"""Registered committee-recall-v1. Separate training, blind ranking, scoring and dated review."""
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from hashlib import sha256
from itertools import zip_longest
from math import fsum, log, sqrt
from pathlib import Path
import argparse
import csv
import json
import subprocess

from engine import committee_recall as estimator


VERSION = "committee-recall-v1"
IMAGE = "sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515"
ROOT = Path("data/committee-recall-20261219")
SOURCE, MODEL, PRED, SCORES, TRACE = (ROOT/d for d in ("source", "model", "predictions", "results", "trace"))
REG, START, LOCK, POST, END = (ROOT/(s+".json") for s in (
    "registration", "fit-start", "forecast-lock", "score-hashes", "trace-hashes"))
DOCS = Path("docs/operations/runs/2026-12-19-committee-recall")
PREV = DOCS.parent/"2026-12-19-expanded-agenda"
SCRIPT = Path("scripts/committee_recall.py")
ENGINE = Path("engine/committee_recall.py")
PLAN = Path("docs/research/COMMITTEE_RECALL_20261219.md")
CODE = [SCRIPT, ENGINE, PLAN, Path("Dockerfile.stage-backtest"), Path("scripts/review_committee_recall.py"),
        Path("tests/test_committee_recall.py"), Path("tests/test_review_committee_recall.py")]
PINS = {str(PREV/name): sig for name, sig in {
    "weekly-cases.tsv": "dea2091ae5c06419b98089ed0e108b74b4de540de204e6b6a09334f124a51de1",
    "weekly-train.tsv": "d68b56c7c91092dda2e5d17d945934dcc99ee6d4817d1d91a60d98da43d74656",
    "weekly-model.tsv": "2c737b00d2255aaa5c1cdcfe8958fdde644008cc1506cca95fa73d58144d9821",
    "weekly-stops.tsv": "dc6d8febf946841832008703c0ae28652b1e12c2d037b39db2a9cab5d88f4930",
    "weekly-registration.json": "952e249f271b21457c97b4f49cc52194fe026dca02c852c212842ca877ae0e40",
    "weekly-forecast-lock.json": "26714a11c54c79c95e92576f0d59a8fe9180cdf5761d6ae432a4a1c42c1eea08",
    "weekly-score-hashes.json": "46a3ad940c1247f88c8b05e49e0c61cc1f720c4e337bca3d10ced2200e36e4b9",
    "weekly-summary.json": "7322d22e5d030b31a1a42723661e0e826d4f7d6045490abb218c4077f6940061",
    "actions/events.tsv": "76a5c1a84df59fd7e0733036bae7d1b49a12c189f78b1584c8a8ecf95e520283",
    "house/notices.tsv": "eebfc16c8ea2e4cb40b788fa22fdbe17d52200b6b22e43f49f5d8c2d63d0267e",
    "senate/notices.tsv": "e123d0ad76195e3efa55478c0d5d566e30083c93ba1c4cad1aa86b71875bb0b4",
    "inputs/source-weekly.tsv": "bba4b40aa99ed466c116b54a87462088775680ac2615a616b1f7d26a3d2933fe",
    "inputs/source-families.tsv": "81b1db15b4918ceea8cc2b7188d54defb208258718f63745ec54ab464791c6ce",
}.items()}
TRAIN_FILES = [PREV/"weekly-model.tsv", PREV/"weekly-train.tsv"]
REVIEW_FILES = [PREV/name for name in ("weekly-stops.tsv", "actions/events.tsv", "inputs/source-weekly.tsv",
                                       "house/notices.tsv", "senate/notices.tsv")]
ARMS = estimator.ARMS
GROUPS = ("117", "118", "119", "119_unscored")
EXPECTED = {"117": 694710, "118": 749880, "119": 771205, "119_unscored": 416996}
PRIMARY = dict(group="119_unscored", rule="top20", metric="recall")
BUDGETS = {"top20": 20, "top5": 5, "top10": 10, "top50": 50}
THRESHOLDS = {"p50": .50, "p25": .25, "p10": .10}
RULES = (*BUDGETS, *THRESHOLDS)
EDGES = (0., .001, .003, .01, .03, .10, .25, .50, .75, .90, 1.)
WEIGHTS = (20, 20, 10, 10)
CELLS = ("origin", "prior", "age_band", "mask")
FEATURES = ("id", "family", "previously_scored", "sunday", "weeks", *CELLS, ARMS[0])
FORECASTS = (*FEATURES, ARMS[1])
TRUTH = ("id", "sunday", "weeks", "positive_offsets")
SLOTS = (("p50", "miss"), ("p50", "false_alarm"), ("top20", "miss"), ("top20", "false_alarm"),
         ("top20", "recovered"), ("top20", "lost"))


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(p):
    with Path(p).open("rb") as f:
        return sha256(f.read()).hexdigest()


def hashes(paths):
    return {str(p): digest(p) for p in sorted(paths)}


def verify(pins):
    for p, value in pins.items():
        check(digest(p) == value, "Changed file "+str(p))


def read(path):
    return json.loads(path.read_bytes())


def save(path, value):
    with path.open("x") as f:
        json.dump(value, f, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")


def table(path):
    with path.open(newline="") as f:
        yield from csv.DictReader(f, delimiter="\t", strict=True)


def writer(stream, header):
    w = csv.writer(stream, delimiter="\t", lineterminator="\n")
    w.writerow(header)
    return w


def day(text):
    return date.fromisoformat(text).toordinal()


def iso(ordinal):
    return date.fromordinal(ordinal).isoformat()


def key(row):
    return row["origin"], row["prior"], int(row["age_band"]), int(row["mask"])


def groups(r):
    term = r["id"][-3:]
    return ("119", "119_unscored") if term == "119" and r["previously_scored"] == "0" else (term,)


def offsets(text, n):
    if text == "NA":
        return set()
    values = list(map(int, text.split("|")))
    check(values == sorted(set(values)) and 0 <= values[0] <= values[-1] < n, "Bad positive offsets")
    return set(values)


def training():
    """One row per old exact cell. Preserve the original probability strings."""
    data, totals = {}, {}
    for r in table(TRAIN_FILES[1]):
        if r["arm"] == ARMS[0]:
            k = key(r)
            check(k not in totals, "Duplicate training cell")
            totals[k] = int(r["n"]), int(r["y"])
    for r in table(TRAIN_FILES[0]):
        if r["arm"] != ARMS[0]:
            continue
        k = key(r)
        n, y = int(r["n"]), int(r["y"])
        check(k not in data and (n, y) == totals.get(k, (0, 0)) and 0 <= y <= n, "Training cell mismatch")
        check(0 <= float(r["enhanced"]) <= 1, "Invalid archived probability")
        data[k] = (n, y, r["enhanced"])
    check(data.keys() == set(estimator.CELLS) and totals.keys() <= data.keys(), "Training grid mismatch")
    return data


def prepare(dest, expected=EXPECTED, total_runs=204898, train_size=2570147):
    """Verify and split historical rows. Do not compute scores or access future action fields."""
    base = training()
    check(sum(v[0] for v in base.values()) == train_size, "Wrong training universe")
    with (dest/"train.tsv").open("x") as f:
        out = writer(f, (*CELLS, "n", "y", ARMS[0]))
        for k, v in sorted(base.items()):
            out.writerow((*k, *v))
    roles = {r["id"]: r for r in table(PREV/"inputs/source-weekly.tsv")}
    training_families = {r["family"] for r in roles.values() if r["role"] == "train"}
    check(not any(r["family"] in training_families and r["role"] == "test" for r in roles.values()),
          "Family contamination")
    ends, counts = {}, Counter()
    runs = 0
    with (dest/"features.tsv").open("x") as xf, (dest/"labels.tsv").open("x") as yf:
        features, labels = writer(xf, FEATURES), writer(yf, TRUTH)
        for r in table(PREV/"weekly-cases.tsv"):
            bid, start, n = r["id"], day(r["sunday"]), int(r["weeks"])
            a = roles[bid]
            check(a["role"] == "test" and a["previously_scored"] == r["previously_scored"]
                  and r["family"] == a["family"] and r["origin"] == ("hr" if bid.startswith("hr") else "s"),
                  "Bill membership mismatch")
            check(n > 0 and start % 7 == 0 and ends.get(bid, start) == start, "Duplicate or invalid run")
            check(base[key(r)][2] == r[ARMS[0]], "Changed archived probabilities")
            ends[bid] = start + 7*n
            offsets(r["positive_offsets"], n)
            labels.writerow([r[k] for k in TRUTH])
            features.writerow([r[k] for k in FEATURES])
            runs += 1
            for group in groups(r):
                counts[group] += n
    check(runs == total_runs and counts == expected, "Missing weekly cases")
    save(dest/"coverage.json", dict(runs=runs, eligible_bills=len(ends), groups=counts, training_weeks=train_size))


def pooling(data):
    """Named weeks alone supply the prior. Prefixes index mask, origin, state and age."""
    nodes = defaultdict(lambda: [0, 0])
    for (origin, state, age, mask), (n, y, _) in data.items():
        if mask:
            path = (mask, origin, state, age)
            for i in range(5):
                node = nodes[path[:i]]
                node[0] += n
                node[1] += y
    total, events = nodes[()]
    center = (events+.5)/(total+1)
    for k, (n, y, old) in sorted(data.items()):
        origin, state, age, mask = k
        if not mask:
            yield (*k, n, y, old, old)
            continue
        path = (mask, origin, state, age)
        p = center
        for i, strength in enumerate(WEIGHTS, 1):
            count, positive = nodes[path[:i]]
            if count:
                p = (positive+strength*p)/(count+strength)
        yield (*k, n, y, old, str(p))


def fit(dest):
    data = {}
    for r in table(SOURCE/"train.tsv"):
        k = key(r)
        n, y = int(r["n"]), int(r["y"])
        check(k not in data and 0 <= y <= n, "Invalid training count")
        data[k] = n, y, r[ARMS[0]]
    check(data.keys() == set(estimator.CELLS), "Missing training cell")
    with (dest/"model.tsv").open("x") as f:
        writer(f, (*CELLS, "n", "y", *ARMS)).writerows(pooling(data))
    estimator.load_model(dest/"model.tsv")


def ranked(items, arm):
    """Order by descending probability, ascending bill ID. Return each boundary tie block."""
    ordered = sorted(((p[arm], bid) for bid, p in items), key=lambda x: (-x[0], x[1]))
    checks = []
    n = len(ordered)
    for k in BUDGETS.values():
        take = min(k, n)
        boundary = ordered[take-1][0]
        before = sum(p > boundary for p, _ in ordered[:take])
        block = sum(p == boundary for p, _ in ordered)
        checks.append((k, n, take, boundary, block, take-before, int(block > take-before)))
    return ordered[:max(BUDGETS.values())], checks


def predict(dest):
    model = estimator.load_model(MODEL/"model.tsv")
    schedules = {g: defaultdict(list) for g in GROUPS}
    with (dest/"forecasts.tsv").open("x") as f:
        out = writer(f, FORECASTS)
        for r in table(SOURCE/"features.tsv"):
            check(tuple(r) == FEATURES, "Undeclared field in prediction")
            p = model[key(r)]
            check(float(r[ARMS[0]]) == p[0], "Changed reference estimate")
            out.writerow((*[r[k] for k in FEATURES], r[ARMS[0]] if not int(r["mask"]) else str(p[1])))
            item = r["id"], p
            start = day(r["sunday"])
            for group in groups(r):
                for i in range(int(r["weeks"])):
                    schedules[group][start+7*i].append(item)
    with (dest/"rankings.tsv").open("x") as a, (dest/"cutoffs.tsv").open("x") as b:
        ranks = writer(a, ("group", "sunday", "arm", "rank", "id", "p"))
        cuts = writer(b, ("group", "sunday", "arm", "k", "n", "alerts", "boundary_p", "tie_pool",
                          "tie_selected", "tied"))
        for group, schedule in schedules.items():
            for d, items in sorted(schedule.items()):
                check(len({k for k, _ in items}) == len(items), "Duplicate Sunday bill")
                for j, arm in enumerate(ARMS):
                    selected, details = ranked(items, j)
                    for rank, (p, bid) in enumerate(selected, 1):
                        ranks.writerow((group, iso(d), arm, rank, bid, p))
                    for values in details:
                        cuts.writerow((group, iso(d), arm, *values))


def ratio(a, b):
    return a/b if b else None


def calibration(sample):
    """Input keys are (reference, pooled, event, notice mask), weighted by bill-weeks."""
    n = sum(sample.values())
    events = sum(count*y for (_, _, y, _), count in sample.items())
    obj = dict(n=n, events=events, prevalence=ratio(events, n), arms={})
    if not n:
        return obj
    for j, name in enumerate(ARMS):
        buckets = [[] for _ in range(len(EDGES)-1)]
        scores, logs = [], []
        for key_, count in sample.items():
            p, y = key_[j], key_[2]
            check(0 <= p <= 1, "Bad probability")
            i = min(len(buckets)-1, bisect_right(EDGES, p)-1)
            buckets[i].append((count, count*y, count*p))
            scores.append(count*(p-y)**2)
            bounded = max(1e-12, min(1-1e-12, p))
            logs.append(-count*log(bounded if y else 1-bounded))
        bins, errors = [], []
        for i, items in enumerate(buckets):
            size = sum(v[0] for v in items)
            actual = sum(v[1] for v in items)
            forecast = fsum(v[2] for v in items)
            errors.append(abs(forecast-actual))
            bins.append(dict(lo=EDGES[i], hi=EDGES[i+1], n=size, events=actual, mean_p=ratio(forecast, size),
                             rate=ratio(actual, size)))
        obj["arms"][name] = dict(mean_p=fsum(k[j]*v for k, v in sample.items())/n, brier=fsum(scores)/n,
                                 logloss=fsum(logs)/n, ece=fsum(errors)/n, bins=bins)
    return obj


# Within each cluster keep row count, event count, summed loss reduction, then (alerts, hits) per rule × arm.
POSITION = {(rule, j): 3+4*i+2*j for i, rule in enumerate(RULES) for j in range(2)}


def block():
    return [0, 0, 0.] + [0]*(4*len(RULES))


def statistics(totals, pos, weeks, tied_weeks):
    n, events = totals[:2]
    alerts, tp = totals[pos:pos+2]
    fp, fn = alerts-tp, events-tp
    return dict(alerts=alerts, tp=tp, fp=fp, fn=fn, tn=n-events-fp, precision=ratio(tp, alerts),
                recall=ratio(tp, events), accuracy=ratio(n-fp-fn, n), alert_rate=ratio(alerts, n),
                per_week=ratio(alerts, weeks), tied_weeks=tied_weeks)


def paired(totals, clusters, first, second=None):
    """Second ratio is subtracted. A single ratio allows a signed sum in its numerator."""
    pairs = [first] + ([second] if second else [])
    values = [ratio(totals[num], totals[den]) for num, den in pairs]
    if None in values:
        return dict(estimate=None, week_ci95=None, family_ci95=None)
    estimate = values[0] - (values[1] if second else 0.)
    obj = dict(estimate=estimate)
    for axis, blocks in clusters.items():
        g = len(blocks)
        ci = None
        if g > 1:
            squared = []
            for b in blocks.values():
                val = (b[first[0]]-values[0]*b[first[1]])/totals[first[1]]
                if second:
                    val -= (b[second[0]]-values[1]*b[second[1]])/totals[second[1]]
                squared.append(val*val)
            margin = 1.96*sqrt(g/(g-1)*fsum(squared))
            ci = [estimate-margin, estimate+margin]
        obj[axis+"_ci95"] = ci
    return obj


def changes(totals, clusters, a, b):
    return dict(recall=paired(totals, clusters, (a+1, 1), (b+1, 1)),
                precision=paired(totals, clusters, (a+1, a), (b+1, b)),
                alert_rate=paired(totals, clusters, (a, 0), (b, 0)))


class Results:
    def __init__(self, group):
        self.group = group
        self.blocks = {axis: defaultdict(block) for axis in ("family", "week")}
        self.sample, self.ties, self.expected = Counter(), Counter(), Counter()
        self.bests = {(rule, kind): dict(group=group, rule=rule, kind=kind, eligible=0, ties=0,
                                         status="empty") for rule, kind in SLOTS}

    def extreme(self, slot, bid, d, y, probs, ranks, mask):
        entry = self.bests[slot]
        entry["eligible"] += 1
        p = probs[0] if slot[1] == "recovered" else probs[1]
        loss = (p-y)**2
        if loss < entry.get("loss", -1):
            return
        tied = loss == entry.get("loss")
        entry["ties"] = entry["ties"]+1 if tied else 1
        if tied and (bid, d) >= (entry["id"], day(entry["sunday"])):
            return
        entry.update(status="selected", id=bid, sunday=iso(d), observed=y, expanded108=probs[0],
                     pooled=probs[1], mask=mask, loss=loss, rank_expanded108=ranks[0], rank_pooled=ranks[1])

    def add(self, family, bid, d, mask, y, probs, ranks):
        self.sample[probs[0], probs[1], y, mask] += 1
        one = self.blocks["family"][family]
        two = self.blocks["week"][d]
        diff = (probs[0]-y)**2-(probs[1]-y)**2
        for b in (one, two):
            b[0] += 1
            b[1] += y
            b[2] += diff
        if not (y or ranks[0] or ranks[1] or max(probs) >= .10):
            return
        for j, rank in enumerate(ranks):
            for rule, k in BUDGETS.items():
                if rank and rank <= k:
                    pos = POSITION[rule, j]
                    for b in (one, two):
                        b[pos] += 1
                        b[pos+1] += y
            for rule, threshold in THRESHOLDS.items():
                if probs[j] >= threshold:
                    pos = POSITION[rule, j]
                    for b in (one, two):
                        b[pos] += 1
                        b[pos+1] += y
        old, new = [bool(rank and rank <= 20) for rank in ranks]
        for rule, yes in (("top20", new), ("p50", probs[1] >= .5)):
            if bool(y) != yes:
                self.extreme((rule, "miss" if y else "false_alarm"), bid, d, y, probs, ranks, mask)
        if y and old != new:
            self.extreme(("top20", "recovered" if new else "lost"), bid, d, y, probs, ranks, mask)

    def report(self):
        totals = [sum(v) for v in zip(*self.blocks["week"].values())] or block()
        totals[2] = fsum(v*((a-y)**2-(b-y)**2) for (a, b, y, _), v in self.sample.items())
        obj = calibration(self.sample)
        check((obj["n"], obj["events"]) == tuple(totals[:2]), "Totals drift")
        weeks = len(self.blocks["week"])
        obj.update(weeks=weeks, families=len(self.blocks["family"]), rules={}, subsets={},
                   brier_gain=paired(totals, self.blocks, (2, 0)))
        for kind in ("named", "unnamed", *map(str, range(8))):
            sample = {k: v for k, v in self.sample.items() if kind in
                      (str(k[-1]), "named" if k[-1] else "unnamed")}
            obj["subsets"][kind] = calibration(sample)
        for rule in RULES:
            terms = obj["rules"][rule] = {}
            for j, arm in enumerate(ARMS):
                terms[arm] = statistics(totals, POSITION[rule, j], weeks, self.ties[rule, arm])
                if rule in BUDGETS:
                    check(terms[arm]["alerts"] == self.expected[rule, arm], "Lost ranked alert")
            terms["delta"] = changes(totals, self.blocks, POSITION[rule, 1], POSITION[rule, 0])
            if rule in ("p25", "p10"):
                terms["vs_p50"] = {arm: changes(totals, self.blocks, POSITION[rule, j], POSITION["p50", j])
                                   for j, arm in enumerate(ARMS)}
        return obj


def score(dest):
    reports = {name: Results(name) for name in GROUPS}
    rankings = defaultdict(lambda: [None, None])
    for r in table(PRED/"rankings.tsv"):
        k = r["group"], day(r["sunday"]), r["id"]
        j, rank = ARMS.index(r["arm"]), int(r["rank"])
        check(not rankings[k][j] and 1 <= rank <= 50, "Bad ranking")
        rankings[k][j] = rank
    for r in table(PRED/"cutoffs.tsv"):
        s = reports[r["group"]]
        k = "top"+r["k"], r["arm"]
        s.ties[k] += int(r["tied"])
        s.expected[k] += int(r["alerts"])
    with (dest/"cases.tsv").open("x") as f:
        out = writer(f, (*FORECASTS, "positive_offsets"))
        for r, outcome in zip_longest(table(PRED/"forecasts.tsv"), table(SOURCE/"labels.tsv")):
            check(r and outcome and all(r[k] == outcome[k] for k in TRUTH[:-1]), "Different label ordering")
            bid, start, n = r["id"], day(r["sunday"]), int(r["weeks"])
            check(n >= 1 and start % 7 == 0, "Invalid forecast run")
            p = tuple(float(r[arm]) for arm in ARMS)
            hits = offsets(outcome["positive_offsets"], n)
            mask = int(r["mask"])
            for group in groups(r):
                report = reports[group]
                for i in range(n):
                    d = start+7*i
                    pair = rankings.pop((group, d, bid), (None, None))
                    report.add(r["family"], bid, d, mask, int(i in hits), p, pair)
            out.writerow((*[r[k] for k in FORECASTS], outcome["positive_offsets"]))
    check(not rankings, "Unknown ranked observations")
    summary = {k: value.report() for k, value in reports.items()}
    old = read(PREV/"weekly-summary.json")
    for k, group in summary.items():
        original = old[k]["all"]
        check(all(original[name] == group[name] for name in ("n", "events")), "Population changed")
        a = group["arms"][ARMS[0]]
        b = original["arms"][ARMS[0]]
        check(all(abs(a[name]-b[name]) < 1e-10 for name in ("mean_p", "brier", "logloss")), "Baseline drift")
        confusion = group["rules"]["p50"][ARMS[0]]
        check((confusion["fp"], confusion["fn"]) == (b["false_alarms"], b["misses"]), "Baseline errors changed")
    save(dest/"summary.json", dict(version=VERSION, primary=PRIMARY, groups=summary))
    save(dest/"selected.json", [v.bests[k] for v in reports.values() for k in SLOTS])


def trace(dest):
    records = read(SCORES/"selected.json")
    ids = {r["id"] for r in records if r["status"] == "selected"}
    intro = {v["id"]: day(v["intro"]) for v in table(PREV/"inputs/source-weekly.tsv") if v["id"] in ids}
    stop = {v["id"]: day(v["stop"]) for v in table(PREV/"weekly-stops.tsv") if v["id"] in ids}
    work, notices = defaultdict(list), defaultdict(list)
    for r in table(PREV/"actions/events.tsv"):
        if r["id"] in ids:
            work[r["id"]].append((day(r["day"]), r["kind"], r["panel"]))
    for chamber in ("house", "senate"):
        for r in table(PREV/chamber/"notices.tsv"):
            if r["id"] in ids:
                notices[r["id"]].append((day(r["meeting"]), day(r["available"]), r["kind"], chamber, r["event"]))
    bits = {"hearing": 1, "markup": 2, "other": 4}
    fields = ("group", "rule", "kind", "eligible", "ties", "status", "id", "sunday", "observed", *ARMS,
              "rank_expanded108", "rank_pooled", "loss", "mask", "horizon_end", "stop", "actions",
              "notices", "date_check", "url")
    with (dest/"errors.tsv").open("x") as f:
        out = writer(f, fields)
        for item in records:
            if item["status"] == "selected":
                bid, start = item["id"], day(item["sunday"])
                horizon, end = start+7, stop.get(bid)
                obs = mask = 0
                events, cites = [], []
                for d, kind, panel in sorted(work[bid]):
                    if start < d <= horizon:
                        eligible = kind != "referral" and (end is None or d <= end)
                        obs |= int(eligible)
                        events.append(f"{iso(d)}/{panel}/{kind}/"+("counted" if eligible else "excluded"))
                for m, a, kind, chamber, event in sorted(notices[bid]):
                    if start < m <= horizon:
                        active = intro[bid] <= a < start
                        if active:
                            mask |= bits[kind]
                        cites.append(f"{chamber}/{event}/{iso(a)}/{iso(m)}/{kind}/"+("used" if active else "excluded"))
                ok = (obs == item["observed"] and mask == item["mask"] and intro[bid] <= start and
                      (end is None or start < end))
                leg, congress = bid.split("-")
                typ, number = ("house-bill", leg[2:]) if leg.startswith("hr") else ("senate-bill", leg[1:])
                item.update(horizon_end=iso(horizon), stop=iso(end) if end else "NA",
                            actions="|".join(events) or "NA", notices="|".join(cites) or "NA",
                            date_check="pass" if ok else "mismatch",
                            url=f"https://www.congress.gov/bill/{congress}th-congress/{typ}/{number}/all-actions")
            out.writerow(["NA" if item.get(field) is None else item[field] for field in fields])


def stamp():
    return datetime.now(timezone.utc).isoformat()


def sandbox(phase, inputs, dest):
    args = ["docker", "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges"]
    for p in sorted({SCRIPT, ENGINE, *map(Path, inputs)}):
        args += ["--mount", f"type=bind,source={p.resolve(strict=True)},target=/study/{p},readonly"]
    dest.mkdir(parents=True, exist_ok=False)
    args += ["--mount", f"type=bind,source={dest.resolve()},target=/study/out",
             IMAGE, "-O", "-m", "scripts.committee_recall", "_"+phase]
    with (ROOT/(phase+".log")).open("x") as f:
        print(stamp(), args, file=f, flush=True)
        process = subprocess.run(args, stdout=f, stderr=subprocess.STDOUT)
        print(stamp(), process.returncode, file=f)
        process.check_returncode()


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def publish(path):
    DOCS.mkdir(exist_ok=True, parents=True)
    public = DOCS/path.name
    if not public.exists():
        with public.open("xb") as out:
            out.write(path.read_bytes())
    check(digest(path) == digest(public), "Published evidence differs "+path.name)


def guard(reg_hash):
    r = read(REG)
    check(r["version"] == VERSION and r["release_eligible"] is False and r["image"] == IMAGE
          and r["inputs"] == PINS and r["primary"] == PRIMARY, "Registration mismatch")
    check(reg_hash == digest(REG) == digest(DOCS/REG.name), "Registration hash changed")
    check(set(r["code"]) == set(map(str, CODE)), "Changed implementation inventory")
    for section in ("inputs", "prepared", "code"):
        verify(r[section])
    head = git("rev-parse", "HEAD")
    check(head == git("rev-parse", "@{upstream}"), "Unpushed registration")
    for name, value in {**r["code"], str(DOCS/REG.name): reg_hash}.items():
        check(sha256(subprocess.check_output(["git", "show", head+":"+name])).hexdigest() == value,
              "Unexpected committed bytes "+name)
    return dict(registration=reg_hash, pushed=head)


def launch(phase, reg_hash):
    if phase == "prepare":
        check(not REG.exists() and not (DOCS/REG.name).exists(), "Registration exists")
        verify(PINS)
        code = hashes(CODE)
        sandbox("prepare", [*TRAIN_FILES, PREV/"weekly-cases.tsv", PREV/"inputs/source-weekly.tsv"], SOURCE)
        verify(code)
        verify(PINS)
        save(REG, dict(version=VERSION, parent=git("rev-parse", "HEAD"), utc=stamp(), image=IMAGE, code=code,
                       inputs=PINS, prepared=hashes(SOURCE.iterdir()), primary=PRIMARY, arms=ARMS, groups=GROUPS,
                       training=list(range(108, 117)), weeks=EXPECTED, budgets=BUDGETS, thresholds=THRESHOLDS,
                       prior_weights=WEIGHTS, bin_edges=EDGES, errors=SLOTS, max_new_fits=1,
                       historical_labels_previously_exposed=True, externally_timestamped=False,
                       prospective=False, release_eligible=False))
        publish(REG)
        print(REG, digest(REG))
        return
    binding = guard(reg_hash)
    if phase == "fit":
        save(START, dict(utc=stamp(), **binding))
        sandbox("fit", [SOURCE/"train.tsv"], MODEL)
        fitted = hashes([MODEL/"model.tsv"])
        sandbox("predict", [MODEL/"model.tsv", SOURCE/"features.tsv"], PRED)
        verify(fitted)
        check(guard(reg_hash) == binding, "Changed fit inputs")
        save(LOCK, dict(utc=stamp(), **binding, fitted=fitted, forecasts=hashes(PRED.iterdir())))
        print(LOCK, digest(LOCK))
        return
    lock = read(LOCK)
    check(all(lock[k] == v and read(START)[k] == v for k, v in binding.items()), "Unbound forecast")
    verify(lock["fitted"])
    verify(lock["forecasts"])
    key_ = digest(LOCK)
    if phase == "score":
        sandbox("score", [*PRED.iterdir(), SOURCE/"labels.tsv", PREV/"weekly-summary.json"], SCORES)
        verify(lock["forecasts"])
        check(key_ == digest(LOCK) and guard(reg_hash) == binding, "Changed forecast")
        save(POST, dict(utc=stamp(), forecast_lock=key_, scores=hashes(SCORES.iterdir())))
        print(POST, digest(POST))
        return
    post = read(POST)
    check(key_ == post["forecast_lock"], "Unbound scores")
    verify(post["scores"])
    if phase == "trace":
        sandbox("trace", [*REVIEW_FILES, SCORES/"selected.json"], TRACE)
        verify(post["scores"])
        check(guard(reg_hash) == binding, "Changed trace source")
        save(END, dict(utc=stamp(), score_lock=digest(POST), trace=hashes(TRACE.iterdir())))
    check(phase in ("trace", "publish"), "Unknown phase")
    end = read(END)
    check(end["score_lock"] == digest(POST), "Unbound trace")
    verify(end["trace"])
    for path in (START, LOCK, POST, END, SOURCE/"coverage.json", MODEL/"model.tsv", PRED/"rankings.tsv",
                 PRED/"cutoffs.tsv", *SCORES.iterdir(), TRACE/"errors.tsv"):
        publish(path)
    print(END, digest(END))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    phases = dict(prepare=prepare, fit=fit, predict=predict, score=score, trace=trace)
    cli.add_argument("phase", choices=["prepare", "fit", "score", "trace", "publish", *["_"+k for k in phases]])
    cli.add_argument("--registration")
    args = cli.parse_args()
    if args.phase.startswith("_"):
        phases[args.phase[1:]](Path("out"))
    else:
        launch(args.phase, args.registration)
