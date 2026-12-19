"""No-fit verification of the historical hierarchical-model comparison."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import floor, fsum, isclose, isfinite
from pathlib import Path

import numpy as np

if __package__:
    from . import review_stage_backtest as old
else:
    import review_stage_backtest as old


YEARS = (117, 118)
STAGES = ("intro_next", "committee_next", "floor", "first", "second",
          "resolve", "intro", "committee", "day30")
V1_PARTITION = "6c812cb8f97a135f6b89df9851b454a272ff0690b1e2fe8e2b92032f7712d659"
V1_FIT = "087deb10a68c4aed6206e55c1a44bb3b9d96d8def3e871f5380de034975f9af0"
V1_SCORE = "1c6a6a477fc88af0be2b3e0724c3a7ccd8ee48a3d90310584a7ebb9c96fa9b71"
ATLAS = "053d4e2148f1349ec216c37987a47508c3a5ef9eb4868e7e9f321395d62e2a47"
ARMS = ("current", "hierarchy", "type_only", "specific")
COHORTS = {"fresh": (119,), "unlisted": (119,), "historical": YEARS}
CONTRASTS = ("raw", "practical", "type_vs_current", "policy_increment",
             "specific_vs_current", "specific_vs_hierarchy", "specific_practical")
SCALES = {"policy": .50, "type": .75, "cell": .35, "detail": .35}
FAMILY_INPUTS = (
    "241fb223d8ff4119230b241e1655600116b4d094bb82c5f0ac489dcdf500555d",
    "d519ea012c1106bf99f3bd76fdd89fe1810928be11b0ca24262f9ca46e5efeae",
    "1440a182c29e73d7c3a58f0e0f0c15ea9b84a982908b0293e1ba2b82e350adf2",
)
# SHA-256 of sorted unique 119th IDs, one per line, from the prior public
# stages.tsv id column plus 2026-12-18-stage-examples.json bill_id fields.
PRIOR_IDS = "e291ccc55718771063e849834a3fc2dbe6d31705c3ea5567eff003c94ca3d5b0"


def check(ok, description):
    if not ok:
        raise ValueError(description)


def close(actual, expected, description, tol=1e-12):
    check(type(actual) in (int, float) and isfinite(actual) and isfinite(expected)
          and isclose(actual, expected, rel_tol=tol, abs_tol=tol),
          f"{description}: {actual!r} vs {expected!r}")


def score_intervals(families, values, draws=10_000, seed=20261219):
    """Resample family IDs, retaining every bill in each sampled family, pooling all periods."""
    names, mapping = np.unique(families, return_inverse=True)
    mapping = mapping.ravel()
    values = np.asarray(values, dtype=np.float64)
    check(len(names) and all(names) and len(families) == len(values) and values.ndim == 2
          and values.shape[1] == 4 and np.isfinite(values).all() and draws > 1, "Bad resampling population")
    rng = np.random.Generator(np.random.PCG64(seed))
    pieces = []
    for start in range(0, draws, 50):
        size = min(draws-start, 50)
        index = rng.choice(len(names), size=(size, len(names)), replace=True)
        frequency = np.array([np.bincount(r, minlength=len(names)) for r in index], dtype=np.float64)
        weights = frequency[:, mapping]
        weighted = weights @ values / np.sum(weights, axis=1)[:, None]
        base, full, other, fine = weighted.T
        pieces.append(np.column_stack((full-base, full-.98*base, other-base, full-other,
                                       fine-base, fine-full, fine-.98*base)))
    ordered = np.sort(np.concatenate(pieces), axis=0)
    count = len(ordered)
    check(count > 1, "Too few paired draws")
    bounds = []
    for probability in (.025, .975):
        rank = (count-1)*probability
        j = floor(rank)
        bounds.append(ordered[j] + (rank-j)*(ordered[j+1] - ordered[j]))
    return dict(zip(CONTRASTS, np.column_stack(bounds).tolist()))


def memberships(row, arm):
    """Missing main effects also prevent a policy–type interaction."""
    kind, policy = row["bill_type"], row["policy"]
    known_kind = kind not in ("Unknown", "Other / unclear mechanism")
    if known_kind:
        yield ("type", kind)
    if arm in ("hierarchy", "specific") and policy != "Unknown":
        yield ("policy", policy)
        if known_kind:
            yield ("cell", policy, kind)
    if arm == "specific":
        for term in row["fine"]:
            yield ("detail", term)


def vocabulary(train, arm):
    count = Counter(level for row in train for level in memberships(row, arm))
    return sorted(level for level in count if level[0] != "detail" or count[level] >= 5)


def design(rows, names, center, scale, training):
    lookup = {k: i for i, k in enumerate(names)}
    check(len(lookup) == len(names) and not any(k.startswith("policy:") for k in names),
          "Invalid base design columns")
    matrix = np.zeros((len(rows), len(names)))
    seen = set()
    for i, row in enumerate(rows):
        for column, value in old.raw_covariates(row).items():
            if not column.startswith("policy:"):
                seen.add(column)
                if column in lookup:
                    matrix[i, lookup[column]] = value
    if training:
        check(set(lookup) == seen and np.allclose(center, matrix.mean(axis=0), rtol=1e-12, atol=1e-12)
              and np.allclose(scale, np.clip(matrix.std(axis=0), .1, None), rtol=1e-12, atol=1e-12),
              "Training vocabulary, centering or scaling")
    matrix -= np.asarray(center)
    matrix /= np.asarray(scale)
    check(np.isfinite(matrix).all(), "Nonfinite transformed data")
    return matrix


def offsets(rows, indexes, arm):
    row, col = [], []
    for i, item in enumerate(rows):
        for level in memberships(item, arm):
            if level in indexes:
                row.append(i)
                col.append(indexes[level])
    return np.array(row, dtype=int), np.array(col, dtype=int)


def check_arm(arm, fit, train, test, xa, xb):
    """Independently evaluate every penalized score equation on the original training data."""
    levels = vocabulary(train, arm)
    check([list(x) for x in levels] == fit["levels"], f"{arm} training-only levels")
    names = {g: i for i, g in enumerate(levels)}
    n, columns = xa.shape
    params = np.asarray(fit["coef"], dtype=np.float64)
    check(params.shape == (1+columns+len(levels),) and np.isfinite(params).all(), "Coefficient count")
    intercept, slopes, shift = params[0], params[1:1+columns], params[1+columns:]
    inv_variance = np.array([1.0 / SCALES[g[0]]**2 for g in levels])

    def scores(features, rows):
        subjects, categories = offsets(rows, names, arm)
        base = features @ slopes + intercept
        adjustment = np.bincount(subjects, weights=shift[categories], minlength=len(rows))
        return base + adjustment, subjects, categories

    logits, obs, group = scores(xa, train)
    check(np.bincount(group, minlength=len(levels)).tolist() == fit["support"],
          f"{arm} incorrect training support")
    check(type(fit["iterations"]) is int and 0 <= fit["iterations"] < 80, "Iteration count")
    target = np.asarray([old.binary(r["y"]) for r in train])
    check(set(target) == {0, 1}, "One training class")
    residuals = np.asarray([old.sigmoid(float(v)) for v in logits]) - target
    errors = np.bincount(group, weights=residuals[obs], minlength=len(levels))
    gradients = np.concatenate(([fsum(residuals)/n], xa.T @ residuals/n + .005*slopes,
                                (errors + shift * inv_variance)/n))
    norm = float(np.max(np.abs(gradients)))
    check(norm <= 1e-7, f"{arm} gradient outside tolerance")
    close(fit["gradient"], norm, arm+" maximum gradient")
    objective = (fsum(np.logaddexp(0., (1-2*target)*logits))/n +
                 .0025*fsum(slopes*slopes) + fsum(shift*shift*inv_variance)/(2*n))
    close(fit["objective"], objective, arm+" penalized objective")
    test_logits, _, _ = scores(xb, test)
    return [old.sigmoid(float(v)) for v in test_logits], norm, len(levels)


def align_design(frozen, model):
    selected = [i for i, name in enumerate(frozen["columns"]) if not name.startswith("policy:")]
    check(selected == frozen["arms"]["model"]["keep"], "Changed v1 comparator")
    for field in ("columns", "mean", "scale"):
        check([frozen[field][i] for i in selected] == model[field], f"Changed frozen {field}")
    check(set(model["arms"]) == set(ARMS) and model["sd"] == SCALES and model["penalty"] == .005,
          "Wrong arm or penalty settings")
    check(model["arms"]["current"] == dict(levels=[], coef=frozen["arms"]["model"]["coef"]),
          "Changed frozen comparator")


def evaluate_models(directory, stage, train, test, frozen, published):
    root = directory / "fit" / stage
    model = old.read_json(root / "model.json")
    align_design(frozen, model)
    check(model["stage"] == stage and model["version"] == "stage-hierarchy-v1" and
          model["train_n"] == len(train) == frozen["n"] and
          model["train_events"] == sum(r["y"] for r in train) == frozen["events"], "Model identity")
    xa, xb = [design(rows, model["columns"], model["mean"], model["scale"], flag)
              for rows, flag in ((train, True), (test, False))]
    weights = np.asarray(frozen["arms"]["model"]["coef"])
    check(len(weights) == 1+xa.shape[1] and np.isfinite(weights).all(), "Changed v1 coefficients")
    expected = {"current": [old.sigmoid(float(v)) for v in xb @ weights[1:] + weights[0]]}
    fit_stats = {}
    for arm in ARMS[1:]:
        p, grad, size = check_arm(arm, model["arms"][arm], train, test, xa, xb)
        expected[arm] = p
        fit_stats[arm] = dict(gradient=grad, levels=size)
    predictions = {}
    for saved in old.json_lines(root / "predictions.jsonl"):
        check(saved["id"] not in predictions and saved["stage"] == stage and
              set(saved["p"]) == set(ARMS) and "y" not in saved, "Prediction identity or scope")
        predictions[saved["id"]] = saved
    highest = 0.
    for i, row in enumerate(test):
        saved = predictions.pop(row["id"])
        check(all(saved[f] == row[f] for f in ("stage", "congress", "checkpoint", "family")),
              f"Prediction alignment {row['id']}")
        for arm, value in saved["p"].items():
            check(type(value) in (float, int) and 0 <= value <= 1, "Probability bounds")
            error = abs(expected[arm][i] - value)
            check(error <= 1e-12, f"Logit mismatch {stage} {row['id']} {arm}")
            highest = max(highest, error)
        if row["congress"] in YEARS:
            earlier = published.pop(row["id"])
            check(abs(float(earlier["model"]) - saved["p"]["current"]) <= 1e-12
                  and int(earlier["observed"]) == row["observed"]
                  and earlier["family"] == row["family"] and earlier["checkpoint"] == row["checkpoint"],
                  f"Old forecast replay mismatch {stage} {row['id']}")
        row["p"] = saved["p"]
    check(not predictions and not published, "Unexpected prediction coverage")
    return dict(training=len(train), testing=len(test), probabilities=len(test)*len(ARMS),
                maximum_probability_error=highest, arms=fit_stats)


def verify_export(path, stage, rows):
    observed = {r["id"]: r for r in rows}
    for r in old.table(path / "results" / (stage + ".tsv")):
        row = observed.pop(r["id"])
        for field in ("stage", "family", "congress", "checkpoint", "policy", "bill_type", "observed"):
            old.same(r[field], row[field], f"Exported {field}")
        old.same(r["unlisted"], int(row["unlisted"]), "List exposure")
        y = row["observed"]
        for arm in ARMS:
            p = row["p"][arm]
            check(float(r[arm]) == p, f"Exported probability {arm}")
            if arm != "type_only":
                close(float(r[arm + "_squared"]), (p-y)**2, "Squared loss")
                error = "correct" if (p >= .5) == bool(y) else "miss" if y else "false_alarm"
                old.same(r[arm + "_error"], error, f"{arm} threshold")
    check(not observed, "Incomplete case export")


def metric_set(group, rows):
    labels, ids = [r["observed"] for r in rows], [r["id"] for r in rows]
    n = len(labels)
    old.same(group["n"], n, "Case count")
    old.same(group["events"], sum(labels), "Event count")
    results = {}
    for arm in ARMS:
        if not n:
            check(group[arm] is None, "Empty group has metrics")
            continue
        values = [r["p"][arm] for r in rows]
        result = old.metrics(ids, labels, values)
        old.check_stats(group[arm], result, arm)
        results[arm] = result
    return results


def check_results(report, rows, years, train):
    stage = report["id"]
    check(report["train_n"] == len(train) and report["train_events"] == sum(r["y"] for r in train),
          f"Training sample {stage}")
    metrics = metric_set(report, rows)
    old.same(report["families"], len(set(r["family"] for r in rows)), "Family count")
    old.same(report["draws"], 10000 if rows else 0, "Bootstrap draws")
    vocabulary = {level for row in train for level in memberships(row, "hierarchy")}
    counts = Counter(level[0] + ("" if level in vocabulary else "_unseen")
                     for row in rows for level in memberships(row, "hierarchy"))
    check(dict(counts) == report["coverage"], "Mismatch in supported or unseen levels")
    minority = min(report["events"], len(rows) - report["events"])
    old.same(report["sparse"], minority < 10, "Sparse flag")
    old.same(report["single_class"], minority == 0, "Single class flag")
    check([r["congress"] for r in report["periods"]] == list(years), "Wrong Congress list")
    for item in report["periods"]:
        metric_set(item, [row for row in rows if row["congress"] == item["congress"]])
    if not rows:
        check(all(report[k] is None for k in ("skill", "specific_skill", "ci", "intervals"))
              and report["practical_screen"] is False and report["specific_screen"] is False,
              "Empty endpoint claims")
        return 0, 0.
    base = metrics["current"]
    for arm, key in (("hierarchy", "skill"), ("specific", "specific_skill")):
        if base["brier"] == 0:
            check(report[key] is None, "Undefined Brier skill")
        else:
            close(report[key], 1-metrics[arm]["brier"]/base["brier"], "Brier skill")
    values = [[(r["p"][arm]-r["observed"])**2 for arm in ARMS] for r in rows]
    intervals = score_intervals([r["family"] for r in rows], values)
    supplied = report["intervals"]
    check(set(supplied) == set(CONTRASTS) and report["ci"] == supplied["raw"], "Interval definitions")
    differences = []
    for name, interval in intervals.items():
        check(len(supplied[name]) == 2, "Missing interval bound")
        for a, b in zip(supplied[name], interval):
            close(a, b, f"{stage} {name} interval")
            differences.append(abs(a-b))
    for arm, contrast, key in (("hierarchy", "practical", "practical_screen"),
                               ("specific", "specific_practical", "specific_screen")):
        passed = (minority >= 10 and base["brier"] > 0 and metrics[arm]["brier"] <= .98*base["brier"]
                  and metrics[arm]["log_loss"] <= base["log_loss"] and intervals[contrast][1] < 0)
        old.same(report[key], passed, "Practical screen")
    return len(differences), max(differences)


def check_summary(summary, train, test):
    check(summary["version"] == "stage-hierarchy-v1" and summary["mode"] == "retrospective" and
          summary["release_eligible"] is False, "Wrong study or release claim")
    old.check_claims(summary)
    old.check_stats(summary, dict(fits=27, seed=20261219, current="stage-proxy-v1",
                                 independent_success=False, certified_labels=0,
                                 issued_forecasts=0, sd=SCALES), "Evidence scope")
    cohorts = summary["cohorts"]
    check(len(cohorts) == 3 and {c["id"] for c in cohorts} == set(COHORTS), "Cohort coverage")
    audit = {}
    for cohort in cohorts:
        name = cohort["id"]
        years = COHORTS[name]
        check(cohort["congresses"] == list(years), "Period definition")
        check(len(cohort["stages"]) == len(STAGES) and {r["id"] for r in cohort["stages"]} == set(STAGES),
              "Stage coverage")
        n = endpoints = nonempty = 0
        peak, bills = 0., set()
        for item in cohort["stages"]:
            stage = item["id"]
            cases = [r for r in test[stage] if r["congress"] in years and
                     (name != "unlisted" or r["unlisted"])]
            n += len(cases)
            bills.update(r["id"] for r in cases)
            count, error = check_results(item, cases, years, train[stage])
            endpoints += count
            nonempty += bool(cases)
            peak = max(error, peak)
        check(n == cohort["cases"] and len(bills) == cohort["bills"], "Cohort denominator")
        audit[name] = dict(cases=n, bills=len(bills), nonempty=nonempty, endpoints=endpoints,
                           maximum_interval_error=peak)
    return audit


def family_components(records):
    """Rebuild connected components including external bill nodes and both title fields."""
    graph, ids = defaultdict(set), set()
    for r in records:
        key = r["id"]
        check(key not in ids, "Duplicate family input")
        ids.add(key)
        linked = set(r["related"])
        linked.update("key:"+r[k] for k in ("family", "short_family") if r.get(k))
        graph[key].update(linked)
        for node in linked:
            graph[node].add(key)
    labels = {}
    for node in sorted(graph):
        if node in labels:
            continue
        queue = [node]
        while queue:
            current = queue.pop()
            if current in labels:
                continue
            labels[current] = node
            queue.extend(x for x in graph[current] if x not in labels)
    return {bid: labels[bid] for bid in ids}


def source_membership(v1, fresh, partition):
    names = [v1 / "source" / role / "families.jsonl" for role in ("train", "test")]
    names += [fresh / "families.jsonl"]
    check(tuple(old.file_hash(p) for p in names) == FAMILY_INPUTS, "Changed family graph inputs")
    components = family_components(row for path in names for row in old.json_lines(path))
    earlier = {f for k, f in components.items() if not k.endswith("-119")}
    candidate_ids = {k for k in components if k.endswith("-119")}
    check(len(components) == 74254 and len(candidate_ids) == 17628, "Changed inventory")
    prior = set((partition / "prior119.txt").read_text().splitlines())
    check(sha256(("\n".join(sorted(prior))+"\n").encode()).hexdigest() == PRIOR_IDS,
          "Changed list of previously published 119th bills")
    flagged = {components[b] for b in prior if b in candidate_ids}
    eligible = {k: (components[k], components[k] not in flagged)
                for k in candidate_ids if components[k] not in earlier}
    return eligible, components


def check_partitions(train, test):
    old_ids, old_families = set(), set()
    for stage in STAGES:
        check(stage in train and stage in test and train[stage] and test[stage], "Missing endpoint")
        for group in (train[stage], test[stage]):
            check(len({r["id"] for r in group}) == len(group), "Duplicate bill endpoint")
        check(len({r["family"] for r in train[stage]}) == len(train[stage]), "Repeated training family")
        old_ids.update(r["id"] for r in train[stage])
        old_families.update(r["family"] for r in train[stage])
    for stage in STAGES:
        for row in test[stage]:
            check(row["family"] not in old_families and row["id"] not in old_ids, "Train/test overlap")


def check_terms(terms):
    check(type(terms) is list and all(isinstance(t, str) and t.strip() for t in terms)
          and terms == sorted(set(terms)), "Invalid title-term list")
    return terms


def read_inputs(run, v1, fresh, atlas, published):
    part = run / "partition"
    previous = v1 / "partition"
    check(old.file_hash(previous / "hashes.json") == V1_PARTITION, "V1 split digest")
    pins = old.read_json(previous / "hashes.json")
    for name in ("train.jsonl", "test.jsonl", "truth.jsonl"):
        check(old.file_hash(previous / name) == pins[name], "Changed v1 " + name)
    check(old.file_hash(atlas) == ATLAS, "Changed classification")
    taxonomy = {r["id"]: (r["policy"], r["bill_type"]) for r in old.table(atlas)}
    check(len(taxonomy) == 56626, "Incomplete historical taxonomy")
    check(old.file_hash(published / "score-hashes.json") == V1_SCORE, "Changed old results")
    receipt = old.read_json(fresh / "manifest.json")
    for name in ("families.jsonl", "rows.jsonl"):
        check(old.file_hash(fresh / name) == receipt["hashes"][name], f"Changed 119 input {name}")
    fresh_ids, graph = source_membership(v1, fresh, part)
    details = {}
    for r in old.table(part / "fine.tsv"):
        check(r["id"] not in details, "Duplicate term assignment")
        details[r["id"]] = check_terms(json.loads(r["terms"]))
    by_role = {"train": defaultdict(list), "test": defaultdict(list)}
    sources, historical, study = {}, {}, {}
    for role, target in by_role.items():
        for item in old.json_lines(part / (role + ".jsonl")):
            k = old.key(item)
            wanted = {"stage", "id", "family", "checkpoint", "horizon", "congress", "policy", "fine",
                      "bill_type", "x", "y" if role == "train" else "unlisted"}
            check(set(item) == wanted and k not in sources and
                  item["congress"] in ((115, 116) if role == "train" else (117, 118, 119)), "Row shape")
            old.verify_row(item, graph_record(item), role)
            check(details[item["id"]] == check_terms(item["fine"]), f"Fine label mismatch {k}")
            if role == "test":
                check(type(item["unlisted"]) is bool and
                      (not item["unlisted"] or item["congress"] == 119), "List exposure")
            if item["congress"] == 119:
                check((item["family"], item["unlisted"]) == fresh_ids[item["id"]]
                      and item["horizon"] <= "2026-09-30", f"Fresh cohort gap {k}")
            else:
                check(taxonomy[item["id"]] == (item["policy"], item["bill_type"]), "Taxonomy join")
            sources[k] = item
            target[k[0]].append(item)
            if role == "test":
                study[k] = item
        for before in old.json_lines(previous / (role + ".jsonl")):
            key = old.key(before)
            now = sources.pop(key)
            before["policy"] = before["policy"] or "Unknown"
            check(all(now[field] == value for field, value in before.items()), f"Changed v1 input {key}")
    train, test = by_role["train"], by_role["test"]
    check_partitions(train, test)
    check(sum(map(len, train.values())) == 35279, "Unexpected training count")
    for r in old.json_lines(previous / "truth.jsonl"):
        key = old.key(r)
        check(key not in historical, "Duplicate v1 label")
        historical[key] = old.binary(r["y"])
    check(len(historical) == 76379, "Unexpected v1 test population")
    for r in old.json_lines(fresh / "rows.jsonl"):
        if r["id"] not in fresh_ids:
            continue
        key = old.key(r)
        now = sources.pop(key)
        for field in ("congress", "policy", "bill_type", "x", "checkpoint", "horizon"):
            check(r[field] == now[field], f"Changed fresh feature or date {key} {field}")
        historical[key] = old.binary(r["y"])
    check(not sources and historical.keys() == study.keys(), "Historical or fresh cases omitted")
    for r in old.json_lines(part / "truth.jsonl"):
        k = old.key(r)
        check(old.binary(r["y"]) == historical.pop(k), f"Changed label {k}")
        study[k]["observed"] = r["y"]
    check(not historical, "No label for retained row")
    learned = {graph[r["id"]] for sample in train.values() for r in sample}
    prior_test = {graph[r["id"]] for sample in test.values() for r in sample if r["congress"] in YEARS}
    return train, test, dict(extended_graph_old_split_bridges=len(learned & prior_test),
                             fresh_inventory_without_prior_families=len(fresh_ids))


def graph_record(item):
    """Adapt one row for the v1 timing and type checks. Family provenance is checked separately."""
    return {item["id"]: (item["congress"], item["family"])}


def replay(run, v1=Path("v1"), fresh=Path("source119"), atlas=Path("atlas/bills.tsv"),
           published=Path("published")):
    # The prior checker supplies only independent data readers, formulae and metrics.
    # No code from either model producer is imported.
    fit_manifest = published / "fit-hashes.json"
    check(old.file_hash(fit_manifest) == V1_FIT, "Frozen model manifest")
    frozen_pins = old.read_json(fit_manifest)
    stage_pins = old.read_json(published / "score-hashes.json")
    summary_file = run / "results/summary.json"
    summary = old.read_json(summary_file)
    train, test, split = read_inputs(run, v1, fresh, atlas, published)
    results = {}
    for stage in STAGES:
        old_path = published / "models" / (stage + ".json")
        old_scores = published / (stage + ".tsv")
        check(old.file_hash(old_path) == frozen_pins[stage + "/model.json"]
              and old.file_hash(old_scores) == stage_pins[old_scores.name], "Frozen evidence " + stage)
        frozen = old.read_json(old_path)
        published_cases = {r["id"]: r for r in old.table(old_scores)}
        results[stage] = evaluate_models(run, stage, train[stage], test[stage], frozen, published_cases)
        verify_export(run, stage, test[stage])
    cohorts = check_summary(summary, train, test)
    return dict(status="reconciled", independent_validation=False, release_eligible=False, reviewer_fits=0,
                comparator_replayed=76379, fitted_arms_checked=sum(len(r["arms"]) for r in results.values()),
                probabilities=sum(r["probabilities"] for r in results.values()),
                interval_endpoints=sum(c["endpoints"] for c in cohorts.values()),
                resamples=sum(c["nonempty"]*10000 for c in cohorts.values()),
                split=split, cohorts=cohorts, stages=results,
                reviewer_sha256=old.file_hash(Path(__file__)), helper_sha256=old.file_hash(Path(old.__file__)),
                summary_sha256=old.file_hash(summary_file),
                limitations="Replays supplied metadata, offsets, predictions and scores. "
                            "Does not certify source completeness, ancestry, term interpretation, "
                            "historical availability, novelty to designers or generalization.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    record = json.dumps(replay(args.run), sort_keys=True, indent=2, allow_nan=False)
    if args.report:
        with args.report.open("x", encoding="utf-8") as handle:
            handle.write(record + "\n")
    print(record)


if __name__ == "__main__":
    main()
