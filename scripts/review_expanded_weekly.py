"""Independent post-lock calculation of the v2 weekly ledgers. No model fitting."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
from math import fsum, isclose, log, sqrt
from pathlib import Path
import csv
import json
import subprocess
import sys


ROOT = Path("data/expanded-20261219")
STUDY = ROOT/"weekly"
ARCHIVE = Path("docs/operations/runs/2026-12-19-stage-agenda")
PROJ = Path("data/stage-study/projection3")
RUNNER = Path("scripts/review_expanded_weekly.py")
IMAGE = "sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515"
OLD_TRAIN = Path("data/priority-20261219/run1/partition/train.jsonl")
OLD_GRAPH = Path("data/priority-20261219/source/inventory.tsv")
PRIOR_IDS = Path("data/backtest-20261218/run1/prior-ids.txt")
V1_INPUTS = {
    OLD_TRAIN: "64249a35e6eafd855d69a6a1c2f4074ae975f0315ec03cfc747df70ab8832e0b",
    OLD_GRAPH: "9041361c9773bbf6b854d4ae9de8bd0d78d54e976953ab5bbb2ec2c8615053dd",
    PRIOR_IDS: "cfb91af17645503ff395691a2c4c8c8bade75f73c9c1ae107f4ec01d6d616d54",
    ARCHIVE/"train-features.tsv": "fffede460573c408f5797924d34fa3f2d12db061f58b5a091318e88988b062e9",
    ARCHIVE/"weekly-cases.tsv": "65cd4007867e5210d8da46181bece6835c71ee93f68abc16f83459a0ead471ab",
}
TERMS = ("117", "118", "119", "119_unscored")
LAYERS = ("all", "named", "old_named", "new_named", "no_notice", *map(str, range(8)))
ARMS = ("frozen", "base115", "old115", "expanded115", "base108", "expanded108")
PAIRS = {"coverage": (2, 3), "history": (3, 5), "prior_notice": (1, 2), "notice115": (1, 3),
         "notice108": (4, 5), "vs_frozen": (0, 5)}
DAY, WEEK = timedelta(days=1), timedelta(days=7)
FINAL = date(2026, 12, 10)


def expect(ok, detail):
    if not ok:
        raise ValueError(detail)


def same(x, y, detail):
    expect(isclose(x, y, abs_tol=1e-12, rel_tol=1e-9), detail)


def rows(path):
    with path.open(newline="") as f:
        yield from csv.DictReader(f, delimiter="\t", strict=True)


def read(path):
    return json.loads(path.read_bytes())


def digest(p):
    with p.open("rb") as f:
        h = sha256()
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
        return h.hexdigest()


def files():
    reg = STUDY/"registration.json"
    main = ROOT/"run1/registration.json"
    lock = STUDY/"forecast-lock.json"
    post = STUDY/"score-hashes.json"
    review = STUDY/"trace-hashes.json"
    r, f, s, e = map(read, (reg, lock, post, review))
    expect(digest(main) == f["main"] and read(main)["inputs"][str(reg)] == digest(reg) == f["weekly"],
           "Pre-fit seal")
    expect(s["forecast_lock"] == digest(lock) and e["score_lock"] == digest(post), "Post-fit seals")
    expect(r["image"] == IMAGE and read(main)["image"] == IMAGE, "Unexpected image")
    pins = {}
    for group in (V1_INPUTS, r["code"], r["inputs"], r["prepared"], f["forecasts"], f["fitted"], s["scores"], e["trace"]):
        for key, expected in group.items():
            path = Path(key)
            expect(digest(path) == expected, key)
            pins[path] = expected
    return sorted({*pins, reg, main, lock, post, review, RUNNER})


def population():
    """Rebuild the 90-day roster from original projections and the given graph role assignments."""
    graph = {r["id"]: r for r in rows(ROOT/"source/families.tsv")}
    roster = {r["id"]: r for r in rows(ROOT/"source/weekly.tsv")}
    included, short, long, tests = {}, {}, {}, set()
    for c in range(108, 120):
        end = min(date(1789+2*c, 1, 2), FINAL)
        for origin in ("hr", "s"):
            with (PROJ/f"BILLSTATUS-{c}-{origin}.jsonl").open() as f:
                for line in f:
                    r = json.loads(line)
                    k = r["id"]
                    g = graph[k]
                    if g["role"] not in ("train", "test") or not r["intro"] or "reserved number" in r["flags"]:
                        continue
                    intro = date.fromisoformat(r["intro"])
                    stop = min(date.fromisoformat(r[field] or "2100-01-01") for field in ("first", "floor"))
                    if (intro+timedelta(days=90) > end or stop <= intro or
                            (r["committee"] and r["committee"] <= r["intro"])):
                        continue
                    fam = g["family"]
                    check = roster[k]
                    expect(all(g[a] == check[a] for a in ("family", "role", "previously_scored")) and
                           str(c) == check["congress"] and r["intro"] == check["intro"], "Roster "+k)
                    included[k] = (fam, intro, stop, end, origin, g["previously_scored"])
                    if c >= 117:
                        expect(g["role"] == "test", "Test role")
                        tests.add(fam)
                    else:
                        expect(g["role"] == "train", "Train role")
                        for tag in [long] + ([short] if c >= 115 else []):
                            tag.setdefault(fam, []).append(k)
    expect(included.keys() == roster.keys() and not tests.intersection(long), "Roster universe or overlap")
    return included, {sorted(ids)[0] for ids in short.values()}, {sorted(ids)[0] for ids in long.values()}


def prior_overlap(roster):
    """The frozen estimates also require isolation from the archived training representatives."""
    graph = {r["id"]: r["family"] for r in rows(OLD_GRAPH)}
    retired = {graph[k] for k in PRIOR_IDS.read_text().splitlines() if k in graph}
    by_family = defaultdict(list)
    with OLD_TRAIN.open() as f:
        for line in f:
            record = json.loads(line)
            k = record["id"]
            if record["stage"] == "intro_next" and graph[k] not in retired:
                by_family[graph[k]].append(k)
    original = {min(candidates) for candidates in by_family.values()}
    stage_train = {r["id"] for r in rows(ARCHIVE/"train-features.tsv")}
    expect(original <= stage_train, "Original weekly representative omitted from the earlier stage training list")
    removed = {r["family"] for r in rows(ROOT/"source/families.tsv") if r["id"] in stage_train}
    test = {v[0] for k, v in roster.items() if k[-3:] in TERMS}
    expect(not test.intersection(removed), "Family leakage against archived training")
    old_test = {r["id"] for r in rows(ARCHIVE/"weekly-cases.tsv")}
    unscored = {k for k, v in roster.items() if k.endswith("-119") and v[-1] == "0"}
    expect(not unscored.intersection(old_test), "Repeating earlier weekly ID in unscored split")
    return dict(original_weekly_representatives=len(original), earlier_stage_train_ids=len(stage_train),
                training_family_overlap=0, unscored_119_candidates=len(unscored), earlier_weekly_id_overlap=0)


def inputs(public=None):
    root = public or ROOT
    work, old, new = defaultdict(list), defaultdict(set), defaultdict(set)
    for row in rows(root/"actions/events.tsv"):
        work[row["id"]].append((date.fromisoformat(row["day"]), row["kind"]))
    for folder, archive in [(ARCHIVE, old), (root, new)]:
        for house in ("house", "senate"):
            for row in rows(folder/house/"notices.tsv"):
                a, m = map(date.fromisoformat, (row["available"], row["meeting"]))
                archive[row["id"]].add((a, m, {"hearing": 1, "markup": 2, "other": 4}[row["kind"]]))
    expect(all(v.issubset(new[k]) for k, v in old.items()), "Previously visible notices lost")
    return work, old, new


def observations(bill, events, old, new):
    _, intro, stop, end, origin, _ = bill
    sunday = intro
    while sunday.weekday() != 6:
        sunday += DAY
    while sunday < stop and sunday+WEEK <= end:
        horizon = sunday+WEEK
        prior = {kind for d, kind in events if intro <= d <= sunday}
        state = "work" if prior-{"referral"} else "referral" if prior else "none"
        age = sum((sunday-intro).days >= boundary for boundary in (14, 42, 90, 180, 365))
        y = any(sunday < d <= min(horizon, stop) and kind != "referral" for d, kind in events)
        masks = [sum({bit for a, m, bit in archive if intro <= a < sunday < m <= horizon}) if archive else 0
                 for archive in (old, new)]
        yield sunday, (origin, state, str(age), str(masks[0]), str(masks[1])), int(y)
        sunday = horizon


def check_training(roster, short, long, data, public=None):
    def source_file(name):
        return public/("weekly-"+Path(name).name) if public else STUDY/name
    ids = {r["id"]: r for r in rows(source_file("source/representatives.tsv"))}
    expect(ids.keys() == short | long, "Representative set")
    n, positives = Counter(), Counter()
    for k in sorted(ids):
        fam = roster[k][0]
        row = ids[k]
        expect(fam == row["family"] and (k in short) == bool(int(row["span115"])) and
               (k in long) == bool(int(row["span108"])), "Representative "+k)
        tags = (["old115", "expanded115"] if k in short else []) + (["expanded108"] if k in long else [])
        weeks = 0
        for _, values, y in observations(roster[k], *(source[k] for source in data)):
            weeks += 1
            for tag in tags:
                key = (tag, *values[:3], values[3 if tag == "old115" else 4])
                n[key] += 1
                positives[key] += y
        expect(weeks == int(row["weeks"]), "Training weeks "+k)
    for name in ("source/train.tsv", "model/model.tsv"):
        seen = set()
        for row in rows(source_file(name)):
            key = tuple(row[a] for a in ("arm", "origin", "prior", "age_band", "mask"))
            expect(key not in seen and int(row["n"]) == n[key] and int(row["y"]) == positives[key],
                   "Training count "+str(key))
            seen.add(key)
            if "adjusted" in row:
                adjusted = int(n[key] > 0 and sum(n[(*key[:4], str(i))] > 0 for i in range(8)) >= 2)
                expect(int(row["adjusted"]) == adjusted and (adjusted or row["base"] == row["enhanced"]),
                       "Unseen or unsupported training mask")
        expect(seen.issuperset(n) and len(seen) == (864 if name.startswith("model") else len(n)), name)
    return {tag: sum(v for k, v in n.items() if k[0] == tag) for tag in ("old115", "expanded115", "expanded108")}


def forecasts(public=None, expected_sha=None):
    models = {}
    for path in (ARCHIVE/"weekly-model.tsv", public/"weekly-model.tsv" if public else STUDY/"model/model.tsv"):
        for r in rows(path):
            key = (r.get("arm", "frozen"), r["origin"], r["prior"], r["age_band"], r["mask"])
            expect(key not in models, "Repeated fitted cell")
            models[key] = (r["base"], r["enhanced"])
    expect(len(models) == 4*288, "Fitted tables")
    cases = rows(public/"weekly-cases.tsv" if public else STUDY/"results/cases.tsv")
    locked = None if public else iter(rows(STUDY/"predictions/forecasts.tsv"))
    digest_ = sha256()
    header = ("id", "family", "previously_scored", "sunday", "weeks", "origin", "prior", "age_band",
              "old_mask", "mask", *ARMS)
    digest_.update(("\t".join(header)+"\n").encode())
    for observed in cases:
        expect(tuple(observed.keys()) == (*header, "positive_offsets"), "Unexpected case header")
        digest_.update(("\t".join(observed[h] for h in header)+"\n").encode())
        if locked is not None:
            expected = next(locked, None)
            expect(expected and all(observed[k] == v for k, v in expected.items()), "Forecast drift")
        features = tuple(observed[k] for k in ("origin", "prior", "age_band", "old_mask", "mask"))
        old, new = features[:4], (*features[:3], features[4])
        prediction = (models[("frozen", *old)][1], *models[("old115", *old)], models[("expanded115", *new)][1],
                      *models[("expanded108", *new)])
        expect(prediction == tuple(observed[k] for k in ARMS), "Probability lookup")
        pred = tuple(map(float, prediction))
        start = date.fromisoformat(observed["sunday"])
        n = int(observed["weeks"])
        hits = [] if observed["positive_offsets"] == "NA" else list(map(int, observed["positive_offsets"].split("|")))
        expect(n >= 1 and (not hits or (hits == sorted(set(hits)) and 0 <= hits[0] <= hits[-1] < n)), "Offsets")
        for i in range(n):
            yield ((observed["id"], observed["family"], observed["previously_scored"], start+i*WEEK,
                    features, int(i in hits)), pred)
    if locked is not None:
        expect(next(locked, None) is None, "Missing forecast")
    else:
        expect(expected_sha and digest_.hexdigest() == expected_sha, "Restored forecast digest")


class Cohort:
    """Each bill-week is reconstructed individually before grouping equal label and probability vectors."""

    def __init__(self):
        self.tally = {k: Counter() for k in LAYERS}
        self.clusters = {kind: defaultdict(Counter) for kind in ("family", "week")}
        self.errors = defaultdict(list)

    def add(self, bid, family, sunday, y, pred, old, new):
        result = y, pred
        self.tally["all"][result] += 1
        self.tally[new][result] += 1
        if old != "0":
            self.tally["old_named"][result] += 1
        elif new != "0":
            self.tally["new_named"][result] += 1
        self.tally["no_notice" if new == "0" else "named"][result] += 1
        self.clusters["family"][family][result] += 1
        self.clusters["week"][sunday][result] += 1
        if (pred[-1] >= .5) != bool(y):
            self.errors["miss" if y else "false_alarm"].append((-(pred[-1]-y)**2, bid, sunday.isoformat()))

    def verify(self, report):
        expect(self.tally.keys() == report.keys(), "Missing layer")
        for layer, sample in self.tally.items():
            obj = report[layer]
            n, y = sum(sample.values()), sum(count for (z, _), count in sample.items() if z)
            expect(n == obj["n"] and y == obj["events"] and obj["prevalence"] == (y/n if n else None), "Counts")
            if not n:
                expect(not obj["arms"] and not obj["pairs"], "Populated empty cell")
                continue
            losses = []
            for i, name in enumerate(ARMS):
                vals = [(z, vector[i], count) for (z, vector), count in sample.items()]
                ms = sum(c for z, p, c in vals if z and p < .5)
                fa = sum(c for z, p, c in vals if not z and p >= .5)
                mean = fsum(c*p for z, p, c in vals)/n
                brier = fsum(c*(z-p)**2 for z, p, c in vals)/n
                ll = -fsum(c*log(max(1e-12, min(1-1e-12, p if z else 1-p))) for z, p, c in vals)/n
                values = dict(mean_p=mean, brier=brier, misses=ms, false_alarms=fa, accuracy=(n-ms-fa)/n, logloss=ll)
                for metric, target in values.items():
                    same(obj["arms"][name][metric], target, name+" "+metric)
                losses.append(brier)
            for tag, (a, b) in PAIRS.items():
                pair = obj["pairs"][tag]
                delta = losses[a]-losses[b]
                same(pair["gain"], delta, "Gain "+tag)
                expect(pair["changed"] == sum(c for (_, p), c in sample.items() if p[a] != p[b]), "Changed "+tag)
                if layer != "all":
                    continue
                for axis, clusters in self.clusters.items():
                    g = len(clusters)
                    expect(g == obj[axis+"_clusters"], "Clusters "+axis)
                    interval = pair[axis+"_ci95"]
                    if g < 2:
                        expect(interval is None, "Single cluster")
                        continue
                    squares = []
                    for group in clusters.values():
                        residual = fsum(c*((p[a]-z)**2-(p[b]-z)**2-delta) for (z, p), c in group.items())
                        squares.append(residual**2)
                    margin = 1.96*sqrt(fsum(squares)*g/(g-1))/n
                    same(interval[0], delta-margin, "Lower "+tag)
                    same(interval[1], delta+margin, "Upper "+tag)


def check_predictions(roster, data, summary, trace, check):
    groups = {name: Cohort() for name in TERMS}
    test_bills = 0
    for k, bill in sorted(roster.items()):
        term = k[-3:]
        if term not in TERMS:
            continue
        test_bills += 1
        family, seen = bill[0], bill[-1]
        keys = [term] + (["119_unscored"] if term == "119" and seen == "0" else [])
        for date_, values, y in observations(bill, *(source[k] for source in data)):
            row, pred = next(check)
            expect(row == (k, family, seen, date_, values, y), "Checkpoint "+k+" "+date_.isoformat())
            for name in keys:
                groups[name].add(k, family, date_, y, pred, values[3], values[4])
    expect(next(check, None) is None, "Unexpected extra week")
    expect(len(trace) == 8 and set(summary) == set(TERMS), "Error slots or groups")
    filled = 0
    for name, report in groups.items():
        report.verify(summary[name])
        for kind in ("miss", "false_alarm"):
            errors = sorted(report.errors[kind])
            item, = [r for r in trace if r["group"] == name and r["kind"] == kind]
            expect(int(item["error_count"]) == len(errors), "Error count")
            if not errors:
                expect(item["status"] == "empty" and item["id"] == "NA", "Inserted error")
                continue
            first = errors[0]
            filled += 1
            expect(first == (-float(item["loss"]), item["id"], item["sunday"]) and item["date_check"] == "pass"
                   and int(item["ties"]) == sum(e[0] == first[0] for e in errors), "Extreme "+name+" "+kind)
    return dict(evaluation_candidates=test_bills,
                evaluation_bill_weeks={k: sum(g.tally["all"].values()) for k, g in groups.items()},
                layers=len(groups)*len(LAYERS), error_slots=len(trace), errors_traced=filled)


def review():
    bound = files()
    roster, short, long = population()
    historical = prior_overlap(roster)
    data = inputs()
    train = check_training(roster, short, long, data)
    summary = read(STUDY/"results/summary.json")
    trace = list(rows(STUDY/"trace/errors.tsv"))
    check = iter(forecasts())
    values = check_predictions(roster, data, summary, trace, check)
    print(json.dumps(dict(checked_files=len(bound), roster=len(roster), historical=historical,
                          representatives={"short": len(short), "long": len(long)}, training_bill_weeks=train,
                          reviewer_sha256=digest(RUNNER), mismatches=0, **values), sort_keys=True, indent=2))


if __name__ == "__main__":
    if sys.argv[1:] == ["_review"]:
        review()
    elif not sys.argv[1:]:
        args = ["docker", "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
                "--security-opt", "no-new-privileges"]
        for p in files():
            args += ["--mount", f"type=bind,source={p.resolve(strict=True)},target=/study/{p},readonly"]
        subprocess.run([*args, IMAGE, "-O", str(RUNNER), "_review"], check=True)
    else:
        raise SystemExit("Run without options after the trace seal.")
