"""Offline, all-panel House advance notices. Uses posting records only."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from .agenda_house import (
    BILL, EVENT, FIELDS, export, identify, meeting_kind, publications,
    record as old_record, registers, revisions, stamp, tally,
)
from .agenda_house_capture import digest, pack, save
from .expanded_house_events import (
    BICAM_HASH, BICAM_URL, EventSources, OLD, OUT, STOP, event, old_sources, selection,
)


# Explicit 108–119 Clerk IDs and THOMAS parents in committees-{current,historical}.yaml
# commit 97261713f5dcd1b846050130cea77eded642268b. Do not infer from a title or BICAM prefix.
PARENT = {code[-2:]: code.lower() for code in (
    "HSAG HSAP HSAS HSBA HSBU HSED HSFA HSGO HSHA HSHM HSIF HSII HLIG HSJU HSPW HSRU "
    "HSSM HSSO HSSY HSVR HSWM HSZS HSQJ HSVC HSFD HSZT HSGW HSCN HSEF HSMH HSIJ").split()}


def canonical_panel(node):
    code = node.get("id", "")
    if not re.fullmatch("[A-Z]{2}[0-9]{2}", code) or code[:2] not in PARENT:
        return ""
    parent = node.get("parent-name") or node.text or ""
    if re.search(r"\bJoint Committee\b|\bSenate\b", parent, re.I):
        return ""
    return PARENT[code[:2]]+code[2:]


def bill_number(doc, congress):
    """Require the v1 direct citation and reject a contradictory canonical file link."""
    bid, basis = identify(doc, congress)
    if not bid:
        return bid, basis
    for link in doc.findall(".//file"):
        found = re.search(r"/BILLS-(\d{3})-?(hr|s)(\d+)(?!\d)", link.get("doc-url", ""), re.I)
        if found and bid != found[2].lower()+found[3]+"-"+found[1]:
            return "", "file_link_conflict"
    return bid, basis


def record(raw, key, indexed):
    """Audit final published meeting details and all BR entries, including exclusions."""
    row = dict.fromkeys(EVENT, "")
    row.update(event=key, indexed=" | ".join(sorted(indexed)))
    if not raw or b"<committee-meeting " not in raw:
        row["reason"] = "missing_xml"
        return row, []
    if b"<!ENTITY" in raw or b"\x00" in raw:
        raise ValueError("Unexpected XML")
    root = ET.fromstring(raw)
    details = root.find("meeting-details")
    if (root.tag != "committee-meeting" or not re.fullmatch(
            r"[A-Z]{4}"+re.escape(key), root.get("meeting-id", "")) or details is None):
        raise ValueError("Meeting identity "+key)
    changes = details.findall(".//update-date")
    bodies = sorted({canonical_panel(node) for node in details.findall(".//committee-name")} - {""})
    docs = root.findall("meeting-documents/meeting-document[@type='BR']")
    congress = int(root.get("congress-num"))
    releases = {e.get("date") for e in root.findall("publish-dates/publish-date")}
    row.update(congress=congress, meeting=details.findtext("meeting-date/calendar-date") or "",
               kind=meeting_kind(root, details), panel=" | ".join(bodies),
               status=root.findtext("current-status") or "", first=root.get("orig-publish-date"),
               revisions=revisions(changes), bill_docs=len(docs))
    try:
        if root.get("meeting-id") != root.get("meeting-type", "")+key:
            raise ValueError("type_conflict")
        if row["status"] not in {"S", "R"}:
            raise ValueError({"C": "cancelled_snapshot", "P": "postponed_snapshot"}.get(
                row["status"], "unknown_status"))
        if not bodies:
            raise ValueError("missing_panel")
        if not row["meeting"] or row["meeting"] not in indexed:
            raise ValueError("date_mismatch")
        day = date.fromisoformat(row["meeting"])
        start = date(1787+2*congress, 1, 3)
        if not (108 <= congress <= 119 and start <= day < date(start.year+2, 1, 3) and day <= STOP):
            raise ValueError("congress_boundary")
        when = publications(root, "create-date", changes, releases)
        if row["status"] == "R" and not any(stamp(e.get("publish-date")) >
                                            stamp(row["first"]) for e in changes):
            when = max(when, max(map(stamp, releases)), stamp(root.get("update-date")))
        row["available"] = str(when.date())
        if when.date() < start or when.date() >= day:
            raise ValueError("outside_advance_window")
        row["reason"] = "eligible"
    except ValueError as exc:
        row["reason"] = str(exc)
    ledger = []
    for i, doc in enumerate(docs, 1):
        changes = doc.findall(".//update-date")
        bid, basis = bill_number(doc, congress)
        entry = dict(event=key, ordinal=i, id=bid, basis=basis, first=doc.get("publish-date"),
                     revisions=revisions(changes), removed=doc.get("remove-date", ""), available="")
        try:
            if not bid:
                raise ValueError(basis)
            if row["reason"] != "eligible":
                raise ValueError("no_advance_meeting")
            known = max(when, publications(doc, "add-date", changes, releases))
            entry["available"] = str(known.date())
            if known.date() >= day:
                raise ValueError("outside_advance_window")
            entry["reason"] = "eligible"
        except ValueError as exc:
            entry["reason"] = str(exc)
        ledger.append(entry)
    return row, ledger


def inclusion(rows, previous):
    with previous.open() as stream:
        old = list(csv.DictReader(stream, delimiter="\t"))
    canonical = lambda r: tuple(sorted(r.items()))
    if not set(map(canonical, old)).issubset(set(map(canonical, rows))):
        raise ValueError("Missing sealed v1 notices or panels")
    return len(old)


def build(out, publish=None):
    source = EventSources(out)
    known, selected, locations, old, indexed, listed = selection(source)
    events, documents = [], defaultdict(list)
    clerk_ids = {key for keys in listed.values() for key in keys}
    catalog = []
    for key, dates in sorted(indexed.items()):
        catalog.append(dict(event=key, indexed=" | ".join(sorted(dates)),
                            clerk=int(key in clerk_ids), bicam=int(key in known),
                            selection=" | ".join(sorted(selected.get(key, ())))))
    for key in sorted(selected):
        xml = event(source, key, locations, old)
        if key in old:
            row, docs = old_record(xml, key, tuple(sorted(old[key])))
        else:
            row, docs = record(xml, key, indexed[key])
        events.append(row)
        documents[key].extend(docs)
    if not set(selected) <= set(indexed):
        raise ValueError("Incomplete index")
    panels, notices = registers(events, documents)
    old_panels = inclusion(panels, OLD/"panels.tsv")
    old_notices = inclusion(notices, OLD/"notices.tsv")
    docs = [doc for group in documents.values() for doc in group]
    outputs = {"events.tsv": export(EVENT, events), "documents.tsv": export(BILL, docs),
               "catalog.tsv": export(["event", "indexed", "clerk", "bicam", "selection"], catalog),
               "panels.tsv": export(["panel"]+FIELDS, panels),
               "notices.tsv": export(["id"]+FIELDS, notices), "sources.json": pack(source.index)}
    groups = {}
    for c in range(108, 120):
        ids = {e["event"] for e in events if e["congress"] == c}
        nr = [r for r in notices if r["event"] in ids]
        pr = [r for r in panels if r["event"] in ids]
        groups[str(c)] = dict(events=len(ids), panels=len(pr), notices=len(nr),
                              parents=len({r["panel"][:4] for r in pr}),
                              bills=len({r["id"] for r in nr}), bill_kinds=tally(nr, "kind"),
                              panel_kinds=tally(pr, "kind"))
    manifest = dict(version="house-expanded-agenda-v2", as_of=str(STOP), months=216,
                    selected_days=len(listed), by_year=dict(Counter(d.year for d in listed)),
                    earliest_day=str(min(listed)), latest_day=str(max(listed)),
                    clerk_meetings=len(clerk_ids), clerk_listings=sum(map(len, listed.values())),
                    clerk_dates_reused=sum("day-"+str(d) in old_sources() for d in listed),
                    bicam_meetings=len(known), bicam_only_selected=len(set(selected)-clerk_ids),
                    selection=dict(Counter(reason for reasons in selected.values() for reason in reasons)),
                    bicam_only=len(set(known)-clerk_ids), catalog_ids=len(indexed),
                    discovered=len(events), published_panel_events=len(panels),
                    distinct_parents=len({r["panel"][:4] for r in panels}),
                    distinct_panels=len({r["panel"] for r in panels}),
                    bill_events=len(notices), distinct_bills=len({r["id"] for r in notices}),
                    meetings_with_bill=len({r["event"] for r in notices}),
                    event_reasons=tally(events, "reason"), document_reasons=tally(docs, "reason"),
                    statuses=tally(events, "status"), document_count=len(docs), by_congress=groups,
                    prior=dict(manifest_sha256=digest((OLD/"manifest.json").read_bytes()),
                               events=len(old), panel_entries=old_panels, notices=old_notices),
                    locator_archive=dict(url=BICAM_URL, sha256=BICAM_HASH),
                    source_count=len(source.index), http_status=tally(source.index.values(), "status"),
                    http_attempts=tally(source.index.values(), "attempts"),
                    files={name: digest(data) for name, data in outputs.items()})
    manifest["hashes"] = manifest["files"]
    outputs["manifest.json"] = pack(manifest)
    for name, data in outputs.items():
        save(out/name, data)
        if publish is not None:
            publish.mkdir(exist_ok=True, parents=True)
            save(publish/name, data)
    print(pack(manifest).decode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--publish", type=Path)
    args = parser.parse_args()
    build(args.out, args.publish)
