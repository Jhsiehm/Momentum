"""Reconstruct all held-out weekly checkpoints, predictions and metrics after lock.

Independent date arithmetic, direct event-window searches and uncompressed scores.
No training, parameter changes or call to the production implementation.
"""
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
from math import fsum, isclose, log, sqrt
from pathlib import Path
import csv
import json


AGENDA = Path("data/agenda-20261219")
WEEKLY = AGENDA / "weekly"
PROJ = Path("data/stage-study/projection3")
PRIORITY = Path("data/priority-20261219")
OLD = Path("data/backtest-20261218/run1/prior-ids.txt")
END = {"117": date(2023, 1, 3), "118": date(2025, 1, 3), "119": date(2026, 12, 11)}
DAY = timedelta(days=1)
WEEK = timedelta(days=7)


def expect(ok, issue):
    if not ok:
        raise ValueError(issue)


def load(p):
    return json.loads(p.read_bytes())


def table(p):
    with p.open() as f:
        yield from csv.DictReader(f, delimiter="\t", strict=True)


def lines(p):
    with p.open() as f:
        for line in f:
            yield json.loads(line)


def digest(p):
    with p.open("rb") as f:
        h = sha256()
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_seals():
    reg = load(WEEKLY/"registration.json")
    lock = load(WEEKLY/"forecast-lock.json")
    post = load(WEEKLY/"score-hashes.json")
    expect(digest(WEEKLY/"forecast-lock.json") == post["forecast_lock"], "Forecast seal")
    expect(digest(WEEKLY/"registration.json") == lock["weekly"], "Weekly seal")
    expect(digest(AGENDA/"run1/registration.json") == lock["main"], "Study seal")
    for d in [reg["inputs"], reg["prepared"], reg["code"], post["scores"], lock["forecasts"], lock["fitted"]]:
        for path, value in d.items():
            expect(digest(Path(path)) == value, "Artifact drift "+path)


def risk_set():
    families = {r["id"]: r["family"] for r in table(PRIORITY/"source/inventory.tsv")}
    exclusions = {families[k] for k in OLD.read_text().splitlines() if k in families}
    exclusions.update(f for k, f in families.items() if k.endswith(("-115", "-116")))
    hold = {}
    for x in lines(PRIORITY/"run1/partition/test.jsonl"):
        k = x["id"]
        if x["stage"] == "intro_next" and families[k] not in exclusions:
            expect(k not in hold, "Repeated bill "+k)
            hold[k] = date.fromisoformat(x["checkpoint"])
    stops = {}
    for c in END:
        for t in ("s", "hr"):
            for row in lines(PROJ/f"BILLSTATUS-{c}-{t}.jsonl"):
                k = row["id"]
                if k in hold:
                    expect(date.fromisoformat(row["intro"]) == hold[k], "Date mismatch "+k)
                    stops[k] = min(date.fromisoformat(row.get(z) or "2100-01-01") for z in ("floor", "first"))
    expect(set(hold) == set(stops), "Missing projection")
    return families, hold, stops


def inputs(hold):
    actions, notices = defaultdict(list), defaultdict(list)
    for r in table(AGENDA/"actions/events.tsv"):
        if r["id"] in hold:
            actions[r["id"]].append((date.fromisoformat(r["day"]), r["kind"]))
    for source in ("house", "senate"):
        for r in table(AGENDA/source/"notices.tsv"):
            if r["id"] in hold:
                notices[r["id"]].append((date.fromisoformat(r["available"]), date.fromisoformat(r["meeting"]),
                                         r["kind"]))
    return actions, notices


class Sample:
    def __init__(self, clustered):
        self.metrics = Counter()
        self.clusters = {k: defaultdict(list) for k in ("family", "week")} if clustered else {}

    def add(self, family, sunday, y, p, q):
        m = self.metrics
        m["n"] += 1
        m["events"] += y
        m["changed"] += int(p != q)
        for arm, pred in [("base", p), ("enhanced", q)]:
            m[arm, "brier"] += (pred-y)**2
            m[arm, "mean_p"] += pred
            m[arm, "logloss"] -= log(max(1.e-12, min(1-1.e-12, pred if y else 1-pred)))
            m[arm, "misses"] += int(y and pred < .5)
            m[arm, "false_alarms"] += int(not y and pred >= .5)
            m[arm, "accuracy"] += int((pred >= .5) == bool(y))
        if self.clusters:
            diff = (q-y)**2 - (p-y)**2
            self.clusters["family"][family].append(diff)
            self.clusters["week"][sunday].append(diff)

    def verify(self, report):
        m = self.metrics
        n = m["n"]
        for key in ("n", "events", "changed"):
            expect(report[key] == m[key], "Count "+key)
        if not n:
            return
        expect(m["events"]/n == report["prevalence"], "Prevalence")
        for arm in ("base", "enhanced"):
            for metric in ("brier", "mean_p", "logloss", "misses", "false_alarms", "accuracy"):
                scale = 1 if metric in ("misses", "false_alarms") else n
                expect(isclose(m[arm, metric]/scale, report[arm][metric], rel_tol=1e-9, abs_tol=1e-12),
                       "Metric "+arm+" "+metric)
        for axis, data in self.clusters.items():
            g = len(data)
            delta = fsum(fsum(v) for v in data.values())/n
            expect(g == report[axis+"_clusters"], "Cluster count")
            expect(isclose(delta, report["brier_delta"], abs_tol=1e-12), "Paired difference")
            if g < 2:
                expect(report[axis+"_ci95"] is None, "Single cluster")
                continue
            margin = 1.96*sqrt(g/(g-1)*fsum(fsum(v-delta for v in group)**2 for group in data.values()))/n
            for observed, expected in zip((delta-margin, delta+margin), report[axis+"_ci95"]):
                expect(isclose(observed, expected, abs_tol=1e-12), "Cluster interval "+axis)


def review():
    check_seals()
    families, hold, stops = risk_set()
    actions, notices = inputs(hold)
    cells = ("origin", "prior", "age_band", "mask")
    rates = {tuple(r[x] for x in cells): (r["base"], r["enhanced"]) for r in table(WEEKLY/"model/model.tsv")}
    records = defaultdict(list)
    forecasts = iter(table(WEEKLY/"predictions/forecasts.tsv"))
    for r in table(WEEKLY/"results/cases.tsv"):
        expected = next(forecasts)
        expect(all(r[k] == v for k, v in expected.items()), "Cases differ from locked forecasts")
        records[r["id"]].append(r)
    expect(next(forecasts, None) is None, "Missing locked case")
    stats = {(c, group): Sample(group == "all") for c in END for group in ["all", "named", *map(str, range(8))]}
    for k, intro in hold.items():
        c = k[-3:]
        sunday = intro
        while sunday.weekday() != 6:
            sunday += DAY
        for r in records.pop(k, []):
            expect(sunday.isoformat() == r["sunday"] and r["family"] == families[k], "Start or family "+k)
            hits = set() if r["positive_offsets"] == "NA" else set(map(int, r["positive_offsets"].split("|")))
            expect(not hits or 0 <= min(hits) <= max(hits) < int(r["weeks"]), "Offset outside run")
            for i in range(int(r["weeks"])):
                end = sunday+WEEK
                expect(sunday < stops[k] and end < END[c], "Ineligible week "+k)
                past = [what for d, what in actions[k] if d <= sunday]
                state = "work" if set(past)-{"referral"} else "referral" if past else "none"
                age = sum((sunday-intro).days >= v for v in (14, 42, 90, 180, 365))
                scheduled = {kind for posted, meeting, kind in notices[k] if intro <= posted < sunday < meeting <= end}
                mask = sum({"hearing": 1, "markup": 2, "other": 4}[kind] for kind in scheduled)
                key = ("hr" if k.startswith("hr") else "s", state, str(age), str(mask))
                expect(key == tuple(r[x] for x in cells), "Wrong feature cell "+k)
                expect(rates[key] == (r["base"], r["enhanced"]), "Probability mismatch "+k)
                outcome = any(sunday < d <= end and d <= stops[k] and kind != "referral" for d, kind in actions[k])
                expect((i in hits) == outcome, "Event label "+k)
                for group in ["all", str(mask)]+(["named"] if mask else []):
                    stats[c, group].add(families[k], sunday, int(outcome), float(r["base"]), float(r["enhanced"]))
                sunday = end
        expect(sunday >= stops[k] or sunday+WEEK >= END[c], "Missing eligible week "+k)
    expect(not records, "Unexpected bill")
    summary = load(WEEKLY/"results/summary.json")
    expect(set(stats) == {(c, g) for c in summary for g in summary[c]}, "Missing group")
    for (c, g), sample in stats.items():
        sample.verify(summary[c][g])
    print(json.dumps(dict(eligible_or_censored_bills=len(hold), groups=len(stats),
                          bill_weeks={c: stats[c, "all"].metrics["n"] for c in END}, mismatches=0), sort_keys=True))


if __name__ == "__main__":
    review()
