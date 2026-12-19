"""Predeclared weekly forecasts with longer histories and separately expanded schedules."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
from math import fsum, log
import argparse
import subprocess

if __package__:
    from . import agenda_weekly as v1
else:
    import agenda_weekly as v1


ROOT = Path("data/expanded-20261219")
DOCS = Path("docs/operations/runs/2026-12-19-expanded-agenda")
W = ROOT/"weekly"
PREP, FIT, PRED, SCORED, TRACE = [W/d for d in ("source", "model", "predictions", "results", "trace")]
REG, LOCK = W/"registration.json", W/"forecast-lock.json"
MAIN = ROOT/"run1/registration.json"
CODE, TEST, PLAN = Path("scripts/expanded_weekly.py"), Path("tests/test_expanded_weekly.py"), DOCS/"weekly-protocol.md"
SOURCE = ROOT/"source/weekly.tsv"
GRAPH = ROOT/"source/families.tsv"
EVENTS = ROOT/"actions/events.tsv"
FROZEN = v1.DOCS/"weekly-model.tsv"
LEGACY = [v1.DOCS/(d+"/notices.tsv") for d in ("house", "senate")]
NOTICES = [ROOT/(d+"/notices.tsv") for d in ("house", "senate")]
VERSION = "expanded-weekly-v2"
PIN = {
    v1.CODE: "12dab02c2fa1fd5e9a024b3b081b01cb8a10c47445028530dbc284ce1f34b5ee",
    FROZEN: "21672a76307949eeebed60f6c2d0578127b7bf7dbcaeaedfffe8580844badbc8",
    EVENTS: "76a5c1a84df59fd7e0733036bae7d1b49a12c189f78b1584c8a8ecf95e520283",
    LEGACY[0]: "060a7212e893a6849a29a10da04cc500fea451931826fa8e7f861b694b6122a8",
    LEGACY[1]: "3e7a114e943d8cc4bc891050a0c38b8a719e7e99caffa86bf0554314324bd0ea",
    SOURCE: "bba4b40aa99ed466c116b54a87462088775680ac2615a616b1f7d26a3d2933fe",
    GRAPH: "81b1db15b4918ceea8cc2b7188d54defb208258718f63745ec54ab464791c6ce",
    v1.PROJ/"index.json": "62e18e31972292dc53491e7993103a7c25db873eae0696e4fb610a2c65066dda",
}
ARMS = ("frozen", "base115", "old115", "expanded115", "base108", "expanded108")
TRAIN = ("old115", "expanded115", "expanded108")
GROUPS = ("117", "118", "119", "119_unscored")
SUBSETS = ("all", "old_named", "named", "new_named", "no_notice", *map(str, range(8)))
COMPARISONS = {
    "coverage": ("old115", "expanded115"),
    "history": ("expanded115", "expanded108"),
    "prior_notice": ("base115", "old115"),
    "notice115": ("base115", "expanded115"),
    "notice108": ("base108", "expanded108"),
    "vs_frozen": ("frozen", "expanded108"),
}
KEYS = ("id", "family", "previously_scored", "sunday", "weeks", "origin", "prior", "age_band", "old_mask", "mask")
ERRORS = ("miss", "false_alarm")
check, digest, table, writer, day, iso = v1.check, v1.digest, v1.table, v1.writer, v1.day, v1.iso
read, save, hashes, verify = v1.read, v1.save, v1.hashes, v1.verify


def groups(bid, seen):
    return ("119", "119_unscored") if bid.endswith("-119") and str(seen) == "0" else (bid[-3:],)


def select(rows):
    """Choose each span's representative before observing weekly exposure, events or censoring."""
    candidates, test, short, long = {}, set(), {}, {}
    for r in rows:
        bid, fam, c, role = r["id"], r["family"], int(r["congress"]), r["role"]
        check(bid not in candidates and fam and bid.endswith("-"+str(c)) and 108 <= c <= 119 and
              role == ("train" if c <= 116 else "test") and r["previously_scored"] in ("0", "1"), "Bad roster")
        candidates[bid] = r
        if role == "test":
            test.add(fam)
        else:
            long[fam] = min(bid, long.get(fam, bid))
            if c >= 115:
                short[fam] = min(bid, short.get(fam, bid))
    check(not test.intersection(long), "Shared training family")
    return candidates, set(short.values()), set(long.values())


def projections():
    return [v1.PROJ/f"BILLSTATUS-{c}-{k}.jsonl" for c in range(108, 120) for k in ("hr", "s")]


def stops(roster):
    out = {}
    for path in projections():
        for r in v1.records(path):
            bid = r["id"]
            if bid in roster:
                check(bid not in out and r["intro"] == roster[bid]["intro"], "Projection mismatch")
                out[bid] = min((day(r[k]) for k in ("first", "floor") if r[k]), default=None)
    check(out.keys() == roster.keys(), "Missing projection")
    return out


def load_notices(paths):
    found = defaultdict(set)
    for path in paths:
        for r in table(path):
            a, d, kind = day(r["available"]), day(r["meeting"]), r["kind"]
            check(a < d and r["event"] and kind in v1.BITS, "Invalid notice")
            found[r["id"]].add((a, d, kind))
    return found


def rows_for(bid, intro, stop, actions, old, expanded):
    old_mask = v1.masks(intro, old)
    for d, (state, age, mask), y in v1.weeks(intro, int(bid[-3:]), stop, actions, expanded):
        old_value = old_mask.get(d, 0)
        check((old_value & mask) == old_value, "Lost notice visibility")
        yield d, (state, age, old_value, mask), y


def coverage(stats, rows):
    stats["selected"] += 1
    stats["bills"] += int(bool(rows))
    stats["no_week"] += int(not rows)
    stats["weeks"] += len(rows)
    stats["old_named"] += sum(int(x[-2] > 0) for _, x, _ in rows)
    stats["named"] += sum(int(x[-1] > 0) for _, x, _ in rows)
    stats["new_named"] += sum(int(x[-1] > 0 and not x[-2]) for _, x, _ in rows)
    stats["type_changed"] += sum(int(x[-2] > 0 and x[-2] != x[-1]) for _, x, _ in rows)


def prepare(dest, *, graph_count=144388, candidate_count=111953):
    roster, short, long = select(table(SOURCE))
    graph = {r["id"]: r for r in table(GRAPH)}
    check(len(graph) == graph_count and len(roster) == candidate_count, "Unexpected candidate inventory")
    for bid, r in roster.items():
        g = graph[bid]
        check(all(g[k] == r[k] for k in ("family", "role", "previously_scored")), "Graph mismatch")
        if r["role"] == "test" and r["previously_scored"] == "0":
            check(g["previously_listed"] == "0", "Previous listing in unscored IDs")
    del graph
    limit = stops(roster)
    actions = defaultdict(set)
    for r in table(EVENTS):
        if r["id"] in roster:
            check(r["kind"] in ("hearing", "markup", "consideration", "order", "referral"), "Unknown activity")
            actions[r["id"]].add((day(r["day"]), r["kind"]))
    prior, expanded = load_notices(LEGACY), load_notices(NOTICES)
    check(all(rows <= expanded.get(bid, set()) for bid, rows in prior.items()), "Expanded notice gap")
    train, test = defaultdict(Counter), defaultdict(Counter)
    counts, positive = Counter(), Counter()
    with (dest/"features.tsv").open("x") as x, (dest/"labels.tsv").open("x") as y, \
            (dest/"representatives.tsv").open("x") as ids:
        features, labels = writer(x, KEYS), writer(y, ("id", "positive_sundays"))
        reps = writer(ids, ("id", "family", "span115", "span108", "weeks"))
        for bid, r in sorted(roster.items()):
            term = r["congress"]
            training = r["role"] == "train"
            if training:
                train[term]["source"] += 1
                if bid not in short and bid not in long:
                    continue
            origin = "hr" if bid.startswith("hr") else "s"
            rows = list(rows_for(bid, day(r["intro"]), limit[bid], actions[bid], prior[bid], expanded[bid]))
            if training:
                reps.writerow((bid, r["family"], int(bid in short), int(bid in long), len(rows)))
                for span, active in [("115", bid in short), ("108", bid in long)]:
                    if active:
                        coverage(train["span"+span+"/"+term], rows)
                        coverage(train["span"+span], rows)
                arms = (TRAIN[:2] if bid in short else ()) + (TRAIN[2:] if bid in long else ())
                for _, (state, age, old, new), outcome in rows:
                    for tag in arms:
                        key = tag, origin, state, age, old if tag == "old115" else new
                        counts[key] += 1
                        positive[key] += outcome
            else:
                for group in groups(bid, r["previously_scored"]):
                    coverage(test[group], rows)
                if not rows:
                    continue
                for start, n, values in v1.compact(rows):
                    features.writerow((bid, r["family"], r["previously_scored"], iso(start), n, origin, *values))
                labels.writerow((bid, "|".join(iso(t) for t, _, outcome in rows if outcome) or "NA"))
    with (dest/"train.tsv").open("x") as f:
        out = writer(f, ("arm", "origin", "prior", "age_band", "mask", "n", "y"))
        for key, n in sorted(counts.items()):
            out.writerow((*key, n, positive[key]))
    save(dest/"coverage.json", dict(train=train, test=test, candidates=len(roster), shared_reps=len(short & long),
                                    changed_reps=len(short-long), distinct_training_bills=len(short | long)))


def fit(dest):
    counts = defaultdict(dict)
    for r in table(PREP/"train.tsv"):
        key = v1.cell(r)
        check(key not in counts[r["arm"]], "Repeated training cell")
        counts[r["arm"]][key] = int(r["n"]), int(r["y"])
    check(set(counts) == set(TRAIN), "Missing training arm")
    models = {tag: v1.model(cells) for tag, cells in counts.items()}
    with (dest/"model.tsv").open("x") as f:
        output = writer(f, ("arm", "origin", "prior", "age_band", "mask", "base", "enhanced", "n", "y", "adjusted"))
        for tag in TRAIN:
            for key, result in sorted(models[tag].items()):
                check(models["old115"][key][0] == models["expanded115"][key][0], "Mismatched 115–116 base")
                output.writerow((tag, *key, *result))


def estimates(r, cells):
    old = (*v1.cell(r)[:3], int(r["old_mask"]))
    expanded = v1.cell(r)
    return (cells["frozen", old][1], *cells["old115", old], cells["expanded115", expanded][1],
            *cells["expanded108", expanded])


def predict(dest):
    cells = {}
    for path in (FROZEN, FIT/"model.tsv"):
        for r in table(path):
            key = r.get("arm", "frozen"), v1.cell(r)
            check(key not in cells, "Duplicate fitted cell")
            cells[key] = r["base"], r["enhanced"]
    check(len(cells) == 288*4, "Missing fitted cell")
    with (dest/"forecasts.tsv").open("x") as f:
        output = writer(f, (*KEYS, *ARMS))
        for r in table(PREP/"features.tsv"):
            output.writerow((*[r[k] for k in KEYS], *estimates(r, cells)))


def logloss(pred, y):
    p = max(1e-12, min(1-1e-12, pred))
    return -log(p) if y else -log(1-p)


def subsets(old, new):
    yield "all"
    yield str(new)
    if old:
        yield "old_named"
    if new:
        yield "named"
        if not old:
            yield "new_named"
    else:
        yield "no_notice"


class Summary:
    """Run-length sums for metrics, and residual totals by Sunday and family."""

    def __init__(self, clustered=False):
        self.n = self.y = 0
        self.arms = {k: Counter() for k in ARMS}
        self.pairs = {k: Counter() for k in COMPARISONS}
        self.clusters = {g: defaultdict(Counter) for g in ("week", "family")} if clustered else {}

    def update(self, family, start, n, offsets, p, stats):
        y = len(offsets)
        self.n += n
        self.y += y
        for arm in ARMS:
            self.arms[arm].update(stats[arm])
        for pair, (left, right) in COMPARISONS.items():
            self.pairs[pair]["changed"] += n * (p[left] != p[right])
        if self.clusters:
            f = self.clusters["family"][family]
            f["n"] += n
            for name, (left, right) in COMPARISONS.items():
                f[name] += stats[left]["brier"] - stats[right]["brier"]
            zero = {k: p[a]**2-p[b]**2 for k, (a, b) in COMPARISONS.items()}
            one = {k: (p[a]-1)**2-(p[b]-1)**2 for k, (a, b) in COMPARISONS.items()}
            for i in range(n):
                block = self.clusters["week"][start+7*i]
                block["n"] += 1
                block.update(one if i in offsets else zero)

    def report(self):
        n = self.n
        obj = dict(n=n, events=self.y, prevalence=self.y/n if n else None, arms={}, pairs={})
        if not n:
            return obj
        for name, data in self.arms.items():
            obj["arms"][name] = dict(mean_p=data["mean_p"]/n, brier=data["brier"]/n,
                                     logloss=data["logloss"]/n, misses=data["misses"],
                                     false_alarms=data["false_alarms"],
                                     accuracy=1-(data["misses"]+data["false_alarms"])/n)
        for name, (left, right) in COMPARISONS.items():
            gain = obj["arms"][left]["brier"] - obj["arms"][right]["brier"]
            pair = obj["pairs"][name] = dict(gain=gain, changed=self.pairs[name]["changed"])
            for axis, blocks in self.clusters.items():
                obj[axis+"_clusters"] = len(blocks)
                totals = {k: (b["n"], b[name]) for k, b in blocks.items()}
                check(abs(fsum(v for _, v in totals.values())/n-gain) < 1e-10, "Cluster mean drift")
                pair[axis+"_ci95"] = v1.ci(totals, gain, n)
        return obj


def metrics(n, positives, p):
    check(0 <= positives <= n and 0 <= p <= 1, "Invalid observation")
    negatives = n-positives
    return dict(mean_p=n*p, brier=positives*(1-p)**2+negatives*p**2,
                logloss=positives*logloss(p, 1)+negatives*logloss(p, 0),
                misses=positives if p < .5 else 0, false_alarms=negatives if p >= .5 else 0)


def errors(best, group, row, start, n, offsets, p):
    """One extreme of each kind. Equal loss chooses canonical bill ID then the earlier Sunday."""
    miss = p < .5
    kind = "miss" if miss else "false_alarm"
    count = len(offsets) if miss else n-len(offsets)
    if not count:
        return
    offset = min(offsets) if miss else next(i for i in range(n) if i not in offsets)
    rank = (-(p-int(miss))**2, row["id"], start+7*offset)
    key = group, kind
    old = best.get(key)
    ties = count + (old["ties"] if old and rank[0] == old["rank"][0] else 0)
    if not old or rank < old["rank"]:
        best[key] = dict(rank=rank, row=row, ties=ties)
    elif rank[0] == old["rank"][0]:
        old["ties"] = ties


def score(dest):
    labels = {}
    for r in table(PREP/"labels.tsv"):
        check(r["id"] not in labels, "Repeated bill")
        labels[r["id"]] = set() if r["positive_sundays"] == "NA" else {
            day(v) for v in r["positive_sundays"].split("|")}
    totals = {c: {s: Summary(s == "all") for s in SUBSETS} for c in GROUPS}
    best, ends = {}, {}
    with (dest/"cases.tsv").open("x") as f:
        out = writer(f, (*KEYS, *ARMS, "positive_offsets"))
        for r in table(PRED/"forecasts.tsv"):
            bid, start, n = r["id"], day(r["sunday"]), int(r["weeks"])
            check(bid in labels and n >= 1 and ends.get(bid, start) == start and start % 7 == 0,
                  "Unmatched or overlapping case")
            ends[bid] = start + 7*n
            consumed = {t for t in labels[bid] if start <= t < ends[bid] and t % 7 == 0}
            offsets = {(t-start)//7 for t in consumed}
            labels[bid] -= consumed
            p = {k: float(r[k]) for k in ARMS}
            stats = {k: metrics(n, len(offsets), v) for k, v in p.items()}
            for group in groups(bid, r["previously_scored"]):
                for level in subsets(int(r["old_mask"]), int(r["mask"])):
                    totals[group][level].update(r["family"], start, n, offsets, p, stats)
                errors(best, group, r, start, n, offsets, p["expanded108"])
            out.writerow((*[r[k] for k in (*KEYS, *ARMS)], "|".join(map(str, sorted(offsets))) or "NA"))
    check(labels.keys() == ends.keys() and not any(labels.values()), "Unconsumed event or bill")
    summary = {c: {s: g.report() for s, g in terms.items()} for c, terms in totals.items()}
    for group, terms in summary.items():
        check(terms["all"]["n"] == sum(terms[str(k)]["n"] for k in range(8)), "Mask count mismatch")
        check(terms["all"]["n"] == terms["named"]["n"] + terms["no_notice"]["n"], "Notice count")
    save(dest/"summary.json", summary)
    save(dest/"selected.json", {group: {k: best.get((group, k)) for k in ERRORS} for group in GROUPS})


def source_pins():
    pins = dict(PIN)
    verify(pins)
    index = read(v1.PROJ/"index.json")["files"]
    pins.update({p: index[p.name] for p in projections()})
    for path in NOTICES:
        receipt = path.parent/"manifest.json"
        pins[path] = read(receipt)["hashes"][path.name]
        pins[receipt] = digest(receipt)
    meta = SOURCE.parent/"manifest.json"
    pins[meta] = digest(meta)
    for p in (SOURCE, GRAPH):
        check(read(meta)["outputs"][str(p)] == pins[p], "Roster changed")
    verify(pins)
    return {str(p): h for p, h in pins.items()}


def trace(dest):
    """After scoring, replay all error slots from the original action and announcement dates."""
    selected, summary = read(SCORED/"selected.json"), read(SCORED/"summary.json")
    ids = {v["row"]["id"] for group in selected.values() for v in group.values() if v}
    roster = {r["id"]: r for r in table(SOURCE) if r["id"] in ids}
    limit = stops(roster)
    acts, notices = defaultdict(list), defaultdict(list)
    for r in table(EVENTS):
        if r["id"] in ids:
            acts[r["id"]].append((day(r["day"]), r["kind"], r["panel"]))
    for archive, paths in [("old", LEGACY), ("expanded", NOTICES)]:
        for path in paths:
            for r in table(path):
                if r["id"] in ids:
                    notices[r["id"]].append((day(r["meeting"]), day(r["available"]), r["kind"],
                                             archive, path.parent.name, r["event"]))
    keys = ("group", "kind", "n", "error_count", "ties", "status", "id", "sunday", "horizon_end",
            "observed", "p", "loss", "first_event", "stop", "old_mask", "mask", "actions",
            "notices", "date_check", "url")
    with (dest/"errors.tsv").open("x") as f:
        output = writer(f, keys)
        for group in GROUPS:
            totals = summary[group]["all"]
            for kind in ERRORS:
                report_key = "misses" if kind == "miss" else "false_alarms"
                n = totals["n"]
                errors_n = totals["arms"]["expanded108"][report_key] if n else 0
                result = selected[group][kind]
                check(bool(result) == bool(errors_n), "Missing or unexpected error slot")
                if result is None:
                    output.writerow((group, kind, n, 0, 0, "empty", *(["NA"]*(len(keys)-6))))
                    continue
                loss, bid, start = result["rank"]
                row = result["row"]
                p, y, end = float(row["expanded108"]), int(kind == "miss"), start+7
                intro, stop = day(roster[bid]["intro"]), limit[bid]
                check(bid == row["id"] and group in groups(bid, roster[bid]["previously_scored"]) and
                      start % 7 == 0 and intro <= start and (stop is None or start < stop) and
                      day(row["sunday"]) <= start < day(row["sunday"])+7*int(row["weeks"]) and
                      (p < .5) == bool(y) and -loss == (p-y)**2, "Misclassified extreme")
                events, matches, records = [], [], []
                for d, k, panel in sorted(acts[bid]):
                    if start < d <= end:
                        use = (stop is None or d <= stop) and k != "referral"
                        events.append(f"{iso(d)}/{panel}/{k}/{'counted' if use else 'excluded'}")
                        if use:
                            matches.append(d)
                mask = {"old": 0, "expanded": 0}
                for m, a, k, archive, chamber, event in sorted(notices[bid]):
                    if start < m <= end:
                        active = intro <= a < start
                        if active:
                            mask[archive] |= v1.BITS[k]
                        records.append(f"{archive}/{chamber}/{event}/{iso(a)}/{iso(m)}/{k}/"
                                       + ("used" if active else "excluded"))
                ok = (bool(matches) == bool(y) and mask["old"] == int(row["old_mask"]) and
                      mask["expanded"] == int(row["mask"]))
                leg, c = bid.split("-")
                typ, number = ("house-bill", leg[2:]) if leg.startswith("hr") else ("senate-bill", leg[1:])
                url = f"https://www.congress.gov/bill/{c}th-congress/{typ}/{number}/all-actions"
                output.writerow((group, kind, n, errors_n, result["ties"], "reviewed", bid, iso(start), iso(end),
                                 y, p, -loss, iso(matches[0]) if matches else "NA", iso(stop) if stop else "NA",
                                 row["old_mask"], row["mask"], "|".join(events) or "NA",
                                 "|".join(records) or "NA", "pass" if ok else "mismatch", url))


def sandbox(phase, files, dest):
    command = ["docker", "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
               "--security-opt", "no-new-privileges"]
    for p in sorted({CODE, v1.CODE, *map(Path, files)}):
        command += ["--mount", f"type=bind,source={p.resolve(strict=True)},target=/study/{p},readonly"]
    dest.mkdir(parents=True, exist_ok=False)
    with (W/(phase+".log")).open("x") as log_file:
        args = command + ["--mount", f"type=bind,source={dest.resolve()},target=/study/out",
                          v1.IMAGE, "-O", str(CODE), "_"+phase]
        print(v1.stamp(), args, file=log_file, flush=True)
        done = subprocess.run(args, stdout=log_file, stderr=subprocess.STDOUT)
        print(v1.stamp(), done.returncode, file=log_file)
        done.check_returncode()


def registered(main, weekly_hash):
    check(main.get("version") == "expanded-agenda-v2" and main.get("image") == v1.IMAGE and
          main.get("release_eligible") is False and main.get("inputs", {}).get(str(REG)) == weekly_hash,
          "Main registration binding")


def guard(main_hash):
    record = read(REG)
    check(record["version"] == VERSION and record["image"] == v1.IMAGE and record["release_eligible"] is False,
          "Invalid weekly registration")
    verify(record["code"])
    verify(record["prepared"])
    verify(record["inputs"])
    check(digest(MAIN) == main_hash, "Changed main registration")
    registered(read(MAIN), digest(REG))
    head = subprocess.check_output(["git", "rev-parse", "@{upstream}"], text=True).strip()
    check(head == subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(), "Unpushed HEAD")
    public = {str(DOCS/"weekly-registration.json"): digest(REG), str(DOCS/"registration.json"): main_hash}
    verify(public)
    for p, h in {**record["code"], **public}.items():
        check(sha256(subprocess.check_output(["git", "show", f"{head}:{p}"])).hexdigest() == h,
              "Unpushed weekly code or plan")
    return dict(weekly=digest(REG), main=main_hash, pushed=head)


def launch(phase, main_hash):
    if phase == "prepare":
        pins = source_pins()
        code = hashes([CODE, TEST, PLAN, v1.CODE])
        sandbox("prepare", pins, PREP)
        verify(pins)
        verify(code)
        prepared = hashes(sorted(PREP.iterdir()))
        save(REG, dict(version=VERSION, utc=v1.stamp(), inputs=pins, code=code, image=v1.IMAGE,
                       prepared=prepared, train={"short": [115, 116], "long": list(range(108, 117))},
                       test=list(GROUPS), arms=list(ARMS), gain_left_minus_right=COMPARISONS,
                       last_date=iso(v1.END), retrospective=True, release_eligible=False,
                       externally_timestamped=False))
        with (DOCS/"weekly-registration.json").open("xb") as fh:
            fh.write(REG.read_bytes())
        print(REG, digest(REG))
        return
    binding = guard(main_hash)
    if phase == "fit":
        save(W/"fit-start.json", dict(utc=v1.stamp(), **binding))
        sandbox("fit", [PREP/"train.tsv"], FIT)
        fitted = hashes([FIT/"model.tsv", FROZEN])
        sandbox("predict", [PREP/"features.tsv", FIT/"model.tsv", FROZEN], PRED)
        verify(fitted)
        check(guard(main_hash) == binding, "Changed binding")
        save(LOCK, dict(utc=v1.stamp(), **binding, fitted=fitted, forecasts=hashes([PRED/"forecasts.tsv"])))
        print(LOCK, digest(LOCK))
        return
    lock = read(LOCK)
    check(all(lock[k] == v for k, v in binding.items()), "Forecast lock mismatch")
    verify(lock["fitted"])
    verify(lock["forecasts"])
    key = digest(LOCK)
    if phase == "score":
        sandbox("score", [PRED/"forecasts.tsv", PREP/"labels.tsv"], SCORED)
        verify(lock["forecasts"])
        verify(read(REG)["prepared"])
        check(key == digest(LOCK), "Changed forecast lock")
        save(W/"score-hashes.json", dict(forecast_lock=key, scores=hashes(sorted(SCORED.iterdir()))))
        print(W/"score-hashes.json", digest(W/"score-hashes.json"))
        return
    check(phase == "trace", "Invalid phase")
    post = read(W/"score-hashes.json")
    check(post["forecast_lock"] == key, "Mismatch between scores and forecasts")
    verify(post["scores"])
    sandbox("trace", [SCORED/"selected.json", SCORED/"summary.json", SOURCE, EVENTS,
                      *NOTICES, *LEGACY, *projections()], TRACE)
    verify(post["scores"])
    verify(read(REG)["inputs"])
    save(W/"trace-hashes.json", dict(score_lock=digest(W/"score-hashes.json"), trace=hashes(sorted(TRACE.iterdir()))))
    print(W/"trace-hashes.json", digest(W/"trace-hashes.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = {"prepare": prepare, "fit": fit, "predict": predict, "score": score, "trace": trace}
    parser.add_argument("phase", choices=["prepare", "fit", "score", "trace", *["_"+k for k in tasks]])
    parser.add_argument("--main-hash")
    args = parser.parse_args()
    if args.phase.startswith("_"):
        tasks[args.phase[1:]](Path("out"))
    else:
        launch(args.phase, args.main_hash)
