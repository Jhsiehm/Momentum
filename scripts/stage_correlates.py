"""Historical counts of recorded advancement. No fitted, issued or scored forecasts."""
import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
from math import sqrt
from pathlib import Path
import json

if __package__:
    from .stage_trends import digest, save, STAGES
else:
    from stage_trends import digest, save, STAGES

RUNS = Path("docs/operations/runs")
PLAN = Path("docs/research/STAGE_CORRELATES_20261218.md")
PARTIES = RUNS / "2026-12-18-stage-parties.json"
EXAMPLES = RUNS / "2026-12-18-stage-examples.json"
VERSION = "stage-correlates-20261218-v1"
TARGET = dict(intro="origin", committee="origin", floor="origin", first="second",
              second="law", resolve="law")


def opportunity(r, stage):
    """End-of-day risk set, calendar window, no assertion of negative coverage."""
    if "reserved number" in r["flags"]:
        return "reserved number", None
    if not r[stage]:
        return "stage absent", None
    start = date.fromisoformat(r[stage])
    end = start + timedelta(days=90)
    chamber = r["chamber"].lower()
    target = r[chamber if TARGET[stage] == "origin" else TARGET[stage]]
    if target and target <= r[stage]:
        return "advanced already" if target < r[stage] else "same day", None
    if end >= date(1789 + 2*r["congress"], 1, 3):
        return "short window", None
    return "eligible", int(bool(target and date.fromisoformat(target) <= end))


def covariates(r, parties, chairs, changes):
    intro, chamber = r["intro"], r["chamber"]
    year = int(intro[:4])
    control = parties[str(r["congress"])]
    house, senate = control["House"]["majority"], control["Senate"]["majority"]
    if r["congress"] == 117 and intro < "2021-01-20":
        senate = "R"
    own, other = (house, senate) if chamber == "House" else (senate, house)
    p = r.get("party") or "Unknown"
    roles = dict(chairs.get(str(year), {}))
    for change in changes:
        if change["start"] <= intro <= change["end"]:
            roles[change["code"]] = change["chair"]
    ids = [roles.get(k) for k in r.get("referrals", [])]
    chair = ("Yes" if r.get("sponsor") and r["sponsor"] in ids else
             "No" if r.get("sponsor") and ids and all(ids) else "Unknown")
    def align(leader):
        return ("Majority" if p == leader else "Minority") if p in ("R", "D") else "Other"
    return dict(chair=chair, party=p, chamber=chamber, alignment=align(own),
                other_alignment=align(other), control=f"H {house} / S {senate}",
                month=intro[5:7], quarter=f"Q{(int(intro[5:7])-1)//3+1}",
                session="Year 1" if year % 2 else "Year 2", policy=r.get("policy") or "Unassigned")


def wilson(hits, n):
    if not n:
        return None, None
    z = 1.95996398454
    p = hits/n
    center = (p+z*z/(2*n))/(1+z*z/n)
    delta = z*sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return max(0., center-delta), min(1., center+delta)


def estimate(hits, n):
    low, high = wilson(hits, n)
    return dict(events=hits, n=n, rate=hits/n if n else None, low=low, high=high)


def compare(strata):
    """Direct standardization of nonchair rates to comparable chair bills."""
    covered = hits = missing = peers = peer_hits = 0
    expected = 0.
    for group in strata.values():
        if group["Yes"] and group["No"]:
            covered += group["Yes"]
            hits += group["Yes_hits"]
            peers += group["No"]
            peer_hits += group["No_hits"]
            expected += group["Yes"] * group["No_hits"]/group["No"]
        else:
            missing += group["Yes"]
    return dict(matched=covered, unmatched=missing, hits=hits, peers=peers, peer_hits=peer_hits,
                peer_expected=expected, chair_rate=hits/covered if covered else None,
                peer_rate=expected/covered if covered else None,
                difference=(hits-expected)/covered if covered else None)


def run(work, out, chairs_file, changes_file):
    index = json.loads((work / "index.json").read_text())
    inp = [Path(__file__), PLAN, PARTIES, EXAMPLES, chairs_file, changes_file, work / "index.json"]
    parties, examples, chairs, changes = [json.loads(p.read_text()) for p in inp[2:-1]]
    if not all(str(year) in chairs for year in range(2017, 2025)):
        raise ValueError("Missing chair snapshot")
    out.mkdir(parents=True, exist_ok=False)
    cases, totals, dispositions, comparisons = {}, defaultdict(Counter), defaultdict(Counter), defaultdict(
        lambda: defaultdict(Counter))
    stages = list(dict.fromkeys(x["stage"] for x in examples))
    if len(stages) != 6 or len({x["bill_id"] for x in examples}) != 30:
        raise ValueError("Unexpected example set")
    stage_code = dict(zip(stages, STAGES[:6]))
    example_features = {}
    for name, expected in sorted(index["files"].items()):
        if int(name.split("-")[1]) < 115:
            continue
        if digest(work / name) != expected:
            raise ValueError("Changed source projection")
        with (work / name).open() as f:
            for line in f:
                r = json.loads(line)
                if r["congress"] == 119:
                    if r["id"] in {x["bill_id"] for x in examples}:
                        example_features[r["id"]] = r
                    continue
                if r["id"] in cases:
                    raise ValueError("Duplicate analysis case")
                c = str(r["congress"])
                vals = covariates(r, parties, chairs, changes)
                case = cases[r["id"]] = dict(**vals, introduction=r["intro"], sponsor=r["sponsor"],
                                              referrals=r["referrals"], outcomes={})
                for stage in TARGET:
                    status, hit = opportunity(r, stage)
                    dispositions[c, stage][status] += 1
                    case["outcomes"][stage] = hit if hit is not None else status
                    if hit is None:
                        continue
                    fields = [("All", "All"), ("chamber", vals["chamber"]),
                              ("chamber and policy", vals["chamber"] + " / " + vals["policy"])]
                    if stage == "intro":
                        fields += [(k, v) for k, v in vals.items() if k != "chamber"]
                        for a, b in (("party", "chamber"), ("party", "alignment"),
                                     ("alignment", "chamber"), ("party", "control"), ("chair", "chamber"),
                                     ("quarter", "session"), ("month", "session"), ("chair", "alignment"),
                                     ("policy", "alignment")):
                            fields.append((a + " and " + b, vals[a] + " / " + vals[b]))
                        fields += [("initial committee", code) for code in r["referrals"] or ["Unassigned"]]
                        fields += [("subject", subject) for subject in r["subjects"] or ["Unassigned"]]
                    for period in ("All", c):
                        for k, v in fields:
                            g = totals[period, stage, k, v]
                            g["n"] += 1
                            g["events"] += hit
                        if stage == "intro" and vals["chair"] in ("Yes", "No"):
                            keys = (c, vals["chamber"], vals["party"], vals["session"], vals["policy"])
                            g = comparisons[period][keys]
                            g[vals["chair"]] += 1
                            g[vals["chair"] + "_hits"] += hit
    rates = [dict(period=c, stage=s, variable=k, level=v, **estimate(g["events"], g["n"]))
             for (c, s, k, v), g in sorted(totals.items())]
    analogs = []
    for example in examples:
        r = example_features[example["bill_id"]]
        stage = stage_code[example["stage"]]
        level = r["chamber"] + " / " + (r["policy"] or "Unassigned")
        same = totals["All", stage, "chamber and policy", level]
        broad = totals["All", stage, "chamber", r["chamber"]]
        analogs.append(dict(id=r["id"], stage=stage, target=TARGET[stage], sponsor=r["sponsor_name"],
                            party=r["party"], level=level, matched=estimate(same["events"], same["n"]),
                            chamber=estimate(broad["events"], broad["n"])))
    save(out / "rates.json", rates)
    save(out / "analogs.json", analogs)
    save(out / "cases.json", cases)
    save(out / "strata.json", [dict(stratum=list(keys), **g)
                               for keys, g in sorted(comparisons["All"].items())])
    save(out / "summary.json", dict(version=VERSION, candidates=len(cases),
        inputs={str(p): digest(p) for p in inp},
        dispositions=[dict(period=c, stage=s, **g) for (c, s), g in sorted(dispositions.items())],
        matched={k: compare(g) for k, g in comparisons.items()}))
    save(out / "checksums.json", {p.name: digest(p) for p in sorted(out.glob("*.json"))})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--chairs", type=Path, required=True)
    parser.add_argument("--changes", type=Path, required=True)
    args = parser.parse_args()
    run(args.work, args.out, args.chairs, args.changes)
