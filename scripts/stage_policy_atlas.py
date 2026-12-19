"""Build the descriptive policy atlas or replay it entirely from published bill rows."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from math import sqrt, fsum
from pathlib import Path
import re

ROOT = Path("docs/operations/runs/2026-12-18-stage-backtest")
PROJECT = Path("data/stage-study/projection3")
LABELS = Path("data/backtest-20261218/taxonomy/classification.tsv")
DATES = ("intro", "committee", "floor", "first", "second", "resolve", "law")
EVENTS = ("movement", "origin", "both", "law")
STOPS = ("no_movement", "before_passage", "one_chamber", "both_no_law", "law")
PERIODS = ("115", "116", "117", "118")
MISSING = re.compile(r"^(?:unknown|(?:other|general|mixed|unclassified|unspecified|unclear)\b)", re.I)
LEVELS = ("policy", "bill_type", "industry", "sector", "topic", "referral", "policy_type", "policy_topic")


def check(value, msg):
    if not value:
        raise ValueError(msg)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    with path.open(newline="", encoding="utf-8") as stream:
        yield from csv.DictReader(stream, delimiter="\t", strict=True)


def save(path, rows):
    rows = iter(rows)
    first = next(rows)
    with path.open("x", encoding="utf-8", newline="") as stream:
        out = csv.DictWriter(stream, fieldnames=list(first), delimiter="\t", lineterminator="\n")
        out.writeheader()
        out.writerow(first)
        out.writerows(rows)


def groups(bill):
    policy = bill["policy"]
    yield "all", "", "All bills"
    for dimension in ("policy", "bill_type", "industry"):
        yield dimension, "", bill[dimension]
    yield "sector", bill["industry"], bill["sector"]
    yield "policy_type", policy, bill["bill_type"]
    for subject in sorted(set(bill["topics"].split(" | "))):
        yield "topic", "", subject
        yield "policy_topic", policy, subject
    for code in sorted(set(bill["referrals"].split(" | "))):
        yield "referral", "", code


def outcomes(bill):
    passed = bool(bill["first"])
    moved = bool(bill["committee"] or bill["floor"] or passed)
    both, law = bool(bill["second"]), bool(bill["law"])
    return moved, passed, both, law


def stop(values):
    return next(name for name, ok in zip(reversed(STOPS), (*reversed(values), True)) if ok)


def register(labels, base):
    classified = {}
    for entry in read(labels):
        bid = entry.pop("id")
        check(bid not in classified and all(entry.values()), "Missing or repeated classification " + bid)
        classified[bid] = entry
    inventory = {r["id"]: r["family"] for r in read(base / "inventory.tsv")}
    check(len(inventory) == 56626 and inventory.keys() == classified.keys(), "Classification ID mismatch")
    hashes = {}
    for role in ("train", "test"):
        hashes.update(json.loads((base / (role + "-source.json")).read_bytes())["inputs"])
    for period in PERIODS:
        for kind in ("hr", "s"):
            path = PROJECT / f"BILLSTATUS-{period}-{kind}.jsonl"
            check(digest(path) == hashes[str(path)], "Changed projection " + str(path))
            with path.open() as stream:
                for line in stream:
                    r = json.loads(line)
                    bid = r["id"]
                    labels = classified.pop(bid)
                    check(labels["policy"] == (r["policy"] or "Unknown"), "Policy join " + bid)
                    check(set(labels["topics"].split(" | ")) == (set(r["subjects"]) or {"Unknown"}),
                          "Subject join " + bid)
                    check(set(labels["referrals"].split(" | ")) == (set(r.get("referrals") or []) or {"Unknown"}),
                          "Referral join " + bid)
                    check(r["first"] == r[r["chamber"].lower()], "Origin passage mismatch " + bid)
                    keep = "reserved number" not in r["flags"] and bool(r["intro"])
                    record = dict(id=bid, congress=period, family=inventory.pop(bid), chamber=r["chamber"],
                                  status="included" if keep else "excluded", **{k: r[k] or "" for k in DATES})
                    record["stop"] = stop(outcomes(record)) if keep else "excluded"
                    yield dict(**record, **labels)
    check(not inventory and not classified, "Omitted input bills")


def wilson(events, n):
    p = events / n
    z = 1.959963984540054
    center = p + z*z/(2*n)
    radius = z * sqrt((p*(1-p)+z*z/(4*n))/n)
    scale = 1 + z*z/n
    return max(0., (center-radius)/scale), min(1., (center+radius)/scale)


def family_se(bills, values, rate):
    if rate in (0., 1.):
        return ""
    residuals = defaultdict(float)
    for bill, value in zip(bills, values):
        residuals[bill["family"]] += value - rate
    f = len(residuals)
    if f < 2:
        return ""
    return sqrt(f/(f-1) * fsum(x*x for x in residuals.values()))/len(values)


def cell(bill):
    year, month = map(int, bill["intro"].split("-")[:2])
    quarter = (year - (1787 + 2*int(bill["congress"]))) * 4 + (month-1)//3 + 1
    # Rare January 1–2 introductions at the end of a Congress belong to its final quarter.
    check(1 <= quarter <= 9, "Inconsistent introductory date")
    return bill["congress"], bill["chamber"], min(quarter, 8)


def eligible(dim, parent, name, counts, families):
    return (dim != "all" and sum(counts) >= 200 and min(counts) >= 30 and families >= 100
            and not MISSING.match(parent) and not MISSING.match(name)
            and not name.casefold().endswith((' — general', ' — mixed')))


def historical(rows):
    by_group = defaultdict(list)
    by_cell = defaultdict(list)
    for row in rows.values():
        row["events"] = outcomes(row)
        row["cell"] = cell(row)
        by_cell[row["cell"]].append(row["events"])
        for group in groups(row):
            by_group[group].append(row)
    reference = {key: [sum(col)/len(v) for col in zip(*v)] for key, v in by_cell.items()}
    for (dim, parent, name), bills in sorted(by_group.items()):
        periods = Counter(b["congress"] for b in bills)
        counts = [periods[c] for c in PERIODS]
        families = len({b["family"] for b in bills})
        n = len(bills)
        tally = Counter(b["stop"] for b in bills)
        rec = dict(dimension=dim, parent=parent, category=name,
                   rankable=int(eligible(dim, parent, name, counts, families)), n=n, families=families,
                   **{"n_"+c: periods[c] for c in PERIODS}, **{"stop_"+k: tally[k] for k in STOPS},
                   resolution=sum(bool(b["resolve"]) for b in bills))
        for j, event in enumerate(EVENTS):
            values = [int(b["events"][j]) for b in bills]
            k = sum(values)
            expected = fsum(reference[b["cell"]][j] for b in bills)/n
            old = sum(y for b, y in zip(bills, values) if b["congress"] in PERIODS[:2])
            lo, hi = wilson(k, n)
            rec.update({event+"_"+key: value for key, value in dict(
                events=k, rate=k/n, low=lo, high=hi, family_se=family_se(bills, values, k/n),
                expected=expected, gap=k/n-expected, events_115_116=old, events_117_118=k-old).items()})
        yield rec


def windows(rows, base):
    summary = json.loads((base / "summary.json").read_bytes())
    checks = json.loads((base / "score-hashes.json").read_bytes())
    check(digest(base / "summary.json") == checks["summary.json"], "Score binding")
    for stage in summary["stages"]:
        tag = stage["id"]
        source = base / (tag + ".tsv")
        check(digest(source) == checks[source.name], "Changed score file")
        counts = defaultdict(lambda: [0, 0, 0., 0., 0., 0., 0, 0])
        seen = set()
        for case in read(source):
            bid = case["id"]
            bill = rows[bid]
            check(bid not in seen and bill["congress"] == case["congress"] and bill["family"] == case["family"],
                  "Misaligned evaluation " + bid)
            seen.add(bid)
            y, a, b = int(case["observed"]), float(case["baseline"]), float(case["model"])
            values = 1, y, a, b, (a-y)**2, (b-y)**2, int(b < .5 and y == 1), int(b >= .5 and y == 0)
            for group in groups(bill):
                totals = counts[group]
                for j, value in enumerate(values):
                    totals[j] += value
        full = counts["all", "", "All bills"]
        pool = stage["pooled"]
        check(full[:2] == [pool["n"], pool["events"]] and abs(full[5]/full[0]-pool["model"]["brier"]) < 1e-12,
              "Pooled count or score mismatch " + tag)
        for (dim, parent, name), v in sorted(counts.items()):
            yield dict(stage=tag, dimension=dim, parent=parent, category=name, n=v[0], events=v[1],
                       rate=v[1]/v[0], reference_expected=v[2], model_expected=v[3], reference_brier=v[4]/v[0],
                       model_brier=v[5]/v[0], misses=v[6], false_alarms=v[7])


def run(out, labels, bills, base):
    out.mkdir(parents=True, exist_ok=True)
    if not bills:
        bills = out / "bills.tsv"
        save(bills, register(labels, base))
    inventory = {}
    for b in read(bills):
        check(b["id"] not in inventory and b["congress"] in PERIODS, "Duplicate or unknown bill")
        check(b["status"] in ("included", "excluded"), "Invalid status")
        check((b["status"] == "excluded" and b["stop"] == "excluded") or
              (b["status"] == "included" and b["stop"] == stop(outcomes(b))), "Invalid stop")
        inventory[b["id"]] = b
    rows = {k: b for k, b in inventory.items() if b["status"] == "included"}
    check(len(inventory) == 56626 and len(rows) == 56606, "Unexpected historical census")
    save(out / "rates.tsv", historical(rows))
    save(out / "windows.tsv", windows(rows, base))
    print("Complete", len(rows), "introduced bills", len(inventory)-len(rows), "excluded")
    for path in (bills, out / "rates.tsv", out / "windows.tsv"):
        print(digest(path), path.name)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    cli.add_argument("--labels", type=Path, default=LABELS)
    cli.add_argument("--bills", type=Path, help="Replay from the published register without raw archives")
    cli.add_argument("--base", type=Path, default=ROOT)
    args = cli.parse_args()
    run(args.out, args.labels, args.bills, args.base)
