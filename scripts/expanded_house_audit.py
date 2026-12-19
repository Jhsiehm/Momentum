"""Check the expanded House ledger against source XML and BILLSTATUS filenames only."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from .expanded_house_capture import OUT
from .expanded_house_events import OLD

BULK = Path("data/stage-bulk")


def require(test, message):
    if not test:
        raise ValueError(message)


def ids_from_archive(root):
    """Only the published member names are inspected. No actions or labels are read."""
    known = set()
    for c in range(108, 120):
        for kind in ("hr", "s"):
            with ZipFile(root/f"BILLSTATUS-{c}-{kind}.zip") as z:
                for name in z.namelist():
                    m = re.search(rf"BILLSTATUS-{c}({kind}\d+)\.xml$", name)
                    if m:
                        known.add(f"{m[1]}-{c}")
    return known


def rows(path):
    return list(csv.DictReader(io.StringIO(path.read_text()), delimiter="\t", strict=True))


def time_known(obj, first, public, releases):
    pairs = [(obj.attrib[first], obj.attrib[public])]
    pairs.extend((update.attrib["date"], update.attrib["publish-date"]) for update in obj.iter("update-date"))
    for edit, release in pairs:
        require(release in releases and datetime.fromisoformat(edit) <= datetime.fromisoformat(release),
                "Invalid release history")
    return max(datetime.fromisoformat(release).date() for _, release in pairs)


def review_sample(events, documents):
    """Two retained and two excluded BRs per available Congress, at most one per meeting in each group."""
    groups = defaultdict(list)
    for doc in documents:
        tag = doc["event"]+":"+doc["ordinal"]
        rank = sha256(("expanded-house-20261219:"+tag).encode()).hexdigest()
        c = events[doc["event"]]["congress"]
        groups[c, doc["reason"] == "eligible"].append((rank, tag))
    sampled = {}
    for (c, retained), group in sorted(groups.items()):
        seen, keys = set(), []
        for _, tag in sorted(group):
            k = tag.split(":")[0]
            if k not in seen:
                seen.add(k)
                keys.append(tag)
            if len(keys) == 2:
                break
        sampled[c+("-retained" if retained else "-excluded")] = keys
    return sampled


def audit(out, bulk):
    manifest = json.loads((out/"manifest.json").read_text())
    for name, expected in manifest["hashes"].items():
        require(sha256((out/name).read_bytes()).hexdigest() == expected, "Ledger hash mismatch "+name)
    sources = json.loads((out/"sources.json").read_text())
    raw = out/"raw"
    for key, source in sources.items():
        require(source["sha256"] == sha256((raw/(key+".body")).read_bytes()).hexdigest(),
                "Unverified HTTP response "+key)
    panels, notices = rows(out/"panels.tsv"), rows(out/"notices.tsv")
    documents = rows(out/"documents.tsv")
    events = {r["event"]: r for r in rows(out/"events.tsv")}
    known = ids_from_archive(bulk)
    require(len(events) == manifest["discovered"] and len(documents) == manifest["document_count"],
            "Bad ledger totals")
    for name, ledger, field in (("notices.tsv", notices, "id"), ("panels.tsv", panels, "panel")):
        expected = rows(OLD/name)
        require(len({(r["event"], r[field]) for r in ledger}) == len(ledger), "Repeated key "+name)
        require({tuple(sorted(r.items())) for r in ledger} >= {tuple(sorted(r.items())) for r in expected},
                "Missing previous evidence "+name)
    bill_dates = defaultdict(list)
    per_event, details, all_bodies = {}, {}, set()
    for key, header in events.items():
        if header["reason"] != "eligible":
            continue
        method = next((m for m in ("event", "linked", "direct") if m+"-"+key in sources and
                       sources[m+"-"+key]["status"] == 200), None)
        require(method is not None, "Missing XML "+key)
        source = ET.parse(raw/f"{method}-{key}.body")
        root = source.getroot()
        md = root.find("meeting-details")
        require(root.attrib["meeting-id"] == root.attrib["meeting-type"]+key, "Meeting mismatch "+key)
        require(root.findtext("current-status") in ("S", "R"), "Unsupported meeting status "+key)
        planned = md.findtext("meeting-date/calendar-date")
        require(planned == header["meeting"] and planned in header["indexed"].split(" | "), "Bad date "+key)
        releases = {item.attrib["date"] for item in root.find("publish-dates")}
        earliest = time_known(root_for_dates(root, md), "create-date", "orig-publish-date", releases)
        shown = date.fromisoformat(header["available"])
        require(earliest <= shown < date.fromisoformat(planned), "Invalid panel availability "+key)
        bodies = {x.attrib["id"].lower() for x in md.iter("committee-name")}
        all_bodies.update(bodies)
        per_event[key] = (bodies, releases, shown)
        details[key] = [d for d in root.findall("meeting-documents/meeting-document") if d.get("type") == "BR"]
    for r in panels:
        bodies, _, when = per_event[r["event"]]
        require(r["panel"][2:] in bodies and str(when) == r["available"] and
                r["meeting"] == events[r["event"]]["meeting"], "Wrong committee "+r["event"])
    for d in documents:
        if d["reason"] != "eligible":
            continue
        key = d["event"]
        _, releases, when = per_event[key]
        doc = details[key][int(d["ordinal"])-1]
        release = time_known(doc, "add-date", "publish-date", releases)
        require(str(max(when, release)) == d["available"] < events[key]["meeting"], "Bad BR date "+key)
        number = re.sub(r"[.\s]", "", doc.findtext("legis-num").lower())
        prefix = d["id"].split("-")[0]
        require(number == prefix or number == prefix.lstrip("hrs"), "Number drift "+key)
        require(d["id"] in known, "Nonexistent official bill "+d["id"])
        bill_dates[key, d["id"]].append(d["available"])
    require(len(bill_dates) == len(notices), "Missing or extra named notices")
    leads = Counter()
    for r in notices:
        require(r["available"] == min(bill_dates[r["event"], r["id"]]) and
                r["meeting"] == events[r["event"]]["meeting"], "Wrong earliest bill date "+r["event"])
        days = (date.fromisoformat(r["meeting"])-date.fromisoformat(r["available"])).days
        leads["1" if days == 1 else "2-7" if days <= 7 else "8-14" if days <= 14 else "15+"] += 1
    print(json.dumps(dict(source_responses=len(sources), meetings=len(per_event), panel_entries=len(panels),
                          unique_body_codes=len(all_bodies), bill_pairs=len(notices),
                          unique_bills=len({r["id"] for r in notices}), lead_days=leads,
                          published_bill_ids=len(known), sample=review_sample(events, documents)),
                     indent=2, sort_keys=True))


def root_for_dates(root, details):
    """Only edits to meeting details affect the meeting clock, independently from attachments."""
    node = ET.Element("meeting", dict(root.attrib))
    node.append(details)
    return node


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--bulk", type=Path, default=BULK)
    options = parser.parse_args()
    audit(options.out, options.bulk)
