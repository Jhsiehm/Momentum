"""Offline stage forecasts with complete meeting dates held together. No live store."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from pathlib import Path

import numpy as np

from . import stage_backtest as v1, stage_hierarchy as h, stage_priority as prior

VERSION, SEED, DRAWS = "stage-agenda-v1", 20261221, 10_000
FROZEN = {"current": "current", "core": "recommended", "prior_full": "full"}
AGENDA = ("meetings", "batches", "advance")
ARMS = {"agenda": AGENDA, **{"no_"+g: tuple(t for t in AGENDA if t != g) for g in AGENDA},
        "margins": AGENDA+("margin",), "elections": AGENDA+("election",),
        "combined": AGENDA+("margin", "election")}
NAMES = (*FROZEN, *ARMS)
PAIRS = {"agenda": ("core", "agenda"), "current": ("current", "agenda"),
         "prior_full": ("prior_full", "agenda"), **{g: ("no_"+g, "agenda") for g in AGENDA},
         "margin": ("agenda", "margins"), "election": ("agenda", "elections"),
         "conditional_margin": ("elections", "combined"), "conditional_election": ("margins", "combined"),
         "politics": ("agenda", "combined"), "practical": ("core", "agenda")}
KEYS = ("id", "stage", "cohort", "checkpoint", "congress", "family", "extended")
COHORTS = [str(n)+suffix for suffix in ("", "-short") for n in (119, 118, 117)]
check = v1.require


def load(path, train):
    out, seen, schema = defaultdict(list), set(), None
    for r in v1.lines(path):
        tag, c = r["stage"], r["congress"]
        check(set(r) == set(KEYS) | {"horizon", "policy", "bill_type", "blocks", "add", "x"} | ({"y"} if train else set())
              and tag in prior.TARGETS and r["id"].endswith("-"+str(c)) and (tag, r["id"]) not in seen, "Case schema")
        seen.add((tag, r["id"]))
        duration = 14 if tag in prior.SHORT else 90
        end = date.fromisoformat(r["horizon"])
        check((end-date.fromisoformat(r["checkpoint"])).days == duration and end < date(1789+2*c, 1, 3)
              and end <= date(2026, 12, 10), "Outside observation window")
        if train:
            check(c in (115, 116) and r["cohort"] == "train" and r["y"] in (0, 1), "Bad training row")
        else:
            check(c in (117, 118, 119) and r["cohort"] == str(c)+("-short" if duration == 14 else ""), "Cohort")
        shape = sorted((g, k) for g, data in r["add"].items() for k in data)
        if not schema:
            schema = shape
        check(set(r["add"]) == set(ARMS["combined"]) and schema == shape, "Column drift")
        out[tag].append(r)
    check(set(out) == set(prior.TARGETS), "Missing target")
    return out, schema


def matrix(rows, columns, field):
    idx = [k.split(":", 1) for k in columns]
    values = np.array([[r[field][g][k] for g, k in idx] for r in rows], dtype=float)
    check(np.isfinite(values).all(), "Nonfinite predictors")
    return values


def estimate(tag, train, test, old):
    check(old["version"] == prior.VERSION and old["stage"] == tag and old["train_n"] == len(train)
          and old["train_events"] == sum(r["y"] for r in train), "Wrong reference")
    check(not any("y" in r for r in test) and not {r["extended"] for r in train}.intersection(
        r["extended"] for r in test), "Exposed target")
    model = {k: old[k] for k in ("columns", "mean", "scale", "train_n", "train_events", "stage", "sd", "penalty")}
    model.update(version=VERSION, arms={})
    a, b = h.fixed(train, old), h.fixed(test, old)
    p = {}
    for name, key in FROZEN.items():
        arm = old["arms"][key]
        model["arms"][name] = arm
        features = (matrix(test, arm["extra_columns"], "blocks")-arm["extra_mean"])/arm["extra_scale"]
        p[name] = v1.sigmoid(prior.logits(np.column_stack((b, features)), test, arm))
    core = model["arms"]["core"]
    left, right = [np.column_stack((x, (matrix(rows, core["extra_columns"], "blocks")
                   -core["extra_mean"])/core["extra_scale"])) for x, rows in ((a, train), (b, test))]
    keys = sorted(g+":"+k for g, fields in train[0]["add"].items() for k in fields)
    raw = matrix(train, keys, "add")
    mean, scale, varying = raw.mean(axis=0), np.maximum(.1, raw.std(axis=0)), np.ptp(raw, axis=0) > 0
    model["constant"] = [k for i, k in enumerate(keys) if not varying[i]]
    u, v = (raw-mean)/scale, (matrix(test, keys, "add")-mean)/scale
    for name, groups in ARMS.items():
        idx = [i for i, k in enumerate(keys) if k.split(":")[0] in groups and varying[i]]
        x, z = np.column_stack((left, u[:, idx])), np.column_stack((right, v[:, idx]))
        print("Fit", tag, name, len(idx), flush=True)
        arm = h.solve(x, train, "hierarchy")
        arm.update(extra_columns=core["extra_columns"]+[keys[i] for i in idx],
                   extra_mean=core["extra_mean"]+mean[idx].tolist(),
                   extra_scale=core["extra_scale"]+scale[idx].tolist())
        model["arms"][name] = arm
        p[name] = v1.sigmoid(prior.logits(z, test, arm))
    check(all(np.isfinite(v).all() for v in p.values()), "Nonfinite prediction")
    return model, p


def fit(part, baseline, out):
    train, schema = load(part/"train.jsonl", True)
    test, valid = load(part/"test.jsonl", False)
    check(valid == schema and not {r["extended"] for rows in train.values() for r in rows}.intersection(
        r["extended"] for rows in test.values() for r in rows), "Feature mismatch or cross-target overlap")
    out.mkdir()
    for tag in prior.TARGETS:
        held = test.pop(tag)
        model, p = estimate(tag, train.pop(tag), held, h.read(baseline/(tag+".json")))
        folder = out/tag
        folder.mkdir()
        v1.write(folder/"model.json", model)
        with (folder/"predictions.jsonl").open("x") as f:
            for i, r in enumerate(held):
                item = {k: r[k] for k in KEYS}
                item["p"] = {k: float(p[k][i]) for k in NAMES}
                f.write(v1.encode(item)+"\n")
    v1.freeze(out)


def blocks(rows):
    """Union all actual and planned dates per bill, with no access from fit or prediction."""
    parents = {}

    def find(key):
        parents.setdefault(key, key)
        while key != parents[key]:
            parents[key] = parents[parents[key]]
            key = parents[key]
        return key

    groups = []
    for row in rows:
        days = ["d:"+d for d in row["dates"]] or ["c:"+row["checkpoint"]]
        for other in days[1:]:
            a, b = sorted([find(days[0]), find(other)])
            parents[b] = a
        groups.append(days[0])
    return [find(key) for key in groups]


def resample(labels, differences, draws):
    keys, idx = np.unique(labels, return_inverse=True)
    count = len(keys)
    idx = idx.ravel()
    sums = np.column_stack([np.bincount(idx)]+[np.bincount(idx, weights=d) for d in differences])
    samples, rng = [], np.random.default_rng(SEED)
    for start in range(0, draws, 64):
        m = min(64, draws-start)
        chosen = rng.integers(count, size=(m, count))+np.arange(m)[:, None]*count
        totals = np.bincount(chosen.ravel(), minlength=m*count).reshape(m, count) @ sums
        samples.append(totals[:, 1:]/totals[:, :1])
    return np.quantile(np.vstack(samples), [.025, .975], axis=0, method="linear").T.tolist()


def summarize(rows, model, draws=DRAWS):
    tag, n = model["stage"], len(rows)
    y = np.asarray([r["observed"] for r in rows])
    events = int(y.sum())
    ids, families, dates = [[r[k] for r in rows] for k in ("id", "extended", "date_block")]
    counts = Counter(dates)
    effective = n*n/sum(x*x for x in counts.values()) if n else 0.
    sparse = min(events, n-events) < 10
    arms, contrasts = dict.fromkeys(NAMES), dict.fromkeys(PAIRS)
    if n:
        p = {k: np.asarray([r[k] for r in rows]) for k in NAMES}
        arms = {k: v1.metric(ids, y, v) for k, v in p.items()}
        loss = {k: (v-y)**2 for k, v in p.items()}
        differences = [(.98 if k == "practical" else 1.)*loss[a]-loss[b] for k, (a, b) in PAIRS.items()]
        ci = resample(dates, differences, draws)
        ci2 = resample(families, differences, draws)
        for k, diff, d, f in zip(PAIRS, differences, ci, ci2):
            contrasts[k] = dict(delta=float(diff.mean()), date_ci=d, family_ci=f,
                                supported=not sparse and effective >= 20 and min(d[0], f[0]) > 1e-10)
    passed = bool(n and contrasts["practical"]["supported"] and arms["core"]["brier"] > 0.
                  and arms["agenda"]["log_loss"] <= arms["core"]["log_loss"])
    return dict(id=tag, label=prior.TARGETS[tag][0], target=prior.TARGETS[tag][1], n=n, events=events,
                families=len(set(families)), blocks=len(counts), effective_blocks=effective,
                largest_block=max(counts.values(), default=0), train_n=model["train_n"],
                train_events=model["train_events"], sparse=sparse, arms=arms, contrasts=contrasts,
                agenda_screen=passed)


def score(part, fitted, out):
    v1.validate(fitted)
    out.mkdir()
    truth, reports, bills = {}, defaultdict(list), defaultdict(set)
    for r in v1.lines(part/"truth.jsonl"):
        key = r["stage"], r["id"]
        check(key not in truth and type(r["y"]) is int and r["y"] in (0, 1), "Invalid outcome")
        truth[key] = r
    # Once locked, only case identity, descriptive metadata and truth are needed here.
    test = defaultdict(list)
    for r in v1.lines(part/"test.jsonl"):
        check("y" not in r, "Exposed outcome")
        test[r["stage"]].append({k: r[k] for k in (*KEYS, "policy", "bill_type", "horizon")})
    for tag in prior.TARGETS:
        print("Score", tag, flush=True)
        model = h.read(fitted/tag/"model.json")
        grouped = defaultdict(list)
        for index, (item, entry) in enumerate(zip(test.pop(tag), v1.lines(fitted/tag/"predictions.jsonl"), strict=True)):
            check(all(item[k] == entry[k] for k in KEYS) and set(entry["p"]) == set(NAMES), "Misaligned forecast")
            label = truth.pop((tag, item["id"]))
            row = dict(**item, prediction_index=index, observed=label["y"], dates=label["dates"], **{k: entry["p"][k] for k in NAMES})
            grouped[item["cohort"]].append(row)
            bills[item["cohort"]].add(item["id"])
        with (out/(tag+".tsv")).open("x") as f:
            fields = [*KEYS, "policy", "bill_type", "horizon", "observed", "date_block", "meeting_dates", "prediction_index", *NAMES]
            w = csv.DictWriter(f, fields, delimiter="\t", lineterminator="\n")
            w.writeheader()
            for name in COHORTS:
                if ("-short" in name) != (tag in prior.SHORT):
                    continue
                rows = grouped.pop(name, [])
                for r, key in zip(rows, blocks(rows)):
                    r.update(date_block=key, meeting_dates="|".join(r.pop("dates")) or "NA")
                    w.writerow(r)
                reports[name].append(summarize(rows, model))
        check(not grouped, "Unknown cohort")
    check(not test and not truth, "Unmatched outcomes")
    cohorts = [dict(id=k, label=k[:3]+"th Congress", days=14 if "-short" in k else 90,
                    cases=sum(r["n"] for r in reports[k]), bills=len(bills[k]), stages=reports[k]) for k in COHORTS]
    v1.write(out/"summary.json", dict(version=VERSION, release_eligible=False, mode="retrospective",
             fits=len(ARMS)*len(prior.TARGETS), seed=SEED, draws=DRAWS, cohorts=cohorts))
    v1.freeze(out)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("phase", choices=("fit", "score"))
    if cli.parse_args().phase == "fit":
        fit(Path("partition"), Path("baseline"), Path("output/fit"))
    else:
        score(Path("partition"), Path("fit"), Path("output/results"))
