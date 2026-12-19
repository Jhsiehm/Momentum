"""Reconstruct twelve congressional inventories, extended families and eligible stage opportunities."""
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from pathlib import Path
from hashlib import sha256

from engine import stage_backtest as v1
from scripts import stage_backtest_data as data, stage_priority_features as pf, stage_priority_inputs as timed
from scripts.expanded_extract import ROOT, IMAGE, TERMS, CODE as EXTRACTION, check, read, run, stamps, save, verify

CODE = EXTRACTION+[Path("engine/stage_backtest.py"), Path("scripts/expanded_source.py"),
                   Path("scripts/stage_priority_inputs.py")]
PRIOR = Path("docs/operations/runs/2026-12-19-stage-agenda")
BEFORE = Path("data/backtest-20261218/run1/prior-ids.txt")
LISTED = Path("data/hierarchy-20261219/run1/partition/prior119.txt")
FLOOR = Path("data/priority-20261219/notices/house.tsv")
CHAIRS = Path("data/priority-20261219/chairs.json")
END = "2026-12-10"
SHORT = {"short_intro": "intro_next", "short_committee": "committee_next"}
TARGETS = {**v1.STAGES, **{k: v1.STAGES[v] for k, v in SHORT.items()}}
PIN = {str(p): h for p, h in data.PINS.items() if p in (data.CHAIRS, data.CHANGES, data.rates.PARTIES, data.PERIODS)}
PIN.update({str(pf.ROLES): pf.ROLE_HASH,
    str(BEFORE): "cfb91af17645503ff395691a2c4c8c8bade75f73c9c1ae107f4ec01d6d616d54",
    str(LISTED): "e291ccc55718771063e849834a3fc2dbe6d31705c3ea5567eff003c94ca3d5b0",
    str(FLOOR): "cae9d488545b0950ea41a9aba316d0aa53540688f4e2ae06aa88a45bcb2c90eb",
    str(CHAIRS): "da785c289b823cad65fd1a45cc6aba36c99a3ca92b3f4a6ad83c36781f5c0651"})


def table(path):
    with path.open() as f:
        yield from csv.DictReader(f, delimiter="\t", strict=True)


def union(records):
    """Connect introduced-title hashes and explicit links, including via external vertices."""
    parents, seen = {}, set()

    def root(x):
        parents.setdefault(x, x)
        while x != parents[x]:
            parents[x] = parents[parents[x]]
            x = parents[x]
        return x

    for r in records:
        key = r["id"]
        check(key not in seen, "Duplicate bill")
        seen.add(key)
        for v in [*r["related"], *["title:"+r[k] for k in ("family", "short_family") if r.get(k)]]:
            a, b = sorted((root(key), root(v)))
            parents[b] = a
    # Stable, readable representative among actual bills, independent of title and edge ordering.
    least = {}
    for k in sorted(seen):
        least.setdefault(root(k), k)
    return {k: least[root(k)] for k in sorted(seen)}


def risk(r, tag):
    if tag not in SHORT:
        status, day, end, y = data.window(r, tag)
        if status == "eligible" and end > END:
            return "incomplete", day, end, None
        return status, day, end, y
    k = SHORT[tag]
    start, c = r[data.START[k]], r["congress"]
    if "reserved number" in r["flags"] or not r["intro"] or not start or start < r["intro"]:
        return "no valid checkpoint", start, None, None
    end = (date.fromisoformat(start)+timedelta(days=14)).isoformat()
    if end > END or end >= f"{1789+2*c}-01-03":
        return "incomplete", start, end, None
    if c in (117, 118) and not (start[:4] == str(1788+2*c) and "08-01" <= start[5:] <= "12-19"):
        return "outside autumn", start, end, None
    if c == 119 and start < "2026-09-12":
        return "before late period", start, end, None
    first = min((r[x] for x in data.NEXT[k] if r.get(x)), default=None)
    if first and first <= start:
        return "same day or earlier", start, end, None
    return "eligible", start, end, int(bool(first and first <= end))


def members(c):
    return v1.lines(ROOT/"extracted"/f"{c}.jsonl")


def family_plan(out):
    graph = union(x["link"] for c in TERMS for x in members(c))
    check(len(graph) == 144388, "Missing bills")
    used = {graph[x["id"]] for x in table(PRIOR/"train-features.tsv")}
    scored = {x["id"] for x in table(PRIOR/"test-features.tsv")}
    scored.update(x["id"] for x in read(PRIOR/"split.json")["exclusions"])
    check(len(scored) == 32588, "Historical evaluation list")
    exposed = {graph[k] for k in BEFORE.read_text().splitlines() if k in graph}
    listed = set(LISTED.read_text().splitlines())
    future = {v for k, v in graph.items() if int(k.split("-")[1]) >= 117}
    last = {v for k, v in graph.items() if k.endswith("-119")}
    result, counts = {}, defaultdict(Counter)
    with (out/"families.tsv").open("x") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "family", "role", "rolling_train", "previously_scored", "previously_listed"])
        for k, fam in graph.items():
            c = int(k.split("-")[1])
            if fam in exposed:
                role = "prior_publication"
            elif c <= 116:
                role = "future_family" if fam in future else "train"
            elif fam in used:
                role = "frozen_training_family"
            elif k in listed and k not in scored:
                role = "previously_listed"
            else:
                role = "test"
            rolling = c <= 118 and fam not in last and fam not in exposed
            result[k] = (fam, role, int(rolling), int(k in scored))
            counts[c][role] += 1
            counts[c]["rolling_train"] += int(rolling)
            w.writerow([k, *result[k], int(k in listed)])
    return result, counts


def context(r, snapshots, chairs, changes, parties):
    start = r["intro"]
    if r["congress"] == 119:
        slots = next((s["roles"] for s in reversed(snapshots) if s["day"] < start), {})
        return data.rates.covariates(r, parties, {start[:4]: slots}, [])
    if r["congress"] >= 115:
        return data.rates.covariates(r, parties, chairs, changes)
    # Daily affiliation/control is joined in a separate pass for every term. Never impute chair identities.
    return dict(chair="Unknown", alignment="Unknown", other_alignment="Unknown", control="Unknown",
                month=start[5:7], party=r.get("party") or "Unknown", chamber=r["chamber"],
                quarter="Q"+str((int(start[5:7])-1)//3+1), session="Year 1" if int(start[:4]) % 2 else "Year 2")


def build(out):
    plan, counts = family_plan(out)
    coverage = defaultdict(Counter)
    snapshots, chairs, changes, parties = map(read, [CHAIRS, data.CHAIRS, data.CHANGES, data.rates.PARTIES])
    priors = data.history((item["row"] for c in TERMS for item in members(c)), read(data.PERIODS), set(TERMS))
    leaders, posted = defaultdict(list), defaultdict(list)
    for r in read(pf.ROLES)["intervals"]:
        leaders[r["kind"]].append((r["id"], pf.day(r["start"]), pf.day(r["end"])))
    for x in table(FLOOR):
        posted[x["id"]].append((date.fromisoformat(x["available"]), date.fromisoformat(x["week"])))
    previous = {k: pf.Graph([], 0) for k in ("hr", "s")}
    with (out/"weekly.tsv").open("x") as weeks:
        w = csv.writer(weeks, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "congress", "intro", "family", "role", "previously_scored"])
        for c in TERMS:
            titles, by_kind, bills = defaultdict(list), defaultdict(list), {}
            for rec in members(c):
                if rec["bill"]:
                    bill = pf.Bill(*rec["bill"])
                    by_kind[bill.kind].append(bill)
                    bills[bill.ident] = bill
                    if bill.title:
                        titles[bill.kind, bill.title].append(bill)
            current = {k: pf.Graph(v, pf.day(f"{1789+2*c}-01-03")) for k, v in by_kind.items()}
            with (out/f"{c}.jsonl").open("x") as f:
                for item in members(c):
                    r = item["row"]
                    bid = r["id"]
                    family, role, rolling, seen = plan[bid]
                    if not rolling and role not in ("train", "test"):
                        continue
                    dated = ([(date.fromisoformat(d), reported) for d, reported in item["days"]],
                             [(date.fromisoformat(d), date.fromisoformat(end) if end else None, member, party)
                              for d, end, member, party in item["members"]])
                    ctx = context(r, snapshots, chairs, changes, parties) if r["intro"] else {}
                    cache = {}
                    for tag in TARGETS:
                        why, cut, horizon, y = risk(r, tag)
                        group = f"{c}/{tag}"
                        if why != "eligible":
                            coverage[group][why] += 1
                            continue
                        if tag == "intro_next" and role in ("train", "test"):
                            w.writerow([bid, c, r["intro"], family, role, seen])
                        if bid not in bills:
                            coverage[group]["unavailable sponsor or record"] += 1
                            continue
                        x = data.features(r, SHORT.get(tag, tag), cut, dated, ctx, priors)
                        if cut not in cache:
                            b = bills[bid]
                            values, size = pf.features(b, pf.day(cut), previous[b.kind], current[b.kind],
                                                       leaders[b.kind], titles)
                            values.pop("reciprocity")
                            values["notices"] = timed.notices(dict(x=x), date.fromisoformat(cut), posted.get(bid, ()))
                            cache[cut] = values
                        coverage[group][role if role in ("train", "test") else "rolling_only"] += 1
                        data.record(f, dict(id=bid, family=family, congress=c, role=role, rolling=rolling,
                            seen=seen, checkpoint=cut, horizon=horizon, stage=tag, policy=r["policy"],
                            bill_type=r["bill_type"], x=x, blocks=cache[cut], y=y))
            previous = current
            print(c, counts[c], flush=True)
    save(out/"counts.json", dict(bills=counts, stages=coverage))


def launch():
    meta = ROOT/"extracted/manifest.json"
    inputs = {**PIN, **read(meta)["outputs"], **stamps([*CODE, meta, PRIOR/"train-features.tsv",
                  PRIOR/"test-features.tsv", PRIOR/"split.json"])}
    verify(inputs)
    out = ROOT/"source"
    out.mkdir()
    run(IMAGE, ROOT, "source", ["-m", "scripts.expanded_source", "inside"],
        {p: Path(p) for p in inputs}, {"out": out})
    verify(inputs)
    save(out/"manifest.json", dict(inputs=inputs, outputs=stamps(sorted(out.iterdir())), image=IMAGE))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["inside"]:
        build(Path("out"))
    elif not sys.argv[1:]:
        launch()
    else:
        raise SystemExit("No arguments expected")
