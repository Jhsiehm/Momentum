"""Independently check stage and day-30 attention projections from six raw archives.

Report both the superseded and current classifications. This script deliberately
does not import the study code or infer an outcome from a probability.
"""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import re
from xml.etree.ElementTree import fromstring
from zipfile import ZipFile

BULK = Path("data/stage-bulk")
STUDY = Path("data/stage-study")
FLOOR_TEXT = re.compile(
    r"^(considered|debate|the (house|senate) proceeded to (the )?consideration|"
    r"motion to proceed|cloture|on (motion to suspend|passage)|passed (house|senate))"
    r"|^.{0,90} moved to suspend the rules and pass"
)
COMMITTEE_TERMS = ("hearing", "mark-up", "mark up", "markup", "consideration and",
                   "considered", "reported", "filed written report", "filed supplemental report",
                   "filed report", "forwarded by")


def read_rows(path):
    with path.open() as f:
        rows = json.load(f) if path.suffix == ".json" else list(map(json.loads, f))
    by_id = {r["id"]: r for r in rows}
    if len(rows) != len(by_id):
        raise ValueError(f"Duplicate rows in {path}")
    return by_id


def first(values):
    return min(values).isoformat() if values else None


def attention(bill, congress, intro, days, visits, calendars):
    if bill.findtext("title", "").lower().startswith("reserved for"):
        return "reserved number", None
    if intro + timedelta(days=120) >= date(2023 if congress == 117 else 2025, 1, 3):
        return "incomplete window", None
    if days in (30, 120):
        return "date boundary", None
    if days is not None and days < 30:
        return "early passage", None
    close = intro + timedelta(days=30)
    sponsor = bill.findtext("sponsors/item/party")
    bipartisan = None
    if sponsor in ("D", "R"):
        bipartisan = any(
            {member.findtext("party"), sponsor} == {"D", "R"}
            and intro <= date.fromisoformat(member.findtext("sponsorshipDate")) <= close
            and (not member.findtext("sponsorshipWithdrawnDate") or
                 date.fromisoformat(member.findtext("sponsorshipWithdrawnDate")) > close)
            for member in bill.findall("cosponsors/item")
        )
    return "at risk", dict(event=days is not None and 31 <= days <= 119,
                           committee=any(intro <= d <= close for d in visits),
                           calendar=any(intro <= d <= close for d in calendars),
                           bipartisan=bipartisan)


def check(job):
    congress, kind = job
    stem = f"BILLSTATUS-{congress}-{kind}"
    source = BULK / (stem + ".zip")
    manifest = json.loads((BULK / "manifest.json").read_text())
    digest = next(a["sha256"] for a in manifest["archives"] if a["name"] == source.name)
    if sha256(source.read_bytes()).hexdigest() != digest:
        raise ValueError(source)
    projected = read_rows(STUDY / "projection3" / (stem + ".jsonl"))
    audit = read_rows(STUDY / "final" / f"attention-{congress}.json") if congress < 119 else {}
    changes, mismatches, broader = [], [], []
    counts = Counter()
    with ZipFile(source) as archive:
        for name in archive.namelist():
            raw = archive.read(name)
            uid = name.split(str(congress), 1)[1][:-4] + "-" + str(congress)
            row = projected.pop(uid)
            if sha256(raw).hexdigest() != row["sha256"]:
                raise ValueError(f"XML changed for {uid}")
            bill = fromstring(raw).find("bill")
            intro = date.fromisoformat(bill.findtext("introducedDate"))
            passes = {"House": [], "Senate": []}
            floor, generic, visits, calendars, concurrence = [], [], [], [], []
            counts["bills"] += 1
            for a in bill.findall("actions/item"):
                when = date.fromisoformat(a.findtext("actionDate"))
                step, code = a.findtext("type"), a.findtext("actionCode")
                text = a.findtext("text") or ""
                lower = text.lower()
                if a.findtext("sourceSystem/code") == "9":
                    if code in ("17000", "8000"):
                        chamber = "House" if code == "8000" else "Senate"
                        passes[chamber].append(when)
                        if not text.startswith("Passed/agreed to in " + chamber):
                            mismatches.append([uid, "passage text", text])
                    if code in ("17000", "8000", "18000", "9000"):
                        floor.append(when)
                if step == "Committee" and "discharged" not in lower and not lower.startswith("referred "):
                    if any(word in lower for word in COMMITTEE_TERMS):
                        visits.append(when)
                if step == "Calendars" and lower.startswith("placed on"):
                    calendars.append(when)
                if step == "Floor":
                    if code in {"H30000", "H30300", "H37100", "H37300"} or FLOOR_TEXT.search(lower):
                        floor.append(when)
                    if code == "H8D000":
                        generic.append((when, text))
                    if "to concur in the house amendment" in lower or "to concur in the senate amendment" in lower:
                        concurrence.append(when)
            dates = {k.lower(): first(v) for k, v in passes.items()}
            dates["floor"] = first(floor)
            for key, value in dates.items():
                if value != row[key]:
                    mismatches.append([uid, key, value, row[key]])
            if generic and (not floor or min(generic)[0] < min(floor)):
                when, text = min(generic)
                changes.append(dict(id=uid, issue="floor date" if floor else "floor only",
                                    old=when.isoformat(), corrected=first(floor), evidence=text))
            if all(passes.values()) and not row["resolve"] and concurrence:
                broader.append(dict(id=uid, concurrence=first(concurrence)))
            if congress == 119:
                continue
            passage = passes[bill.findtext("originChamber")]
            days = (min(passage) - intro).days if passage else None
            status, flags = attention(bill, congress, intro, days, visits, calendars)
            saved = audit[uid]
            if (status, flags) != (saved["status"], saved["result"]):
                mismatches.append([uid, "attention", status, flags, saved])
            counts[status] += 1
            if flags:
                counts["events"] += int(flags["event"])
                counts["no cosponsor items"] += int(not bill.findall("cosponsors/item"))
                if flags["committee"] and min(visits) < intro:
                    changes.append(dict(id=uid, issue="committee in window", old=first(visits),
                                        corrected=first([d for d in visits if d >= intro]),
                                        event=flags["event"]))
    if projected:
        raise ValueError(f"Rows absent from XML for {stem}")
    return dict(congress=congress, kind=kind, counts=counts, mismatches=mismatches,
                rule_differences=sorted(changes, key=lambda x: x["id"]),
                additional_concurrence=sorted(broader, key=lambda x: x["id"]))


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        checks = list(pool.map(check, [(c, k) for c in (117, 118, 119) for k in ("hr", "s")]))
    print(json.dumps(checks, ensure_ascii=False, indent=2, sort_keys=True))
    if any(x["mismatches"] for x in checks):
        raise SystemExit("See listed deviations")
