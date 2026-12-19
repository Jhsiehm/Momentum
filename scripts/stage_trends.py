"""Descriptive stage cohorts from current renditions. Never emits forecasting labels."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

BULK = Path("data/stage-bulk")
PLAN = Path("docs/research/STAGE_TRENDS_20261218.md")
VERSION = "stage-trends-20261218-v2"
STAGES = ("intro", "committee", "floor", "first", "second", "resolve", "house", "senate")
CUT = "2026-12-18"
WORK = re.compile(r"hearings?\b|mark[ -]?up|consideration and|considered|"
                  r"ordered (?:the (?:bill|measure) )?to be reported|"
                  r"\breported\b|filed (?:written |supplemental )?report|forwarded by", re.I)
FLOOR = re.compile(r"^(?:considered\b|debate\b|the (?:house|senate) proceeded to"
                   r" (?:the )?consideration|(?:motion to proceed|cloture)\b|"
                   r"on (?:motion to suspend|passage)|passed (?:house|senate)\b|"
                   r".{0,90} moved to suspend the rules and pass)", re.I)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def save(path, data):
    payload = (json.dumps(data, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode()
    if path.exists():
        if path.read_bytes() != payload:
            raise ValueError(f"Use a fresh destination. Different bytes at {path}")
    else:
        with path.open("xb") as f:
            f.write(payload)


def extract(raw, member):
    if b"<!DOCTYPE" in raw or b"<!ENTITY" in raw:
        raise ValueError("Unexpected XML declaration")
    b = ET.fromstring(raw).find("bill")
    legacy = b.find("billType") is not None
    if legacy == (b.find("type") is not None):
        raise ValueError(f"Ambiguous identity schema in {member}")
    congress = b.findtext("congress")
    kind = b.findtext("billType" if legacy else "type").lower()
    n = b.findtext("billNumber" if legacy else "number")
    if f"BILLSTATUS-{congress}{kind}{n}.xml" != member:
        raise ValueError("Member and bill identity disagree")
    def panels(item):
        return (item.findtext("chamber", "") + " " + item.findtext("name", "")).strip()
    committees = b.findall("committees/billCommittees/item" if legacy else "committees/item")
    intro = b.findtext("introducedDate")
    party = b.findtext("sponsors/item/party")
    opposition = {"D": "R", "R": "D"}.get(party)
    bipartisan = None
    if opposition and intro:
        end = (date.fromisoformat(intro) + timedelta(days=30)).isoformat()
        bipartisan = any(c.findtext("party") == opposition and
                         intro <= c.findtext("sponsorshipDate", "") <= end and
                         (c.findtext("sponsorshipWithdrawnDate") or "9999") > end
                         for c in b.findall("cosponsors/item"))
    subjects = ("subjects/billSubjects/" if legacy else "subjects/") + "legislativeSubjects/item/name"
    referred = [c.findtext("systemCode", "").lower() for c in committees if
                c.findtext("chamber") == b.findtext("originChamber") and any(
                    a.findtext("date", "")[:10] == intro and
                    a.findtext("name", "").lower() in ("referred to", "reported original measure")
                    for a in c.findall("activities/item"))]
    return dict(id=f"{kind}{n}-{congress}", intro=intro, title=b.findtext("title"), legacy=legacy,
                sponsor=b.findtext("sponsors/item/bioguideId") or b.findtext("sponsors/item/identifiers/bioguideId"),
                sponsor_name=b.findtext("sponsors/item/fullName"), party=party,
                referrals=sorted(set(referred)),
                policy=b.findtext("policyArea/name"),
                committees=sorted({panels(c) for c in committees}),
                subcommittees=sorted({panels(c) + " / " + s.findtext("name", "")
                                      for c in committees for s in c.findall("subcommittees/item")}),
                subjects=sorted({s.text for s in b.findall(subjects)
                                 if s.text}), bipartisan=bipartisan, law_number=b.findtext("laws/item/number"),
                sha256=sha256(raw).hexdigest(),
                latest_date=b.findtext("latestAction/actionDate"), latest=b.findtext("latestAction/text"),
                actions=[dict(date=a.findtext("actionDate"), type=a.findtext("type", ""),
                              source=a.findtext("sourceSystem/code", ""), code=a.findtext("actionCode", ""),
                              text=a.findtext("text", "")) for a in b.findall("actions/item")])


def classify(raw):
    r = raw.copy()
    actions = r.pop("actions")
    kind, number, congress = re.fullmatch(r"(hr|s)([1-9]\d*)-(\d+)", r["id"]).groups()
    c = r["congress"] = int(congress)
    r["chamber"] = "House" if kind == "hr" else "Senate"
    r["source"] = "GovInfo" if c >= 108 else "BICAM"
    ordinal = "th" if 10 <= c % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(c % 10, "th")
    r["url"] = (f"https://www.congress.gov/bill/{c}{ordinal}-congress/"
                f"{r['chamber'].lower()}-bill/{number}/all-actions")
    dates = defaultdict(list)
    flags = set()
    if (r.get("title") or "").lower().startswith("reserved for"):
        flags.add("reserved number")
    if not r.get("intro"):
        flags.add("missing introduction")
    else:
        date.fromisoformat(r["intro"])
    for a in actions:
        d, t, code, txt = a["date"], a["type"], str(a["code"]), a["text"] or ""
        if not d or d > CUT:
            flags.add("undated or future action")
            continue
        date.fromisoformat(d)
        loc = str(a["source"]) == "9"
        if loc and code in ("8000", "17000", "9000", "18000"):
            key = {"8000": "house", "17000": "senate", "9000": "failed_house",
                   "18000": "failed_senate"}[code]
            dates[key].append(d)
            dates["floor"].append(d)
        if t == "Committee" and WORK.search(txt) and not re.search(r"discharged|^referred ", txt, re.I):
            dates["committee"].append(d)
        if t == "Calendars" and txt.lower().startswith("placed on"):
            dates["calendar"].append(d)
        if t == "Floor" and (code in ("H30000", "H30300", "H37100", "H37300")
                             or FLOOR.search(txt)):
            dates["floor"].append(d)
        if t == "ResolvingDifferences" or (loc and (code in ("19500", "20500", "21000", "23000")
                                                    or txt.startswith("Resolving differences"))):
            if code in ("H81000", "H82000", "H82141"):
                dates["procedural"].append(d)
            else:
                dates["exchange"].append(d)
        if loc and (code == "31000" or txt.lower().startswith(("vetoed by", "pocket vetoed"))):
            dates["veto"].append(d)
        if t == "BecameLaw" or re.match(r"^(?:Became (?:Public|Private) Law|Signed by President)", txt, re.I):
            dates["law"].append(d)
    for field in ("committee", "floor", "house", "senate", "calendar", "failed_house",
                  "failed_senate", "veto", "law"):
        r[field] = min(dates[field], default=r.get(field))
    passed = sorted(d for d in (r["house"], r["senate"]) if d)
    r["first"] = passed[0] if passed else None
    r["second"] = passed[-1] if len(passed) == 2 else None
    r["resolve"] = min((d for d in dates["exchange"] if r["second"] and d >= r["second"]), default=None)
    if dates["exchange"] and not r["resolve"]:
        flags.add("exchange lacks prior dual passage")
    if dates["procedural"] and not r["resolve"]:
        flags.add("procedural resolution tag")
    if r["first"] and r["first"] != r[r["chamber"].lower()]:
        flags.add("passage order")
    if r["intro"] and any(r[k] and r[k] < r["intro"] for k in STAGES):
        flags.add("action before introduction")
        r["pre_intro_committee"] = r["committee"]
        r["committee"] = min((d for d in dates["committee"] if d >= r["intro"]), default=None)
    r["enacted"] = bool(r.get("law_number") or r["law"])
    if r.get("law_number") and not r["law"]:
        flags.add("law metadata only")
    if r["enacted"] and not r["second"]:
        flags.add("law lacks dual passage")
    r["last_stage"] = next((k for k in ("resolve", "second", "first", "floor", "committee", "intro")
                            if r[k]), "unknown")
    r["disposition"] = ("Law" if r["enacted"] else "Open" if c == 119 else
                        "Veto recorded" if r["veto"] else
                        "Failed passage vote" if any(r["failed_" + k] and not r[k]
                                                     for k in ("house", "senate")) else
                        "No law recorded")
    r["flags"] = sorted(flags)
    return r


def process(task):
    entry, work = task
    archive = BULK / entry["name"]
    if digest(archive) != entry["sha256"]:
        raise ValueError("Wrong archive")
    temp = work / (archive.stem + ".jsonl")
    with ZipFile(archive) as z, temp.open("x") as dest:
        if len(z.namelist()) != entry["bills"]:
            raise ValueError("Unexpected archive size")
        for name in z.namelist():
            row = classify(extract(z.read(name), name))
            dest.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")
    return temp.name


def parse(work):
    work.mkdir(parents=True, exist_ok=False)
    manifest = BULK / "manifest.json"
    archives = json.loads(manifest.read_text())["archives"]
    if {(a["congress"], a["bill_type"]) for a in archives} != {
            (c, chamber) for c in range(108, 120) for chamber in ("hr", "s")}:
        raise ValueError("Incomplete archive set")
    with ProcessPoolExecutor(5) as pool:
        for name in pool.map(process, [(a, work) for a in archives]):
            print(name, flush=True)
    save(work / "index.json", dict(inputs=digest(manifest), code=digest(Path(__file__)),
                                   files={p.name: digest(p) for p in work.glob("*.jsonl")}))


def cohort(rows, stage, closed=False, limit=1000):
    pool = [r for r in rows if r[stage] and (not closed or r["congress"] < 119)]
    pool.sort(key=lambda r: (-(date.fromisoformat(r[stage]).toordinal()), r["id"]))
    chosen = pool[:limit]
    cutoff = chosen[-1][stage] if chosen else None
    return chosen, dict(available=len(pool), earliest=cutoff, latest=chosen[0][stage] if chosen else None,
                        tied_selected=sum(r[stage] == cutoff for r in chosen),
                        tied_excluded=sum(r[stage] == cutoff for r in pool[limit:]))


def summarize(rows):
    return dict(n=len(rows), enacted=sum(r["enacted"] for r in rows),
                ongoing=sum(r["congress"] == 119 for r in rows),
                disposition=dict(Counter(r["disposition"] for r in rows)),
                last_without_law=dict(Counter(r["last_stage"] for r in rows
                                              if r["congress"] < 119 and not r["enacted"])),
                reached={k: sum(bool(r[k]) for r in rows) for k in STAGES},
                congress=dict(Counter(str(r["congress"]) for r in rows)),
                missing={k: sum(not r.get(k) for r in rows)
                         for k in ("policy", "subjects", "committees", "intro", "title")},
                source=dict(Counter(r["source"] for r in rows)))


def attention(r):
    if "reserved number" in r["flags"]:
        return "reserved number", None
    if not r["intro"]:
        return "missing introduction", None
    intro = date.fromisoformat(r["intro"])
    end = date(1789 + 2 * r["congress"], 1, 3)
    if intro + timedelta(days=120) >= end:
        return "incomplete window", None
    def lag(key):
        return (date.fromisoformat(r[key]) - intro).days if r[key] else None
    passed = lag(r["chamber"].lower())
    if passed in (30, 120):
        return "date boundary", None
    if passed is not None and passed < 30:
        return "early passage", None
    return "at risk", dict(event=passed is not None and 30 < passed < 120,
                           committee=lag("committee") is not None and 0 <= lag("committee") <= 30,
                           calendar=lag("calendar") is not None and 0 <= lag("calendar") <= 30,
                           bipartisan=r["bipartisan"])


def priority(rows):
    dispositions, groups, audit = Counter(), defaultdict(Counter), []
    for r in rows:
        status, result = attention(r)
        dispositions[status] += 1
        audit.append(dict(id=r["id"], status=status, result=result))
        if result is None:
            continue
        for key in ("committee", "calendar", "bipartisan"):
            for chamber in ("Both", r["chamber"]):
                label = "Unknown" if result[key] is None else "Yes" if result[key] else "No"
                g = groups[(key, chamber, label)]
                g["n"] += 1
                g["events"] += int(result["event"])
    return dict(dispositions=dict(dispositions), groups=[dict(signal=k, chamber=c, value=v, **g)
                for (k, c, v), g in sorted(groups.items())]), audit


def groups(rows):
    counts = defaultdict(Counter)
    for r in rows:
        for field in ("committees", "policy", "subjects", "chamber"):
            vals = r.get(field)
            if isinstance(vals, str):
                vals = [vals]
            for name in set(vals or ["Unassigned"]):
                dst = counts[field, name]
                dst["n"] += 1
                for k in ("first", "second", "enacted"):
                    dst[k] += int(bool(r[k]))
    return [dict(field=k, name=v, **g) for (k, v), g in sorted(counts.items(),
            key=lambda x: (x[0][0], -x[1]["n"], x[0][1]))]


def analyze(work, out, supplement):
    index = json.loads((work / "index.json").read_text())
    if index["code"] != digest(Path(__file__)):
        raise ValueError("Reparse after code changes")
    out.mkdir(parents=True, exist_ok=False)
    inventory, selected, findings, memberships = {}, {}, {}, []
    for name, expected in sorted(index["files"].items()):
        if digest(work / name) != expected:
            raise ValueError("Projection changed")
        with (work / name).open() as f:
            for line in f:
                r = json.loads(line)
                if r["id"] in inventory:
                    raise ValueError("Duplicate ID")
                inventory[r["id"]] = r
    rows = [r for r in inventory.values() if "reserved number" not in r["flags"]]
    findings["full"] = {str(c): summarize([r for r in rows if r["congress"] == c])
                        for c in range(108, 120)}
    findings["priority"] = {}
    for c in (117, 118):
        study, audit = priority([r for r in inventory.values() if r["congress"] == c])
        findings["priority"][str(c)] = study
        save(out / f"attention-{c}.json", audit)
    if supplement:
        for line in supplement.read_text().splitlines():
            r = classify(json.loads(line))
            if r["id"] in inventory or r["congress"] >= 108:
                raise ValueError("Supplement overlap")
            inventory[r["id"]] = r
    findings["review"] = {r["id"]: r["flags"] for r in inventory.values() if r["flags"]}
    all_groups = []
    for panel in ("Latest", "Completed"):
        findings[panel] = {}
        for k in STAGES:
            source = inventory.values() if k == "resolve" else rows
            picked, sample = cohort(source, k, panel == "Completed")
            findings[panel][k] = {**sample, **summarize(picked)}
            for rank, r in enumerate(picked, 1):
                selected[r["id"]] = r
                memberships.append(dict(panel=panel, stage=k, rank=rank, id=r["id"], date=r[k]))
            all_groups.extend(dict(panel=panel, stage=k, **group) for group in groups(picked))
    subjects = Counter(t for r in selected.values() for t in set(r.get("subjects") or []))
    for r in selected.values():
        r["focus"] = min(r.get("subjects") or [], key=lambda t: (subjects[t], t), default=None)
    findings.update(version=VERSION, code=digest(Path(__file__)), plan=digest(PLAN),
                    archives=index["inputs"], projection_index=digest(work / "index.json"),
                    supplement=digest(supplement) if supplement else None,
                    scanned_official=sum(a["bills"] for a in json.loads((BULK / "manifest.json").read_text())["archives"]),
                    scanned_supplement=sum(r["congress"] < 108 for r in inventory.values()),
                    selected_unique=len(selected), memberships=len(memberships),
                    forecast_pairs=0, fits=0)
    save(out / "findings.json", findings)
    save(out / "groups.json", all_groups)
    save(out / "memberships.json", memberships)
    save(out / "bills.json", selected)
    save(out / "checksums.json", {p.name: digest(p) for p in sorted(out.glob("*.json"))})
    print(json.dumps({p: {k: (x["n"], x["enacted"], x["earliest"]) for k, x in findings[p].items()}
                      for p in ("Latest", "Completed")}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("parse", "analyze"))
    parser.add_argument("work", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--supplement", type=Path)
    args = parser.parse_args()
    if args.mode == "parse":
        parse(args.work)
    elif args.out:
        analyze(args.work, args.out, args.supplement)
    else:
        parser.error("--out is required for analysis")
