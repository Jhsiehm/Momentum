"""Extract advanced business from all sampled Senate and joint committee headings, 108–119."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from html import unescape
import csv
import gzip
import json
from pathlib import Path
import re

from scripts import agenda_senate as v1
from scripts import expanded_senate_capture as cap
from scripts.stage_backtest_docker import digest, save, verify

PREV = Path("docs/operations/runs/2026-12-19-stage-agenda/senate")
INVENTORY = cap.BASE.parent/"actions/inventory.tsv"
EXTRA = {"Budget": "ssbu00", "Judiciary": "ssju00", "Ethics": "slet00",
         "Governmental Affairs": "ssga00", "Joint Economic Committee": "jsec00",
         "Joint Committee on the Library": "jslc00", "Joint Committee on Printing": "jspr00",
         "Joint Committee on Taxation": "jstx00", "Commission on Security and Cooperation in Europe": "jcse00",
         "United States Senate Caucus on International Narcotics": "scnc00"}
PANELS = {**v1.PANELS, **EXTRA}


def rows(path):
    with path.open() as stream:
        yield from csv.DictReader(stream, delimiter="\t", strict=True)


def load(archive, key):
    meta = json.loads((archive/(key+".json")).read_bytes())
    raw = gzip.decompress((archive/(meta["key"]+".gz")).read_bytes())
    if v1.SHA(raw) != meta["sha256"] or len(raw) != meta["bytes"]:
        raise ValueError("Content changed "+key)
    return meta, raw


def heading(line):
    raw = line.strip()
    if not 5 <= len(line)-len(line.lstrip()) <= 8:
        return None
    named = v1.PANEL.fullmatch(line.rstrip())
    if named:
        return PANELS.get(named[1], "skip")
    if raw.startswith(("Joint ", "Commission on ", "United States Senate Caucus ", "Conferees")):
        return PANELS.get(raw, "skip")
    return PANELS.get(raw)


def entries(text, issue):
    """Read older bare parent headings too. Preserve the order within each article."""
    section = re.split(r"(?m)^[ \t]*MEETINGS SCHEDULED[ \t]*$", text)
    if len(section) != 2:
        return
    meeting, panel, parts, index = None, None, [], 0
    for line in section[1].splitlines()+["CANCELLATIONS"]:
        raw = line.strip()
        change, stamp, parent = v1.CHANGE.match(raw), v1.DAY.fullmatch(raw), heading(line)
        if not (change or stamp or parent):
            if panel and raw:
                parts.append(raw)
            continue
        if panel and meeting and parts:
            body = " ".join(" ".join(parts).split())
            if not re.search(r"\b(?:postponed|cancelled|canceled|rescheduled)\b", body, re.I):
                kind = "markup" if re.search(r"\bmark[ -]?up\b", body, re.I) else (
                    "hearing" if re.search(r"\bhearings?\b", body, re.I) else "other")
                ids = sorted({("hr" if k.upper().startswith("H") else "s")+n+"-"+str(v1.congress(issue))
                              for k, n in v1.BILL.findall(body)})
                yield index, panel, meeting, kind, ids, v1.SHA(body.encode())
        panel, parts = None, []
        if change:
            break
        if stamp:
            month, d, year = stamp.groups()
            m = v1.MONTHS.index(month)+1
            try:
                day = date(int(year or issue.year+int(issue.month == 12 and m == 1)), m, int(d))
            except ValueError:
                meeting = None
                continue
            meeting = day if 0 < (day-issue).days <= 60 and v1.congress(day) == v1.congress(issue) else None
        if parent and parent != "skip":
            panel, index = parent, index+1


def build(out=cap.BASE):
    prev = json.loads((PREV/"manifest.json").read_bytes())
    verify({str(PREV/k): v for k, v in prev["hashes"].items()})
    inventory = {r["id"] for r in rows(INVENTORY)}
    prior = set(cap.original.days())
    stats = defaultdict(Counter)
    sources = []
    panels, notices, events = [], [], []
    published = {r["event"]: r for r in rows(PREV/"entries.tsv")}
    for idx, day in enumerate(cap.days()):
        issue = date.fromisoformat(day)
        group = stats[v1.congress(issue)]
        group["attempts"] += 1
        archive = cap.PRIOR if day in prior else cap.ARCHIVE
        meta, xml = load(archive, day)
        group["issue_http_"+str(meta["http"])] += 1
        sources.append(meta)
        if meta["code"] or meta["http"] != 200:
            continue
        created = re.search(rb'<recordCreationDate[^>]*>(\d{4}-\d\d-\d\d)', xml)
        if not created or not re.search(rb'<dateIssued[^>]*>'+day.encode()+b'</dateIssued>', xml):
            group["metadata_gap"] += 1
            continue
        available = max(issue+timedelta(days=1), date.fromisoformat(created.group(1).decode()))
        hits = cap.HIT.findall(xml)
        group["unlocated"] += int(not hits)
        for loc in hits:
            key = loc.decode()
            rec, data = load(archive, key)
            sources.append(rec)
            group["article_http_"+str(rec["http"])] += 1
            if rec["http"] != 200 or rec["code"]:
                continue
            text = unescape(re.sub(r"<[^>]+>", "", data.decode("utf-8", "replace")))
            if "SENATE COMMITTEE MEETINGS" not in text or "MEETINGS SCHEDULED" not in text:
                group["unrecognized"] += 1
                continue
            group["creation_over_30_days"] += int((available-issue).days > 30)
            old = {(p, m, k, h): n for n, p, m, k, ids, h in v1.entries(text, issue)} if day in prior else {}
            for i, panel, meet, kind, ids, proof in entries(text, issue):
                if meet <= available:
                    group["no_lead"] += 1
                    group["names_without_lead"] += len(ids)
                    continue
                original = old.get((panel, meet, kind, proof))
                event = key+"#"+(str(original) if original else "v2-"+str(i))
                clean = [v for v in ids if v in inventory]
                group["out_of_inventory"] += len(ids)-len(clean)
                if original:
                    saved = published.pop(event)
                    if [saved[k] for k in ("available", "meeting", "bills", "panel", "kind", "text_sha256")] != [
                            str(available), str(meet), "|".join(clean) or "NA", panel, kind, proof]:
                        raise ValueError("Changed v1 evidence "+event)
                group["meetings"] += 1
                group["named"] += len(clean)
                group["named_"+kind] += len(clean)
                group["possible_days"] += len(clean)*int((meet-available).days >= 2)
                panels.append((panel, available, meet, kind, event))
                notices.extend((v, available, meet, kind, event) for v in clean)
                events.append((event, day, available, meet, panel, kind, "|".join(clean) or "NA", proof))
    if published or len(set(v[0] for v in events)) != len(events):
        raise ValueError("Unreconciled agenda events "+str(list(published)[:5]))
    v1.table(out/"panels.tsv", "panel available meeting kind event", panels)
    v1.table(out/"notices.tsv", "id available meeting kind event", notices)
    v1.table(out/"entries.tsv", "event issue available meeting panel kind bills text_sha256", events)
    save(out/"sources.json", sources)
    for name in ("panels.tsv", "notices.tsv"):
        if not set((PREV/name).read_text().splitlines()) <= set((out/name).read_text().splitlines()):
            raise ValueError("Lost v1 evidence")
    report = dict(version="senate-expanded-v2", counts=stats, rows=len(events), named=len(notices),
                  distinct_bills=len({r[0] for r in notices}), kinds=Counter(r[3] for r in notices),
                  prior_rows=prev["rows"], prior_named=prev["named"], inventory=digest(INVENTORY),
                  hashes={f: digest(out/f) for f in ("panels.tsv", "notices.tsv", "entries.tsv", "sources.json")})
    save(out/"manifest.json", report)
    print(len(events), len(notices), report["distinct_bills"], report["kinds"])


if __name__ == "__main__":
    build()
