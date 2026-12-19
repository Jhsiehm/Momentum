"""Retrospective stage-specific partial pooling. No live issuance or store access."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
import json
from pathlib import Path

import numpy as np

from . import stage_backtest as v1

VERSION = "stage-hierarchy-v1"
SD = {"policy": .50, "type": .75, "cell": .35, "detail": .35}
ARMS = ("current", "hierarchy", "type_only", "specific")
SEED = 20261219
DRAWS = 10000
COHORTS = {"fresh": ("New 119th families", [119]),
           "historical": ("Previous test, 117th and 118th", [117, 118]),
           "unlisted": ("119th outside previous case lists", [119])}
check = v1.require


def read(path):
    return json.loads(path.read_bytes())


def levels(row, arm):
    """Unseen or unassigned groups receive the population effect of zero."""
    check(arm in ARMS[1:], "Not a fitted hierarchical arm")
    policy, mechanism = row["policy"], row["bill_type"]
    use_policy = arm in ("hierarchy", "specific") and policy != "Unknown"
    use_type = mechanism not in ("Unknown", "Other / unclear mechanism")
    if use_policy:
        yield ("policy", policy)
    if use_type:
        yield ("type", mechanism)
    if use_policy and use_type:
        yield ("cell", policy, mechanism)
    if arm == "specific":
        for term in row["fine"]:
            yield ("detail", term)


def fixed(rows, model):
    """Use precisely the full model columns and training transforms, including order."""
    x = np.array([[values.get(k, 0.) for k in model["columns"]] for values in map(v1.features, rows)])
    return (x - model["mean"]) / model["scale"]


def structure(original):
    idx = original["arms"]["model"]["keep"]
    check(len(idx) == len(set(idx)) and all(original["groups"][i] != "policy" for i in idx),
          "Wrong baseline columns")
    return {k: [original[k][j] for j in idx] for k in ("columns", "mean", "scale")}


def group_index(rows, arm, vocabulary):
    """Pack one or more active offsets per row. -1 indexes a zero sentinel at scoring."""
    look = {tuple(key): i for i, key in enumerate(vocabulary)}
    active = [[look[k] for k in levels(r, arm) if k in look] for r in rows]
    keys = np.full((len(rows), max(map(len, active), default=0)), -1, dtype=int)
    for i, columns in enumerate(active):
        keys[i, :len(columns)] = columns
    return keys


def solve(x, rows, arm):
    """Joint MAP. Accumulate the sparse columns without an N by group-count array."""
    counts = Counter(k for r in rows for k in levels(r, arm))
    vocab = sorted(k for k in counts if k[0] != "detail" or counts[k] >= 5)
    groups = group_index(rows, arm, vocab)
    y = np.asarray([r["y"] for r in rows], dtype=float)
    n = len(rows)
    check(set(y) == {0., 1.} and len(x) == n and np.isfinite(x).all(), "Unusable fit")
    z = np.column_stack([np.ones(n), x])
    width = z.shape[1]
    penalty = np.asarray([0.] + [v1.PENALTY]*(width-1) + [1/(n * SD[k[0]]**2) for k in vocab])
    coef = np.zeros(len(penalty))
    active = [(np.flatnonzero(g >= 0), g[g >= 0] + width) for g in groups.T]

    def logits(w):
        eta = z @ w[:width]
        for row, col in active:
            eta[row] += w[col]
        return eta

    def objective(w):
        eta = logits(w)
        return float(np.mean(np.logaddexp(0., eta)-y*eta) + .5*np.dot(penalty*w, w))

    for iteration in range(80):
        p = v1.sigmoid(logits(coef))
        residual = (p-y)/n
        grad = penalty*coef
        grad[:width] += z.T @ residual
        for row, col in active:
            np.add.at(grad, col, residual[row])
        norm = float(np.max(np.abs(grad)))
        if norm <= 1e-7:
            return dict(levels=vocab, coef=coef.tolist(), iterations=iteration, gradient=norm,
                        objective=objective(coef), support=[counts[k] for k in vocab])
        weights = p*(1-p)/n
        h = np.diag(penalty)
        weighted = weights[:, None]*z
        h[:width, :width] += z.T @ weighted
        for row, col in active:
            np.add.at(h[:, :width], col, weighted[row])
            np.add.at(h, (col, col), weights[row])
        h[:width, width:] = h[width:, :width].T
        for i in range(groups.shape[1]):
            for j in range(i):
                both = (groups[:, i] >= 0) & (groups[:, j] >= 0)
                a, b = groups[both, i]+width, groups[both, j]+width
                np.add.at(h, (a, b), weights[both])
                np.add.at(h, (b, a), weights[both])
        step = np.linalg.solve(h, grad)
        before = objective(coef)
        for power in range(30):
            alpha = .5**power
            trial = coef-alpha*step
            if objective(trial) <= before-1e-4*alpha*np.dot(grad, step):
                coef = trial
                break
        else:
            raise ArithmeticError("Failed line search")
    raise ArithmeticError("Iteration limit")


def predict(rows, model):
    """Score unlabeled checkpoints, without reading outcomes or changing fitted weights."""
    check(all("y" not in row and row["stage"] == model["stage"] for row in rows),
          "Labeled or wrong-stage inputs")
    if not rows:
        return {name: np.array([], dtype=float) for name in ARMS}
    x = fixed(rows, model)
    result = {}
    for name in ARMS:
        arm = model["arms"][name]
        w = np.asarray(arm["coef"])
        size = x.shape[1]+1
        check(w.shape == (size+len(arm["levels"]),) and np.isfinite(w).all(), "Invalid coefficients")
        eta = w[0] + x @ w[1:size]
        if name != "current":
            lookup = group_index(rows, name, arm["levels"])
            eta += np.append(w[size:], 0.)[lookup].sum(axis=1)
        result[name] = v1.sigmoid(eta)
        check(np.isfinite(result[name]).all(), "Nonfinite prediction")
    return result


def validated(train, test):
    ids, fams = set(), set()
    seen = set()
    by_role = []
    for is_train, path in ((True, train), (False, test)):
        grouped = defaultdict(list)
        for r in v1.lines(path):
            bid, tag = r["id"], r["stage"]
            expected = {"congress", "id", "family", "policy", "bill_type", "stage", "checkpoint",
                        "horizon", "x", "fine", "y" if is_train else "unlisted"}
            check(set(r) == expected and tag in v1.STAGES and (tag, bid) not in seen, "Case schema")
            seen.add((tag, bid))
            c = r["congress"]
            check(c in ((115, 116) if is_train else (117, 118, 119)) and bid.endswith("-"+str(c)),
                  "Wrong Congress")
            check((date.fromisoformat(r["horizon"])-date.fromisoformat(r["checkpoint"])).days == 90
                  and (c != 119 or r["horizon"] <= "2026-09-30"), "Censored row")
            check(all(isinstance(r[k], str) and r[k] for k in ("family", "policy", "bill_type")), "Missing group")
            check(isinstance(r["fine"], list) and all(isinstance(t, str) and t.strip() for t in r["fine"])
                  and r["fine"] == sorted(set(r["fine"])), "Invalid detail terms")
            if is_train:
                check(type(r["y"]) is int and r["y"] in (0, 1), "Malformed target")
                ids.add(bid)
                fams.add(r["family"])
            else:
                check(bid not in ids and r["family"] not in fams and type(r["unlisted"]) is bool
                      and (not r["unlisted"] or c == 119), "Overlap or invalid flag")
            grouped[tag].append(r)
        check(set(grouped) == set(v1.STAGES), "Stage missing")
        by_role.append(grouped)
    return by_role


def fit(inputs, baseline, out):
    train, test = validated(inputs/"train.jsonl", inputs/"test.jsonl")
    out.mkdir(exist_ok=False)
    for tag in v1.STAGES:
        rows, held = train[tag], test[tag]
        old = read(baseline/(tag+".json"))
        check(len(rows) == old["n"] and len({r["family"] for r in rows}) == len(rows)
              and sum(r["y"] for r in rows) == old["events"], "Changed training population")
        model = dict(**structure(old), stage=tag, version=VERSION, train_n=len(rows), train_events=old["events"],
                     sd=SD, penalty=v1.PENALTY, arms={"current": dict(coef=old["arms"]["model"]["coef"], levels=[])})
        x = fixed(rows, model)
        for name in ARMS[1:]:
            print("Fit", tag, name, flush=True)
            model["arms"][name] = solve(x, rows, name)
        predictions = predict(held, model)
        d = out/tag
        d.mkdir()
        v1.write(d/"model.json", model)
        with (d/"predictions.jsonl").open("x") as stream:
            for i, r in enumerate(held):
                item = {k: r[k] for k in ("id", "stage", "family", "congress", "checkpoint")}
                item["p"] = {k: float(predictions[k][i]) for k in ARMS}
                stream.write(v1.encode(item)+"\n")
    v1.freeze(out)


def bootstrap(families, y, probabilities, draws=DRAWS):
    """Draw equal-probability families, then weight all of their bills together."""
    keys, ids = np.unique(families, return_inverse=True)
    count = len(keys)
    ids = ids.ravel()
    a, b, t, d = [(probabilities[k]-y)**2 for k in ARMS]
    contrasts = {"raw": b-a, "practical": b-.98*a, "type_vs_current": t-a, "policy_increment": b-t,
                 "specific_vs_current": d-a, "specific_vs_hierarchy": d-b, "specific_practical": d-.98*a}
    sums = np.column_stack([np.bincount(ids)] + [np.bincount(ids, weights=x) for x in contrasts.values()])
    rng = np.random.default_rng(SEED)
    batches = []
    for start in range(0, draws, 64):
        m = min(draws-start, 64)
        picked = rng.integers(count, size=(m, count))
        picked += np.arange(m)[:, None]*count
        weights = np.bincount(picked.ravel(), minlength=m*count).reshape(m, count)
        total = weights @ sums
        batches.append(total[:, 1:]/total[:, :1])
    samples = np.vstack(batches)
    check(len(samples) == draws and np.isfinite(samples).all(), "Invalid paired resamples")
    return dict(zip(contrasts, np.quantile(samples, [.025, .975], axis=0, method="linear").T.tolist()))


def stats(rows):
    ids = [r["id"] for r in rows]
    y = np.array([r["observed"] for r in rows], dtype=int)
    return dict(n=len(ids), events=int(y.sum()), **{
        k: v1.metric(ids, y, np.array([r[k] for r in rows])) if rows else None for k in ARMS})


def summarize(rows, model, congresses, draws=DRAWS):
    tag = model["stage"]
    full = stats(rows)
    n, e = len(rows), full["events"]
    families = [r["family"] for r in rows]
    intervals, skill, passed = None, None, False
    specific_skill, specific_screen = None, False
    if rows:
        intervals = bootstrap(families, np.array([r["observed"] for r in rows]),
                              {k: np.array([r[k] for r in rows]) for k in ARMS}, draws)
        ref, hier = full["current"], full["hierarchy"]
        skill = 1-hier["brier"]/ref["brier"] if ref["brier"] else None
        passed = (min(e, n-e) >= 10 and draws >= 9000 and hier["brier"] <= .98*ref["brier"]
                  and intervals["practical"][1] < 0 and hier["log_loss"] <= ref["log_loss"])
        fine = full["specific"]
        specific_skill = 1-fine["brier"]/ref["brier"] if ref["brier"] else None
        specific_screen = (min(e, n-e) >= 10 and draws >= 9000 and fine["brier"] <= .98*ref["brier"]
                           and intervals["specific_practical"][1] < 0 and fine["log_loss"] <= ref["log_loss"])
    index = {tuple(t) for t in model["arms"]["hierarchy"]["levels"]}
    coverage = Counter()
    for r in rows:
        for term in levels(r, "hierarchy"):
            coverage[term[0] if term in index else term[0]+"_unseen"] += 1
    return dict(id=tag, label=v1.STAGES[tag][0], target=v1.STAGES[tag][1], **full,
                train_n=model["train_n"], train_events=model["train_events"],
                families=len(set(families)), sparse=min(e, n-e)<10, single_class=min(e, n-e)==0,
                skill=skill, ci=intervals["raw"] if intervals else None, intervals=intervals,
                practical_screen=passed, specific_skill=specific_skill, specific_screen=specific_screen,
                coverage=dict(coverage), draws=draws if rows else 0,
                periods=[dict(congress=c, **stats([r for r in rows if r["congress"] == c])) for c in congresses])


def mistake(p, y):
    return ("miss" if y else "false_alarm") if (p >= .5) != y else "correct"


def score(partition, fit_dir, out):
    v1.validate(fit_dir)
    out.mkdir(exist_ok=False)
    held, truth = {}, {}
    for path, mapping in [(partition/"test.jsonl", held), (partition/"truth.jsonl", truth)]:
        for r in v1.lines(path):
            key = r["stage"], r["id"]
            check(key not in mapping, "Duplicate evaluation key")
            mapping[key] = r
    check(held.keys() == truth.keys() and held, "Misaligned evaluation")
    summaries = {k: [] for k in COHORTS}
    bills = defaultdict(set)
    for tag in v1.STAGES:
        model = read(fit_dir/tag/"model.json")
        cases = []
        for pred in v1.lines(fit_dir/tag/"predictions.jsonl"):
            key = tag, pred["id"]
            r, y = held.pop(key), truth.pop(key)["y"]
            check(type(y) is int and y in (0, 1) and all(r[k] == pred[k] for k in
                  ("stage", "id", "congress", "family", "checkpoint")) and set(pred["p"]) == set(ARMS),
                  "Bad prediction join")
            a, b, t, d = [pred["p"][k] for k in ARMS]
            cases.append(dict(id=r["id"], stage=tag, congress=r["congress"], family=r["family"],
                              checkpoint=r["checkpoint"], policy=r["policy"], bill_type=r["bill_type"],
                              unlisted=int(r["unlisted"]), observed=y, current=a, hierarchy=b, type_only=t, specific=d,
                              current_squared=(a-y)**2, hierarchy_squared=(b-y)**2, specific_squared=(d-y)**2,
                              current_error=mistake(a, y), hierarchy_error=mistake(b, y),
                              specific_error=mistake(d, y)))
        with (out/(tag+".tsv")).open("x", newline="") as stream:
            tab = csv.DictWriter(stream, fieldnames=list(cases[0]), delimiter="\t", lineterminator="\n")
            tab.writeheader()
            tab.writerows(cases)
        for cohort, (_, periods) in COHORTS.items():
            rows = [r for r in cases if r["congress"] in periods and (cohort != "unlisted" or r["unlisted"])]
            bills[cohort].update(r["id"] for r in rows)
            summaries[cohort].append(summarize(rows, model, periods))
        print("Scored", tag, len(cases), flush=True)
    check(not truth and not held, "Unmatched evaluations")
    cohorts = [dict(id=k, label=label, congresses=periods, bills=len(bills[k]),
                    cases=sum(r["n"] for r in summaries[k]), stages=summaries[k])
               for k, (label, periods) in COHORTS.items()]
    v1.write(out/"summary.json", dict(version=VERSION, mode="retrospective", release_eligible=False,
              independent_success=False, issued_forecasts=0, certified_labels=0, fits=3*len(v1.STAGES),
              current=v1.VERSION, seed=SEED, sd=SD, cohorts=cohorts))
    v1.freeze(out)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("phase", choices=("fit", "score"))
    phase = cli.parse_args().phase
    if phase == "fit":
        fit(Path("partition"), Path("baseline"), Path("output/fit"))
    else:
        score(Path("partition"), Path("fit"), Path("output/results"))
