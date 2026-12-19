"""Expand all-panel House agenda locators. Only Clerk XML supplies evidence dates."""
import argparse
from collections import defaultdict, Counter
import csv
import io
import json
from functools import lru_cache
from pathlib import Path
import re
from zipfile import ZipFile

from .agenda_house_capture import CLERK, digest, form_for
from .expanded_house_capture import (LOCATOR, OUT, PRIOR, STATIC, STOP, Sources as EventSources,
                                     days, months, parallel)

OLD = Path("docs/operations/runs/2026-12-19-stage-agenda/house")
OLD_HASH = "6f45514b014220cfb48b6a1a820becfe8526d1a22ac0639b93504f084e2e2499"
BICAM = PRIOR.parent/"bicam.zip"
BICAM_HASH = "27e52cbc40c5a0281af5c89cecb62f0296d8c2b1585a0cece32d5f4b52ae196d"
BICAM_URL = "https://downloads.bicam.net/committee-meetings/bicam_committeemeetings.zip"
BICAM_PATH = "bicam_committeemeetings/committeemeetings"
BILL = re.compile(r"\b(?:h\s*\.?\s*r|s)\s*\.?\s*\d|\bbills?\b|\blegislat(?:ion|ive)\b", re.I)
BUSINESS = re.compile(
    r"\bmark[ -]?ups?\b|\bbusiness meeting\b|\bcommittee (?:business|prints?)\b|\bconsideration of\b"
    r"|\b(?:various|legislative|pending|several) measures\b|\bdiscussion draft\b|\bexecutive session\b"
    r"|\b(?:h|s)\s*\.?\s*(?:(?:j|con)\s*\.?\s*)?res\.?\s*\d|\bh\s*\.?\s*r\s*\.?\s*__"
    r"|\b(?:joint |concurrent )?resolution (?:on|to|of)\b", re.I)


@lru_cache(maxsize=1)
def old_sources():
    raw = (OLD/"manifest.json").read_bytes()
    if digest(raw) != OLD_HASH:
        raise ValueError("Prior House manifest changed")
    manifest = json.loads(raw)
    for name in ("events.tsv", "sources.json", "panels.tsv", "notices.tsv"):
        if digest((OLD/name).read_bytes()) != manifest["hashes"][name]:
            raise ValueError("Prior House evidence changed "+name)
    return json.loads((OLD/"sources.json").read_bytes())


def old_index():
    old_sources()
    with (OLD/"events.tsv").open() as stream:
        return {e["event"]: set(e["indexed"].split(" | ")) for e in csv.DictReader(stream, delimiter="\t")}


def read_bicam(path=BICAM):
    """BICAM provides XML locators and additional candidates, never publication times."""
    if digest(path.read_bytes()) != BICAM_HASH:
        raise ValueError("Unexpected committee meeting locator archive")
    known, selected, locators = {}, defaultdict(set), defaultdict(set)
    with ZipFile(path) as archive:
        def rows(suffix):
            with archive.open(BICAM_PATH+suffix+".csv") as csvfile:
                yield from csv.DictReader(io.TextIOWrapper(csvfile))
        for row in rows(""):
            key = row["meeting_id"]
            if row["chamber"] != "house" or not re.fullmatch(r"\d{6}", key):
                continue
            known[key] = row["date"][:10]
            if row["meeting_type"] == "Markup":
                selected[key].add("bicam_markup")
            if BILL.search(row["title"]) or BUSINESS.search(row["title"]):
                selected[key].add("bicam_title")
        for row in rows("_associated_bills"):
            key = row["meeting_id"]
            if key in known and re.fullmatch(r"(?:hr|s)\d+-\d+", row["bill_id"]):
                selected[key].add("bicam_bill")
        # The archive includes hundreds of MB of padding. Match only fixed,
        # bounded URL fragments across chunk boundaries and deduplicate.
        title = re.compile(rb"/house/(\d{6})/documents/((?:HHRG|HMKP|HMTG)-11\d-[A-Z]{2}\d{2}-\d{8})[-.]")
        bill = re.compile(rb"/house/(\d{6})/documents/BILLS-11\d-?(?:HR|S)\d", re.I)
        with archive.open(BICAM_PATH+"_meeting_documents.csv") as stream:
            tail = b""
            while chunk := stream.read(4 << 20):
                data = tail+chunk
                tail = data[-160:]
                for k, loc in title.findall(data):
                    key = k.decode()
                    if key in known:
                        locators[key].add(loc.decode())
                        if loc.startswith(b"HMKP-"):
                            selected[key].add("bicam_markup")
                for k in bill.findall(data):
                    key = k.decode()
                    if key in known:
                        selected[key].add("bicam_bill_document")
        for row in rows("_witness_documents"):
            key = row["meeting_id"]
            m = re.search(r"/((?:HHRG|HMKP|HMTG)-11\d-[A-Z]{2}\d{2})-[^/]{1,250}-(\d{8})\.", row["url"])
            if m and key in known:
                locators[key].add(m[1]+"-"+m[2])
        panels = defaultdict(set)
        for row in rows("_committees"):
            if row["meeting_id"] in known and re.fullmatch(r"h[sl][a-z]{2}\d{2}", row["committee_code"]):
                panels[row["meeting_id"]].add(row["committee_code"][2:].upper())
        for row in rows(""):
            key = row["meeting_id"]
            if key in known and not locators[key] and len(panels[key]) == 1:
                kind = {"Hearing":"HHRG", "Markup":"HMKP", "Meeting":"HMTG"}.get(row["meeting_type"])
                if kind:
                    locators[key].add("-".join([kind, row["congress"], next(iter(panels[key])),
                                                known[key].replace("-", "")]))
    return known, selected, locators


def direct_url(key, loc):
    if not LOCATOR.fullmatch(loc) or not re.fullmatch(r"\d{6}", key):
        raise ValueError("Unsafe locator")
    _, _, panel, stamp = loc.split("-")
    return f"{STATIC}{panel[:2]}/{panel}/{stamp}/{key}/{loc}.xml"


def event(source, key, locators, old):
    if key in old:
        for prefix in ("detail-", "event-"):
            name = prefix+key
            path = source.raw/(name+".body")
            if not path.exists() and source.prior:
                path = source.prior/(name+".body")
            if digest(path.read_bytes()) != old_sources()[name]["sha256"]:
                raise ValueError("Frozen event changed "+key)
    if key not in old and len(locators.get(key, ())) == 1:
        location = next(iter(locators[key]))
        if LOCATOR.fullmatch(location):
            raw = source.get("direct-"+key, direct_url(key, location))
            if b"<committee-meeting " in raw:
                return raw
    url = CLERK+"ByEvent.aspx?EventID="+key
    detail = source.get("detail-"+key, url)
    form = form_for(detail)
    # The PDFs linked on the public detail page also carry the XML basename.
    # Never infer a publication date or a posted bill from the links.
    if key not in old and not locators.get(key):
        found = set(re.findall(r"/"+key+r"/("+LOCATOR.pattern+r")[-.]", detail.decode("utf-8-sig")))
        if len(found) == 1:
            raw = source.get("linked-"+key, direct_url(key, next(iter(found))))
            if b"<committee-meeting " in raw:
                return raw
    return source.get("event-"+key, url, form) if form else b""


def selection(source, seed_only=False):
    known, selected, locators = read_bicam()
    old = old_index()
    indexed, listed = defaultdict(set), {}
    print("BICAM", len(known), "selected", len(selected), "with locators",
          sum(len(locators.get(k, ())) == 1 for k in selected), flush=True)
    if not seed_only:
        monthly = months(source)
        listed = days(source, monthly)
        for day, events in listed.items():
            missing = monthly[day] - set(events)
            if missing:
                raise ValueError(f"Missing calendar IDs on {day}: {missing}")
            for key, title in events.items():
                indexed[key].add(str(day))
                if BILL.search(title) or BUSINESS.search(title):
                    selected[key].add("clerk_title")
    for key, d in known.items():
        if d and d <= str(STOP) and not indexed.get(key):
            indexed[key].add(d)
    for key, dates in old.items():
        selected[key].add("prior")
        indexed[key].update(dates)
    print("Total selected", len(selected), "from", len(indexed), "distinct IDs", flush=True)
    return known, selected, locators, old, indexed, listed


def capture(source, seed_only=False, clerk_only=False):
    known, selected, locators, old, indexed, listed = selection(source, seed_only)
    todo = set(selected)-set(known)-set(old) if clerk_only else set(selected)
    parallel(lambda k: len(event(source, k, locators, old)), sorted(todo, reverse=True), "XML")
    print("HTTP", dict(Counter(r["status"] for r in source.index.values())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--out", type=Path, default=OUT)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--seed-only", action="store_true")
    group.add_argument("--clerk-only", action="store_true")
    args = parser.parse_args()
    capture(EventSources(args.out, args.download, spacing=.45 if args.seed_only else .27 if args.clerk_only else .22),
            args.seed_only, args.clerk_only)
