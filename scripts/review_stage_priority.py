"""No-fit review of the dated priority and scheduling comparison.

The reviewers depend only on Python and NumPy. No producer or optimizer module
is imported. The historical replay also checks the previous study's digests.
"""
import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
import json
from math import cos, floor, fsum, isfinite, pi, sin
from pathlib import Path
from sys import intern

import numpy as np

if __package__:
    from . import review_stage_hierarchy as historical
else:
    import review_stage_hierarchy as historical


old = historical.old
check, close, STAGES = historical.check, historical.close, historical.STAGES
PRIOR = {
    "fit": "3bfe853897c239db6b21ed5a9e29a44f09c4668e2419ff5b8878099433eee2bc",
    "results": "b4aeddcec80fbbfb3986768554d4f29e3ebe2a90c927da3176917761fb40b941",
    "partition": "cb67df407c690783d1e3e3f9b9c0cd474849bf73a138e1adb02a767302bc36ec",
}
SHORT = ("short_intro", "short_committee")
EXPERIMENT = "stage-priority-v1"
COHORTS = {name: STAGES for name in ("fresh", "returning", "prior119", "historical")}
COHORTS.update(late=SHORT, autumn=SHORT)
GROUPS = frozenset(("priority", "coalition", "schedule", "notices"))
ARMS = {"current": set(), "hierarchy": set(), "recommended": GROUPS,
        "seasonal": GROUPS | {"season"}, "full": GROUPS | {"season", "reciprocity"},
        "without_season": GROUPS | {"reciprocity"}}
ARMS.update({"without_"+g: GROUPS-{g} for g in sorted(GROUPS)})
COMPARISONS = {g: ("without_"+g, "recommended", 1.) for g in GROUPS}
COMPARISONS.update(season=("recommended", "seasonal", 1.), reciprocity=("seasonal", "full", 1.),
                   season_conditional=("without_season", "full", 1.),
                   recommended=("hierarchy", "recommended", 1.), full=("hierarchy", "full", 1.),
                   extras=("recommended", "full", 1.), vs_current=("current", "full", 1.),
                   recommended_practical=("hierarchy", "recommended", .98),
                   full_practical=("hierarchy", "full", .98))
PROJECTION = "62e18e31972292dc53491e7993103a7c25db873eae0696e4fb610a2c65066dda"
PRIOR_IDS = "cfb91af17645503ff395691a2c4c8c8bade75f73c9c1ae107f4ec01d6d616d54"
FEATURE_ROWS = "0ab79ee7e3d3cc562a33945cabd0b16f3cd59d2f32035212de9df3a241eb34f6"
HOUSE = "cae9d488545b0950ea41a9aba316d0aa53540688f4e2ae06aa88a45bcb2c90eb"
SEED, DRAWS = 20261220, 10000
FIELDS = {
    "priority": "sponsor_leader leader_cosponsor low_number bipartisan_launch opposition_share "
                "major_party_balance companion_present companion_active companion_passed",
    "schedule": "heard marked_up ordered_report recent_report recent_calendar recent_committee "
                "rule_or_suspension cloture_or_proceed action_burst days_since_committee_log "
                "days_since_calendar_log recent_hearing days_since_hearing_log",
    "coalition": "recent_join_log post_intro_share withdrawal_share prior_coverage prior_passage_mean "
                 "prior_passage_max prior_cross_party_mean prior_reach_mean prior_selectivity_mean "
                 "recurring_backer_share",
    "reciprocity": "prior_forward prior_reverse prior_mutual_share rolling_forward rolling_reverse "
                   "rolling_mutual_share reverse_before_join reverse_within_90 repeat_exchange_share",
    "season": "annual_sin annual_cos election_year august december fiscal_month fiscal_in_window "
              "pre_election post_election post_election_share term_end_120",
    "notices": "posted recent_post current_week next_week",
}
FEATURES = {g+":"+k for g, fields in FIELDS.items() for k in fields.split()}


def prior_files(root):
    """Pin the previous hierarchy's inputs, direct coefficients and scored cases."""
    for part, manifest_hash in PRIOR.items():
        folder = root / part
        path = folder / "hashes.json"
        check(old.file_hash(path) == manifest_hash, "Changed historical "+part)
        saved = old.read_json(path)
        if part == "partition":
            files = ["train.jsonl", "test.jsonl", "truth.jsonl", "inventory.tsv"]
        elif part == "fit":
            files = [stage+"/model.json" for stage in STAGES]
        else:
            files = [stage+".tsv" for stage in STAGES]
        for name in files:
            check(old.file_hash(folder/name) == saved[name], "Changed historical file "+name)


def family_flags(inventory):
    """Exclude previous exposure at *any* target across the entire 115–119 component."""
    joined, earlier, held, published = {}, set(), set(), set()
    for item in inventory:
        bid, family = item["id"], item["family"]
        check(family and bid.endswith("-119") and bid not in joined, "Invalid 119th inventory")
        joined[bid] = family
        if item["prior_family"] == "1":
            earlier.add(family)
        if item["listed_family"] == "1":
            published.add(family)
        if any(item[tag] == "test" for tag in STAGES):
            held.add(family)
    check(not earlier.intersection(held), "Earlier inventory used in 119th replay")
    return {bid: (f, f in earlier, f in held, f in published) for bid, f in joined.items()}


def late_window(row):
    start, end = [date.fromisoformat(row[k]) for k in ("checkpoint", "horizon")]
    check(row["congress"] == 119 and row["id"].endswith("-119")
          and date(2026, 7, 3) <= start <= date(2026, 9, 11)
          and end == start+timedelta(days=90) and end <= date(2026, 12, 10),
          "Wrong later checkpoint or censored horizon")


def frozen_predictions(arm, rows, design):
    """Evaluate intercept, standardized fixed slopes and all applicable old offsets."""
    coefficients = np.asarray(arm["coef"], dtype=float)
    n = design.shape[1] + 1
    check(len(rows) == len(design) and coefficients.shape == (n+len(arm["levels"]),)
          and np.isfinite(coefficients).all(), "Wrong historical dimensions")
    effects = dict(zip(map(tuple, arm["levels"]), coefficients[n:]))
    check(len(effects) == len(arm["levels"]), "Duplicate previous level")
    values = design @ coefficients[1:n] + coefficients[0]
    for i, row in enumerate(rows):
        values[i] += sum(effects.get(g, 0.) for g in historical.memberships(row, "hierarchy"))
    return [old.sigmoid(float(value)) for value in values]


def paired_intervals(families, losses, comparisons, *, seed, draws):
    """Replay pooled family resampling by reweighting each original observation."""
    keys, members = np.unique(families, return_inverse=True)
    count = len(keys)
    check(count and all(keys) and draws >= 2 and comparisons, "Empty or malformed resampling input")
    members = members.ravel()
    arms = list(losses)
    values = np.column_stack(list(losses.values()))
    check(len(values) == len(families) and np.isfinite(values).all() and
          np.all((values >= 0) & (values <= 1)), "Bad case loss")
    pairs = [(arms.index(a), arms.index(b), scale) for a, b, scale in comparisons.values()]
    rng = np.random.Generator(np.random.PCG64(seed))
    estimates = np.zeros((draws, len(pairs)))
    for start in range(0, draws, 53):
        size = min(draws-start, 53)
        picked = rng.choice(count, (size, count), replace=True)
        frequency = np.array([np.bincount(v, minlength=count) for v in picked], dtype=float)
        weights = frequency[:, members]
        means = (weights @ values)/weights.sum(axis=1, keepdims=True)
        for j, (a, b, scale) in enumerate(pairs):
            estimates[start:start+size, j] = scale*means[:, a]-means[:, b]
    estimates.sort(axis=0)
    bounds = []
    for q in (.025, .975):
        position = (draws-1)*q
        j = floor(position)
        bounds.append(estimates[j]+(position-j)*(estimates[j+1]-estimates[j]))
    return dict(zip(comparisons, np.column_stack(bounds).tolist()))


def window(bill, tag):
    """Recompute eligibility and labels from dates, independent of the source builder."""
    if not bill.get("intro") or "reserved number" in bill["flags"]:
        return None
    field = {"short_intro": "intro", "short_committee": "committee",
             "intro_next": "intro", "committee_next": "committee", "day30": "intro"}.get(tag, tag)
    if not bill.get(field) or bill[field] < bill["intro"]:
        return None
    start = date.fromisoformat(bill[field])
    if tag == "day30":
        start += timedelta(days=30)
    end = start + timedelta(days=14 if tag in SHORT else 90)
    if end >= date(1789+2*bill["congress"], 1, 3) or end > date(2026, 12, 10):
        return None
    if tag in ("intro_next", "short_intro"):
        fields = ("committee", "floor", "first")
    elif tag in ("committee_next", "short_committee"):
        fields = ("floor", "first")
    elif tag in ("resolve", "second"):
        fields = ("law",)
    elif tag == "first":
        fields = ("second",)
    else:
        fields = (bill["chamber"].lower(),)
    action = min((date.fromisoformat(bill[k]) for k in fields if bill.get(k)), default=None)
    if action and (action <= start or (tag == "day30" and action == end)):
        return None
    return start.isoformat(), end.isoformat(), int(bool(action and action <= end))


def projection(path):
    check(old.file_hash(path/"index.json") == PROJECTION, "Projection changed")
    pins = old.read_json(path/"index.json")["files"]
    for congress in range(115, 120):
        for chamber in ("hr", "s"):
            name = f"BILLSTATUS-{congress}-{chamber}.jsonl"
            check(old.file_hash(path/name) == pins[name], "Projection changed "+name)
            yield from old.json_lines(path/name)


def selection(previous, v1, source119, path):
    paths = [v1/"source"/role/"families.jsonl" for role in ("train", "test")]+[source119/"families.jsonl"]
    check(tuple(map(old.file_hash, paths)) == historical.FAMILY_INPUTS, "Family inventory changed")
    families = historical.family_components(row for filename in paths for row in old.json_lines(filename))
    flags = family_flags(old.table(previous/"partition/inventory.tsv"))
    check(len(families) == 74254 and len(flags) == 17628, "Wrong family inventory")
    old_components = {fam for bid, fam in families.items() if not bid.endswith("-119")}
    for bid, (fam, prior, _, _) in flags.items():
        check(fam == families[bid] and prior == (fam in old_components), "Wrong component "+bid)
    check(old.file_hash(v1/"prior-ids.txt") == PRIOR_IDS, "November exposure list changed")
    prior = {families[k] for k in (v1/"prior-ids.txt").read_text().splitlines() if k in families}
    later = {fam for k, fam in families.items() if int(k.split("-")[1]) > 116}
    training_inventory = {fam for k, fam in families.items() if int(k.split("-")[1]) <= 116}
    expected, candidates, late = {}, {}, {}
    prior90 = {fam for fam, _, seen, _ in flags.values() if seen}
    for bill in projection(path):
        bid, c = bill["id"], bill["congress"]
        family = families[bid]
        if c == 119 and family not in old_components:
            for tag in STAGES:
                result = window(bill, tag)
                if result and "2026-07-03" <= result[0] <= "2026-09-11":
                    name = "returning" if flags[bid][2] else "fresh"
                    expected[tag, bid] = (name, family, *result)
                    prior90.add(family)
        if family in prior or (c < 117 and family in later) or (c in (117, 118) and family in training_inventory):
            continue
        for tag in SHORT:
            result = window(bill, tag)
            if not result:
                continue
            start = result[0]
            if c in (115, 116):
                rank = sha256(("stage-proxy-v1\n"+bid).encode()).digest()
                key = tag, family
                item = (rank, bid, result)
                if key not in candidates or candidates[key] > item:
                    candidates[key] = item
            elif c in (117, 118) and start[:4] == str(1788+2*c) and "08-01" <= start[5:] <= "12-19":
                expected[tag, bid] = ("autumn", family, *result)
            elif c == 119 and family not in old_components and "2026-09-12" <= start <= "2026-11-26":
                late[tag, bid] = ("late", family, *result)
    for (tag, family), (_, bid, result) in candidates.items():
        expected[tag, bid] = ("train", family, *result)
    expected.update((k, v) for k, v in late.items() if v[1] not in prior90)
    return expected


def extras(row):
    """Flatten grouped numeric columns without using any metadata outside the blocks."""
    blocks = row["blocks"]
    check(set(blocks) == ARMS["full"], "Missing or unexpected block")
    result = {}
    for group, features in blocks.items():
        check(type(features) is dict and features, "Empty feature block")
        for name, value in features.items():
            check(name and ":" not in name and type(value) in (int, float) and isfinite(value),
                  "Malformed priority feature")
            result[group+":"+name] = value
    return result


def standardized(train, test):
    """Independently recover the dictionary, means and population scales solely from training."""
    train_values = [extras(r) for r in train]
    names = sorted(set().union(*(v.keys() for v in train_values)))

    def encode(records):
        return np.array([[row.get(k, 0.) for k in names] for row in records], dtype=float).reshape(-1, len(names))

    a, b = encode(train_values), encode(map(extras, test))
    center, scale = a.mean(axis=0), np.maximum(a.std(axis=0), .1)
    return names, center, scale, (a-center)/scale, (b-center)/scale


def design_arm(name, arm, extra, xa, xb):
    keys, mean, scale, train, test = extra
    idx = [i for i, k in enumerate(keys) if k.split(":", 1)[0] in ARMS[name]]
    check([keys[i] for i in idx] == arm["extra_columns"], "Wrong omission columns "+name)
    for field, values in (("extra_mean", mean[idx]), ("extra_scale", scale[idx])):
        check(len(arm[field]) == len(idx) and np.allclose(arm[field], values, atol=1e-12, rtol=1e-12),
              "Training normalization "+name)
    return np.column_stack((xa, train[:, idx])), np.column_stack((xb, test[:, idx]))


def short_current(arm, train, xa):
    check(arm["levels"] == [], "Short current has group offsets")
    beta = np.asarray(arm["coef"])
    check(beta.shape == (1+xa.shape[1],) and np.isfinite(beta).all(), "Short current dimensions")
    target = np.asarray([old.binary(r["y"]) for r in train])
    check(set(target) == {0, 1}, "Missing training class")
    logits = xa @ beta[1:] + beta[0]
    err = np.array([old.sigmoid(v) for v in logits]) - target
    grad = max(abs(fsum(err)/len(train)), float(np.max(np.abs(xa.T @ err/len(train) + .005*beta[1:]))))
    check(grad <= 1e-7, "Unconverged short current")
    objective = fsum(np.logaddexp(0., (1-2*target)*logits))/len(train)+.0025*fsum(beta[1:]**2)
    for field, actual in (("gradient", grad), ("objective", objective)):
        if field in arm:
            close(arm[field], actual, "Short current "+field)
    return grad


def keyed(row):
    check(row["stage"] in STAGES+SHORT, "Unexpected endpoint")
    return row["stage"], row["id"]


def check_row(r, training):
    c = r["congress"]
    check(c in ((115, 116) if training else (117, 118, 119)) and r["id"].endswith("-"+str(c)),
          "Wrong period or role")
    if training:
        old.binary(r["y"])
    else:
        check(r["stage"] in COHORTS[r["cohort"]] and "y" not in r, "Leaked target or wrong cohort")
    if r["stage"] in SHORT:
        a, b = (date.fromisoformat(r[k]) for k in ("checkpoint", "horizon"))
        end = date(1789+2*c, 1, 3)
        check(a+timedelta(days=14) == b < end and b <= date(2026, 12, 10)
              and r["x"]["days_left"] == (end-a).days, "Bad short window")
    else:
        old.verify_row(r, {r["id"]: (c, r["family"])}, "train" if training else "test")
        if r.get("cohort") in ("fresh", "returning"):
            late_window(r)


def derived_blocks(row, listings):
    """Rebuild the two date-dependent blocks independently at each checkpoint."""
    day, end = [date.fromisoformat(row[k]) for k in ("checkpoint", "horizon")]
    intro = day-timedelta(days=row["x"]["age_days"])
    evidence = [(posted, week) for posted, week in listings if intro <= posted < day]
    week, recent = day.isocalendar()[:2], day-timedelta(days=14)
    next_week = (day+timedelta(days=7)).isocalendar()[:2]
    notices = dict(posted=int(bool(evidence)), recent_post=int(any(d >= recent for d, _ in evidence)),
                   current_week=int(any(w.isocalendar()[:2] == week for _, w in evidence)),
                   next_week=int(any(w.isocalendar()[:2] == next_week for _, w in evidence)))
    final_year = 1788+2*row["congress"]
    # First Tuesday after the first Monday, even in years where Nov 1 is Tuesday.
    first_monday = next(date(final_year, 11, d) for d in range(1, 8) if date(final_year, 11, d).weekday() == 0)
    election = first_monday+timedelta(days=1)
    phase = 2*pi*(day-date(day.year, 1, 1)).days/365.2425
    length = (end-day).days
    after = min(length, max(0, (end-election).days))
    season = dict(annual_sin=sin(phase), annual_cos=cos(phase), election_year=int(day.year == final_year),
                  august=int(day.month == 8), december=int(day.month == 12), fiscal_month=int(day.month == 9),
                  fiscal_in_window=int(day < date(day.year, 9, 30) <= end),
                  pre_election=int(election-timedelta(days=59) <= day <= election),
                  post_election=int(day > election), post_election_share=after/length,
                  term_end_120=int(day >= date(final_year+1, 1, 3)-timedelta(days=120)))
    return season, notices


def joined_blocks(train, test, features, house):
    check(old.file_hash(features) == FEATURE_ROWS and old.file_hash(house) == HOUSE, "Feature source drift")
    lookup = {keyed(row): row for series in (train, test) for records in series.values() for row in records}
    postings = defaultdict(list)
    for r in old.table(house):
        when = date.fromisoformat(r["available"])
        week = date.fromisoformat(r["week"])
        check(week.weekday() == 0 and when < week+timedelta(days=7), "Invalid House listing date")
        postings[r["id"]].append((when, week))
    totals = defaultdict(Counter)
    for raw in old.json_lines(features):
        row = lookup.pop(keyed(raw))
        check(raw["checkpoint"] == row["checkpoint"], "Feature date mismatch")
        joined = row["blocks"]
        for group in ("priority", "schedule", "coalition", "reciprocity"):
            check(raw[group] == joined[group], "Wrong join for "+group)
        season, notice = derived_blocks(row, postings.get(row["id"], ()))
        check(notice == joined["notices"] and season.keys() == joined["season"].keys(), "Notice or season mismatch")
        for key, value in season.items():
            close(joined["season"][key], value, "Season "+key)
        target = row.get("cohort", "train")+"/"+row["stage"]
        totals[target].update(n=1, **{k: int(value != 0) for k, value in extras(row).items()})
    check(not lookup, "Missing raw feature record")
    return dict(totals)


def read_inputs(run, previous, source, expected, features, house):
    """Reconcile original rows, new selections, raw source and feature-ready partitions."""
    part = run/"partition"
    train, test = defaultdict(list), defaultdict(list)
    combined, truth = {}, {}
    for role, dest in (("train", train), ("test", test)):
        for row in old.json_lines(part/(role+".jsonl")):
            # Share repeated field names across all cases to reduce peak memory.
            row["x"] = {intern(k): v for k, v in row["x"].items()}
            row["blocks"] = {intern(g): {intern(k): v for k, v in fields.items()}
                             for g, fields in row["blocks"].items()}
            k = keyed(row)
            check(k not in combined, "Duplicate case")
            combined[k] = row
            check_row(row, role == "train")
            dest[k[0]].append(row)
        matched = set()
        for base in old.json_lines(source/(role+".jsonl")):
            k = keyed(base)
            item = combined[k]
            check(k not in matched and set(item) == set(base)|{"blocks"} and
                  all(item[field] == v for field, v in base.items()), "Source drift "+str(k))
            matched.add(k)
        check(len(matched) == sum(map(len, dest.values())), "Unjoined feature case")
        for before in old.json_lines(previous/"partition"/(role+".jsonl")):
            k = keyed(before)
            row = combined.pop(k)
            check(all(row[f] == v for f, v in before.items() if f not in ("fine", "unlisted")),
                  "Changed previous case "+str(k))
            if role == "test":
                label = "prior119" if before["congress"] == 119 else "historical"
                check(row["cohort"] == label, "Prior case mislabeled")
    for label in old.json_lines(previous/"partition/truth.jsonl"):
        truth[keyed(label)] = old.binary(label["y"])
    check(len(truth) == 96994 and combined.keys() == expected.keys(),
          f"Eligibility mismatch ({len(expected.keys()-combined.keys())} missing, "
          f"{len(combined.keys()-expected.keys())} extra)")
    for k, (role, family, start, end, y) in expected.items():
        item = combined[k]
        check((item.get("cohort", "train"), item["family"], item["checkpoint"], item["horizon"])
              == (role, family, start, end), "Wrong window or family "+str(k))
        if role == "train":
            check(item["y"] == y, "Incorrect short training label")
        else:
            truth[k] = y
    for origin in (source, part):
        labels = {}
        for item in old.json_lines(origin/"truth.jsonl"):
            k = keyed(item)
            check(k not in labels, "Duplicate outcome")
            labels[k] = old.binary(item["y"])
        check(labels == truth, "Changed, missing or extra outcomes")
    for tags in (STAGES, SHORT):
        learned = {r["family"] for tag in tags for r in train[tag]}
        for tag in tags:
            check(len({r["family"] for r in train[tag]}) == len(train[tag]) > 0, "Duplicate training family")
            for item in test[tag]:
                check(item["family"] not in learned, "Overlapping family "+tag)
                item["observed"] = truth.pop(keyed(item))
    check(not truth, "Unmatched evaluation cases")
    coverage = joined_blocks(train, test, features, house)
    check(coverage == old.read_json(part/"coverage.json"), "Feature coverage mismatch")
    return train, test


def fitted_design(train, test, model, original):
    for k in ("columns", "mean", "scale"):
        if original is not None:
            check(original[k] == model[k], "Changed baseline "+k)
    check(model["columns"] == sorted(model["columns"]), "Changed column ordering")
    return [historical.design(data, model["columns"], model["mean"], model["scale"], fitting)
            for data, fitting in ((train, True), (test, False))]


def check_model(run, previous, stage, train, test):
    root = run/"fit"/stage
    model = old.read_json(root/"model.json")
    check(model["stage"] == stage and set(model["arms"]) == set(ARMS), "Wrong model identity")
    old.check_stats(model, dict(version=EXPERIMENT, penalty=.005, sd=historical.SCALES,
                                train_n=len(train), train_events=sum(r["y"] for r in train)), "Model settings")
    original = old.read_json(previous/"fit"/stage/"model.json") if stage in STAGES else None
    xa, xb = fitted_design(train, test, model, original)
    extended = standardized(train, test)
    probabilities, gradients = {}, {}
    for name, fit in model["arms"].items():
        a, b = design_arm(name, fit, extended, xa, xb)
        if original is not None and name in ("current", "hierarchy"):
            frozen = original["arms"][name]
            check(frozen == {k: v for k, v in fit.items() if not k.startswith("extra_")},
                  "Historical comparator changed")
            probabilities[name] = frozen_predictions(frozen, test, b)
        elif name == "current":
            gradients[name] = short_current(fit, train, a)
            probabilities[name] = frozen_predictions(fit, test, b)
        else:
            probabilities[name], gradients[name], _ = historical.check_arm("hierarchy", fit, train, test, a, b)
    predictions = {}
    for r in old.json_lines(root/"predictions.jsonl"):
        check(r["stage"] == stage and r["id"] not in predictions and set(r["p"]) == set(ARMS)
              and "y" not in r and "observed" not in r, "Wrong prediction keys")
        predictions[r["id"]] = r
    peak, prior_error = 0., 0.
    saved = {r["id"]: r for r in old.table(previous/"results"/(stage+".tsv"))} if original else {}
    n = len(saved)
    for i, row in enumerate(test):
        entry = predictions.pop(row["id"])
        check(all(row[k] == entry[k] for k in ("congress", "checkpoint", "cohort", "family")),
              "Misaligned checkpoint")
        for name, p in entry["p"].items():
            check(type(p) in (int, float) and 0 <= p <= 1, "Invalid prediction")
            error = abs(probabilities[name][i]-p)
            check(error <= 1e-12, f"Incorrect {name} probability {row['id']}")
            peak = max(peak, error)
        row["p"] = entry["p"]
        if row["cohort"] in ("historical", "prior119"):
            record = saved.pop(row["id"])
            for name in ("current", "hierarchy"):
                prior_error = max(prior_error, abs(float(record[name])-entry["p"][name]))
            check(prior_error <= 1e-12, "Previous probability changed")
    check(not saved and not predictions, "Extra forecast or missing historical replay")
    return dict(train_n=len(train), test_n=len(test), previous_cases=n, new_fits=len(gradients),
                gradients=gradients, maximum_prediction_error=peak, maximum_prior_error=prior_error)


def check_export(run, stage, test):
    expected = {item["id"]: item for item in test}
    for r in old.table(run/"results"/(stage+".tsv")):
        item = expected.pop(r["id"])
        for key in ("stage", "cohort", "policy", "bill_type", "congress", "checkpoint", "horizon", "family", "observed"):
            old.same(r[key], item[key], "Exported "+key)
        for arm in ARMS:
            p = item["p"][arm]
            check(p == float(r[arm]), "Exported probability "+arm)
            close(float(r[arm+"_squared"]), (p-item["observed"])**2, "Squared error")
            error = "correct" if (p >= .5) == item["observed"] else "miss" if item["observed"] else "false_alarm"
            old.same(r[arm+"_error"], error, "Error label")
    check(not expected, "Incomplete exported cases")


def verify_statistics(report, rows, train):
    """Check every metric, paired orientation, support flag and practical screen."""
    n = len(rows)
    ids = [r["id"] for r in rows]
    y = [old.binary(r["observed"]) for r in rows]
    families = [r["family"] for r in rows]
    low = min(sum(y), n-sum(y))
    old.check_stats(report, dict(n=n, families=len(set(families)), events=sum(y), sparse=low < 10,
                                 single_class=low == 0, train_n=len(train),
                                 train_events=sum(r["y"] for r in train)), "Counts")
    arms, contrasts = report["arms"], report["contrasts"]
    check(set(arms) == set(ARMS) and set(contrasts) == set(COMPARISONS), "Wrong methods or contrasts")
    if not n:
        check(all(v is None for v in [*arms.values(), *contrasts.values()]) and
              report["recommended_screen"] is False and report["full_screen"] is False,
              "Empty cohort claims")
        return 0, 0.
    scores, losses = {}, {}
    for arm in ARMS:
        probabilities = [r["p"][arm] for r in rows]
        scores[arm] = old.metrics(ids, y, probabilities)
        old.check_stats(arms[arm], scores[arm], "Metrics "+arm)
        losses[arm] = [(p-outcome)**2 for p, outcome in zip(probabilities, y)]
    intervals = paired_intervals(families, losses, COMPARISONS, seed=SEED, draws=DRAWS)
    errors = []
    for label, (base, candidate, ratio) in COMPARISONS.items():
        diff = ratio*scores[base]["brier"] - scores[candidate]["brier"]
        item = contrasts[label]
        close(item["delta"], diff, label+" delta")
        check(len(item["ci"]) == 2, "Missing paired CI")
        for saved, expected in zip(item["ci"], intervals[label]):
            close(saved, expected, label+" bound")
            errors.append(abs(saved-expected))
        old.same(item["supported"], low >= 10 and intervals[label][0] > 0., label+" support")
    for arm in ("recommended", "full"):
        passes = (low >= 10 and intervals[arm+"_practical"][0] > 0. and scores["hierarchy"]["brier"] > 0.
                  and scores[arm]["log_loss"] <= scores["hierarchy"]["log_loss"])
        old.same(report[arm+"_screen"], passes, arm+" screen")
    return len(errors), max(errors)


def check_summary(summary, train, test):
    old.check_claims(summary)
    old.check_stats(summary, dict(mode="retrospective", version=EXPERIMENT,
                                  release_eligible=False, seed=SEED, draws=DRAWS, fits=92), "Scope")
    check([item["id"] for item in summary["cohorts"]] == list(COHORTS), "Missing or unordered cohorts")
    records = {}
    for cohort in summary["cohorts"]:
        name = cohort["id"]
        stage_ids = [s["id"] for s in cohort["stages"]]
        check(len(stage_ids) == len(COHORTS[name]) and set(stage_ids) == set(COHORTS[name]),
              "Target coverage "+name)
        check(cohort["days"] == (14 if name in ("late", "autumn") else 90), "Cohort horizon")
        bills, stages, total, endpoints, discrepancy = set(), 0, 0, 0, 0.
        for report in cohort["stages"]:
            stage = report["id"]
            rows = [r for r in test[stage] if r["cohort"] == name]
            bills.update(r["id"] for r in rows)
            total += len(rows)
            stages += bool(rows)
            count, error = verify_statistics(report, rows, train[stage])
            endpoints += count
            discrepancy = max(discrepancy, error)
        check(total == cohort["cases"] and len(bills) == cohort["bills"], "Distinct case or bill count")
        records[name] = dict(bills=len(bills), cases=total, nonempty=stages, interval_endpoints=endpoints,
                             max_interval_error=discrepancy)
    return records


def check_lock(root):
    """Fail before data access if the prediction lock is absent or no longer matches."""
    check((root/"forecast-lock.json").is_file(), "No forecast lock")
    lock = old.read_json(root/"forecast-lock.json")
    check(old.file_hash(root/"registration.json") == lock["registration"], "Registration drift")
    hashes = {str(p.relative_to(root/"fit")): old.file_hash(p) for p in (root/"fit").rglob("*") if p.is_file()}
    check(hashes and len(lock["files"]) == len(hashes), "Prediction inventory drift")
    for path, value in lock["files"].items():
        check("/fit/" in path and hashes[path.rsplit("/fit/", 1)[1]] == value, "Prediction lock drift")
    return old.file_hash(root/"forecast-lock.json")


def review(run, previous=Path("previous"), source=Path("source"), v1=Path("v1"),
           source119=Path("source119"), data=Path("projection"),
           features=Path("features/rows.jsonl"), house=Path("house.tsv")):
    pin = check_lock(run)
    prior_files(previous)
    summary_path = run/"results/summary.json"
    summary = old.read_json(summary_path)
    expected = selection(previous, v1, source119, data)
    train, test = read_inputs(run, previous, source, expected, features, house)
    results = {}
    for stage in STAGES+SHORT:
        results[stage] = check_model(run, previous, stage, train[stage], test[stage])
        check_export(run, stage, test[stage])
    cohorts = check_summary(summary, train, test)
    fits = sum(r["new_fits"] for r in results.values())
    replay = sum(r["previous_cases"] for r in results.values())
    check(fits == 92 and replay == 96994 and check_lock(run) == pin, "Study totals or lock")
    return dict(status="reconciled", reviewer_fits=0, fitted_arms_checked=fits, previous_cases=replay,
                independent_validation=False, release_eligible=False, stages=results, cohorts=cohorts,
                probabilities=len(ARMS)*sum(r["test_n"] for r in results.values()),
                resamples=DRAWS*sum(r["nonempty"] for r in cohorts.values()),
                interval_endpoints=sum(r["interval_endpoints"] for r in cohorts.values()),
                new_assignments=dict(Counter(v[0] for v in expected.values())),
                feature_joins=sum(r["train_n"]+r["test_n"] for r in results.values()),
                feature_sha256=old.file_hash(features), house_sha256=old.file_hash(house),
                forecast_lock_sha256=pin, summary_sha256=old.file_hash(summary_path),
                reviewer_hashes={Path(p).name: old.file_hash(Path(p)) for p in
                                 (__file__, historical.__file__, old.__file__)},
                scope="No-fit computational checks using saved metadata, fitted parameters and dated projections. "
                      "Not an audit of source completeness, legal meaning, every input's availability, "
                      "true family identity, causal interpretation or prospective accuracy.")


def preflight(part, models=Path("baseline")):
    """Read only training rows, label-free evaluation predictors and historical models."""
    training, targeting = defaultdict(list), defaultdict(list)
    features = sorted(FEATURES)
    seen, cohorts, hashes = set(), defaultdict(set), {}
    for role, by_stage in (("train", training), ("test", targeting)):
        filename = part/(role+".jsonl")
        hashes[role] = old.file_hash(filename)
        for item in old.json_lines(filename):
            k = keyed(item)
            check(k not in seen and set(item) == {"id", "congress", "stage", "family", "checkpoint",
                  "horizon", "policy", "bill_type", "x", "blocks", "y" if role == "train" else "cohort"},
                  "Unexpected row or attributes")
            seen.add(k)
            check_row(item, role == "train")
            check(set(extras(item)) == FEATURES, "Feature inventory "+str(k))
            item["blocks"] = {intern(g): {intern(f): value for f, value in block.items()}
                              for g, block in item["blocks"].items()}
            item["x"] = {intern(g): value for g, value in item["x"].items()}
            by_stage[k[0]].append(item)
            if role == "test":
                cohorts[item["cohort"]].add(item["family"])
    check(not cohorts["fresh"].intersection(cohorts["prior119"]) and
          cohorts["returning"] <= cohorts["prior119"] and not cohorts["late"].intersection(
              cohorts["prior119"] | cohorts["fresh"] | cohorts["returning"]), "Later exposure mismatch")
    diagnostics = {}
    for stage in STAGES+SHORT:
        a, b = training.pop(stage), targeting.pop(stage)
        labels = [old.binary(row["y"]) for row in a]
        learned = {r["family"] for r in a}
        check(len(learned) == len(a) and set(labels) == {0, 1} and b and
              not learned.intersection(r["family"] for r in b), "Unusable stage "+stage)
        if stage in STAGES:
            path = models/(stage+".json")
            hashes[path.name] = old.file_hash(path)
            model = old.read_json(path)
            check(model["stage"] == stage and model["train_n"] == len(a)
                  and model["train_events"] == sum(labels), "Prior denominator "+stage)
            base, _ = fitted_design(a, b, model, model)
            for name in ("current", "hierarchy"):
                arm = model["arms"][name]
                levels = historical.vocabulary(a, name) if name == "hierarchy" else []
                check([list(x) for x in levels] == arm["levels"] and
                      len(arm["coef"]) == 1+base.shape[1]+len(levels) and np.isfinite(arm["coef"]).all(),
                      "Old coefficient alignment "+stage)
            width = base.shape[1]
        else:
            columns = {name for r in a for name in old.raw_covariates(r) if not name.startswith("policy:")}
            width = len(columns)
            check(width and all(isfinite(v) for r in a+b for v in old.raw_covariates(r).values()),
                  "Invalid new design "+stage)
        names, _, _, x, y = standardized(a, b)
        check(names == features and np.isfinite(x).all() and np.isfinite(y).all(), "Invalid extras")
        constants = [key for key, span in zip(names, np.ptp(x, axis=0)) if span == 0]
        diagnostics[stage] = dict(train=len(a), train_events=sum(labels), test=len(b), base_width=width,
                                  constant_training_extras=constants, cohorts=Counter(r["cohort"] for r in b))
    check(not training and not targeting, "Extra targets")
    return dict(status="ready", fits=0, test_labels_read=0, stages=diagnostics, features=features, hashes=hashes,
                scope="Input schema, dimensions and within-target partitions only. No optimization or test scoring.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    result = preflight(args.run) if args.preflight else review(args.run)
    payload = json.dumps(result, sort_keys=True, indent=2, allow_nan=False)
    if args.report:
        with args.report.open("x", encoding="utf-8") as handle:
            handle.write(payload+"\n")
    print(payload)
