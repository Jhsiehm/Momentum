"""Retrospective, isolated stage forecasts for expanded-agenda-v2. No store or live endpoints."""
from collections import Counter
import csv
from pathlib import Path

import numpy as np

from . import stage_agenda as agenda, stage_backtest as v1, stage_hierarchy as h, stage_priority as prior

VERSION, SEED, DRAWS = "expanded-agenda-v2", 20261222, 10_000
KEYS = ("id", "stage", "congress", "family", "checkpoint", "horizon", "policy", "bill_type")
EARLY = ("narrow", "coverage", "short_control", "history", "both", "broad_control")
STATIC = ("frozen", *EARLY)
ROLLING = ("rolling", "limited", "candidate")
PHASES = {"early": ("past", EARLY), "static": ("test", STATIC), "rolling": ("final", ROLLING)}
COHORTS = ("119_unscored", "119_repeat", "119", "118", "117", "114")
PAIRS = dict(coverage=("narrow", "coverage"), history=("narrow", "history"),
             expanded=("history", "both"), earlier=("coverage", "both"), joint=("narrow", "both"),
             short_margin=("coverage", "short_control"), broad_margin=("both", "broad_control"),
             broad=("short_control", "broad_control"), static=("frozen", "broad_control"),
             update=("both", "rolling"), updated_control=("broad_control", "candidate"),
             margin=("rolling", "candidate"), notices=("limited", "candidate"),
             total=("frozen", "candidate"), practical=("frozen", "candidate"))
check = v1.require


def allowed(key, name):
    group = key.split(":", 1)[0]
    if group == "prior":
        return False
    if group == "margin":
        # The pre-fit overlap check found no partial ties at any checkpoint.
        return key != "margin:senate_full_tie" and name in ("short_control", "broad_control", "limited", "candidate")
    if group in ("old", "expanded"):
        return group == ("old" if name in ("narrow", "history", "limited") else "expanded")
    return True


def matrix(rows, columns):
    lookup = {k: i for i, k in enumerate(columns)}
    check(len(lookup) == len(columns), "Duplicate column")
    x = np.zeros((len(rows), len(columns)))
    for i, r in enumerate(rows):
        for k, v in r["values"].items():
            if k in lookup:
                x[i, lookup[k]] = v
    check(np.isfinite(x).all(), "Nonfinite feature")
    return x


def estimate(rows, name):
    keys = sorted({k for r in rows for k in r["values"] if allowed(k, name)})
    raw = matrix(rows, keys)
    varying = np.ptp(raw, axis=0) > 0
    columns = [k for k, use in zip(keys, varying) if use]
    x = np.ascontiguousarray(raw[:, varying])
    del raw
    low, high = x.min(axis=0), x.max(axis=0)
    mean, scale = x.mean(axis=0), np.maximum(.1, x.std(axis=0))
    x -= mean
    x /= scale
    model = h.solve(x, rows, "hierarchy")
    return dict(model, columns=columns, mean=mean.tolist(), scale=scale.tolist(),
                low=low.tolist(), high=high.tolist(), train_n=len(rows), train_events=sum(r["y"] for r in rows))


def frozen(tag, old):
    check(old["version"] == agenda.VERSION and old["stage"] == tag, "Invalid comparator")
    trained = old["arms"]["agenda"]
    return dict(columns=["prior:"+k for k in old["columns"]+trained["extra_columns"]],
                mean=old["mean"]+trained["extra_mean"], scale=old["scale"]+trained["extra_scale"],
                coef=trained["coef"], levels=trained["levels"],
                train_n=old["train_n"], train_events=old["train_events"])


def transform(rows, model):
    x = matrix(rows, model["columns"])
    for i, k in enumerate(model["columns"]):
        if k.startswith("margin:"):
            np.clip(x[:, i], model["low"][i], model["high"][i], out=x[:, i])
    return (x-model["mean"])/model["scale"]


def fit_one(tag, phase, train, held, baseline):
    threshold = 112 if phase == "early" else 115
    train_keys = {r["family"] for r in train}
    check(len(train_keys) == len(train) and not train_keys.intersection(r["family"] for r in held),
          "Repeated or exposed family")
    check(max(r["congress"] for r in train) < min(r["congress"] for r in held), "Term overlap")
    for rows, training in ((train, True), (held, False)):
        schema = {*KEYS, "values"} | ({"y"} if training else set())
        check(all(set(r) == schema and r["stage"] == tag for r in rows), "Unexpected schema")
        check(len({r["id"] for r in rows}) == len(rows), "Duplicate ID")
    recent = [r for r in train if r["congress"] >= threshold]
    arms, predictions = {}, {}
    for name in PHASES[phase][1]:
        subset = recent if name in EARLY[:3] else train
        print(phase, tag, name, flush=True)
        arm = frozen(tag, h.read(baseline/(tag+".json"))) if name == "frozen" else estimate(subset, name)
        arms[name] = arm
        p = v1.sigmoid(prior.logits(transform(held, arm), held, arm))
        check(np.isfinite(p).all(), "Invalid forecast")
        predictions[name] = p
    return dict(version=VERSION, stage=tag, phase=phase, arms=arms), predictions


def fit(phase, out):
    for tag in prior.TARGETS:
        train, held = [list(v1.lines(Path(k)/(tag+".jsonl"))) for k in (phase, PHASES[phase][0])]
        model, probabilities = fit_one(tag, phase, train, held, Path("baseline"))
        folder = out/tag
        folder.mkdir()
        v1.write(folder/"model.json", model)
        with (folder/"predictions.jsonl").open("x") as f:
            for i, r in enumerate(held):
                p = {k: float(v[i]) for k, v in probabilities.items()}
                f.write(v1.encode(dict(id=r["id"], stage=tag, p=p))+"\n")
        del train, held
    v1.freeze(out)


def resample(labels, differences, draws):
    keys, idx = np.unique(labels, return_inverse=True)
    n = len(keys)
    idx = idx.ravel()
    totals = np.column_stack([np.bincount(idx)]+[np.bincount(idx, weights=d) for d in differences])
    samples, rng = [], np.random.default_rng(SEED)
    for start in range(0, draws, 64):
        size = min(64, draws-start)
        ids = rng.integers(n, size=(size, n))+np.arange(size)[:, None]*n
        batch = np.bincount(ids.ravel(), minlength=size*n).reshape(size, n) @ totals
        samples.append(batch[:, 1:]/batch[:, :1])
    return np.quantile(np.vstack(samples), [.025, .975], axis=0, method="linear").T.tolist()


def select(rows, cohort):
    term, _, subset = cohort.partition("_")
    return [r for r in rows if r["congress"] == int(term) and (not subset or r["seen"] == int(subset == "repeat"))]


def summarize(tag, cohort, rows, draws=DRAWS):
    names = EARLY if cohort == "114" else STATIC if cohort in ("118", "117") else STATIC+ROLLING
    pairs = {k: (a, b) for k, (a, b) in PAIRS.items() if a in names and b in names}
    families = [r["family"] for r in rows]
    dates = agenda.blocks(rows)
    for r, block in zip(rows, dates):
        if "_" not in cohort:
            r["date_block"] = block
        if cohort != "119":
            r["subset_block"] = block
    n, counts = len(rows), Counter(dates)
    effective = n*n/sum(c*c for c in counts.values()) if n else 0.
    y = np.asarray([r["observed"] for r in rows])
    events = int(y.sum())
    sparse = min(events, n-events) < 10
    arms, contrasts = dict.fromkeys(names), dict.fromkeys(pairs)
    if n:
        ids = [r["id"] for r in rows]
        probabilities = {k: np.asarray([r[k] for r in rows]) for k in names}
        arms = {k: v1.metric(ids, y, p) for k, p in probabilities.items()}
        loss = {k: (p-y)**2 for k, p in probabilities.items()}
        changes = [(.98 if k == "practical" else 1.)*loss[a]-loss[b] for k, (a, b) in pairs.items()]
        for k, diff, ci, alt in zip(pairs, changes, resample(dates, changes, draws),
                                    resample(families, changes, draws)):
            contrasts[k] = dict(delta=float(diff.mean()), date_ci=ci, family_ci=alt,
                                supported=not sparse and effective >= 20 and min(ci[0], alt[0]) > 1e-10)
    screen = bool(n and "practical" in pairs and contrasts["practical"]["supported"]
                  and arms["frozen"]["brier"] > 0 and arms["candidate"]["log_loss"] <= arms["frozen"]["log_loss"])
    return dict(id=tag, label=prior.TARGETS[tag][0], target=prior.TARGETS[tag][1],
                days=14 if tag in prior.SHORT else 90, n=n, events=events, families=len(set(families)),
                blocks=len(counts), effective_blocks=effective, largest_block=max(counts.values(), default=0),
                sparse=sparse, arms=arms, contrasts=contrasts, screen=screen)


def joined(root, tag):
    part = root/"partition"
    truth = {r["id"]: r for r in v1.lines(part/"truth"/(tag+".jsonl"))}
    combined = {}
    for phase in ("static", "early", "rolling"):
        split, names = PHASES[phase]
        test = v1.lines(part/split/(tag+".jsonl"))
        preds = v1.lines(root/phase/tag/"predictions.jsonl")
        for i, r in enumerate(test):
            item = next(preds)
            key = r["id"]
            check(item["id"] == key and item["stage"] == r["stage"] == tag and set(item["p"]) == set(names),
                  "Prediction mismatch")
            fields = {k: r[k] for k in KEYS}
            if phase == "rolling":
                row = combined[key]
                check(row["congress"] == 119 and all(row[k] == v for k, v in fields.items()), "Changed 119th")
                row.update(item["p"], rolling_index=i)
            else:
                t = truth.pop(key)
                check(t["stage"] == tag and t["y"] in (0, 1) and key not in combined, "Bad observation")
                combined[key] = dict(fields, **item["p"], observed=t["y"], dates=t["dates"], seen=t["seen"],
                                     static_index=i, rolling_index="NA", meeting_dates="|".join(t["dates"]) or "NA")
        check(next(preds, None) is None, "Surplus predictions")
    check(not truth, "Surplus truth")
    return list(combined.values())


def score(root, out):
    for phase in PHASES:
        v1.validate(root/phase)
    cohorts = {c: dict(id=c, cases=0, stages=[]) for c in COHORTS}
    ids = {c: set() for c in COHORTS}
    with (root/"families.tsv").open() as f:
        used = {r["family"] for r in csv.DictReader(f, delimiter="\t") if r["previously_scored"] == "1"}
    strict, clean = dict(id="119_strict", cases=0, stages=[]), set()
    for tag in prior.TARGETS:
        rows = joined(root, tag)
        fresh = [r.copy() for r in select(rows, "119_unscored") if r["family"] not in used]
        strict["cases"] += len(fresh)
        clean.update(r["id"] for r in fresh)
        strict["stages"].append(summarize(tag, strict["id"], fresh))
        for c, report in cohorts.items():
            sample = select(rows, c)
            ids[c].update(r["id"] for r in sample)
            report["cases"] += len(sample)
            report["stages"].append(summarize(tag, c, sample))
        fields = (*KEYS, "observed", "seen", "date_block", "subset_block", "meeting_dates",
                  "static_index", "rolling_index", *STATIC, *ROLLING)
        with (out/(tag+".tsv")).open("x") as f:
            w = csv.DictWriter(f, fields, restval="NA", delimiter="\t", lineterminator="\n")
            w.writeheader()
            for r in rows:
                r.pop("dates")
                w.writerow(r)
        print("Scored", tag, len(rows), flush=True)
    for c, report in cohorts.items():
        report["bills"] = len(ids[c])
    v1.write(out/"strict.json", dict(strict, bills=len(clean)))
    v1.write(out/"summary.json", dict(version=VERSION, release_eligible=False, mode="retrospective",
             seed=SEED, draws=DRAWS, fits=15*len(prior.TARGETS), cohorts=list(cohorts.values())))
    v1.freeze(out)


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["score"]:
        score(Path("run"), Path("out"))
    elif len(sys.argv) == 3 and sys.argv[1] == "fit" and sys.argv[2] in PHASES:
        fit(sys.argv[2], Path("out"))
    else:
        raise SystemExit("Use fit PHASE or score")
