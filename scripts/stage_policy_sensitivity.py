"""Frozen stage-proxy-v1 policy sensitivity by observed broad policy area. No model fitting."""
import argparse
from collections import defaultdict
import csv
from hashlib import sha256
import io
import json
from math import fsum, isclose
from pathlib import Path

import numpy as np


RUNS = Path("docs/operations/runs")
BACKTEST = RUNS / "2026-12-18-stage-backtest"
PUBLIC = RUNS / "2026-12-18-stage-cases/opportunities.tsv"
TEST = Path("data/backtest-20261218/run1/partition/test.jsonl")
OUTPUT = RUNS / "2026-12-18-policy-atlas/policy-sensitivity.tsv"
PERIODS = (117, 118)
STAGES = ("intro_next", "committee_next", "floor", "first", "second", "resolve",
          "intro", "committee", "day30")
PINS = {
    BACKTEST / "score-hashes.json": "1c6a6a477fc88af0be2b3e0724c3a7ccd8ee48a3d90310584a7ebb9c96fa9b71",
    BACKTEST / "partition-hashes.json": "6c812cb8f97a135f6b89df9851b454a272ff0690b1e2fe8e2b92032f7712d659",
    PUBLIC: "939930e72fd6ed8ae23d94ae99a848e3d975c324eb5437bb9092d7f74dfcd9e6",
}
SEED = 20261218
DRAWS = 10_000
MIN_VALID = 9_000


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def verified(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, f"Input hash mismatch {path}")
    return raw.decode("utf-8")


def area_index(public):
    areas = {}
    if public:
        data = verified(PUBLIC, PINS[PUBLIC])
        for r in csv.DictReader(io.StringIO(data), delimiter="\t"):
            if int(r["congress"]) in PERIODS:
                key = r["id"], int(r["congress"])
                require(key not in areas, f"Repeated public bill {key}")
                areas[key] = "Unknown" if r["policy"] == "Unassigned" else r["policy"]
    else:
        pins = BACKTEST / "partition-hashes.json"
        test = json.loads(verified(pins, PINS[pins]))["test.jsonl"]
        for line in io.StringIO(verified(TEST, test)):
            r = json.loads(line)
            key = r["id"], r["congress"], r["stage"], r["family"], r["checkpoint"]
            require("y" not in r and key not in areas, f"Repeated or labeled feature record {key}")
            areas[key] = r["policy"] or "Unknown"
    return areas


def population(public):
    manifest = BACKTEST / "score-hashes.json"
    pins = json.loads(verified(manifest, PINS[manifest]))
    summary = json.loads(verified(BACKTEST / "summary.json", pins["summary.json"]))
    require(summary["version"] == "stage-proxy-v1" and summary["mode"] == "retrospective"
            and summary["release_eligible"] is False, "Unexpected study")
    reports = {item["id"]: item for item in summary["stages"]}
    require(set(reports) == set(STAGES), "Wrong endpoints")
    areas, cases = area_index(public), {}
    policy_by_bill = {}
    for stage in STAGES:
        filename = stage + ".tsv"
        text = verified(BACKTEST / filename, pins[filename])
        for r in csv.DictReader(io.StringIO(text), delimiter="\t"):
            bill, c, family = r["id"], int(r["congress"]), r["family"]
            key = stage, bill
            require(c in PERIODS and bill.endswith("-"+str(c)) and key not in cases
                    and r["observed"] in {"0", "1"} and family, f"Case mismatch {key}")
            area = areas[bill, c] if public else areas.pop((bill, c, stage, family, r["checkpoint"]))
            require(area and not area.lstrip().startswith(("=", "+", "-", "@")) and
                    policy_by_bill.setdefault(bill, area) == area, f"Unstable policy label {bill}")
            y = int(r["observed"])
            p, q = float(r["model"]), float(r["policy"])
            require(0 <= p <= 1 and 0 <= q <= 1 and isclose((p-y)**2, float(r["model_squared"]),
                                                           abs_tol=1e-15), f"Bad forecast {key}")
            cases[key] = (area, c, family, y, (p-y)**2, (q-y)**2)
    require(len(cases) == 76379 and (public or not areas), "Unpaired cases")
    return cases, reports


def estimates(sample):
    n = len(sample)
    full = fsum(r[4] for r in sample)/n if n else None
    policy = fsum(r[5] for r in sample)/n if n else None
    return dict(n=n, events=sum(r[3] for r in sample), families=len({r[2] for r in sample}),
                full_brier=full, policy_brier=policy, delta=full-policy if n else None)


def insufficient(stats):
    reasons = []
    for c in PERIODS:
        m = stats[c]
        if not m["n"]:
            reasons.append(f"{c} absent")
            continue
        if m["n"] < 100:
            reasons.append(f"{c} bills <100")
        if m["families"] < 50:
            reasons.append(f"{c} families <50")
        if m["events"] < 10:
            reasons.append(f"{c} events <10")
        if m["n"] - m["events"] < 10:
            reasons.append(f"{c} non-events <10")
    return ", ".join(reasons)


def paired(sample):
    """Within a fixed cell, resample its component IDs across both periods at once."""
    index = {v: i for i, v in enumerate(sorted({r[2] for r in sample}))}
    matrix = np.zeros((len(index), 4), dtype=np.float64)
    for _, c, family, _, a, b in sample:
        j = PERIODS.index(c) * 2
        matrix[index[family], j] += 1
        matrix[index[family], j + 1] += a-b
    rng = np.random.Generator(np.random.PCG64(SEED))
    draws = []
    for start in range(0, DRAWS, 100):
        ids = rng.integers(len(index), size=(min(100, DRAWS-start), len(index)))
        # The same family draw contributes every one of its cases to each period.
        totals = matrix[ids].sum(axis=1)
        rows = totals[(totals[:, 0] > 0) & (totals[:, 2] > 0)]
        draws.append(.5 * (rows[:, 1]/rows[:, 0] + rows[:, 3]/rows[:, 2]))
    sample_deltas = np.concatenate(draws)
    valid = len(sample_deltas)
    if valid < MIN_VALID:
        return "too few valid draws", valid, DRAWS-valid, None, None
    lo, hi = np.quantile(sample_deltas, [.025, .975], method="linear")
    return "paired family", valid, DRAWS-valid, float(lo), float(hi)


def describe(stage, area, sample, report=None):
    overall = report is not None
    ans = dict(stage=stage, scope="all" if overall else "policy", policy=area)
    stats = {c: estimates([r for r in sample if r[1] == c]) for c in PERIODS}
    stats["pooled"] = estimates(sample)
    for period, values in stats.items():
        ans.update({f"{k}_{period}": v for k, v in values.items()})
    both = all(stats[c]["n"] for c in PERIODS)
    for k in ("full_brier", "policy_brier", "delta"):
        ans[k + "_equal"] = fsum(stats[c][k] for c in PERIODS)/2 if both else None
    signs = [stats[c]["delta"] for c in PERIODS]
    ans["direction"] = ("one period" if not both else "lower error both" if min(signs) > 0 else
                        "higher error both" if max(signs) < 0 else "mixed or tied")
    reason = insufficient(stats)
    if overall:
        for item in [*report["periods"], report["pooled"]]:
            m = stats[item["congress"] or "pooled"]
            require((m["n"], m["events"]) == (item["n"], item["events"]), "Counts differ")
            for field, arm in (("full_brier", "model"), ("policy_brier", "policy")):
                require(abs(m[field] - item["arms"][arm]["brier"]) <= 1e-12, "Brier mismatch")
        require(abs(ans["delta_equal"] - report["policy_delta"]) <= 1e-12, "Equal-period mismatch")
        b = report["bootstrap"]
        ci = ("original endpoint", b["valid"], b["invalid"], *b["intervals"]["policy"])
    elif reason:
        ci = (reason, None, None, None, None)
    else:
        ci = paired(sample)
    ans.update(dict(zip(("interval_status", "valid_draws", "invalid_draws", "low", "high"), ci)))
    return ans


def build(public=False):
    cases, reports = population(public)
    groups = defaultdict(lambda: defaultdict(list))
    for (stage, _), row in cases.items():
        groups[stage][row[0]].append(row)
    records = []
    for stage in STAGES:
        whole = [r for sub in groups[stage].values() for r in sub]
        records.append(describe(stage, "All areas", whole, reports[stage]))
        for area, subset in sorted(groups[stage].items()):
            records.append(describe(stage, area, subset))
    cells = [r for r in records if r["scope"] == "policy"]
    require(sum(r["n_pooled"] for r in cells) == len(cases), "Coverage failed")
    print(json.dumps(dict(cases=len(cases), bills=len({b for _, b in cases}),
                          policy_areas=len({r["policy"] for r in cells}), cells=len(cells),
                          supported=sum(r["low"] is not None for r in cells),
                          unknown=sum(r["n_pooled"] for r in cells if r["policy"] == "Unknown"))))
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public", action="store_true", help="Join to published introduction metadata")
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()
    rows = build(args.public)
    text = io.StringIO()
    writer = csv.DictWriter(text, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    raw = text.getvalue().encode("utf-8")
    args.out.parent.mkdir(exist_ok=True, parents=True)
    if args.out.exists():
        require(args.out.read_bytes() == raw, "Existing analysis changed, refusing overwrite")
    else:
        with args.out.open("xb") as dest:
            dest.write(raw)
    print(sha256(raw).hexdigest(), args.out)


if __name__ == "__main__":
    main()
