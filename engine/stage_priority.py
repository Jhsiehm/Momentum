"""Stage-specific historical priority experiment. No production store or issuance."""
import argparse
from collections import defaultdict
import csv
from datetime import date
from pathlib import Path

import numpy as np

from . import stage_backtest as v1
from . import stage_hierarchy as h

VERSION = "stage-priority-v1"
SEED, DRAWS = 20261220, 10_000
SHORT = {"short_intro": v1.STAGES["intro_next"], "short_committee": v1.STAGES["committee_next"]}
TARGETS = {**v1.STAGES, **SHORT}
COHORTS = {"fresh": "New 119th families", "returning": "Returning 119th families",
           "prior119": "Previous 119th evaluation", "historical": "Previous 117th and 118th evaluation",
           "late": "New late 119th families", "autumn": "Autumn 117th and 118th"}
CORE = ("priority", "schedule", "coalition", "notices")
GROUPS = {"current": (), "hierarchy": (), "recommended": CORE, "seasonal": CORE+("season",),
          "full": CORE+("season", "reciprocity"),
          **{"without_"+g: tuple(x for x in CORE if x != g) for g in CORE},
          "without_season": CORE+("reciprocity",)}
PAIRS = {**{g: ("without_"+g, "recommended", 1.) for g in CORE},
         "season": ("recommended", "seasonal", 1.), "reciprocity": ("seasonal", "full", 1.),
         "season_conditional": ("without_season", "full", 1.), "extras": ("recommended", "full", 1.),
         "recommended": ("hierarchy", "recommended", 1.), "full": ("hierarchy", "full", 1.),
         "vs_current": ("current", "full", 1.), "recommended_practical": ("hierarchy", "recommended", .98),
         "full_practical": ("hierarchy", "full", .98)}
KEYS = ("id", "stage", "congress", "family", "checkpoint", "cohort")
check = v1.require


def flat(row):
    return {g+":"+k: v for g, d in row["blocks"].items() for k, v in d.items()}


def load(path, training):
    grouped, seen = defaultdict(list), set()
    fields = {"id", "stage", "congress", "family", "checkpoint", "horizon", "x", "policy",
              "bill_type", "blocks", "y" if training else "cohort"}
    schema = None
    for r in v1.lines(path):
        tag, c, bid = r["stage"], r["congress"], r["id"]
        check(set(r) == fields and tag in TARGETS and (bid, tag) not in seen and bid.endswith("-"+str(c)),
              "Malformed case")
        seen.add((bid, tag))
        day, end = (date.fromisoformat(r[k]) for k in ("checkpoint", "horizon"))
        check((end-day).days == (14 if tag in SHORT else 90) and end < date(1789+2*c, 1, 3)
              and end <= date(2026, 12, 10), "Censored observation")
        if training:
            check(c in (115, 116) and type(r["y"]) is int and r["y"] in (0, 1), "Invalid training label")
        else:
            name = r["cohort"]
            check(name in COHORTS and (name in ("late", "autumn")) == (tag in SHORT)
                  and c in ((117, 118) if name in ("autumn", "historical") else (119,)), "Invalid test cohort")
        values = flat(r)
        if schema is None:
            schema = set(values)
        check(set(r["blocks"]) == set(GROUPS["full"]) and set(values) == schema
              and np.isfinite(list(values.values())).all(), "Invalid feature blocks")
        grouped[tag].append(r)
    check(set(grouped) == set(TARGETS), "Missing endpoint")
    return grouped, schema


def matrices(rows, held):
    a, b = list(map(flat, rows)), list(map(flat, held))
    columns = sorted(a[0])
    train, test = [np.asarray([[r[k] for k in columns] for r in data], dtype=float) for data in (a, b)]
    mean, scale = train.mean(axis=0), np.maximum(.1, train.std(axis=0))
    return columns, mean, scale, (train-mean)/scale, (test-mean)/scale


def logits(x, rows, arm):
    coef = np.asarray(arm["coef"])
    width = x.shape[1]+1
    check(len(coef) == width+len(arm["levels"]) and np.isfinite(coef).all(), "Invalid fit")
    lookup = h.group_index(rows, "hierarchy", arm["levels"])
    return coef[0] + x @ coef[1:width] + np.append(coef[width:], 0.)[lookup].sum(axis=1)


def estimate(tag, train, held, old):
    check(not any("y" in r for r in held), "Outcomes at prediction")
    families = {r["family"] for r in train}
    check(len(families) == len(train) and not families.intersection(r["family"] for r in held),
          "Family leak or repeated training family")
    y = np.array([r["y"] for r in train])
    check(set(y) == {0, 1}, "Missing training class")
    model = dict(stage=tag, version=VERSION, train_n=len(train), train_events=int(y.sum()),
                 penalty=v1.PENALTY, sd=h.SD, arms={})
    if tag in SHORT:
        keys, mean, scale, *_ = v1.design(train, held)
        for key, values in zip(("columns", "mean", "scale"), (keys, mean.tolist(), scale.tolist())):
            model[key] = [v for k, v in zip(keys, values) if not k.startswith("policy:")]
    else:
        check(old["stage"] == tag and old["train_n"] == len(y) and old["train_events"] == int(y.sum()),
              "Changed comparator")
        model.update({k: old[k] for k in ("columns", "mean", "scale")})
    a, b = h.fixed(train, model), h.fixed(held, model)
    keys, mean, scale, extra_train, extra_test = matrices(train, held)
    probabilities = {}
    for name, groups in GROUPS.items():
        idx = [i for i, k in enumerate(keys) if k.split(":")[0] in groups]
        x, z = np.column_stack((a, extra_train[:, idx])), np.column_stack((b, extra_test[:, idx]))
        if not groups and tag not in SHORT:
            arm = dict(old["arms"][name])
        else:
            print("Fit", tag, name, flush=True)
            arm = dict(v1.solve(x, y), levels=[], support=[]) if name == "current" else h.solve(x, train, "hierarchy")
        arm.update(extra_columns=[keys[i] for i in idx], extra_mean=mean[idx].tolist(),
                   extra_scale=scale[idx].tolist())
        model["arms"][name] = arm
        probabilities[name] = v1.sigmoid(logits(z, held, arm))
        check(np.isfinite(probabilities[name]).all(), "Prediction failed")
    return model, probabilities


def fit(part, baseline, out):
    train, schema = load(part/"train.jsonl", True)
    test, schema2 = load(part/"test.jsonl", False)
    check(schema == schema2, "Training and test schemas differ")
    out.mkdir()
    for tag in TARGETS:
        held = test[tag]
        old = h.read(baseline/(tag+".json")) if tag not in SHORT else None
        model, p = estimate(tag, train.pop(tag), held, old)
        dest = out/tag
        dest.mkdir()
        v1.write(dest/"model.json", model)
        with (dest/"predictions.jsonl").open("x") as f:
            for i, r in enumerate(held):
                item = {k: r[k] for k in KEYS}
                item["p"] = {k: float(p[k][i]) for k in p}
                f.write(v1.encode(item)+"\n")
    v1.freeze(out)


def compare(families, y, probabilities, draws=DRAWS):
    """Paired family draws, pooling all observations in each selected family."""
    keys, inverse = np.unique(families, return_inverse=True)
    ids, n = inverse.ravel(), len(keys)
    loss = {k: (v-y)**2 for k, v in probabilities.items()}
    diffs = [factor*loss[a]-loss[b] for a, b, factor in PAIRS.values()]
    totals = np.column_stack([np.bincount(ids)]+[np.bincount(ids, weights=v) for v in diffs])
    rng, sampled = np.random.default_rng(SEED), []
    for start in range(0, draws, 64):
        m = min(64, draws-start)
        idx = rng.integers(n, size=(m, n)) + np.arange(m)[:, None]*n
        aggregate = np.bincount(idx.ravel(), minlength=m*n).reshape(m, n) @ totals
        sampled.append(aggregate[:, 1:]/aggregate[:, :1])
    intervals = np.quantile(np.vstack(sampled), [.025, .975], axis=0, method="linear").T.tolist()
    enough = min(int(y.sum()), len(y)-int(y.sum())) >= 10
    return {k: dict(delta=float(diff.mean()), ci=ci, supported=enough and ci[0] > 0.)
            for k, diff, ci in zip(PAIRS, diffs, intervals)}


def summarize(rows, model, draws=DRAWS):
    tag = model["stage"]
    n, events = len(rows), sum(r["observed"] for r in rows)
    ids, families = [[r[k] for r in rows] for k in ("id", "family")]
    arms, contrasts = dict.fromkeys(GROUPS), dict.fromkeys(PAIRS)
    if n:
        y = np.array([r["observed"] for r in rows])
        p = {name: np.array([r[name] for r in rows]) for name in GROUPS}
        arms = {k: v1.metric(ids, y, v) for k, v in p.items()}
        contrasts = compare(families, y, p, draws)

    def screen(k):
        return bool(n and contrasts[k+"_practical"]["supported"] and arms["hierarchy"]["brier"] > 0.
                    and arms[k]["log_loss"] <= arms["hierarchy"]["log_loss"])

    return dict(id=tag, label=TARGETS[tag][0], target=TARGETS[tag][1], n=n, events=events,
                sparse=min(events, n-events) < 10, single_class=min(events, n-events) == 0,
                families=len(set(families)), train_n=model["train_n"], train_events=model["train_events"],
                arms=arms, contrasts=contrasts, recommended_screen=screen("recommended"), full_screen=screen("full"))


def export(row, item, observed):
    check(all(item[k] == row[k] for k in KEYS) and set(item["p"]) == set(GROUPS)
          and type(observed) is int and observed in (0, 1), "Prediction or truth mismatch")
    r = {k: row[k] for k in (*KEYS, "horizon", "policy", "bill_type")}
    r.update(observed=observed, **{k: item["p"][k] for k in GROUPS})
    for k in GROUPS:
        r[k+"_squared"] = (r[k]-observed)**2
        r[k+"_error"] = "correct" if (r[k] >= .5) == observed else "miss" if observed else "false_alarm"
    return r


def score(part, fitted, out):
    from .stage_priority_analysis import Diagnostics
    v1.validate(fitted)
    out.mkdir()
    test, _ = load(part/"test.jsonl", False)
    truth, bills, reports = {}, defaultdict(set), defaultdict(list)
    for r in v1.lines(part/"truth.jsonl"):
        k = r["stage"], r["id"]
        check(k not in truth, "Repeated outcome")
        truth[k] = r["y"]
    with Diagnostics(out) as diag:
        for tag in TARGETS:
            print("Score", tag, flush=True)
            model = h.read(fitted/tag/"model.json")
            check(model["stage"] == tag and model["version"] == VERSION, "Different model")
            held, grouped, sources = test.pop(tag), defaultdict(list), defaultdict(list)
            with (out/(tag+".tsv")).open("x") as f:
                for i, (r, item) in enumerate(zip(held, v1.lines(fitted/tag/"predictions.jsonl"), strict=True)):
                    report = export(r, item, truth.pop((tag, r["id"])))
                    name = r["cohort"]
                    grouped[name].append(report)
                    bills[name].add(r["id"])
                    sources[name].append(r)
                    if not i:
                        writer = csv.DictWriter(f, list(report), delimiter="\t", lineterminator="\n")
                        writer.writeheader()
                    writer.writerow(report)
            for name in COHORTS:
                if (name in ("late", "autumn")) == (tag in SHORT):
                    reports[name].append(summarize(grouped[name], model))
                    if grouped[name]:
                        diag.record(name, tag, sources[name], grouped[name], model)
    check(not truth and not test, "Unmatched outcomes")
    cohorts = [dict(id=k, label=label, days=14 if k in ("late", "autumn") else 90,
                    bills=len(bills[k]), cases=sum(v["n"] for v in reports[k]), stages=reports[k]) for k, label in COHORTS.items()]
    v1.write(out/"summary.json", dict(version=VERSION, release_eligible=False, mode="retrospective", fits=92,
                                     seed=SEED, draws=DRAWS, cohorts=cohorts))
    v1.freeze(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("fit", "score"))
    if parser.parse_args().phase == "fit":
        fit(Path("partition"), Path("baseline"), Path("output/fit"))
    else:
        score(Path("partition"), Path("fit"), Path("output/results"))
