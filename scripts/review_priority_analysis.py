"""Recompute post-lock priority diagnostics without fitting or importing the model."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date, timedelta
import json
from math import expm1, fsum, isclose, isfinite, sqrt
from pathlib import Path
from sys import intern

import numpy as np

if __package__:
    from . import review_stage_backtest as evidence
else:
    import review_stage_backtest as evidence


check = evidence.require
ARMS = ("current", "hierarchy", "recommended", "seasonal", "full")
PROXIES = ("reverse_within_90", "rolling_mutual_share")
SEASONS = ("winter", "winter", "spring", "spring", "spring", "summer", "summer",
           "summer", "autumn", "autumn", "autumn", "winter")
KEYS = {"reciprocity": ("proxy",), "strata": ("group", "value"), "variables": ("variable",)}


def tags(item):
    """Use calendar arithmetic for the introductory and checkpoint fields separately."""
    x, blocks = item["x"], item["blocks"]
    when = date.fromisoformat(item["checkpoint"])
    introduced = when - timedelta(days=x["age_days"])
    check(x["month"] == introduced.strftime("%m"), "Unreconciled introduction month")
    group = {key: x[key] for key in ("chamber", "party", "alignment", "control", "chair")}
    group.update(congress=item["congress"], policy=item["policy"], bill_type=item["bill_type"],
                 policy_type=" / ".join([item["policy"], item["bill_type"]]))
    for key, day in (("introduction", introduced), ("checkpoint", when)):
        group[key+"_month"] = day.strftime("%m")
        group[key+"_quarter"] = "Q"+str(bisect_right((1, 4, 7, 10), day.month))
        group[key+"_season"] = SEASONS[day.month-1]
    for block, names in {
        "priority": ("sponsor_leader", "companion_present"),
        "season": ("fiscal_month", "post_election"), "notices": ("posted",),
        "schedule": ("heard", "recent_hearing", "ordered_report"),
        "coalition": ("withdrawal_share", "recurring_backer_share")
    }.items():
        for field in names:
            group[field] = int(blocks[block][field] > 0.)
    group["hearing_age"] = "none observed"
    if group["heard"]:
        age = round(expm1(blocks["schedule"]["days_since_hearing_log"]))
        check((age <= 14) == bool(group["recent_hearing"]), "Inconsistent hearing recency")
        group["hearing_age"] = "15+ days" if age >= 15 else "0-14 days"
    for field in PROXIES:
        group[field] = int(blocks["reciprocity"][field] > 0.) if x["cosponsors"] else "no backers"
    return {k: str(v) for k, v in group.items()}


def strata(rows):
    grouped = defaultdict(list)
    for index, row in enumerate(rows):
        for pair in tags(row).items():
            grouped[pair].append(index)
    actual = np.array([r["observed"] for r in rows])
    p = np.array([[r["p"][arm] for arm in ARMS] for r in rows])
    losses = (p - actual[:, None])**2
    correct = ((p >= .5) == actual[:, None])
    for (name, value), members in grouped.items():
        n, events = len(members), int(actual[members].sum())
        record = dict(group=name, value=value, n=n, events=events, stalls=n-events,
                      families=len({rows[i]["family"] for i in members}), sparse=int(min(events, n-events) < 10))
        for j, arm in enumerate(ARMS):
            record[arm+"_correct"] = int(correct[members, j].sum())
            record[arm+"_brier"] = float(losses[members, j].mean())
            record[arm+"_expected"] = float(p[members, j].sum())
        yield record


def matched(rows, field):
    """Compute residuals by family and cell from counts, not individual weights."""
    counts, stalls, cells = Counter(), Counter(), defaultdict(Counter)
    for row in rows:
        x = row["x"]
        if not x["cosponsors"]:
            continue
        band = bisect_right((2, 5, 10, 25), x["cosponsors"])
        quarter = bisect_right((4, 7, 10), int(row["checkpoint"][5:7]))
        key = (row["congress"], x["party"], row["policy"], band, x["chamber"], quarter)
        exposed = int(row["blocks"]["reciprocity"][field] > 0.)
        no_advance = 1-row["observed"]
        counts[exposed] += 1
        stalls[exposed] += no_advance
        cells[key][exposed, row["family"], no_advance] += 1
    output = dict(proxy=field, exposed=counts[1], exposed_stalls=stalls[1],
                  controls=counts[0], control_stalls=stalls[0], cells=0, matched_exposed=0,
                  matched_controls=0, matched_stalls=None, expected_stalls=None, difference=None,
                  families=None, se=None)
    influence, counterfactual, observed = defaultdict(list), [], 0
    for cell in cells.values():
        sizes, sums = [0, 0], [0, 0]
        for (arm, _, y), k in cell.items():
            sizes[arm] += k
            sums[arm] += y*k
        if min(sizes) == 0:
            continue
        output["cells"] += 1
        output["matched_exposed"] += sizes[1]
        output["matched_controls"] += sizes[0]
        observed += sums[1]
        counterfactual.append(sums[0]*sizes[1]/sizes[0])
        for (arm, family, y), k in cell.items():
            residual = (y*sizes[arm]-sums[arm])/sizes[arm]
            influence[family].append((1 if arm else -sizes[1]/sizes[0])*residual*k)
    if output["cells"]:
        n, m = output["matched_exposed"], len(influence)
        weighted = fsum(counterfactual)
        variance = fsum(fsum(seq)**2 for seq in influence.values()) / (n*n)
        output.update(matched_stalls=observed, expected_stalls=weighted,
                      difference=(observed-weighted)/n, families=m,
                      se=sqrt(variance*m/(m-1)) if m > 1 else None)
    return output


def sensitivities(rows, model):
    """Rebuild the original logit and use separate partial sums on either side of each term."""
    arm = model["arms"]["full"]
    cols, added = model["columns"], arm["extra_columns"]
    fixed = np.array([[x.get(k, 0.) for k in cols] for x in map(evidence.raw_covariates, rows)])
    fixed = (fixed-np.array(model["mean"]))/model["scale"]
    pairs = [key.split(":", 1) for key in added]
    raw = np.array([[r["blocks"][g][k] for g, k in pairs] for r in rows], dtype=float)
    slopes = np.asarray(arm["coef"])
    a, b = 1+len(cols), 1+len(cols)+len(added)
    base = slopes[0] + fixed @ slopes[1:a]
    shifts = dict(zip(map(tuple, arm["levels"]), slopes[b:]))
    for i, r in enumerate(rows):
        p, kind = r["policy"], r["bill_type"]
        base[i] += sum(shifts.get(k, 0.) for k in (("policy", p), ("type", kind), ("cell", p, kind)))
    effects = (raw-arm["extra_mean"])/arm["extra_scale"]*slopes[a:b]
    left = np.cumsum(np.column_stack((base, effects)), axis=1)
    right = np.cumsum(np.column_stack((np.zeros(len(rows)), effects[:, ::-1])), axis=1)[:, ::-1]
    saved = np.array([r["p"]["full"] for r in rows])
    check(np.max(np.abs((1+np.tanh(left[:, -1]/2))/2-saved)) <= 1e-12, "Full logit replay")
    target = np.array([r["observed"] for r in rows])
    for col, key in enumerate(added):
        p = (1+np.tanh((left[:, col]+right[:, col+1])/2))/2
        yield dict(variable=key, n=len(rows), events=int(target.sum()), standardized_slope=float(slopes[a+col]),
                   nonzero=int((raw[:, col] != 0).sum()), distinct=len(set(raw[:, col])),
                   mean_absolute_shift=float(np.mean(abs(p-saved))),
                   brier_reduction=float(np.mean((p-saved)*(p+saved-2*target))))


class Tables:
    def __init__(self, folder):
        self.index, self.maximum, self.counts = {}, defaultdict(float), Counter()
        for name, fields in KEYS.items():
            rows = {}
            for item in evidence.table(folder/(name+".tsv")):
                key = tuple(item[k] for k in ("cohort", "stage", *fields))
                check(key not in rows, "Duplicate supplement row")
                rows[key] = item
            self.index[name] = rows

    def verify(self, name, cohort, stage, record):
        key = (cohort, stage, *(record[k] for k in KEYS[name]))
        saved = self.index[name].pop(key)
        check(set(saved) == set(record)|{"cohort", "stage"}, "Changed table width")
        for label, value in record.items():
            if isinstance(value, float):
                actual = float(saved[label])
                check(isfinite(actual) and isclose(actual, value, rel_tol=2e-12, abs_tol=1e-12), (key, label))
                self.maximum[label] = max(self.maximum[label], abs(actual-value))
            else:
                evidence.same(saved[label], value, str((key, label)))
        self.counts[name] += 1


def review(root):
    check((root/"forecast-lock.json").exists(), "Missing prediction lock")
    lock = evidence.read_json(root/"forecast-lock.json")
    check(lock["registration"] == evidence.file_hash(root/"registration.json"), "Changed registration")
    registered = evidence.read_json(root/"registration.json")
    check(registered["version"] == "stage-priority-v1" and registered["release_eligible"] is False,
          "Unexpected experiment")
    files = registered["inputs"]
    anchors = [key for key in files if key.endswith("/partition/coverage.json")]
    check(len(anchors) == 1, "Missing priority partition")
    for name in ("truth.jsonl", "test.jsonl"):
        original = str(Path(anchors[0]).with_name(name))
        check(evidence.file_hash(root/"partition"/name) == files[original], "Registered partition drift")
    for p, expected in lock["files"].items():
        check(evidence.file_hash(root/"fit"/p.rsplit("/fit/", 1)[1]) == expected, "Prediction changed")
    hashes = {name: evidence.file_hash(root/"results"/(name+".tsv")) for name in KEYS}
    manifest = evidence.read_json(root/"results/hashes.json")
    check(all(manifest[name+".tsv"] == sig for name, sig in hashes.items()), "Results changed")
    tables = Tables(root/"results")
    truth = {}
    for r in evidence.json_lines(root/"partition/truth.jsonl"):
        k = r["stage"], r["id"]
        check(k not in truth, "Duplicate truth")
        truth[k] = evidence.binary(r["y"])
    cases = defaultdict(dict)
    for row in evidence.json_lines(root/"partition/test.jsonl"):
        row["observed"] = truth.pop((row["stage"], row["id"]))
        row["x"] = {intern(k): v for k, v in row["x"].items()}
        row["blocks"] = {intern(g): {intern(k): v for k, v in d.items()} for g, d in row["blocks"].items()}
        cases[row["stage"]][row["id"]] = row
    check(not truth and len(cases) == 11, "Outcome mismatch or missing target")
    total = stages = 0
    for stage in sorted(cases):
        cases_for_stage = cases.pop(stage)
        grouped = defaultdict(list)
        model = evidence.read_json(root/"fit"/stage/"model.json")
        for item in evidence.json_lines(root/"fit"/stage/"predictions.jsonl"):
            row = cases_for_stage.pop(item["id"])
            check(all(item[k] == row[k] for k in ("stage", "family", "cohort", "checkpoint", "congress")),
                  "Wrong forecast join")
            row["p"] = item["p"]
            grouped[row["cohort"]].append(row)
        check(not cases_for_stage, "Incomplete predictions")
        for cohort, rows in grouped.items():
            total += len(rows)
            stages += 1
            for field in PROXIES:
                tables.verify("reciprocity", cohort, stage, matched(rows, field))
            for item in strata(rows):
                tables.verify("strata", cohort, stage, item)
            for item in sensitivities(rows, model):
                tables.verify("variables", cohort, stage, item)
    check(not any(tables.index.values()), "Unverified supplemental rows")
    return dict(status="reconciled", fits=0, independent_validation=False, release_eligible=False,
                cases=total, nonempty_windows=stages, rows=tables.counts, max_absolute_error=tables.maximum,
                sha256=hashes, forecast_lock_sha256=evidence.file_hash(root/"forecast-lock.json"),
                checker_sha256=evidence.file_hash(Path(__file__)), helper_sha256=evidence.file_hash(Path(evidence.__file__)),
                scope="Arithmetic and joins on supplied evidence. No independent role or event adjudication, "
                      "causal claim, or validation of residual uncertainty in sparse overlap cells.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    output = json.dumps(review(args.run), sort_keys=True, indent=2, allow_nan=False)
    if args.report:
        with args.report.open("x", encoding="utf-8") as handle:
            handle.write(output+"\n")
    print(output)
