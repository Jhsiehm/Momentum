"""Independent, no-fit paired interval replay. Reads frozen forecasts or exported case TSVs."""
import argparse
import csv
from hashlib import sha256
import json
from math import floor
from pathlib import Path
import platform
import sys

import numpy as np


STAGES = ("intro_next", "committee_next", "floor", "first", "second",
          "resolve", "intro", "committee", "day30")
GROUPS = ("activity", "chair", "coalition", "control", "party",
          "referrals", "sponsorship", "timing", "voting")
ARMS = ("baseline", "model", "policy") + tuple("without_" + group for group in GROUPS)
CONTRASTS = ("raw", "practical", "policy") + GROUPS
SEED = 20261218
DRAWS = 10_000
TOLERANCE = 1e-12


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def replay(year, family, y, forecasts):
    """Resample the same families, apply multiplicities to original bills, then contrast losses."""
    names, index = np.unique(family, return_inverse=True)
    f = len(names)
    index = index.ravel()
    years = np.asarray(year)
    truth = np.asarray(y, dtype=np.float64)
    p = np.asarray(forecasts, dtype=np.float64)
    check(p.shape == (len(y), len(ARMS)) and np.isfinite(p).all() and
          (p >= 0).all() and (p <= 1).all(), "Malformed probability array")
    check(len(year) == len(family) == len(y) and set(year) == {117, 118}
          and set(y) <= {0, 1} and f and all(names), "Invalid cohort")
    squared = (p - truth[:, None])**2
    subsets = [(index[years == c], squared[years == c]) for c in (117, 118)]
    gen = np.random.Generator(np.random.PCG64(SEED))
    estimates = []
    for start in range(0, DRAWS, 50):
        batch = min(DRAWS - start, 50)
        selected = gen.choice(f, size=(batch, f), replace=True)
        weights = np.asarray([np.bincount(draw, minlength=f) for draw in selected], dtype=np.float64)
        usable = np.ones(batch, dtype=bool)
        paired = np.zeros((batch, len(ARMS)))
        for mapping, error in subsets:
            # Each bill in a sampled family contributes once per appearance
            # of that family, including when the family spans both periods.
            bill_weights = weights[:, mapping]
            n = bill_weights.sum(axis=1)
            usable &= n > 0
            paired += (bill_weights @ error) / np.maximum(n[:, None], 1)
        averages = paired[usable] / 2
        full, baseline = averages[:, 1], averages[:, 0]
        estimates.append(np.column_stack((full - baseline, full - 0.98*baseline,
                                           full - averages[:, 2], averages[:, 3:] - full[:, None])))
    ordered = np.sort(np.concatenate(estimates), axis=0)
    valid = len(ordered)
    check(valid >= 9000, "Insufficient paired replicates")
    endpoints = []
    for q in (.025, .975):
        pos = (valid-1) * q
        left = floor(pos)
        endpoints.append((1-(pos-left)) * ordered[left] + (pos-left) * ordered[left+1])
    return f, valid, np.stack(endpoints, axis=1)


def bound(mapping, name, path):
    hits = [sig for item, sig in mapping.items() if item.endswith("/" + name)]
    check(hits == [digest(path)], f"Changed or unregistered {name}")


def verify_locked(root):
    reg = read(root / "registration.json")
    lock = read(root / "forecast-lock.json")
    check(reg["release_eligible"] is False and reg["development_only"] is True and
          lock["registration"] == digest(root / "registration.json"), "Invalid forecast lock")
    ref = "partition/truth.jsonl"
    bound(reg["inputs"], ref, root / ref)
    truth = {}
    with (root / ref).open() as src:
        for line in src:
            z = json.loads(line)
            key = z["stage"], z["id"]
            check(key not in truth and type(z["y"]) is int and z["y"] in (0, 1), "Invalid case label")
            truth[key] = z["y"]
    return truth, lock["files"]


def arrays(stage, rows):
    seen, years, families, observed, values = set(), [], [], [], []
    for row in rows:
        bill = row["id"]
        check(bill not in seen and bill.endswith("-" + str(row["congress"])),
              f"Wrong ID in {stage}: {bill}")
        seen.add(bill)
        years.append(int(row["congress"]))
        families.append(row["family"])
        observed.append(int(row["observed"]))
        values.append([float(row[k]) for k in ARMS])
    return years, families, observed, values


def locked_rows(root, stage, truth, saved):
    ref = f"fit/{stage}/predictions.jsonl"
    bound(saved, ref, root / ref)
    with (root / ref).open() as src:
        for line in src:
            r = json.loads(line)
            check(r["stage"] == stage and "y" not in r, "Prediction scope mismatch")
            yield dict(id=r["id"], congress=r["congress"], family=r["family"],
                       observed=truth.pop((stage, r["id"])), **r["p"])


def review(root, public=False):
    summary = root / "summary.json" if public else root / "results/summary.json"
    raw = read(summary)
    check(raw["mode"] == "retrospective" and not raw["release_eligible"]
          and raw["version"] == "stage-proxy-v1" and raw["evaluation"] == [117, 118],
          "Unexpected study")
    studies = {row["id"]: row for row in raw["stages"]}
    check(len(raw["stages"]) == len(STAGES) and set(studies) == set(STAGES), "Stage coverage")
    if not public:
        check(digest(summary) == read(root / "results/hashes.json")["summary.json"], "Summary hash")
        truth, locked = verify_locked(root)
    result = []
    for stage in STAGES:
        reported = studies[stage]["bootstrap"]
        if public:
            with (root / (stage + ".tsv")).open(newline="", encoding="utf-8") as src:
                sample = arrays(stage, csv.DictReader(src, delimiter="\t"))
        else:
            sample = arrays(stage, locked_rows(root, stage, truth, locked))
        families, valid, endpoints = replay(*sample)
        check(reported["families"] == families and reported["draws"] == DRAWS and
              reported["seed"] == SEED and reported["valid"] == valid and
              reported["invalid"] == DRAWS - valid, f"Resampling mismatch {stage}")
        expected = reported["intervals"]
        check(set(expected) == set(CONTRASTS), "Unexpected contrasts")
        supplied = np.asarray([expected[name] for name in CONTRASTS])
        check(supplied.shape == endpoints.shape, "Interval shape")
        errors = np.abs(supplied - endpoints)
        check(np.isfinite(errors).all() and errors.max() <= TOLERANCE,
              f"Endpoint discrepancy in {stage}: {errors.max()}")
        result.append(dict(stage=stage, cases=len(sample[0]), families=families, valid=valid,
                           invalid=DRAWS-valid, endpoints=errors.size,
                           max_absolute_error=float(errors.max())))
        print("Verified", stage, valid, float(errors.max()), file=sys.stderr, flush=True)
    if not public:
        check(not truth, "Unmatched labels")
    evidence = dict(status="reconciled", fits=0, release_eligible=False, independent_validation=False,
                    python=platform.python_version(), numpy=np.__version__,
                    reviewer_sha256=digest(Path(__file__)), summary_sha256=digest(summary),
                    source="public case exports" if public else "locked predictions and registered labels",
                    draws_per_stage=DRAWS, seed_per_stage=SEED, contrasts=list(CONTRASTS),
                    intervals=len(STAGES)*len(CONTRASTS), endpoints=sum(s["endpoints"] for s in result),
                    cases=sum(s["cases"] for s in result), stages=result,
                    tolerance=TOLERANCE, max_absolute_error=max(s["max_absolute_error"] for s in result),
                    method="Sample proxy families globally, assign draw counts to individual bills, "
                           "average arm losses across the two periods, then contrast and interpolate "
                           "the ordered values at 2.5% and 97.5%.",
                    limits="Uses the same seed, family mapping and supplied labels. No independent "
                           "source or family certification, new forecasts, fitting or multiplicity correction.")
    if not public:
        evidence.update(registration_sha256=digest(root / "registration.json"),
                        forecast_lock_sha256=digest(root / "forecast-lock.json"))
    return evidence


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--public", action="store_true", help="Use case TSVs alongside summary.json")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    output = json.dumps(review(args.root, args.public), allow_nan=False, sort_keys=True, indent=2)
    if args.report:
        with args.report.open("x", encoding="utf-8") as stream:
            stream.write(output + "\n")
    print(output)
