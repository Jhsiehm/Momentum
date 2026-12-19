"""Replay a saved historical stage diagnostic without importing the fitter or fitting a model."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime, timedelta
from hashlib import sha256
import json
from math import exp, fsum, isclose, isfinite, log, log1p
from pathlib import Path
import re

import numpy as np


STAGES = ("intro", "committee", "floor", "first", "second", "resolve",
          "day30", "intro_next", "committee_next")
GROUPS = {"timing", "party", "control", "chair", "referrals",
          "sponsorship", "voting", "coalition", "activity"}
TRAIN = (115, 116)
TEST = (117, 118)


def require(ok, message):
    """All validation remains active in an optimized interpreter."""
    if not ok:
        raise ValueError(message)


def unique_object(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Repeated JSON key")
    return obj


def finite(value):
    number = float(value)
    require(isfinite(number), f"Nonfinite value {value!r}")
    return number


def read_json(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique_object,
                      parse_constant=finite, parse_float=finite)


def json_lines(path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line, object_pairs_hook=unique_object,
                             parse_constant=finite, parse_float=finite)
            require(type(row) is dict, f"Bad JSONL record in {path}")
            yield row


def table(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t", strict=True)
        keys = reader.fieldnames
        require(keys and all(keys) and len(keys) == len(set(keys)), f"Bad header in {path.name}")
        for row in reader:
            require(None not in row and None not in row.values(),
                    f"Malformed record at {path.name} line {reader.line_num}")
            yield row


def file_hash(path):
    hasher = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(2**20), b""):
            hasher.update(block)
    return hasher.hexdigest()


def same(actual, expected, field):
    if expected is None:
        ok = actual is None or actual == ""
    elif isinstance(expected, float):
        ok = (type(actual) in (float, int, str) and
              isclose(finite(actual), expected, rel_tol=1e-10, abs_tol=1e-12))
    elif type(expected) is int and isinstance(actual, str):
        ok = str(expected) == actual
    else:
        ok = type(expected) is type(actual) and actual == expected
    require(ok, f"{field}: got {actual!r}, expected {expected!r}")


def sigmoid(z):
    tail = exp(-abs(z))
    return (1.0 if z >= 0 else tail) / (1.0 + tail)


def key(row):
    require(row["stage"] in STAGES, "Unexpected stage")
    return row["stage"], row["id"]


def binary(y):
    require(type(y) is int and y in (0, 1), f"Invalid outcome {y!r}")
    return y


def inventory(directory):
    """Reserve future families even when their future bill has no eligible stage."""
    members, reserved = {}, set()
    for row in table(directory / "families.tsv"):
        bill, c, family = row["id"], int(row["congress"]), row["family"]
        require(bill not in members and family.strip() and c in TRAIN + TEST and
                re.fullmatch(r"(hr|s)[1-9][0-9]*-" + str(c), bill), f"Inventory identity {bill}")
        members[bill] = (c, family)
        if c in TEST:
            reserved.add(family)
    require(set(c for c, _ in members.values()) == set(TRAIN + TEST), "Missing Congress")
    require(Counter(c for c, _ in members.values()) ==
            {115: 11199, 116: 14148, 117: 15066, 118: 16213}, "Unexpected inventory sizes")
    return members, reserved


def selection(directory, members, reserved, banned):
    chosen, training, by_role = {}, defaultdict(list), Counter()
    for row in table(directory / "selection.tsv"):
        ident = key(row)
        stage, bill = ident
        c, family = members[bill]
        role = row["role"]
        require(ident not in chosen and (int(row["congress"]), row["family"]) == (c, family),
                f"Selection join {ident}")
        if c in TRAIN and family in reserved:
            require(role == "future_family", f"Evaluation family leaked {ident}")
        elif family in banned:
            require(role == "prior_exposure", f"Previously exposed family retained {ident}")
        elif c in TEST:
            require(role == "test", f"Missing evaluation row {ident}")
        else:
            require(role in ("train", "duplicate_train"), f"Wrong training role {ident}")
            training[stage, family].append((bill, role))
        chosen[ident] = role
        by_role[role] += 1
    for pair, rows in training.items():
        representative = min((bill for bill, _ in rows),
                             key=lambda bill: sha256(("stage-proxy-v1\n" + bill).encode()).digest())
        require([bill for bill, role in rows if role == "train"] == [representative],
                f"Training representative mismatch for {pair}")
    return chosen, by_role


def verify_row(row, members, role):
    ident = key(row)
    c, family = members[row["id"]]
    require(type(row["congress"]) is int and row["congress"] == c and row["family"] == family,
            f"Origin or family mismatch {ident}")
    require((c in TRAIN) == (role == "train"), f"Unexpected split {ident}")
    if role == "train":
        binary(row["y"])
    else:
        require("y" not in row, f"Evaluation outcome supplied to prediction {ident}")
    checkpoint = date.fromisoformat(row["checkpoint"])
    horizon = date.fromisoformat(row["horizon"])
    close = date(1789 + 2*c, 1, 3)
    require(date(close.year - 2, 1, 3) <= checkpoint < horizon < close and
            horizon == checkpoint + timedelta(days=90), f"Invalid time window {ident}")
    x = row["x"]
    require(x["chamber"] == ("House" if row["id"].startswith("hr") else "Senate"),
            f"Chamber mismatch {ident}")
    require(type(x["days_left"]) is int and x["days_left"] == (close - checkpoint).days,
            f"Time remaining mismatch {ident}")
    require(x["reported"] in (0, 1), f"Bad reported flag {ident}")
    require(not {"y", "outcome", "event", "target", "label", "id", "family"}.intersection(x),
            f"Outcome or ID field included in design inputs {ident}")


def partitions(out):
    directory = out / "partition"
    members, reserved = inventory(directory)
    earlier = (out / "prior-ids.txt").read_text().splitlines()
    require(earlier and sorted(set(earlier)) == earlier, "Invalid public exposure index")
    banned = {members[b][1] for b in earlier if b in members}
    require(banned, "No prior-exposure overlap")
    chosen, counts = selection(directory, members, reserved, banned)
    sets = {"train": defaultdict(list), "test": defaultdict(list)}
    for role in sets:
        pending = {k for k, value in chosen.items() if value == role}
        for row in json_lines(directory / (role + ".jsonl")):
            ident = key(row)
            require(ident in pending, f"Unexpected or duplicate {role} case {ident}")
            pending.remove(ident)
            verify_row(row, members, role)
            sets[role][row["stage"]].append(row)
        require(not pending, f"Missing {role} cases: {len(pending)}")
    truth = {}
    for item in json_lines(directory / "truth.jsonl"):
        ident = key(item)
        require(ident not in truth and chosen.get(ident) == "test", f"Truth join {ident}")
        truth[ident] = binary(item["y"])
    require(len(truth) == counts["test"], "Incomplete evaluation labels")
    source_review = reconcile_sources(out, members, chosen, sets, truth)
    return sets["train"], sets["test"], truth, dict(source=source_review,
        inventory=len(members), future_families=len(reserved), prior_families=len(banned),
        eligible=len(chosen), roles=counts)


def reconcile_sources(out, members, chosen, sets, truth):
    """Account for every stage disposition and join back to the derived source rows."""
    source_ids, links, selected = set(), defaultdict(set), {}
    statuses = Counter()
    stages = {s: 1 << i for i, s in enumerate(STAGES)}
    appearances = Counter()
    for role, years in (("train", TRAIN), ("test", TEST)):
        source = out / "source" / role
        manifest = read_json(source / "manifest.json")
        require(manifest["congresses"] == list(years) and manifest["release_eligible"] is False
                and manifest["fits"] == manifest["predictions"] == 0, "Unexpected source manifest")
        for name in ("families.jsonl", "dispositions.jsonl", "rows.jsonl"):
            require(file_hash(source / name) == manifest["hashes"][name], f"Source digest {name}")
        for record in json_lines(source / "families.jsonl"):
            bill = record["id"]
            require(bill not in source_ids and members[bill][0] in years, f"Duplicate source bill {bill}")
            source_ids.add(bill)
            for lookup in ["family", "short_family"]:
                if record[lookup]:
                    token = "key:" + record[lookup]
                    links[bill].add(token)
                    links[token].add(bill)
            for other in record["related"]:
                links[bill].add(other)
                links[other].add(bill)
        breakdown = defaultdict(Counter)
        for record in json_lines(source / "dispositions.jsonl"):
            ident = key(record)
            stage, bill = ident
            status = record["status"]
            require(members[bill][0] == record["congress"] and record["congress"] in years
                    and not appearances[bill] & stages[stage], f"Disposition key {ident}")
            appearances[bill] |= stages[stage]
            statuses[status] += 1
            kind = "hr" if bill.startswith("hr") else "s"
            breakdown[f"{record['congress']}/{kind}/{stage}"][status] += 1
            require((status == "eligible") == (ident in chosen), f"Wrong eligibility {ident}")
            if status == "eligible":
                selected[ident] = (record["checkpoint"], record["horizon"])
        require(breakdown == manifest["counts"], "Source disposition totals")
        retained = {key(r): r for group in sets[role].values() for r in group}
        for record in json_lines(source / "rows.jsonl"):
            ident = key(record)
            require(selected.pop(ident, None) == (record["checkpoint"], record["horizon"]),
                    f"Source disposition dates {ident}")
            if chosen[ident] != role:
                continue
            row = retained.pop(ident)
            y = row["y"] if role == "train" else truth[ident]
            require(binary(record["y"]) == y, f"Outcome join {ident}")
            for field in ("checkpoint", "horizon", "congress", "x", "policy"):
                require(record[field] == row[field], f"Source {field} mismatch {ident}")
        require(not selected and not retained, f"Incomplete derived rows {role}")
    require(source_ids == set(members) == set(appearances) and
            all(mask == (1 << len(STAGES))-1 for mask in appearances.values()),
            "Missing family or stage disposition")
    # Traverse the graph, including external bill IDs that can connect in-scope cases.
    scanned, labels = set(), set()
    for start in members:
        if start in scanned:
            continue
        component = members[start][1]
        require(component not in labels, f"Unlinked bills combined under {component}")
        labels.add(component)
        pending = [start]
        lowest = start
        while pending:
            vertex = pending.pop()
            if vertex in scanned:
                continue
            scanned.add(vertex)
            lowest = min(lowest, vertex)
            if vertex in members:
                require(members[vertex][1] == component, f"Related bill split {vertex}")
            pending.extend(v for v in links[vertex] if v not in scanned)
        require(component == lowest, f"Unexpected component key for {start}")
    return dict(dispositions=statuses, components=len(labels), derived_cases=len(chosen))


def reference(train, test):
    """Training-only Beta(1,1), then two partially pooled count estimates."""
    def cell(row):
        x = row["x"]
        return x["chamber"], x["reported"] if row["stage"] == "day30" else 0

    n, hits = Counter(), Counter()
    for row in train:
        for level in (cell(row), (*cell(row), row["x"]["days_left"] > 365)):
            n[level] += 1
            hits[level] += row["y"]
    base = (sum(row["y"] for row in train) + 1) / (len(train) + 2)
    estimates = []
    for row in test:
        parent = cell(row)
        child = (*parent, row["x"]["days_left"] > 365)
        rate = (hits[parent] + 5 * base) / (n[parent] + 5)
        estimates.append((hits[child] + 5 * rate) / (n[child] + 5))
    return {"rate": [base] * len(test), "baseline": estimates}


def raw_covariates(row):
    x = row["x"]
    n, votes = x["prior_bills"], x["prior_compared"]
    require(0 <= x["prior_passed"] <= n and 0 <= x["prior_aligned"] <= votes,
            "Invalid previous-Congress counts")
    active = {
        "core:long": x["days_left"] >= 366,
        "core:reported": int(row["stage"] == "day30") * x["reported"],
        "core:senate": x["chamber"] == "Senate",
        "timing:days": x["days_left"]/730,
        "timing:age": log1p(x["age_days"]),
        "timing:interval": log1p(x["previous_interval"] or 0),
        "timing:no_interval": x["previous_interval"] is None,
        "referrals:count": len(x["referrals"]),
        "referrals:unassigned": len(x["referrals"]) == 0,
        "sponsorship:rate": (1 + x["prior_passed"]) / (10 + n),
        "sponsorship:count": log1p(n),
        "sponsorship:none": not n,
        "voting:agreement": (9 + x["prior_aligned"]) / (10 + votes),
        "voting:count": log1p(votes),
        "voting:sparse": votes < 10,
        "coalition:cosponsors": log1p(x["cosponsors"]),
        "coalition:opposite": log1p(x["opposition"] or 0),
        "coalition:both": int(x["bipartisan"] == 1),
        "coalition:missing": x["bipartisan"] is None,
        "activity:actions": log1p(x["actions"]),
        "activity:days": log1p(x["action_days"]),
        "activity:recent": log1p(x["actions_30"]),
        "activity:recency": log1p(x["recency"] or 0),
        "activity:missing": x["recency"] is None,
        "activity:reported": 0 if row["stage"] == "day30" else x["reported"],
    }
    active.update({"activity:" + name: x[name] for name in ("committee", "calendar", "floor")})
    for field in ("month", "party", "chair", "alignment", "other_alignment", "control"):
        group = {"month": "timing", "party": "party", "chair": "chair"}.get(field, "control")
        active[f"{group}:{field}={x[field]}"] = 1
    active["policy:area=" + (row["policy"] or "Unknown")] = 1
    for panel in x["referrals"]:
        active[f"referrals:referral={panel}"] = 1
    return active


def design_check(model, train, test, train_x, test_x):
    names = model["columns"]
    index = {k: i for i, k in enumerate(names)}
    require(names == sorted(index) and model["groups"] == [k.partition(":")[0] for k in names],
            "Column group assignment")
    require(model["n"] == len(train) and model["events"] == sum(row["y"] for row in train),
            "Training denominator")
    for sample, matrix, training in ((train, train_x, True), (test, test_x, False)):
        features = np.zeros((len(sample), len(names)))
        found = set()
        for i, row in enumerate(sample):
            for k, v in raw_covariates(row).items():
                if training:
                    found.add(k)
                if k in index:
                    features[i, index[k]] = v
        if training:
            require(found == set(index), f"Training vocabulary mismatch {found ^ set(index)}")
            means = np.mean(features, axis=0)
            scales = np.clip(np.std(features, axis=0), .1, None)
            for tag, data in (("mean", means), ("scale", scales)):
                require(len(model[tag]) == len(names) and
                        np.allclose(model[tag], data, atol=1e-12, rtol=1e-12), f"Wrong {tag}")
        features -= means
        features /= scales
        require(features.shape == matrix.shape and
                np.allclose(features, matrix, atol=1e-11, rtol=1e-12), "Design value mismatch")


def fitted_probabilities(model, train_x, test_x, outcomes):
    """Check feature omissions, score equations and all saved-model probabilities."""
    groups, cols, arms = model["groups"], model["columns"], model["arms"]
    require(len(cols) == len(set(cols)) == len(groups) and all(cols), "Invalid feature names")
    require(len(train_x.shape) == len(test_x.shape) == 2 and
            train_x.shape == (len(outcomes), len(cols)) and test_x.shape[1] == len(cols),
            "Design shape mismatch")
    for x in (train_x, test_x):
        require(x.dtype == np.float64 and np.isfinite(x).all(), "Invalid design values")
    require(np.max(abs(np.mean(train_x, axis=0))) < 1e-9 and
            np.max(np.std(train_x, axis=0)) <= 1.000000001, "Training normalization")
    penalty = model["penalty"]
    require(penalty == .005 and set(outcomes) == {0, 1}, "Penalty or class failure")
    require(set(arms) == {"core", "model", "policy"} | {"without_" + g for g in GROUPS},
            "Wrong arm roster")
    keep = {}
    for name in arms:
        excluded = {"policy"}
        if name == "policy":
            excluded.clear()
        elif name == "core":
            excluded = set(groups) - {"core"}
        elif name != "model":
            require(name.startswith("without_") and name[8:] in set(groups), f"Bad arm {name}")
            excluded.add(name[8:])
        keep[name] = [j for j, group in enumerate(groups) if group not in excluded]
        require(keep[name] == arms[name]["keep"] and
                all(type(v) is int for v in arms[name]["keep"]), f"Column omission {name}")
    weights = np.zeros((len(cols), len(arms)), dtype=np.float64)
    intercepts = np.empty(len(arms), dtype=np.float64)
    for j, name in enumerate(arms):
        coef = arms[name]["coef"]
        require(len(coef) == len(keep[name]) + 1 and
                all(type(t) in (int, float) and isfinite(t) for t in coef), f"Coefficients {name}")
        intercepts[j] = coef[0]
        weights[keep[name], j] = coef[1:]
    # All fitted coefficients are read-only. Solve no optimization problem.
    z = train_x @ weights + intercepts
    objectives = (np.logaddexp(0, z) - z * np.asarray(outcomes)[:, None]).mean(axis=0)
    objectives += .5 * penalty * np.sum(weights**2, axis=0)
    residuals = np.exp(-np.logaddexp(0., -z)) - np.asarray(outcomes)[:, None]
    bias = np.mean(residuals, axis=0)
    slopes = (train_x.T @ residuals) / len(outcomes) + penalty * weights
    maximum = 0.
    for j, name in enumerate(arms):
        same(arms[name]["objective"], float(objectives[j]), name + " objective")
        require(0 <= arms[name]["iterations"] < 80, "Iteration count")
        g = max(abs(float(bias[j])), *(abs(float(slopes[i, j])) for i in keep[name]))
        maximum = max(g, maximum)
        require(g <= 1e-7 and isclose(g, arms[name]["gradient"], abs_tol=1e-12),
                f"First-order check {name} ({g})")
    z = test_x @ weights + intercepts
    require(np.isfinite(z).all(), "Nonfinite score")
    return {name: [sigmoid(float(v)) for v in z[:, i]] for i, name in enumerate(arms)}, maximum


def metrics(ids, outcomes, values):
    n = len(ids)
    require(n and n == len(values) == len(outcomes), "Unpaired metric input")
    require(all(0 <= p <= 1 for p in values), "Probability out of range")
    clipped = [max(1e-15, min(1.-1e-15, p)) for p in values]
    order = sorted(range(n), key=lambda i: (-values[i], ids[i]))[:20]
    hits, events, k = sum(outcomes[i] for i in order), sum(outcomes), len(order)
    at = values[order[-1]]
    positives, negatives = [], []
    confusion = Counter()
    calibration = [dict(bin=j, n=0, events=0, expected=0.) for j in range(10)]
    for p, y in zip(values, outcomes):
        (positives if y else negatives).append((p-y)**2)
        confusion[("tn", "fp", "fn", "tp")[2*y + int(p >= .5)]] += 1
        slot = calibration[min(int(10*p), 9)]
        slot["n"] += 1
        slot["events"] += y
        slot["expected"] += p
    return dict(brier=fsum(positives+negatives)/n,
                positive_brier=fsum(positives)/events if events else None,
                negative_brier=fsum(negatives)/(n-events) if events < n else None,
                log_loss=-fsum(log(p) if y else log1p(-p) for p, y in zip(clipped, outcomes))/n,
                expected=float(fsum(values)), top_hits=hits, top_n=k, top_ids=[ids[i] for i in order],
                precision=hits/k, recall=hits/events if events else None,
                lift=hits*n/(events*k) if events else None, cutoff_ties=values.count(at),
                cutoff_slots=k-sum(p > at for p in values), calibration=calibration,
                accuracy=(confusion["tp"] + confusion["tn"])/n,
                **{k: confusion[k] for k in ("tp", "fp", "tn", "fn")})


def check_stats(row, estimates, desc):
    for name, val in estimates.items():
        if name == "calibration":
            require(len(row[name]) == 10, "Calibration bin count")
            for item, expected in zip(row[name], val):
                check_stats(item, expected, f"{desc} bin {expected['bin']}")
        else:
            same(row[name], val, f"{desc} {name}")


def summary_check(summary, rows, truth, probs):
    periods = summary["periods"]
    require([int(s["congress"]) for s in periods] == list(TEST), "Wrong period list")
    losses, scores, counts = defaultdict(list), defaultdict(list), []
    require(summary["pooled"]["congress"] is None, "Wrong pooling label")
    for report in periods + [summary["pooled"]]:
        c = report["congress"]
        indices = [i for i, r in enumerate(rows) if c is None or r["congress"] == c]
        ids = [rows[i]["id"] for i in indices]
        y = [truth[key(rows[i])] for i in indices]
        same(report["n"], len(y), "Evaluation count")
        same(report["events"], sum(y), "Evaluation events")
        if c is not None:
            counts.append(min(sum(y), len(y)-sum(y)))
        require(set(report["arms"]) == set(probs), "Missing or extra period arms")
        for name, values in probs.items():
            m = metrics(ids, y, [values[i] for i in indices])
            check_stats(report["arms"][name], m, f"{name} in {c}")
            if name in {"baseline", "model"}:
                check_stats(report[name], m, f"Repeated {name} in {c}")
            if c is not None:
                losses[name].append(m["brier"])
                scores[name].append(m)
    require(set(summary["means"]) == set(scores), "Equal-period arm list")
    for name, pair in scores.items():
        for field in ("brier", "accuracy", "log_loss"):
            same(summary["means"][name][field], fsum(m[field] for m in pair)/2, name + " " + field)
    average = {name: fsum(v)/len(TEST) for name, v in losses.items()}
    same(summary["baseline_brier"], average["baseline"], "Equal-period baseline Brier")
    same(summary["model_brier"], average["model"], "Equal-period model Brier")
    same(summary["skill"], 1 - average["model"]/average["baseline"], "Equal-period skill")
    same(summary["policy_delta"], average["model"] - average["policy"], "Policy increment")
    practical = average["model"] - .98 * average["baseline"]
    same(summary["practical_delta"], practical, "Practical contrast")
    boot = summary["bootstrap"]
    require(boot["valid"] + boot["invalid"] == boot["draws"] == 10000 and boot["invalid"] >= 0
            and boot["seed"] == 20261218 and boot["families"] == len({r["family"] for r in rows}),
            "Bootstrap metadata")
    intervals = boot["intervals"]
    require(set(intervals) == GROUPS | {"raw", "policy", "practical"}
            and all(-1 <= lo <= hi <= 1 for lo, hi in intervals.values())
            and intervals["raw"] == summary["ci"], "Interval completeness and order")
    same(summary["sparse"], min(counts) < 10, "Sparse period flag")
    same(summary["single_class"], min(counts) == 0, "Single class flag")
    good = all(a["brier"] < b["brier"] and a["log_loss"] <= b["log_loss"]
               for a, b in zip(scores["model"], scores["baseline"]))
    same(summary["practical_screen"], min(counts) > 0 and good and practical <= 0 and
         boot["valid"] >= 9000 and intervals["practical"][1] < 0, "Practical screen")
    omitted = {name[8:] for name in probs if name.startswith("without_")}
    for item in summary["ablation"]:
        group = item["group"]
        require(group in omitted, f"Extra ablation {group}")
        require(item["ci"] == intervals[group], f"Interval reference {group}")
        omitted.remove(group)
        estimates = [a-b for a, b in zip(losses["without_" + group], losses["model"])]
        same(item["delta"], fsum(estimates) / len(TEST), group)
        require(len(item["periods"]) == len(TEST), "Ablation period count")
        for val, expected in zip(item["periods"], estimates):
            same(val, expected, f"Ablation {group}")
    require(not omitted, "Missing ablation group")
    return len(summary["ablation"])


def review_stage(out, summary, train, test, truth):
    directory = out / "fit" / summary["id"]
    meta = read_json(directory / "model.json")
    same(summary["train_n"], len(train), "Summary training count")
    same(summary["train_events"], sum(r["y"] for r in train), "Summary training events")
    with np.load(directory / "design.npz", allow_pickle=False) as arrays:
        require(sorted(arrays.files) == ["test", "train"], "Unexpected matrix keys")
        train_x, test_x = arrays["train"], arrays["test"]
    require(len(test_x) == len(test), "Test matrix count")
    design_check(meta, train, test, train_x, test_x)
    calculated, gradient = fitted_probabilities(meta, train_x, test_x, [r["y"] for r in train])
    calculated.update(reference(train, test))
    saved = {k: [] for k in calculated}
    lines = json_lines(directory / "predictions.jsonl")
    exported = table(out / "results" / (summary["id"] + ".tsv"))
    for i, row in enumerate(test):
        prediction = next(lines, None)
        flat = next(exported, None)
        require(flat is not None, f"Missing case export {key(row)}")
        require(prediction is not None and set(prediction["p"]) == set(calculated)
                and "y" not in prediction, f"Missing predictions or labels in fit {key(row)}")
        for field in ("id", "stage", "congress", "family", "checkpoint"):
            same(prediction[field], row[field], field)
            if field != "stage":
                same(flat[field], row[field], field)
        y = truth[key(row)]
        same(flat["observed"], y, "Exported label")
        expected = ("correct" if (prediction["p"]["model"] >= .5) == bool(y) else
                    "miss" if y else "false_alarm")
        same(flat["threshold_error"], expected, "Exported error")
        for name, p in prediction["p"].items():
            require(type(p) in (float, int) and 0 <= p <= 1 and abs(p - calculated[name][i]) <= 1e-12,
                    f"Prediction mismatch {key(row)} {name}")
            saved[name].append(p)
            require(finite(flat[name]) == p, f"Exported probability {name}")
            if name in ("baseline", "model"):
                same(flat[name + "_squared"], (p-y)**2, "Exported squared loss")
    require(next(lines, None) is None, "Extra prediction")
    require(next(exported, None) is None, "Extra exported case")
    # Rank saved values after recomputation to preserve stored floating-point ties.
    groups = summary_check(summary, test, truth, saved)
    return dict(stage=summary["id"], train=len(train), test=len(test),
                arms=len(calculated), probabilities=len(test)*len(calculated),
                ablations=groups, max_gradient=gradient)


def check_hashes(folder):
    captured = read_json(folder / "hashes.json")
    disk = {str(path.relative_to(folder)) for path in folder.rglob("*")
            if path.is_file() and path != folder / "hashes.json"}
    require(disk and set(captured) == disk, f"Digest inventory in {folder.name}")
    for name in sorted(disk):
        require(file_hash(folder / name) == captured[name], f"Changed file {name}")
    return file_hash(folder / "hashes.json")


def check_claims(record):
    """Reject contradictory certification or release flags anywhere in the summary."""
    if isinstance(record, dict):
        for name, value in record.items():
            if name in {"certified", "historically_certified", "historical_availability_certified",
                        "negative_labels_certified", "release_eligible", "independent_validation",
                        "prospective", "prospective_validation", "forecast_issued", "historical_eligibility"}:
                require(value is False, f"Invalid retrospective claim {name}")
            check_claims(value)
    if isinstance(record, list):
        for item in record:
            check_claims(item)


def bindings(out):
    registration = read_json(out / "registration.json")
    source = read_json(out / "source-start.json")
    started = read_json(out / "fit-start.json")
    locked = read_json(out / "forecast-lock.json")
    require(registration["development_only"] is True and registration["release_eligible"] is False
            and registration["externally_timestamped"] is False and registration["maximum_fits"] == 108
            and registration["version"] == "stage-proxy-v1" and registration["training"] == list(TRAIN)
            and registration["held_out"] == list(TEST), "Unexpected protocol claim")
    digest = file_hash(out / "registration.json")
    require(started["registration"] == locked["registration"] == digest, "Registration changed")
    require(source["prior"] == file_hash(out / "prior-ids.txt")
            and source["image"] == registration["image"], "Source registration mismatch")
    times = [datetime.fromisoformat(v) for v in
             (source["started_utc"], registration["utc"], started["utc"], locked["utc"])]
    require(all(t.utcoffset() is not None for t in times) and times == sorted(times),
            "Registration and prediction time order")
    files = [out / "prior-ids.txt", out / "source-start.json", *sorted((out / "source").glob("*/*")),
             *sorted((out / "partition").iterdir())]
    for saved, paths in [(registration["inputs"], files),
                         (locked["files"], [p for p in (out / "fit").rglob("*") if p.is_file()])]:
        require(len(saved) == len(paths), "Incomplete registration or lock")
        for p in paths:
            ending = "/" + str(p.relative_to(out))
            matches = [v for k, v in saved.items() if k.endswith(ending)]
            require(matches == [file_hash(p)], f"Sealed file mismatch {ending}")
    return dict(registration=digest, forecast_lock=file_hash(out / "forecast-lock.json"))


def review(out):
    summary_path = out / "results/summary.json"
    summary = read_json(summary_path)
    check_claims(summary)
    check_stats(summary, dict(mode="retrospective", version="stage-proxy-v1", fits=108,
                              training=list(TRAIN), evaluation=list(TEST), certified_labels=0,
                              independent_success=False, release_eligible=False, issued_forecasts=0),
                "Study scope")
    stages = summary["stages"]
    require(len(stages) == len(STAGES) and {s["id"] for s in stages} == set(STAGES),
            "Missing or repeated stage summary")
    digests = bindings(out)
    digests.update({name: check_hashes(out / name) for name in ("partition", "fit", "results")})
    train, test, truth, coverage = partitions(out)
    audit = []
    for stage in stages:
        tag = stage["id"]
        audit.append(review_stage(out, stage, train.pop(tag), test.pop(tag), truth))
    require(not train and not test and sum(s["test"] for s in audit) == len(truth),
            "Evaluation coverage mismatch")
    return dict(status="reconciled", input_manifests=digests, summary_sha256=file_hash(summary_path),
                reviewer_sha256=file_hash(Path(__file__)), prior_ids_sha256=file_hash(out / "prior-ids.txt"),
                partition=coverage, stages=audit,
                probabilities=sum(s["probabilities"] for s in audit),
                fitted_arms_checked=sum(s["arms"] - 2 for s in audit),
                equal_period_ablations=sum(s["ablations"] for s in audit),
                period_metrics=sum(len(TEST)*s["arms"] for s in audit),
                pooled_metrics=sum(s["arms"] for s in audit),
                model_fits_by_reviewer=0, release_eligible=False, independent_validation=False,
                limits="Replays supplied projections, family links, and prior-ID list. "
                       "No raw extraction audit, bootstrap replay, source certification or new forecasts.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    result = json.dumps(review(args.output), allow_nan=False, indent=2, sort_keys=True)
    if args.report:
        with args.report.open("x", encoding="utf-8") as stream:
            stream.write(result + "\n")
    print(result)


if __name__ == "__main__":
    main()
