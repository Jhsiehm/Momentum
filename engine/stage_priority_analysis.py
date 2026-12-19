"""Post-lock descriptive strata and fixed-fit diagnostics, with no model selection."""
from collections import defaultdict
from contextlib import ExitStack
import csv
from math import sqrt

import numpy as np

from . import stage_backtest as v1
from . import stage_hierarchy as h

EXPOSURES = ("rolling_mutual_share", "reverse_within_90")
CANDIDATES = ("current", "hierarchy", "recommended", "seasonal", "full")


def stratum(r):
    x = r["x"]
    band = sum(x["cosponsors"] >= n for n in (2, 5, 10, 25))
    return r["congress"], x["chamber"], x["party"], (int(r["checkpoint"][5:7])-1)//3, band, r["policy"]


def matched(rows, obs, exposure):
    """Weight controls to exposed counts in exact common-support cells only."""
    groups = defaultdict(lambda: [[], []])
    totals = [0, 0]
    stalls = [0, 0]
    for r, case in zip(rows, obs):
        if r["x"]["cosponsors"] < 1:
            continue
        exp = int(r["blocks"]["reciprocity"][exposure] > 0)
        stalled = 1-case["observed"]
        groups[stratum(r)][exp].append((r["family"], stalled))
        totals[exp] += 1
        stalls[exp] += stalled
    common = [(a, b) for a, b in groups.values() if a and b]
    n, m = sum(len(b) for a, b in common), sum(len(a) for a, b in common)
    result = dict(proxy=exposure, exposed=totals[1], exposed_stalls=stalls[1],
                  controls=totals[0], control_stalls=stalls[0], matched_exposed=n, matched_controls=m,
                  cells=len(common), matched_stalls=None, expected_stalls=None, difference=None,
                  families=None, se=None)
    if n:
        observed = expected = 0.
        influence = defaultdict(float)
        for a, b in common:
            base = sum(y for _, y in a)/len(a)
            active = sum(y for _, y in b)/len(b)
            observed += sum(y for _, y in b)
            expected += len(b)*base
            for key, y in a:
                influence[key] -= (y-base)*len(b)/len(a)
            for key, y in b:
                influence[key] += y-active
        count = len(influence)
        # Fixed-cell, fixed-overlap approximation. Singleton arms can understate uncertainty.
        se = sqrt(sum(u*u for u in influence.values())*count/(count-1))/n if count > 1 else None
        result.update(matched_stalls=int(observed), expected_stalls=expected,
                      difference=(observed-expected)/n, families=count, se=se)
    return result


def categories(r):
    x, b = r["x"], r["blocks"]
    yield "congress", r["congress"]
    for k in ("chamber", "party", "alignment", "control", "chair"):
        yield k, x[k]
    for k in ("policy", "bill_type"):
        yield k, r[k]
    yield "policy_type", r["policy"]+" / "+r["bill_type"]
    for prefix, month in (("introduction", x["month"]), ("checkpoint", r["checkpoint"][5:7])):
        yield prefix+"_month", month
        yield prefix+"_quarter", "Q"+str((int(month)-1)//3+1)
        yield prefix+"_season", ("winter", "spring", "summer", "autumn")[int(month) % 12 // 3]
    for g, k in (("season", "post_election"), ("season", "fiscal_month"), ("notices", "posted"),
                 ("priority", "sponsor_leader"), ("priority", "companion_present"),
                 ("schedule", "heard"), ("schedule", "recent_hearing"), ("schedule", "ordered_report"),
                 ("coalition", "recurring_backer_share"), ("coalition", "withdrawal_share")):
        yield k, int(b[g][k] > 0)
    yield "hearing_age", ("none observed" if not b["schedule"]["heard"] else
                          "0-14 days" if b["schedule"]["recent_hearing"] else "15+ days")
    for k in EXPOSURES:
        yield k, "no backers" if not x["cosponsors"] else int(b["reciprocity"][k] > 0)


def sensitivities(rows, obs, model):
    """Replace one standardized column by zero, retaining all other terms and weights."""
    arm = model["arms"]["full"]
    keys = arm["extra_columns"]
    raw = np.asarray([[r["blocks"][g][k] for g, k in (name.split(":") for name in keys)]
                      for r in rows], dtype=float)
    z = (raw-arm["extra_mean"])/arm["extra_scale"]
    base = h.fixed(rows, model)
    x = np.column_stack((base, z))
    coef = np.asarray(arm["coef"])
    width = x.shape[1]+1
    groups = h.group_index(rows, "hierarchy", arm["levels"])
    eta = coef[0] + x @ coef[1:width] + np.append(coef[width:], 0.)[groups].sum(axis=1)
    p = v1.sigmoid(eta)
    v1.require(np.allclose(p, [c["full"] for c in obs], atol=1e-12, rtol=0.), "Sensitivity replay drift")
    y = np.asarray([c["observed"] for c in obs])
    loss = (y-p)**2
    for i, key in enumerate(keys):
        slope = coef[1+base.shape[1]+i]
        q = v1.sigmoid(eta-z[:, i]*slope)
        yield dict(variable=key, n=len(y), events=int(y.sum()), nonzero=int(np.count_nonzero(raw[:, i])),
                   distinct=int(len(np.unique(raw[:, i]))), standardized_slope=float(slope),
                   brier_reduction=float(np.mean((y-q)**2-loss)), mean_absolute_shift=float(np.abs(p-q).mean()))


class Diagnostics(ExitStack):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.writers = {}

    def put(self, name, cohort, tag, values):
        row = dict(cohort=cohort, stage=tag, **values)
        if name not in self.writers:
            stream = self.enter_context((self.path/(name+".tsv")).open("x"))
            writer = csv.DictWriter(stream, list(row), delimiter="\t", lineterminator="\n")
            writer.writeheader()
            self.writers[name] = writer
        self.writers[name].writerow(row)

    def record(self, cohort, tag, rows, obs, model):
        for exposure in EXPOSURES:
            self.put("reciprocity", cohort, tag, matched(rows, obs, exposure))
        for stats in sensitivities(rows, obs, model):
            self.put("variables", cohort, tag, stats)
        groups = defaultdict(list)
        for r, item in zip(rows, obs):
            for k, v in categories(r):
                groups[k, str(v)].append(item)
        for (key, value), cells in sorted(groups.items()):
            n, events = len(cells), sum(c["observed"] for c in cells)
            values = dict(group=key, value=value, n=n, events=events, stalls=n-events,
                          families=len({c["family"] for c in cells}), sparse=int(min(events, n-events) < 10))
            for arm in CANDIDATES:
                values[arm+"_brier"] = sum(c[arm+"_squared"] for c in cells)/n
                values[arm+"_expected"] = sum(c[arm] for c in cells)
                values[arm+"_correct"] = sum(c[arm+"_error"] == "correct" for c in cells)
            self.put("strata", cohort, tag, values)
