"""Archive weekly House floor XML and extract dated, bill-specific candidate notices.

Network is opt-in, single-stream and paced. No subject, outcome or fitted data is read.
"""
import argparse
from collections import Counter
import csv
from datetime import date, datetime, timedelta
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
import subprocess
import time
from xml.etree import ElementTree as ET

BASE = "https://docs.house.gov/billsthisweek"
OUT = Path("data/priority-20261219/notices")
START, STOP = date(2017, 1, 2), date(2026, 12, 14)


def weeks():
    return [START + timedelta(weeks=i) for i in range((STOP-START).days // 7 + 1)]


def frozen(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Existing evidence differs at {path}")
        return
    with path.open("xb") as f:
        f.write(data)


def encode(obj):
    return (json.dumps(obj, indent=2, sort_keys=True) + "\n").encode()


def address(week):
    name = week.strftime("%Y%m%d")
    return f"{BASE}/{name}/{name}.xml"


def capture(out):
    folder = out / "raw"
    folder.mkdir(parents=True, exist_ok=True)
    next_request = 0
    counts = Counter()
    for i, week in enumerate(weeks(), 1):
        stem = folder / week.isoformat()
        response = stem.with_suffix(".json")
        if response.exists():
            counts[json.loads(response.read_bytes())["status"]] += 1
            continue
        url = address(week)
        for attempt in range(3):
            time.sleep(max(0, next_request - time.monotonic()))
            next_request = time.monotonic() + .55
            raw = stem.with_suffix(f".{attempt}.body")
            hdr = stem.with_suffix(f".{attempt}.headers")
            if raw.exists() or hdr.exists():
                raise ValueError(f"Inspect partial capture at {stem}")
            result = subprocess.run([
                "curl", "--silent", "--show-error", "--connect-timeout", "10", "--max-time", "35",
                "--max-filesize", "2000000", "--dump-header", str(hdr), "--output", str(raw),
                "--write-out", "%{http_code}", url], capture_output=True)
            code = int(result.stdout or 0)
            if not result.returncode and code in (200, 404):
                break
            print("Request failure", week, attempt, result.returncode, code, flush=True)
            next_request = time.monotonic() + 4 * (attempt+1)
        rec = dict(week=week.isoformat(), url=url, attempts=attempt+1, status=code,
                   curl_code=result.returncode, file=raw.name,
                   sha256=sha256(raw.read_bytes()).hexdigest() if raw.exists() else None,
                   headers_sha256=sha256(hdr.read_bytes()).hexdigest() if hdr.exists() else None)
        frozen(response, encode(rec))
        counts[code] += 1
        if not i % 20 or i == len(weeks()):
            print("House weekly XML", i, week, dict(counts), flush=True)
        if code in (403, 429):
            raise RuntimeError("Stopped after server refusal or throttling")


BILL = re.compile(r"\s*(H\.?\s*R\.?|S\.?)\s*([1-9][0-9]*)\s*", re.I)
FIELDS = ("week", "congress", "item", "id", "available", "status", "add", "publish", "remove",
          "updates", "files")
RULES = [
    "One House repository XML snapshot per Monday. HTTP 404 is unavailable evidence, not absence of plans.",
    "Require a direct floor-item legis-num consisting solely of H.R. or S. plus the number, in a week wholly "
    "inside the XML header Congress. Exclude subitems, indirect references and placeholders. A later "
    "removal cannot erase a qualifying posting. Removal dates in the item register are informational.",
    "Use the latest publication of the primary item and its own dated revisions, each verified against "
    "the weekly list of releases. The header alone cannot date a bill. Attachments and subitems do not "
    "supply the bill number. Record direct attachment timestamps separately and do not use them as "
    "publication of the bill listing. A later edit can obscure earlier coverage.",
    "Date-only source calendar. Require the available date strictly before a prediction checkpoint. "
    "Publications later than the scheduled Sunday do not create an advance notice.",
    "The earliest independently qualifying item per bill and week is retained. Later weeks remain separate.",
    "A surviving listing may be incomplete, revised or cancelled. No real-time archive of every version, "
    "Senate agenda, outcome, bill status or confirmation that consideration occurred is inferred."
]


def stamp(value):
    if not value or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?", value):
        raise ValueError("Missing source date")
    return datetime.fromisoformat(value)


def assess(item, week, congress, releases):
    def dates(path, attribute):
        return [(el.get(attribute, ""), el.get("publish-date", "")) for el in item.findall(path)]

    updates = dates("updates/update-date", "date")
    files = dates("files/file", "add-date")
    start = date(2017 + 2 * (congress - 115), 1, 3)
    end = date(start.year + 2, 1, 3)
    sunday = week + timedelta(days=6)
    rec = dict(week=str(week), congress=congress, item=item.get("id", ""), id="", available="",
               add=item.get("add-date", ""), publish=item.get("publish-date", ""),
               remove=item.get("remove-date", ""), updates=json.dumps(updates), files=json.dumps(files))
    match = BILL.fullmatch(item.findtext("legis-num") or "")
    if not match:
        return dict(rec, status="no_direct_bill")
    if not (115 <= congress <= 119 and start <= week <= sunday < end):
        return dict(rec, status="congress_boundary")
    kind = "hr" if match.group(1).lower().startswith("h") else "s"
    rec["id"] = f"{kind}{match.group(2)}-{congress}"
    stamps = []
    for changed, published in [(rec["add"], rec["publish"]), *updates]:
        try:
            write_time, release_time = stamp(changed), stamp(published)
        except ValueError:
            return dict(rec, status="missing_or_invalid_timestamp")
        if published not in releases or write_time > release_time:
            return dict(rec, status="unconfirmed_publication")
        stamps.append(release_time)
    known = max(stamps).date()
    rec["available"] = str(known)
    if known > sunday:
        return dict(rec, status="after_week")
    if known < start:
        return dict(rec, status="before_congress")
    return dict(rec, status="eligible")


def parse(raw, week):
    if b"<!ENTITY" in raw or b"\x00" in raw:
        raise ValueError("Unexpected XML encoding or entity")
    root = ET.fromstring(raw)
    if root.tag != "floorschedule" or root.get("week-date") != str(week) or week.weekday():
        raise ValueError("Wrong weekly schedule")
    congress = int(root.get("congress-num", "0"))
    releases = {x.get("date") for x in root.findall("publish-dates/publish-date")}
    items = root.findall("category/floor-items/floor-item")
    if len(items) != len(root.findall(".//floor-item")):
        raise ValueError("Unexpected primary item structure")
    return [assess(item, week, congress, releases) for item in items]


def table(rows, fields):
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=fields, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode()


def eligible(records):
    chosen = {}
    for row in records:
        if row["status"] == "eligible":
            key = row["id"], row["week"]
            chosen[key] = min(chosen.get(key, row["available"]), row["available"])
    return [dict(id=bid, available=chosen[bid, week], week=week) for bid, week in sorted(chosen)]


def build(out):
    responses, records, missing = [], [], []
    folder = out / "raw"
    for week in weeks():
        rec = json.loads((folder / f"{week}.json").read_bytes())
        name = f"{week}.{rec['attempts']-1}.body"
        if rec["week"] != str(week) or rec["url"] != address(week) or rec["file"] != name:
            raise ValueError(f"Unexpected receipt at {week}")
        raw = folder / name
        for p, field in ((raw, "sha256"), (raw.with_suffix(".headers"), "headers_sha256")):
            if (sha256(p.read_bytes()).hexdigest() if p.exists() else None) != rec[field]:
                raise ValueError(f"Changed capture at {week}")
        if rec["status"] != 200 or rec["curl_code"]:
            missing.append(dict(week=str(week), status=rec["status"], curl_code=rec["curl_code"]))
        else:
            items = parse(raw.read_bytes(), week)
            rec.update(items=len(items), eligible_items=sum(r["status"] == "eligible" for r in items))
            records.extend(items)
        responses.append(rec)
    kept = eligible(records)
    files = {"house.tsv": table(kept, ("id", "available", "week")), "items.tsv": table(records, FIELDS),
             "sources.json": encode(responses)}
    manifest = dict(version="stage-house-floor-v1", start=str(START), end=str(STOP),
                    source="https://docs.house.gov/committee/Help.aspx", weeks=len(responses),
                    status=Counter(str(r["status"]) for r in responses), gaps=missing,
                    retries=sum(r["attempts"]-1 for r in responses), rules=RULES,
                    items=len(records), reasons=Counter(r["status"] for r in records),
                    removal_dates=sum(bool(r["remove"]) for r in records),
                    later_revision=sum(r["status"] == "eligible" and r["available"] > r["publish"][:10]
                                       for r in records),
                    notice_rows=len(kept), bill_ids=len({r["id"] for r in kept}),
                    rows_by_congress=Counter(r["id"].split("-")[1] for r in kept),
                    hashes={n: sha256(data).hexdigest() for n, data in files.items()},
                    script=sha256(Path(__file__).read_bytes()).hexdigest())
    for name, content in files.items():
        frozen(out / name, content)
    frozen(out / "manifest.json", encode(manifest))
    print(json.dumps({k: v for k, v in manifest.items() if k not in ("rules", "gaps")}, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    if args.download:
        capture(args.out)
    build(args.out)
