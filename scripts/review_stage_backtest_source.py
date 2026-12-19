"""Read-only, post-run source census for the December proxy experiment.

Run from the repository root. Uses the sealed Docker image and prints a
deterministic JSON report. No imports from the experiment or its source builder.
"""
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from xml.etree.ElementTree import fromstring
from zipfile import ZipFile


SEAL = Path("docs/operations/runs/2026-12-18-stage-backtest/registration.json")
SEAL_HASH = "bb3a193da597aad0571cc4e786d1cad97c884074a82b5378cfe0faf8f604f75f"
SOURCE = Path("data/backtest-20261218/run1/source")
ORDER = ("intro", "committee", "floor", "first", "second", "resolve")
TASKS = (*ORDER, "day30", "intro_next", "committee_next")


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def digest(path):
    with path.open("rb") as stream:
        h = sha256()
        for block in iter(lambda: stream.read(1048576), b""):
            h.update(block)
        return h.hexdigest()


def sources(congress, kind):
    name = f"BILLSTATUS-{congress}-{kind}"
    return (Path("data/stage-bulk") / (name + ".zip"),
            Path("data/stage-study/projection3") / (name + ".jsonl"))


def docker(image):
    paths = [SEAL, SOURCE, Path("scripts") / Path(__file__).name]
    for c in range(115, 119):
        for kind in ("hr", "s"):
            paths.extend(sources(c, kind))
    command = ["docker", "run", "--rm", "--network", "none", "--read-only",
               "--cap-drop", "ALL", "--security-opt", "no-new-privileges"]
    for p in paths:
        command.extend(["--mount", f"type=bind,source={p.resolve(strict=True)},target=/study/{p},readonly"])
    subprocess.run([*command, image, str(paths[2]), "--inside"], check=True)


def raw_dates(bill, projected, kind):
    """Use the projection only for the three action-text-dependent milestones."""
    intro = bill.findtext("introducedDate")
    stamp = lambda s: date.fromisoformat(s) if s else None
    dates = {k: stamp(projected[k]) for k in ("committee", "floor", "resolve")}
    dates["intro"] = stamp(intro)
    passages, actions, calendar, laws, reports = defaultdict(set), Counter(), set(), set(), set()
    for node in bill.iterfind("actions/item"):
        day = stamp(node.findtext("actionDate"))
        if day is None:
            continue
        typ, text = node.findtext("type"), (node.findtext("text") or "").casefold()
        if typ == "BecameLaw" or text.startswith(("became public law", "became private law",
                                                 "signed by president")):
            laws.add(day)
        if typ == "Calendars" and text.startswith("placed on"):
            calendar.add(day)
        if dates["intro"] and day >= dates["intro"]:
            actions[day] += 1
        if node.findtext("sourceSystem/code") == "9":
            code = node.findtext("actionCode")
            if code in ("8000", "17000"):
                passages["hr" if code == "8000" else "s"].add(day)
            if (kind, code) in {("hr", "5000"), ("s", "14000")}:
                reports.add(day)
    dates["calendar"] = min(calendar, default=None)
    dates["law"] = min(laws, default=None)
    dates["house"], dates["senate"] = (min(passages[k], default=None) for k in ("hr", "s"))
    passed = sorted(d for d in (dates["house"], dates["senate"]) if d)
    dates["first"] = passed[0] if passed else None
    dates["second"] = passed[1] if len(passed) == 2 else None
    for key in ("intro", "house", "senate", "first", "second", "calendar", "law"):
        check(dates[key] == stamp(projected[key]), (projected["id"], key, dates[key], projected[key]))
    dates["origin"] = dates["house" if kind == "hr" else "senate"]
    return dates, actions, reports


def reconstruct(dates, reserved, close, stage):
    """Resolve the risk set and event from an integer lag in calendar days."""
    base = stage.split("_")[0]
    opening = dates[base] if stage != "day30" else (
        dates["intro"] + timedelta(days=30) if dates["intro"] else None)
    stop = opening + timedelta(days=90) if opening else None
    targets = {"first": ("second",), "second": ("law",), "resolve": ("law",),
               "intro_next": ("committee", "floor", "first"), "committee_next": ("floor", "first")}
    candidates = [dates[k] for k in targets.get(stage, ("origin",)) if dates[k]]
    lag = (min(candidates) - opening).days if opening and candidates else None
    if reserved:
        status = "reserved number"
    elif not dates["intro"]:
        status = "missing introduction"
    elif not opening:
        status = "stage absent"
    elif opening < dates["intro"]:
        status = "before introduction"
    elif stage == "day30" and (close - opening).days <= 90:
        status = "incomplete window"
    elif stage == "day30" and lag in (0, 90):
        status = "date boundary"
    elif lag is not None and lag < 0:
        status = "early passage" if stage == "day30" else "advanced already"
    elif lag == 0:
        status = "same day"
    elif stop >= close:
        status = "short window"
    else:
        status = "eligible"
    return status, opening, stop, int(lag is not None and 0 < lag <= 90)


def replay_x(bill, dates, close, actions, reports, stage, day):
    start, end = dates["intro"], day
    origin = bill.findtext("originChamber")
    party = bill.findtext("sponsors/item/party") or "Unknown"
    opposition = {"R": "D", "D": "R"}.get(party)
    active, opposite = set(), set()
    for node in bill.iterfind("cosponsors/item"):
        joined = node.findtext("sponsorshipDate")
        left = node.findtext("sponsorshipWithdrawnDate")
        bio = node.findtext("bioguideId") or node.findtext("identifiers/bioguideId")
        if bio and joined and start.isoformat() <= joined <= end.isoformat() < (left or "9999"):
            active.add(bio)
            if node.findtext("party") == opposition:
                opposite.add(bio)
    panels = set()
    for path in ("committees/billCommittees/item", "committees/item"):
        for panel in bill.iterfind(path):
            if panel.findtext("chamber") == origin:
                for a in panel.iterfind("activities/item"):
                    if (a.findtext("date", "")[:10] == start.isoformat()
                            and a.findtext("name", "").casefold() in ("referred to", "reported original measure")):
                        panels.add(panel.findtext("systemCode", "").lower())
    ages = {(end - d).days: n for d, n in actions.items() if d <= end}
    earlier = ORDER if stage == "day30" else ORDER[:ORDER.index(stage.split("_")[0])]
    intervals = [(end - dates[k]).days for k in earlier if dates[k] and start <= dates[k] <= end]
    return dict(chamber=origin, party=party, referrals=sorted(panels),
                cosponsors=len(active), opposition=len(opposite) if opposition else None,
                bipartisan=int(bool(opposite)) if opposition else None,
                actions=sum(ages.values()), action_days=len(ages), recency=min(ages, default=None),
                actions_30=sum(n for lag, n in ages.items() if lag <= 29),
                reported=int(any(start <= r <= end for r in reports)),
                age_days=(end - start).days, days_left=(close - end).days,
                previous_interval=min(intervals, default=None),
                **{k: int(bool(dates[k] and start <= dates[k] <= end))
                   for k in ("floor", "committee", "calendar")})


def read(path):
    with path.open() as f:
        for line in f:
            yield json.loads(line)


def review(seal):
    counts, statuses = defaultdict(Counter), defaultdict(Counter)
    fields, checksums = Counter(), {}
    for role, years in (("train", (115, 116)), ("test", (117, 118))):
        root = SOURCE / role
        for name in ("manifest.json", "families.jsonl", "rows.jsonl", "dispositions.jsonl"):
            path = root / name
            check(digest(path) == seal["inputs"][str(path)], path)
        manifest = json.loads((root / "manifest.json").read_bytes())
        families = iter(read(root / "families.jsonl"))
        dispositions = iter(read(root / "dispositions.jsonl"))
        eligible = iter(read(root / "rows.jsonl"))
        for c in years:
            close = date({115: 2019, 116: 2021, 117: 2023, 118: 2025}[c], 1, 3)
            for kind in ("hr", "s"):
                archive, projection = sources(c, kind)
                for path in (archive, projection):
                    check(digest(path) == manifest["inputs"][str(path)], path)
                tally = counts[f"{c}/{kind}"]
                audit = sha256()
                with ZipFile(archive) as z:
                    remaining = set(z.namelist())
                    check(len(remaining) == len(z.infolist()), "Duplicate member")
                    for p in read(projection):
                        ident = p["id"]
                        key = f"BILLSTATUS-{c}{ident.split('-')[0]}.xml"
                        remaining.remove(key)
                        raw = z.read(key)
                        check(sha256(raw).hexdigest() == p["sha256"], key)
                        bill = fromstring(raw).find("bill")
                        number = bill.findtext("number") or bill.findtext("billNumber")
                        typ = bill.findtext("type") or bill.findtext("billType")
                        check((typ.lower(), bill.findtext("congress"), ident, next(families)["id"]) ==
                              (kind, str(c), f"{kind}{number}-{c}", ident), key)
                        dates, actions, reports = raw_dates(bill, p, kind)
                        reserved = bill.findtext("title", "").casefold().startswith("reserved for")
                        tally["ids"] += 1
                        for stage in TASKS:
                            status, start, end, hit = reconstruct(dates, reserved, close, stage)
                            expected = dict(congress=c, id=ident, stage=stage,
                                            checkpoint=str(start) if start else None,
                                            horizon=str(end) if end else None)
                            check(next(dispositions) == dict(**expected, status=status), (expected, status))
                            tally["windows"] += 1
                            statuses[stage][status] += 1
                            if status == "eligible":
                                r = next(eligible)
                                expected["y"] = hit
                                check(all(r[k] == v for k, v in expected.items()), expected)
                                x = replay_x(bill, dates, close, actions, reports, stage, start)
                                for k, v in x.items():
                                    check(r["x"][k] == v, (ident, stage, k, r["x"][k], v))
                                    fields[k] += 1
                                expected["x"] = x
                                tally["eligible"] += 1
                                tally["events"] += hit
                            expected["status"] = status
                            audit.update((json.dumps(expected, sort_keys=True, separators=(",", ":")) + "\n").encode())
                    check(not remaining, "Archive members missing from projection")
                    checksums[f"{c}/{kind}"] = audit.hexdigest()
        check(all(next(stream, None) is None for stream in (families, dispositions, eligible)), "Extra row")
    return dict(archives=counts, stages=statuses, feature_checks=fields,
                total=sum(counts.values(), Counter()), evidence=checksums,
                registration=SEAL_HASH, script=digest(Path(__file__)), image=seal["image"])


if __name__ == "__main__":
    check(digest(SEAL) == SEAL_HASH, "Changed seal")
    registration = json.loads(SEAL.read_bytes())
    if sys.argv[1:] == ["--inside"]:
        print(json.dumps(review(registration), sort_keys=True, indent=2))
    else:
        check(len(sys.argv) == 1, "Run without arguments")
        docker(registration["image"])
