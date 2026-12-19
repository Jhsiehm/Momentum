"""Summarize already locked 90-day forecasts by overlapping title and policy groups.

No fitting, selection by model performance, or claim of subgroup significance.
The same bill may belong to several groups within a target. A category's
direct offset is one conditional log-odds component, never its total effect.
"""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from math import fsum, isclose, isfinite, sqrt
from pathlib import Path
from typing import NamedTuple


ARMS = ("current", "hierarchy", "type_only", "specific")
PAIRS = (("hierarchy", "current"), ("type_only", "current"), ("hierarchy", "type_only"),
         ("specific", "current"), ("specific", "hierarchy"))
COHORTS = {"fresh": (119,), "historical": (117, 118)}
STAGES = ("intro", "committee", "floor", "first", "second", "resolve", "day30",
          "intro_next", "committee_next")
GROUPS = ("all", "policy", "type", "policy_type", "issue", "action", "region", "subregion",
          "area", "country", "country_action", "policy_type_action")
FOCUS_COUNTRIES = ("China", "Taiwan", "Ukraine", "Russia", "Iran")
FOCUS_ACTIONS = ("Trade / Export bans", "Trade / Export controls and licensing",
                 "Spending / Appropriations", "Spending / Making appropriations",
                 "Spending / Authorization of appropriations")
NA = "NA"
ALL = ("all", "All bills")
METRICS = [a+"_"+stat for a in ARMS for stat in ("brier", "accuracy")]
DELTAS = [a+"_minus_"+b for a, b in PAIRS]
FIELDS = ["cohort", "stage", "group", "level", "train_n", "train_events", "specific_offset",
          "n", "events", "families", "rate", "wilson_low", "wilson_high", "sparse", "supported",
          *METRICS, *DELTAS]


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    h = sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(2**20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def table(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t", strict=True)
        check(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames), "Bad header")
        for r in reader:
            check(None not in r and None not in r.values(), "Incomplete TSV row")
            yield r


def wilson(n, events):
    """Marginal 95% Wilson score interval for a binary rate, without cluster adjustment."""
    check(0 <= events <= n, "Impossible rate")
    if not n:
        return NA, NA
    z = 1.959963984540054
    half = z * sqrt(events*(1-events/n) + z*z/4)
    mid = events + z*z/2
    return (0. if not events else (mid-half)/(n+z*z),
            1. if events == n else (mid+half)/(n+z*z))


def term_key(term):
    group, sep, level = term.partition(" / ")
    check(sep and level.strip() and group in
          {"issue", "action", "area", "country", "region", "subregion", "pair"}, "Invalid title term")
    return ("country_action" if group == "pair" else group, level)


def groups(policy, mechanism, terms):
    """Only use same-field pair labels, never a product of all countries and actions."""
    check(policy and mechanism and " | " not in policy and " | " not in mechanism, "Ambiguous metadata")
    cell = policy+" | "+mechanism
    yield ALL
    yield "policy", policy
    yield "type", mechanism
    yield "policy_type", cell
    for key in terms:
        yield key
        if key[0] == "action":
            yield "policy_type_action", cell+" | "+key[1]


def offsets(model):
    """Return the actual single coefficient, or no entry when there is no such level."""
    arm = model["arms"]["specific"]
    coef = arm["coef"][1+len(model["columns"]):]
    check(len(coef) == len(arm["levels"]) == len(arm["support"]), "Bad offset dimensions")
    result = {}
    for level, value, count in zip(arm["levels"], coef, arm["support"]):
        kind, *parts = level
        check(kind in ("policy", "type", "cell", "detail") and len(parts) == (2 if kind == "cell" else 1),
              "Unsupported model level")
        if kind == "detail":
            key = term_key(parts[0])
        else:
            key = ("policy_type" if kind == "cell" else kind, " | ".join(parts))
        check(key not in result and isfinite(value) and count >= (5 if kind == "detail" else 1),
              "Invalid fitted offset")
        result[key] = (value, count)
    return result


class Case(NamedTuple):
    family: str
    y: int
    loss: tuple
    correct: tuple


def case(row):
    check(row["observed"] in ("0", "1") and row["family"].strip(), "Invalid observation")
    y = int(row["observed"])
    probs = [float(row[k]) for k in ARMS]
    check(all(0 <= v <= 1 for v in probs), "Invalid probability")
    return Case(row["family"], y, tuple((v-y)**2 for v in probs), tuple((v >= .5) == y for v in probs))


def summarize(rows):
    n = len(rows)
    events = sum(r.y for r in rows)
    families = len({r.family for r in rows})
    lo, hi = wilson(n, events)
    sparse = min(events, n-events) < 10
    ret = dict(n=n, events=events, families=families, rate=events/n if n else NA, wilson_low=lo,
               wilson_high=hi, sparse=int(sparse), supported=int(not sparse and n >= 100 and families >= 50))
    if not n:
        return dict(ret, **dict.fromkeys(METRICS+DELTAS, NA))
    for index, name in enumerate(ARMS):
        ret[name+"_brier"] = fsum(r.loss[index] for r in rows)/n
        ret[name+"_accuracy"] = sum(r.correct[index] for r in rows)/n
    for a, b in PAIRS:
        i, j = ARMS.index(a), ARMS.index(b)
        ret[a+"_minus_"+b] = fsum(r.loss[i]-r.loss[j] for r in rows)/n
    return ret


def bound_files(root):
    """Verify membership in the registration and forecast lock across different mount paths."""
    registration = root/"registration.json"
    lock = load(root/"forecast-lock.json")
    check(digest(registration) == lock["registration"], "Changed registration")
    reg = load(registration)
    check(reg["version"] == "stage-hierarchy-v1" and reg["release_eligible"] is False, "Wrong study")
    files = {}
    # The registration also contains the previous study's partition train/test files.
    # Anchor to the single registered hierarchy title table, independent of mount path.
    anchors = [k for k in reg["inputs"] if k.endswith("/partition/fine.tsv")]
    check(len(anchors) == 1, "Expected one registered title table")
    base = str(Path(anchors[0]).parent.parent)
    for prefix, pins, names in (("partition", reg["inputs"], ("fine.tsv", "train.jsonl", "test.jsonl")),
                                ("fit", lock["files"], [s+"/model.json" for s in STAGES])):
        for name in names:
            label = prefix+"/"+name
            key = base+"/"+label
            check(key in pins and digest(root/label) == pins[key], "Changed input "+label)
            files[label] = pins[key]
    scores = load(root/"results/hashes.json")
    for name in ["summary.json", *(s+".tsv" for s in STAGES)]:
        check(digest(root/"results"/name) == scores[name], "Changed score "+name)
        files["results/"+name] = scores[name]
    files["forecast-lock.json"] = digest(root/"forecast-lock.json")
    return files


def index(part):
    terms = {}
    levels = {("country_action", place+" / "+action) for place in FOCUS_COUNTRIES for action in FOCUS_ACTIONS}
    for row in table(part/"fine.tsv"):
        bid, raw = row["id"], json.loads(row["terms"])
        check(bid not in terms and isinstance(raw, list) and raw == sorted(set(raw)), "Duplicate title label")
        terms[bid] = tuple(map(term_key, raw))
        levels.update(terms[bid])
    counts, events = Counter(), Counter()
    held = defaultdict(dict)
    seen, metadata = set(), {}
    for role, periods in (("train", (115, 116)), ("test", (117, 118, 119))):
        with (part/(role+".jsonl")).open(encoding="utf-8") as stream:
            for line in stream:
                r = json.loads(line)
                stage, bid, c = r["stage"], r["id"], r["congress"]
                check(stage in STAGES and c in periods and bid.endswith("-"+str(c)) and (stage, bid) not in seen,
                      "Duplicate case or invalid window")
                seen.add((stage, bid))
                check(terms[bid] == tuple(map(term_key, r["fine"])), "Changed title terms")
                names = r["policy"], r["bill_type"]
                check(metadata.setdefault(bid, names) == names, "Bill changes groups across targets")
                keys = list(groups(*names, terms[bid]))
                levels.update(keys)
                if role == "train":
                    check(type(r["y"]) is int and r["y"] in (0, 1), "Bad training outcome")
                    for key in keys:
                        counts[stage, key] += 1
                        events[stage, key] += r["y"]
                else:
                    check("y" not in r, "Labels in prediction inputs")
                    held[stage][bid] = c, r["family"], r["checkpoint"], *names
    return terms, sorted(levels, key=lambda k: (GROUPS.index(k[0]), k[1])), counts, events, held


def scores(root, terms, levels, counts, events, held):
    doc = load(root/"results/summary.json")
    check(doc["version"] == "stage-hierarchy-v1" and doc["mode"] == "retrospective"
          and doc["release_eligible"] is False, "Wrong result scope")
    expected = {(c["id"], r["id"]): r for c in doc["cohorts"] for r in c["stages"]}
    for stage in STAGES:
        model = load(root/"fit"/stage/"model.json")
        check(model["stage"] == stage and model["train_n"] == counts[stage, ALL]
              and model["train_events"] == events[stage, ALL], "Misaligned training population")
        direct = offsets(model)
        check(all(counts[stage, k] == n for k, (_, n) in direct.items()), "Wrong group support")
        data = defaultdict(list)
        for r in table(root/"results"/(stage+".tsv")):
            bid, c = r["id"], int(r["congress"])
            check(r["stage"] == stage and held[stage].pop(bid) ==
                  (c, r["family"], r["checkpoint"], r["policy"], r["bill_type"]), "Incorrect case join")
            name = "fresh" if c == 119 else "historical"
            obs = case(r)
            for key in groups(r["policy"], r["bill_type"], terms[bid]):
                data[name, key].append(obs)
        check(not held[stage], "Missing predictions")
        for name in COHORTS:
            for key in levels:
                result = summarize(data.get((name, key), []))
                if key == ALL:
                    check_overall(result, expected[name, stage])
                yield dict(cohort=name, stage=stage, group=key[0], level=key[1],
                           train_n=counts[stage, key], train_events=events[stage, key],
                           specific_offset=direct[key][0] if key in direct else NA, **result)


def check_overall(observed, expected):
    check(all(observed[k] == expected[k] for k in ("n", "events", "families")), "Wrong cohort size")
    for a in ARMS:
        if observed["n"]:
            check(all(isclose(observed[a+"_"+k], expected[a][k], abs_tol=1e-12, rel_tol=1e-12)
                      for k in ("brier", "accuracy")), "Wrong overall metric")
        else:
            check(expected[a] is None, "Metric for an empty cohort")


def display(v):
    return format(v, ".12g") if isinstance(v, float) else v


def build(root, out):
    files = bound_files(root)
    data = index(root/"partition")
    out.mkdir(exist_ok=True)
    check(not any(out.iterdir()), "Output directory must be empty")
    path = out/"category-scores.tsv"
    tally = {name: Counter(rows=0, nonempty=0, supported=0) for name in COHORTS}
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for item in scores(root, *data):
            tally[item["cohort"]].update(rows=1, nonempty=int(item["n"] > 0), supported=item["supported"])
            writer.writerow({k: display(v) for k, v in item.items()})
    meta = dict(version="stage-hierarchy-categories-v1", release_eligible=False, fits=0, mode="retrospective",
                cohorts=COHORTS, counts=tally, distinct_levels=Counter(k[0] for k in data[1]), inputs=files,
                missing=NA, definition="Every distinct title feature in the 115–119 inventory, policy and type "
                "memberships in selected cases, their observed action intersections, and listed focus pairs. "
                "Categories overlap. Counts pool all observations in that cohort and target. A pair requires "
                "an explicit same-title term. No direct policy × type × action offset is fitted.",
                focus_countries=FOCUS_COUNTRIES, focus_actions=FOCUS_ACTIONS,
                metrics="Rate is observed events divided by cases. Wilson bounds are nominal 95% for the "
                "event rate, ignoring family clustering. Brier is mean squared probability error. Accuracy "
                "uses 0.5 inclusive. Paired differences are first minus second Brier. Negative favors first. "
                "No subgroup significance tests. Values use 12 significant digits.",
                flags="Sparse if either outcome has fewer than 10 observations. Supported requires 100 cases, "
                "50 families and 10 of each outcome. This is a descriptive count screen. The direct specific "
                "log-odds coefficient is NA if absent. Empty cells have zero counts and NA metrics.",
                source_sha256=digest(Path(__file__)), sha256=digest(path))
    with (out/"manifest.json").open("x", encoding="utf-8") as f:
        json.dump(meta, f, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps(tally, sort_keys=True), meta["sha256"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("run", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    build(args.run, args.output)
