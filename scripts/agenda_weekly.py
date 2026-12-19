"""Run the predeclared bill-week notice comparison. One offline container per phase."""
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from hashlib import sha256
from itertools import product
from math import fsum, log, sqrt
from pathlib import Path
import argparse
import csv
import json
import subprocess


ROOT = Path("data/agenda-20261219")
WK = ROOT / "weekly"
SOURCE, MODEL, PRED, SCORES = (WK / s for s in ("source", "model", "predictions", "results"))
REG, MAIN, LOCK = WK/"registration.json", ROOT/"run1/registration.json", WK/"forecast-lock.json"
CODE = Path("scripts/agenda_weekly.py")
TEST = Path("tests/test_agenda_weekly.py")
DOCS = Path("docs/operations/runs/2026-12-19-stage-agenda")
PLAN = DOCS / "weekly-protocol.md"
PART = Path("data/priority-20261219/run1/partition")
INVENTORY = Path("data/priority-20261219/source/inventory.tsv")
OLD = Path("data/backtest-20261218/run1/prior-ids.txt")
PROJ = Path("data/stage-study/projection3")
EVENTS = ROOT / "actions/events.tsv"
NOTICES = [ROOT / f"{k}/notices.tsv" for k in ("house", "senate")]
IMAGE = "sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515"
VERSION = "agenda-weekly-v1"
END = date(2026, 12, 10).toordinal()
BITS = {"hearing": 1, "markup": 2, "other": 4}
LEVELS = ("none", "referral", "work")
BANDS = (14, 42, 90, 180, 365)
BASES = tuple(product(("hr", "s"), LEVELS, range(6)))
KEYS = ("id", "family", "sunday", "weeks", "origin", "prior", "age_band", "mask")
PROBS = ("base", "enhanced")
FIXED = {
    PART/"train.jsonl": "64249a35e6eafd855d69a6a1c2f4074ae975f0315ec03cfc747df70ab8832e0b",
    PART/"test.jsonl": "b794b9e29fe8b3c9bba9ebc466195f874492841c24872966033f0fd12ee0dd77",
    INVENTORY: "9041361c9773bbf6b854d4ae9de8bd0d78d54e976953ab5bbb2ec2c8615053dd",
    OLD: "cfb91af17645503ff395691a2c4c8c8bade75f73c9c1ae107f4ec01d6d616d54",
    PROJ/"index.json": "62e18e31972292dc53491e7993103a7c25db873eae0696e4fb610a2c65066dda",
    EVENTS: "3f2561cbddb46ae05cefc01700648e568ecee9aef9a273c18530533cf872b800",
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    h = sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def hashes(paths):
    return {str(p): digest(p) for p in paths}


def verify(pins):
    for path, pin in pins.items():
        check(digest(Path(path)) == pin, "Changed input " + str(path))


def save(path, obj):
    with path.open("x") as f:
        json.dump(obj, f, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")


def read(path):
    return json.loads(path.read_bytes())


def stamp():
    return datetime.now(timezone.utc).isoformat()


def records(path):
    with path.open() as f:
        for line in f:
            yield json.loads(line)


def table(path):
    with path.open(newline="") as f:
        yield from csv.DictReader(f, delimiter="\t", strict=True)


def writer(f, keys):
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(keys)
    return w


def day(text):
    return date.fromisoformat(text).toordinal()


def iso(i):
    return date.fromordinal(i).isoformat()


def sunday_of(i):
    # Sunday on or after the date, as 0001-01-01 was a Monday.
    return i + (-i) % 7


def masks(intro, notices):
    out = defaultdict(int)
    for available, meeting, kind in notices:
        check(kind in BITS and available < meeting, "Malformed notice")
        checkpoint = sunday_of(meeting) - 7
        if intro <= available < checkpoint:
            out[checkpoint] |= BITS[kind]
    return out


def weeks(intro, congress, stop, actions, notices):
    """Sunday close features and separate following-week labels. Stop is a floor/passage day."""
    last = min(END, date(1789 + 2 * congress, 1, 3).toordinal()-1)
    stop = stop if stop is not None else last+1
    work = sorted({d for d, k in actions if intro <= d <= stop and k != "referral"})
    referral = min((d for d, k in actions if d >= intro and k == "referral"), default=last+1)
    mask = masks(intro, notices)
    for start in range(sunday_of(intro), min(stop, last-6), 7):
        pos = bisect_right(work, start)
        state = "work" if pos else "referral" if referral <= start else "none"
        y = int(pos < len(work) and work[pos] <= start+7)
        yield start, (state, bisect_right(BANDS, start-intro), mask.get(start, 0)), y


def compact(rows):
    """Compress only features. Changing an outcome never creates a segment boundary."""
    key, start, n = None, None, 0
    for checkpoint, features, _ in rows:
        if n and features != key:
            yield start, n, key
            n = 0
        if not n:
            key, start = features, checkpoint
        check(start + 7*n == checkpoint, "Non-contiguous bill weeks")
        n += 1
    if n:
        yield start, n, key


def select(candidates, graph, prior):
    earlier = {family for bid, family in graph.items() if int(bid[-3:]) <= 116}
    excluded = {graph[bid] for bid in prior if bid in graph}
    seen, kept, audit = set(), [], defaultdict(Counter)
    for bid, checkpoint in sorted(candidates.items()):
        fam, c = graph[bid], int(bid[-3:])
        a = audit[str(c)]
        a["intro_next"] += 1
        if fam in excluded:
            a["prior_publication"] += 1
        elif c > 116 and fam in earlier:
            a["training_congress_family"] += 1
        elif c <= 116 and fam in seen:
            a["duplicate_training_family"] += 1
        else:
            if c <= 116:
                seen.add(fam)
            kept.append((bid, fam, c, checkpoint))
            a["selected"] += 1
    return kept, audit


def projections():
    return [PROJ/f"BILLSTATUS-{c}-{k}.jsonl" for c in range(115, 120) for k in ("hr", "s")]


def prepare(dest):
    graph = {r["id"]: r["family"] for r in table(INVENTORY)}
    check(len(graph) == 74254, "Incomplete family graph")
    candidates = {}
    for role in ("train", "test"):
        for r in records(PART/(role+".jsonl")):
            if r["stage"] != "intro_next":
                continue
            bid = r["id"]
            check(bid not in candidates and r["congress"] == int(bid[-3:]) and bid in graph and
                  (r["congress"] <= 116) == (role == "train"), "Duplicate or misassigned candidate")
            candidates[bid] = r["checkpoint"]
    chosen, audit = select(candidates, graph, set(OLD.read_text().splitlines()))
    dates = {}
    for path in projections():
        for r in records(path):
            bid = r["id"]
            if bid not in candidates:
                continue
            check(bid not in dates and candidates[bid] == r["intro"], "Unexpected checkpoint")
            dates[bid] = min((day(r[k]) for k in ("floor", "first") if r[k]), default=None)
    check(dates.keys() == candidates.keys(), "Missing floor date source")
    actions, notices = defaultdict(set), defaultdict(set)
    for r in table(EVENTS):
        if r["id"] in candidates:
            check(r["kind"] in ("hearing", "markup", "consideration", "order", "referral"), "Event type")
            actions[r["id"]].add((day(r["day"]), r["kind"]))
    for path in NOTICES:
        for r in table(path):
            check(r["kind"] in BITS and r["event"], "Unknown notice type")
            if r["id"] in candidates:
                notices[r["id"]].add((day(r["available"]), day(r["meeting"]), r["kind"]))
    counts, hits = Counter(), Counter()
    with (dest/"cases.tsv").open("x") as f, (dest/"labels.tsv").open("x") as truth:
        xout = writer(f, KEYS)
        yout = writer(truth, ("id", "positive_sundays"))
        for bid, fam, c, checkpoint in chosen:
            origin = "hr" if bid.startswith("hr") else "s"
            rows = list(weeks(day(checkpoint), c, dates[bid], actions[bid], notices[bid]))
            a = audit[str(c)]
            if not rows:
                a["no_eligible_week"] += 1
                continue
            a["bills"] += 1
            a["weeks"] += len(rows)
            a["named"] += sum(int(x[-1] != 0) for _, x, _ in rows)
            if c <= 116:
                for _, features, y in rows:
                    key = (origin, *features)
                    counts[key] += 1
                    hits[key] += y
            else:
                for start, n, features in compact(rows):
                    xout.writerow((bid, fam, iso(start), n, origin, *features))
                    a["feature_runs"] += 1
                yout.writerow((bid, "|".join(iso(t) for t, _, y in rows if y) or "NA"))
    with (dest/"train.tsv").open("x") as f:
        out = writer(f, (*KEYS[4:], "n", "y"))
        for key, n in sorted(counts.items()):
            out.writerow((*key, n, hits[key]))
    save(dest/"coverage.json", audit)


def model(train):
    base_n, base_y, masks = Counter(), Counter(), defaultdict(set)
    for key, (n, y) in train.items():
        base, mask = key[:3], key[3]
        check(base in BASES and mask in range(8) and n > 0 and 0 <= y <= n, "Invalid training cell")
        base_n[base] += n
        base_y[base] += y
        masks[base].add(mask)
    check(sum(base_n.values()) > 0, "Empty training population")
    global_rate = sum(base_y.values())/sum(base_n.values())
    result = {}
    for base in BASES:
        p = (base_y[base] + 100*global_rate)/(base_n[base] + 100)
        for mask in range(8):
            key = (*base, mask)
            n, y = train.get(key, (0, 0))
            adjusted = n > 0 and len(masks[base]) >= 2
            q = (y + 10*p)/(n + 10) if adjusted else p
            result[key] = (p, q, n, y, int(adjusted))
    return result


def cell(r):
    return r["origin"], r["prior"], int(r["age_band"]), int(r["mask"])


def fit(dest):
    train = {cell(r): (int(r["n"]), int(r["y"])) for r in table(SOURCE/"train.tsv")}
    with (dest/"model.tsv").open("x") as f:
        w = writer(f, (*KEYS[4:], *PROBS, "n", "y", "adjusted"))
        for key, values in sorted(model(train).items()):
            w.writerow((*key, *values))


def predict(dest):
    cells = {cell(r): (r["base"], r["enhanced"]) for r in table(MODEL/"model.tsv")}
    check(len(cells) == 288, "Missing locked rates")
    with (dest/"forecasts.tsv").open("x") as f:
        out = writer(f, (*KEYS, *PROBS))
        for row in table(SOURCE/"cases.tsv"):
            out.writerow((*[row[k] for k in KEYS], *cells[cell(row)]))


def ci(clusters, delta, n):
    g = len(clusters)
    if g < 2:
        return None
    check(sum(x[0] for x in clusters.values()) == n, "Cluster coverage")
    se = sqrt(g/(g-1)*fsum((total-size*delta)**2 for size, total in clusters.values()))/n
    return [delta-1.96*se, delta+1.96*se]


def paired(p, q, y):
    return (q-y)**2 - (p-y)**2


class Totals:
    def __init__(self, clusters=False):
        self.n = self.events = self.changed = 0
        self.totals = {arm: Counter() for arm in PROBS}
        self.clusters = {axis: defaultdict(lambda: [0, 0.]) for axis in ("family", "week")} if clusters else {}

    def update(self, fam, start, weeks, offsets, p, q):
        y = len(offsets)
        self.n += weeks
        self.events += y
        self.changed += weeks * (p != q)
        for arm, pred in zip(PROBS, (p, q)):
            check(0 <= pred <= 1, "Invalid probability")
            a = self.totals[arm]
            clip = max(1e-12, min(1-1e-12, pred))
            a["pred"] += weeks * pred
            a["brier"] += y*(1-pred)**2 + (weeks-y)*pred**2
            a["logloss"] -= y*log(clip) + (weeks-y)*log(1-clip)
            a["miss"] += y if pred < .5 else 0
            a["false_alarm"] += weeks-y if pred >= .5 else 0
        if self.clusters:
            d0, d1 = paired(p, q, 0), paired(p, q, 1)
            group = self.clusters["family"][fam]
            group[0] += weeks
            group[1] += (weeks-y)*d0+y*d1
            for t in range(weeks):
                week = self.clusters["week"][start+7*t]
                week[0] += 1
                week[1] += d1 if t in offsets else d0

    def report(self):
        n = self.n
        result = dict(n=n, events=self.events, prevalence=self.events/n if n else None, changed=self.changed)
        if not n:
            return result
        for arm, v in self.totals.items():
            result[arm] = dict(brier=v["brier"]/n, logloss=v["logloss"]/n,
                               mean_p=v["pred"]/n, accuracy=1-(v["miss"]+v["false_alarm"])/n,
                               misses=v["miss"], false_alarms=v["false_alarm"])
        delta = result["brier_delta"] = result["enhanced"]["brier"]-result["base"]["brier"]
        for axis, groups in self.clusters.items():
            result[axis+"_clusters"] = len(groups)
            result[axis+"_ci95"] = ci(groups, delta, n)
        return result


def score(dest):
    labels = {}
    for r in table(SOURCE/"labels.tsv"):
        check(r["id"] not in labels, "Duplicate labels")
        labels[r["id"]] = set() if r["positive_sundays"] == "NA" else {
            day(v) for v in r["positive_sundays"].split("|")}
    totals = {c: {k: Totals(k == "all") for k in ["all", "named", *map(str, range(8))]}
              for c in (117, 118, 119)}
    ends = {}
    with (dest/"cases.tsv").open("x") as f:
        w = writer(f, (*KEYS, *PROBS, "positive_offsets"))
        for r in table(PRED/"forecasts.tsv"):
            bid, start, n = r["id"], day(r["sunday"]), int(r["weeks"])
            c = int(bid[-3:])
            check(bid in labels and n >= 1 and ends.get(bid, start) == start and start % 7 == 0,
                  "Unmatched labels or overlapping forecasts")
            ends[bid] = start + 7*n
            consumed = {t for t in labels[bid] if start <= t < ends[bid] and t % 7 == 0}
            offsets = {(t-start)//7 for t in consumed}
            labels[bid] -= consumed
            args = (r["family"], start, n, offsets, float(r["base"]), float(r["enhanced"]))
            totals[c]["all"].update(*args)
            totals[c][r["mask"]].update(*args)
            if r["mask"] != "0":
                totals[c]["named"].update(*args)
            w.writerow((*[r[k] for k in (*KEYS, *PROBS)], "|".join(map(str, sorted(offsets))) or "NA"))
    check(ends.keys() == labels.keys() and not any(labels.values()), "Unmatched case or event")
    save(dest/"summary.json", {str(c): {k: v.report() for k, v in totals[c].items()} for c in totals})


def source_pins():
    pins = dict(FIXED)
    verify(pins)
    index = read(PROJ/"index.json")["files"]
    pins.update({p: index[p.name] for p in projections()})
    for path in NOTICES:
        receipt = path.parent/"manifest.json"
        pins[path] = read(receipt)["files" if path.parent.name == "house" else "hashes"][path.name]
        pins[receipt] = digest(receipt)
    verify(pins)
    return {str(p): h for p, h in pins.items()}


def sandbox(phase, files, dest):
    command = ["docker", "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
               "--security-opt", "no-new-privileges"]
    for p in sorted({CODE, *map(Path, files)}):
        command += ["--mount", f"type=bind,source={p.resolve(strict=True)},target=/study/{p},readonly"]
    dest.mkdir(parents=True, exist_ok=False)
    with (WK/(phase+".log")).open("x") as log_file:
        args = command + ["--mount", f"type=bind,source={dest.resolve()},target=/study/out",
                          IMAGE, "-O", str(CODE), "_"+phase]
        print(stamp(), args, file=log_file, flush=True)
        done = subprocess.run(args, stdout=log_file, stderr=subprocess.STDOUT)
        print(stamp(), done.returncode, file=log_file)
        done.check_returncode()


def registered(main, weekly_hash):
    check(main.get("version") == "stage-agenda-v1" and main.get("image") == IMAGE
          and main.get("release_eligible") is False
          and main.get("inputs", {}).get(str(REG)) == weekly_hash, "Main registration binding")


def guard(main_hash):
    record = read(REG)
    check(record["version"] == VERSION and record["image"] == IMAGE and not record["release_eligible"],
          "Invalid weekly registration")
    verify(record["code"])
    verify(record["prepared"])
    verify(record["inputs"])
    check(digest(MAIN) == main_hash, "Changed main registration")
    registered(read(MAIN), digest(REG))
    head = subprocess.check_output(["git", "rev-parse", "@{upstream}"], text=True).strip()
    check(head == subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(), "Unpushed HEAD")
    public = {str(DOCS/"weekly-registration.json"): digest(REG), str(DOCS/"registration.json"): main_hash}
    for p, h in {**record["code"], **public}.items():
        check(sha256(subprocess.check_output(["git", "show", f"{head}:{p}"])).hexdigest() == h,
              "Unpushed weekly code or plan")
    return dict(weekly=digest(REG), main=main_hash)


def launch(phase, main_hash):
    if phase == "prepare":
        pins = source_pins()
        code = hashes([CODE, TEST, PLAN])
        sandbox("prepare", pins, SOURCE)
        verify(pins)
        verify(code)
        prepared = hashes(sorted(SOURCE.iterdir()))
        save(REG, dict(version=VERSION, utc=stamp(), inputs=pins, code=code, image=IMAGE,
                       prepared=prepared, train=[115, 116], test=[117, 118, 119], last_date=iso(END),
                       retrospective=True, release_eligible=False, externally_timestamped=False))
        print(REG, digest(REG))
        return
    binding = guard(main_hash)
    if phase == "fit":
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        save(WK/"fit-start.json", dict(utc=stamp(), pushed=head, **binding))
        sandbox("fit", [SOURCE/"train.tsv"], MODEL)
        fitted = hashes([MODEL/"model.tsv"])
        sandbox("predict", [SOURCE/"cases.tsv", MODEL/"model.tsv"], PRED)
        verify(fitted)
        check(guard(main_hash) == binding, "Changed binding")
        save(LOCK, dict(utc=stamp(), **binding, fitted=fitted, forecasts=hashes([PRED/"forecasts.tsv"])))
        print(LOCK, digest(LOCK))
    else:
        lock = read(LOCK)
        check(all(lock[k] == v for k, v in binding.items()), "Forecast lock mismatch")
        verify(lock["fitted"])
        verify(lock["forecasts"])
        key = digest(LOCK)
        sandbox("score", [PRED/"forecasts.tsv", SOURCE/"labels.tsv"], SCORES)
        verify(lock["forecasts"])
        verify(read(REG)["prepared"])
        check(key == digest(LOCK), "Changed forecast lock")
        save(WK/"score-hashes.json", dict(forecast_lock=key, scores=hashes(sorted(SCORES.iterdir()))))
        print(WK/"score-hashes.json", digest(WK/"score-hashes.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = {"prepare": prepare, "fit": fit, "predict": predict, "score": score}
    parser.add_argument("phase", choices=["prepare", "fit", "score", *["_"+k for k in tasks]])
    parser.add_argument("--main-hash")
    args = parser.parse_args()
    if args.phase.startswith("_"):
        tasks[args.phase[1:]](Path("out"))
    else:
        launch(args.phase, args.main_hash)
