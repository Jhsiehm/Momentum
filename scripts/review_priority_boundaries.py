"""Post-result exception audit. The original priority reviewer and its failure remain intact.

Replay the original review stages and separately check every literal support flag
and independently recomputed flag. Fail on any other kind of disagreement.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
from sys import float_info

import numpy as np

if __package__:
    from . import review_stage_priority as core
else:
    import review_stage_priority as core


old, check, close = core.old, core.check, core.close
EPS = float_info.epsilon
ORIGINAL = "043b70f4c4304dd52cd89e340e0ae9b6479e80cfa979d54dfa308bf93434435e"


def difference_first(families, rows):
    """Preserve tiny paired case differences before averaging, in a separate calculation."""
    values = {k: np.asarray([r["p"][k] for r in rows]) for k in ("recommended", "without_notices")}
    y = np.array([r["observed"] for r in rows])
    difference = (values["without_notices"]-y)**2-(values["recommended"]-y)**2
    keys, ids = np.unique(families, return_inverse=True)
    size = len(keys)
    index = ids.ravel()
    n = np.bincount(index)
    totals = np.bincount(index, weights=difference)
    rng = np.random.default_rng(core.SEED)
    means = []
    for start in range(0, core.DRAWS, 50):
        draw = rng.integers(size, size=(min(core.DRAWS-start, 50), size))
        means.extend(totals[draw].sum(axis=1)/n[draw].sum(axis=1))
    return dict(delta=float(difference.mean()), ci=np.percentile(means, [2.5, 97.5]).tolist())


def exception(cohort, stage, name, item, estimate, ci, train, rows):
    check(name == "notices" and stage in ("intro_next", "intro", "short_intro"),
          "Non-notice or non-introduction support disagreement")
    check(all(len(r["blocks"]["notices"]) == 4 and not any(r["blocks"]["notices"].values())
              for collection in (train, rows) for r in collection), "Nonzero notice feature")
    check(max(abs(v) for v in [estimate, item["delta"], *ci, *item["ci"]]) <= 4*EPS,
          "Difference exceeds absolute roundoff limit")
    distance = max(abs(r["p"]["without_notices"]-r["p"]["recommended"]) for r in rows)
    check(distance <= 64*EPS, "Case discrepancy exceeds roundoff limit")
    direct = difference_first([r["family"] for r in rows], rows)
    check(abs(direct["delta"]-item["delta"]) < 1e-28 and
          all(abs(a-b) < 1e-28 for a, b in zip(direct["ci"], item["ci"])) and
          (direct["ci"][0] > 0.) == item["supported"], "Cannot reproduce paired-first calculation")
    return dict(cohort=cohort, stage=stage, contrast=name, n=len(rows), train_n=len(train),
                events=sum(r["observed"] for r in rows), maximum_probability_difference=distance,
                all_four_notice_features_zero=True, producer=item, difference_first=direct,
                independent=dict(delta=estimate, ci=ci, supported=bool(ci[0] > 0.)),
                direction="producer only" if item["supported"] else "independent only",
                interpretation="Roundoff at zero with no variation in the notice block. No evidence of a benefit.")


def inspect_cell(cohort, item, rows, train, differences):
    stage = item["id"]
    if not rows:
        return core.verify_statistics(item, rows, train)
    ids = [r["id"] for r in rows]
    families = [r["family"] for r in rows]
    y = [old.binary(r["observed"]) for r in rows]
    minority = min(sum(y), len(y)-sum(y))
    old.check_stats(item, dict(n=len(y), events=sum(y), families=len(set(families)),
                               train_n=len(train), train_events=sum(r["y"] for r in train),
                               sparse=minority < 10, single_class=minority == 0), "Counts")
    check(set(item["arms"]) == set(core.ARMS) and set(item["contrasts"]) == set(core.COMPARISONS),
          "Arm or comparison mismatch")
    metrics, losses = {}, {}
    for arm in core.ARMS:
        values = [r["p"][arm] for r in rows]
        metrics[arm] = old.metrics(ids, y, values)
        old.check_stats(item["arms"][arm], metrics[arm], "Metrics "+arm)
        losses[arm] = [(p-z)**2 for p, z in zip(values, y)]
    intervals = core.paired_intervals(families, losses, core.COMPARISONS, seed=core.SEED, draws=core.DRAWS)
    errors = []
    for label, (base, candidate, ratio) in core.COMPARISONS.items():
        estimate = ratio*metrics[base]["brier"]-metrics[candidate]["brier"]
        saved = item["contrasts"][label]
        close(saved["delta"], estimate, label+" delta")
        check(len(saved["ci"]) == 2, "Missing interval")
        interval = intervals[label]
        for actual, expected in zip(saved["ci"], interval):
            close(actual, expected, label+" bound")
            errors.append(abs(actual-expected))
        literal = minority >= 10 and saved["ci"][0] > 0.
        independent = minority >= 10 and interval[0] > 0.
        old.same(saved["supported"], literal, "Stored rule "+label)
        if independent != literal:
            differences.append(exception(cohort, stage, label, saved, estimate, interval, train, rows))
    for name in ("recommended", "full"):
        passes = (minority >= 10 and intervals[name+"_practical"][0] > 0. and metrics["hierarchy"]["brier"] > 0.
                  and metrics[name]["log_loss"] <= metrics["hierarchy"]["log_loss"])
        old.same(item[name+"_screen"], passes, "Independent screen "+name)
        reported = (item["contrasts"][name+"_practical"]["supported"] and item["arms"]["hierarchy"]["brier"] > 0.
                    and item["arms"][name]["log_loss"] <= item["arms"]["hierarchy"]["log_loss"])
        old.same(item[name+"_screen"], reported, "Stored screen "+name)
    return len(errors), max(errors)


def inspect_cohorts(summary, training, testing, differences):
    old.check_claims(summary)
    old.check_stats(summary, dict(mode="retrospective", version=core.EXPERIMENT, fits=92, release_eligible=False,
                                  seed=core.SEED, draws=core.DRAWS), "Experiment scope")
    check([row["id"] for row in summary["cohorts"]] == list(core.COHORTS), "Wrong cohorts")
    records = {}
    for sample in summary["cohorts"]:
        name = sample["id"]
        check(Counter(r["id"] for r in sample["stages"]) == Counter(core.COHORTS[name]), "Cohort stages")
        check(sample["days"] == (14 if name in ("late", "autumn") else 90), "Wrong horizon")
        bills, stages, total, endpoints, maximum = set(), 0, 0, 0, 0.
        for report in sample["stages"]:
            stage = report["id"]
            rows = [r for r in testing[stage] if r["cohort"] == name]
            bills.update(r["id"] for r in rows)
            stages += bool(rows)
            total += len(rows)
            count, worst = inspect_cell(name, report, rows, training[stage], differences)
            endpoints += count
            maximum = max(maximum, worst)
        check(total == sample["cases"] and len(bills) == sample["bills"], "Distinct case or bill count")
        records[name] = dict(bills=len(bills), cases=total, nonempty=stages, interval_endpoints=endpoints,
                             max_interval_error=maximum)
    return records


def audit(run):
    check(old.file_hash(Path(core.__file__)) == ORIGINAL, "Original reviewer changed")
    lock = core.check_lock(run)
    previous = Path("previous")
    core.prior_files(previous)
    expected = core.selection(previous, Path("v1"), Path("source119"), Path("projection"))
    features, house = Path("features/rows.jsonl"), Path("house.tsv")
    train, test = core.read_inputs(run, previous, Path("source"), expected, features, house)
    stages = {}
    for stage in core.STAGES+core.SHORT:
        stages[stage] = core.check_model(run, previous, stage, train[stage], test[stage])
        core.check_export(run, stage, test[stage])
    summary = run/"results/summary.json"
    exceptions = []
    cohorts = inspect_cohorts(old.read_json(summary), train, test, exceptions)
    fits = sum(r["new_fits"] for r in stages.values())
    replay = sum(r["previous_cases"] for r in stages.values())
    cells = sum(r["nonempty"] for r in cohorts.values())
    check(fits == 92 and replay == 96994 and core.check_lock(run) == lock, "Study counts or forecast drift")
    check(exceptions, "The original discrepancy was not reproduced")
    return dict(status="reviewed_with_exceptions", original_review_passed=False, release_eligible=False,
                independent_validation=False, reviewer_fits=0, fitted_arms_checked=fits, previous_cases=replay,
                stages=stages, cohorts=cohorts, exceptions=exceptions, exception_count=len(exceptions),
                support_flags_checked=cells*len(core.COMPARISONS), all_stored_flags_match_stored_rule=True,
                probabilities=len(core.ARMS)*sum(v["test_n"] for v in stages.values()),
                resamples=cells*core.DRAWS, difference_first_extra_draws=len(exceptions)*core.DRAWS,
                interval_endpoints=sum(r["interval_endpoints"] for r in cohorts.values()),
                new_assignments=dict(Counter(v[0] for v in expected.values())),
                feature_joins=sum(r["train_n"]+r["test_n"] for r in stages.values()),
                feature_sha256=old.file_hash(features), house_sha256=old.file_hash(house),
                forecast_lock_sha256=lock, summary_sha256=old.file_hash(summary),
                reviewer_hashes={Path(p).name: old.file_hash(Path(p)) for p in
                                 (__file__, core.__file__, core.historical.__file__, old.__file__)},
                gates=dict(absolute_loss_limit=4*EPS, absolute_probability_limit=64*EPS,
                           paired_first_replay_tolerance=1e-28),
                scope="Post-result investigation. Initial independent verification failed. "
                      "All original results and rules retained. Case-wise differences before averaging "
                      "can retain numerical noise that separate means round away. No certification.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    payload = json.dumps(audit(args.run), sort_keys=True, indent=2, allow_nan=False)
    if args.report:
        with args.report.open("x", encoding="utf-8") as stream:
            stream.write(payload+"\n")
    print(payload)
