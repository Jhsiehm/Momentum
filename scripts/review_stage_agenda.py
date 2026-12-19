"""Independent no-fit verification for stage-agenda-v1. Requires Python and NumPy.

Checks normalized event and notice exports, not the upstream text classifiers.
Run against read-only artifacts only after the frozen forecast lock exists.
"""
import argparse
from collections import Counter, defaultdict
from datetime import date
from functools import lru_cache
import json
from math import isfinite, log1p
from pathlib import Path
from sys import intern

import numpy as np

if __package__:
    from . import review_stage_priority as prior
else:
    import review_stage_priority as prior

old, check, close = prior.old, prior.check, prior.close
VERSION, SEED, DRAWS = "stage-agenda-v1", 20261221, 10000
TARGETS = prior.STAGES + prior.SHORT
COHORTS = [str(c)+suffix for suffix in ("", "-short") for c in (119, 118, 117)]
IDENTITY = {"id", "stage", "congress", "family", "checkpoint", "cohort", "extended"}
BASELINES = {"core": "recommended", "prior_full": "full", "current": "current"}
MAIN = {"meetings", "advance", "batches"}
CHALLENGERS = {"agenda": MAIN, **{"no_"+g: MAIN-{g} for g in MAIN},
               "margins": MAIN | {"margin"}, "elections": MAIN | {"election"},
               "combined": MAIN | {"margin", "election"}}
ARMS = (*BASELINES, *CHALLENGERS)
PAIRS = {k: (k, "agenda", 1.) for k in ("current", "prior_full")}
PAIRS.update({g: ("no_"+g, "agenda", 1.) for g in MAIN})
PAIRS.update(agenda=("core", "agenda", 1.), margin=("agenda", "margins", 1.),
             election=("agenda", "elections", 1.), conditional_margin=("elections", "combined", 1.),
             conditional_election=("margins", "combined", 1.), politics=("agenda", "combined", 1.),
             practical=("core", "agenda", .98))
CONTEXT_FIELDS = {
    "margin": "house_gap senate_gap house_sponsor_edge senate_sponsor_edge house_vacancies "
              "senate_vacancies house_unattached senate_tie sponsor_unattached sponsor_controls_both",
    "election": "midterm_year general_in_window midterm_in_window pre_midterm_90 post_midterm "
                "primary_covered state_primary_0_30 state_primary_31_90",
}
PINS = {
    "previous/forecast-lock.json": "eb95f7fd95b77b49dea843d45485a43c59c40bcfcd42effc2d9d0fd486658cf7",
    "previous/partition/hashes.json": "ef8c0a42d87dec6acbe82d165c44d1cc91247b916df74a39d22409463a03ecf6",
    "inventory.tsv": "9041361c9773bbf6b854d4ae9de8bd0d78d54e976953ab5bbb2ec2c8615053dd",
    "context/rows.jsonl": "c4736bd93d0e779b739c826978580219b44c392d11a8396a299e6b35fdcf7308",
}
ACTUAL = ("hearing", "markup", "order", "consideration")
KINDS = ("hearing", "markup", "other")


@lru_cache(None)
def ordinal(stamp):
    return date.fromisoformat(stamp).toordinal()


def within(ident, stamp):
    year = 1787 + 2*int(ident.rsplit("-", 1)[1])
    return f"{year}-01-03" <= stamp < f"{year+2}-01-03"


class Activity:
    """Use calendar-day buckets and sets to reconstruct case-level predictors."""
    def __init__(self, inventory, events, direct, calendar):
        self.openings, self.initial, self.excluded = {}, defaultdict(set), Counter()
        self.own, self.others, self.named = defaultdict(list), defaultdict(list), defaultdict(list)
        self.future, self.dates = defaultdict(set), defaultdict(set)
        for r in inventory:
            i, intro = r["id"], r["intro"]
            if not intro:
                continue
            check(i not in self.openings, "Duplicate activity inventory")
            codes = set(r["panels"].split("|")) - {"unknown"}
            self.openings[i] = (ordinal(intro), codes)
            for code in codes:
                self.initial[code, ordinal(intro)].add(i)
        for r in events:
            i, kind, panel, d = r["id"], r["kind"], r["panel"], ordinal(r["day"])
            check(kind in (*ACTUAL, "referral") and d >= self.openings[i][0] and within(i, r["day"]),
                  "Event outside bill life")
            self.own[i].append((kind, d, panel))
            if panel != "unknown":
                self.others[panel, d].append((kind, i))
            if kind != "referral":
                self.dates[i].add(r["day"])
        for r in direct:
            i, published, meeting = r["id"], ordinal(r["available"]), ordinal(r["meeting"])
            check(published < meeting and r["kind"] in KINDS, "Unusable direct listing")
            if i not in self.openings or published < self.openings[i][0] or not within(i, r["meeting"]):
                self.excluded["outside_bill_life"] += 1
                continue
            self.dates[i].add(r["meeting"])
            self.named[i].append((published, meeting, r["kind"]))
        for r in calendar:
            panel, meeting, posted = r["panel"], ordinal(r["meeting"]), ordinal(r["available"])
            check(len(panel) == 6 and posted < meeting and r["kind"] in KINDS, "Invalid panel notice")
            for checkpoint in range(max(posted+1, meeting-14), meeting):
                self.future[panel[:4].lower()+"00", checkpoint].add((meeting, r["kind"]))

    @lru_cache(maxsize=16000)
    def values(self, i, stamp):
        cut = ordinal(stamp)
        intro, panels = self.openings[i]
        check(intro <= cut and within(i, stamp), "Checkpoint outside bill life")
        keys = set(panels)
        days = defaultdict(set)
        for kind, d, panel in self.own.get(i, ()):
            if d <= cut:
                days[kind].add(d)
                if panel != "unknown":
                    keys.add(panel)
        work = set.union(*(days[k] for k in ACTUAL))
        marks, hearings = days["markup"], days["hearing"]
        recent_day = cut-max(marks) if marks else None
        same_intro, sub, same_work, other, agenda = set(), set(), set(), set(), set()
        past = defaultdict(set)
        for code in keys:
            same_intro.update(self.initial.get((code, intro), ()))
            agenda.update(self.future.get((code, cut), ()))
            for d in range(cut-90, cut+1):
                for kind, peer in self.others.get((code, d), ()):
                    if peer == i:
                        continue
                    if d == cut:
                        (sub if kind == "referral" else same_work).add(peer)
                    elif kind != "referral":
                        past[kind].add(d)
                        if cut-d <= 30:
                            other.add(peer)
        seen = set.union(*(past[k] for k in ACTUAL))
        meetings = dict(work_days=log1p(len(work)), repeated=int(len(work) > 1), hearings=log1p(len(hearings)),
                        markups=log1p(len(marks)), markup_14=int(recent_day is not None and recent_day <= 14),
                        ordered_today=int(cut in days["order"]),
                        hearing_then_markup=int(any(h < m for h in hearings for m in marks)),
                        markup_age=log1p(recent_day or 0), panel_days_90=log1p(len(seen)),
                        other_bills_30=log1p(len(other)), active_week=int(any(cut-d <= 7 for d in seen)))
        for kind in ("hearing", "markup", "order"):
            meetings["panel_"+kind+"_days"] = log1p(len(past[kind]))
        ref = days["referral"]
        batches = dict(same_panel_introduced=log1p(len(same_intro-{i})), subreferral=int(bool(ref)),
                       subreferral_today=int(cut in ref), subreferral_cluster=int(cut in ref and bool(sub)),
                       other_subreferrals=log1p(len(sub)), other_work=log1p(len(same_work)),
                       shared_meeting=int(cut in work and bool(same_work)))
        named = {(m, k) for p, m, k in self.named.get(i, ()) if p < cut and 1 <= m-cut <= 14}
        advance = dict(named=int(bool(named)), panel_days=log1p(len({d for d, _ in agenda})))
        for prefix, pairs in (("named", named), ("panel", agenda)):
            advance[prefix+"_7"] = int(any(d-cut <= 7 for d, _ in pairs))
            for kind in KINDS:
                advance[prefix+"_"+kind] = int(any(k == kind for _, k in pairs))
        return dict(meetings=meetings, advance=advance, batches=batches)


def components(rows):
    """Connected components by graph traversal. A checkpoint fallback has its own namespace."""
    adjacency, labels, starts = defaultdict(set), {}, []
    for item in rows:
        keys = ["d:"+s for s in item["dates"]] or ["c:"+item["checkpoint"]]
        starts.append(keys[0])
        for k in keys:
            adjacency[keys[0]].add(k)
            adjacency[k].add(keys[0])
    for root in sorted(adjacency):
        if root in labels:
            continue
        queue = [root]
        while queue:
            key = queue.pop()
            if key not in labels:
                labels[key] = root
                queue.extend(other for other in adjacency[key] if other not in labels)
    return [labels[k] for k in starts]


def source_data(where):
    for name, pin in PINS.items():
        check(old.file_hash(where/name) == pin, "Prior evidence drift "+name)
    previous = where/"previous"
    prior.check_lock(previous)
    old.check_hashes(previous/"partition")
    inventory = {}
    for r in old.table(where/"inventory.tsv"):
        check(r["family"] and r["id"] not in inventory, "Duplicate or missing family")
        inventory[r["id"]] = r["family"]
    check(len(inventory) == 74254, "Incomplete extended inventory")
    context = {}
    for r in old.json_lines(where/"context/rows.jsonl"):
        key = (r["id"], r["stage"], r["checkpoint"])
        check(key not in context and all(set(r[g]) == set(names.split()) for g, names in CONTEXT_FIELDS.items()),
              "Context key or fields")
        context[key] = tuple(r[g][k] for g, names in CONTEXT_FIELDS.items() for k in names.split())

    def listings(name):
        for chamber in ("house", "senate"):
            yield from old.table(where/chamber/name)
    evidence = Activity(old.table(where/"actions/inventory.tsv"), old.table(where/"actions/events.tsv"),
                        listings("notices.tsv"), listings("panels.tsv"))
    return evidence, inventory, context


def activity_check(row, evidence, expected):
    fields = row["add"]
    check(set(fields) == CHALLENGERS["combined"], "Additional group drift")
    got = []
    for g, names in CONTEXT_FIELDS.items():
        check(set(fields[g]) == set(names.split()), "Wrong political fields")
        got.extend(fields[g][k] for k in names.split())
    check(tuple(got) == expected, "Mismatched election or margin join")
    groups = evidence.values(row["id"], row["checkpoint"])
    for g in groups:
        check(fields[g].keys() == groups[g].keys(), "Unexpected activity fields")
        for k, value in groups[g].items():
            close(fields[g][k], value, f"{row['id']} {g} {k}")
    check(all(type(value) in (int, float) and isfinite(value) for fields_ in fields.values()
              for value in fields_.values()), "Nonnumeric predictors")
    return tuple(fields[g][k] for g in sorted(fields) for k in sorted(fields[g]))


def read_partitions(root, where):
    evidence, inventory, context = source_data(where)
    previous, part = where/"previous/partition", root/"partition"
    labels = {}
    for r in old.json_lines(previous/"truth.jsonl"):
        k = prior.keyed(r)
        check(k not in labels, "Duplicate historical truth")
        labels[k] = old.binary(r["y"])
    train, test = defaultdict(list), defaultdict(list)
    seen, families, exclusions = set(), set(), []
    coverage, counts = defaultdict(Counter), defaultdict(Counter)
    meetings, cuts, columns = defaultdict(set), defaultdict(set), None
    truth = old.json_lines(part/"truth.jsonl")
    for role, records in (("train", train), ("test", test)):
        stream = old.json_lines(part/(role+".jsonl"))
        for original in old.json_lines(previous/(role+".jsonl")):
            prior.check_row(original, role == "train")
            key = prior.keyed(original)
            check(key not in seen, "Duplicate prior key")
            seen.add(key)
            tag, i = key
            fam = inventory[i]
            c, cut = original["congress"], original["checkpoint"]
            expected = context.pop((i, tag, cut))
            check(ordinal(cut)-original["x"]["age_days"] == evidence.openings[i][0], "Introduction day mismatch")
            if role == "train":
                families.add(fam)
                cohort = role
            else:
                y = labels.pop(key)
                if fam in families:
                    exclusions.append(dict(id=i, stage=tag, family=fam))
                    continue
                cohort = str(c) + ("-short" if tag in prior.SHORT else "")
            r = next(stream)
            reference = dict(original, cohort=cohort, extended=fam)
            check(set(r) == set(reference) | {"add"} and all(r[k] == v for k, v in reference.items()),
                  "Drift in selection, time split or prior design")
            check(within(i, cut) and within(i, r["horizon"]) and
                  ordinal(r["horizon"])-ordinal(cut) == (14 if tag in prior.SHORT else 90), "Risk window")
            new = activity_check(r, evidence, expected)
            if columns is None:
                columns = [g+":"+k for g in sorted(r["add"]) for k in sorted(r["add"][g])]
            check(len(columns) == len(new) == 49, "New column count")
            coverage[cohort+"/"+tag].update({k: int(v != 0) for k, v in zip(columns, new)})
            counts[cohort][tag] += 1
            dates = sorted(evidence.dates.get(i, ()))
            meetings[str(c)].update(dates)
            cuts[str(c)].add(cut)
            if role == "test":
                check(next(truth) == dict(stage=tag, id=i, y=y, dates=dates), "Labels or date clusters changed")
                r.update(observed=y, dates=dates)
            # Retain dense inputs as tuples and intern covariate names to fit in Docker.
            r["add"] = new
            extra = prior.extras(r)
            check(set(extra) == prior.FEATURES, "Historical columns")
            r["blocks"] = tuple(extra[k] for k in sorted(extra))
            r["x"] = {intern(k): v for k, v in r["x"].items()}
            records[tag].append(r)
        check(next(stream, None) is None, "Extra derived case")
    check(not context and not labels and next(truth, None) is None and len(exclusions) == 24,
          "Unmatched context, labels or exclusions")
    check(set(train) == set(test) == set(TARGETS), "Missing target")
    all_dates = set()
    for c in range(115, 120):
        dates = meetings[str(c)] | cuts[str(c)]
        check(dates and not all_dates.intersection(dates), "Overlapping meeting or checkpoint date")
        all_dates.update(dates)
    split = dict(counts=counts, exclusions=exclusions, notice_gaps=evidence.excluded,
                 meeting_dates={k: sorted(v) for k, v in meetings.items()},
                 checkpoints={k: sorted(v) for k, v in cuts.items()})
    check(old.read_json(part/"split.json") == split, "Wrong exported split details")
    check(old.read_json(part/"coverage.json") == coverage, "Wrong exported feature coverage")
    evidence.values.cache_clear()
    return train, test, columns, dict(input_queries=len(seen), exclusions=len(exclusions),
                                      train_families=len(families), date_keys=len(all_dates),
                                      unmatched_named_notices=sum(evidence.excluded.values()))


def normalization(train, test, field):
    """All columns, including ignored constants, use training population quantities."""
    a = np.asarray([r[field] for r in train], dtype=float)
    b = np.asarray([r[field] for r in test], dtype=float)
    variable = np.any(a != a[0], axis=0)
    center, scale = a.mean(axis=0), np.maximum(.1, a.std(axis=0))
    return (a-center)/scale, (b-center)/scale, center, scale, variable


def arm_design(arm, names, center, scale):
    check(arm["extra_columns"] == names, "Extra column omission or reordering")
    for k, ref in (("extra_mean", center), ("extra_scale", scale)):
        check(len(arm[k]) == len(names) and np.allclose(arm[k], ref, rtol=1.e-12, atol=1.e-12),
              "Extra column normalization "+k)


def verify_fit(root, previous, tag, train, test, columns):
    fitted = root/"fit"/tag
    source = previous/"fit"/tag
    model, baseline = [old.read_json(folder/"model.json") for folder in (fitted, source)]
    check(set(model["arms"]) == set(ARMS), "Arm coverage")
    old.check_stats(model, dict(version=VERSION, stage=tag, train_n=len(train), penalty=.005,
                                train_events=sum(r["y"] for r in train), sd=prior.historical.SCALES), "Model")
    xa, xb = prior.fitted_design(train, test, model, baseline)
    raw_a, raw_b, mean, scale, _ = normalization(train, test, "blocks")
    block = sorted(prior.FEATURES)
    estimates, gradients = {}, {}
    for name, origin in BASELINES.items():
        arm = model["arms"][name]
        check(arm == baseline["arms"][origin], "Old model changed "+name)
        idx = [i for i, k in enumerate(block) if k.split(":")[0] in prior.ARMS[origin]]
        arm_design(arm, [block[i] for i in idx], mean[idx], scale[idx])
        estimates[name] = prior.frozen_predictions(arm, test, np.column_stack((xb, raw_b[:, idx])))
    active = [i for i, k in enumerate(block) if k.split(":")[0] in prior.GROUPS]
    left, right = np.column_stack((xa, raw_a[:, active])), np.column_stack((xb, raw_b[:, active]))
    more_a, more_b, mu, sd, use = normalization(train, test, "add")
    constants = [k for k, varies in zip(columns, use) if not varies]
    check(model["constant"] == constants, "Training constants")
    for name, spec in CHALLENGERS.items():
        arm = model["arms"][name]
        idx = [i for i, k in enumerate(columns) if use[i] and k.split(":")[0] in spec]
        names = [block[i] for i in active] + [columns[i] for i in idx]
        arm_design(arm, names, np.r_[mean[active], mu[idx]], np.r_[scale[active], sd[idx]])
        a, b = np.column_stack((left, more_a[:, idx])), np.column_stack((right, more_b[:, idx]))
        estimates[name], gradients[name], _ = prior.historical.check_arm("hierarchy", arm, train, test, a, b)
    original = {r["id"]: r["p"] for r in old.json_lines(source/"predictions.jsonl")}
    peak, saved_error = 0., 0.
    stream = old.json_lines(fitted/"predictions.jsonl")
    for j, item in enumerate(test):
        saved = next(stream)
        check(set(saved) == IDENTITY | {"p"} and all(saved[k] == item[k] for k in IDENTITY)
              and set(saved["p"]) == set(ARMS), "Wrong forecast key or unexpected field")
        forecast = saved["p"]
        historical = original.pop(item["id"])
        for name, p in forecast.items():
            check(type(p) in (int, float) and 0 <= p <= 1, "Bad prediction")
            close(p, estimates[name][j], "Forecast "+name)
            peak = max(peak, abs(p-estimates[name][j]))
            if name in BASELINES:
                expected = historical[BASELINES[name]]
                close(p, expected, "Previous forecast "+name)
                saved_error = max(saved_error, abs(p-expected))
        item["p"] = forecast
    check(next(stream, None) is None, "Extra prediction")
    return dict(train_n=len(train), n=len(test), omitted_prior_cases=len(original),
                omitted_constants=constants, gradients=gradients, maximum_prediction_error=peak,
                maximum_prior_error=saved_error, probabilities=len(test)*len(ARMS))


def verify_export(root, tag, rows):
    data = old.table(root/"results"/(tag+".tsv"))
    for cohort in COHORTS:
        subset = [r for r in rows if r["cohort"] == cohort]
        for item, label in zip(subset, components(subset)):
            source = next(data)
            item["date_block"] = label
            for k in (*IDENTITY, "policy", "bill_type", "horizon", "observed", "date_block"):
                old.same(source[k], item[k], "Exported "+k)
            check(source["meeting_dates"] == ("|".join(item["dates"]) or "NA"), "Exported meeting dates")
            check(all(float(source[name]) == p for name, p in item["p"].items()), "Exported probability")
    check(next(data, None) is None, "Extra result row")


def summary_cell(report, rows, train, draws=DRAWS):
    ids, obs = [r["id"] for r in rows], [r["observed"] for r in rows]
    dates, families = [r["date_block"] for r in rows], [r["extended"] for r in rows]
    n, events, counts = len(rows), sum(obs), Counter(dates)
    effective = n**2 / sum(x*x for x in counts.values()) if n else 0.
    sparse = min(events, n-events) < 10
    old.check_stats(report, dict(n=n, events=events, families=len(set(families)), blocks=len(counts),
                                 effective_blocks=effective, largest_block=max(counts.values(), default=0),
                                 train_n=len(train), train_events=sum(r["y"] for r in train), sparse=sparse),
                    "Window")
    arms, contrasts = report["arms"], report["contrasts"]
    check(set(arms) == set(ARMS) and set(contrasts) == set(PAIRS), "Wrong score keys")
    if not n:
        check(all(x is None for x in (*arms.values(), *contrasts.values())) and
              report["agenda_screen"] is False, "Unsupported empty cell")
        return 0.
    scores, losses = {}, {}
    for name in ARMS:
        values = [r["p"][name] for r in rows]
        scores[name] = old.metrics(ids, obs, values)
        old.check_stats(arms[name], scores[name], "Metric "+name)
        losses[name] = [(y-p)**2 for p, y in zip(values, obs)]
    paired = {k: prior.paired_intervals(groups, losses, PAIRS, seed=SEED, draws=draws)
              for k, groups in (("date_ci", dates), ("family_ci", families))}
    peak = 0.
    for name, (a, b, factor) in PAIRS.items():
        estimate = contrasts[name]
        close(estimate["delta"], factor*scores[a]["brier"]-scores[b]["brier"], "Contrast "+name)
        for field, intervals in paired.items():
            check(len(estimate[field]) == 2, "Interval shape")
            for actual, value in zip(estimate[field], intervals[name]):
                close(actual, value, name+" "+field)
                peak = max(peak, abs(actual-value))
        good = not sparse and effective >= 20
        for supplied in (False, True):
            lower = min(estimate[k][0] if supplied else paired[k][name][0] for k in paired)
            check(estimate["supported"] is (good and lower > 1.e-10), "Support rule "+name)
    passed = (contrasts["practical"]["supported"] and scores["core"]["brier"] > 0 and
              scores["agenda"]["log_loss"] <= scores["core"]["log_loss"])
    check(report["agenda_screen"] is passed, "Practical screen")
    return peak


def verify_summary(root, train, test):
    result = old.read_json(root/"results/summary.json")
    old.check_claims(result)
    old.check_stats(result, dict(version=VERSION, fits=77, seed=SEED, draws=DRAWS,
                                 mode="retrospective", release_eligible=False), "Summary")
    check([c["id"] for c in result["cohorts"]] == COHORTS, "Wrong cohorts")
    verified = {}
    for cohort in result["cohorts"]:
        key = cohort["id"]
        short = key.endswith("-short")
        tags = prior.SHORT if short else prior.STAGES
        names = [s["id"] for s in cohort["stages"]]
        check(set(names) == set(tags) and len(names) == len(tags), "Missing or unexpected stage")
        ids, n, complete, peak = set(), 0, 0, 0.
        for cell in cohort["stages"]:
            tag = cell["id"]
            subset = [r for r in test[tag] if r["cohort"] == key]
            peak = max(peak, summary_cell(cell, subset, train[tag]))
            ids.update(r["id"] for r in subset)
            n += len(subset)
            complete += int(bool(subset))
        old.check_stats(cohort, dict(days=14 if short else 90, cases=n, bills=len(ids)), "Cohort")
        verified[key] = dict(n=n, bills=len(ids), nonempty=complete, targets=len(names), max_interval_error=peak)
    return verified


def bindings(root, where):
    lock = prior.check_lock(root)
    reg = old.read_json(root/"registration.json")
    old.check_stats(reg, dict(version=VERSION, seed=SEED, draws=DRAWS, max_stage_fits=77,
                              training=[115, 116], evaluation=[117, 118, 119], release_eligible=False,
                              prospective=False, development_only=True), "Plan")
    inputs = reg["inputs"]
    names = ("actions/inventory.tsv", "actions/events.tsv", "context/rows.jsonl",
             "house/notices.tsv", "house/panels.tsv", "senate/notices.tsv", "senate/panels.tsv")
    for name in names:
        check(old.file_hash(where/name) == inputs["data/agenda-20261219/"+name], "Activity input drift "+name)
    manifests = {folder: old.check_hashes(root/folder) for folder in ("partition", "fit", "results")}
    for path in (root/"partition").iterdir():
        check(old.file_hash(path) == inputs["data/agenda-20261219/run1/partition/"+path.name],
              "Changed registered partition")
    return dict(forecast_lock=lock, **manifests)


def review(root, where=Path(".")):
    hashes = bindings(root, where)
    train, test, columns, source = read_partitions(root, where)
    stages = {}
    for tag in TARGETS:
        print("Verifying", tag, flush=True)
        stages[tag] = verify_fit(root, where/"previous", tag, train[tag], test[tag], columns)
        verify_export(root, tag, test[tag])
        for r in test[tag]:
            for k in ("x", "blocks", "add"):
                del r[k]
    cohorts = verify_summary(root, train, test)
    n = sum(s["nonempty"] for s in cohorts.values())
    check(sum(s["n"] for s in stages.values()) == sum(s["n"] for s in cohorts.values()) == 104105
          and sum(s["train_n"] for s in stages.values()) == 47544
          and sum(s["omitted_prior_cases"] for s in stages.values()) == source["exclusions"], "Totals")
    return dict(status="replayed", version=VERSION, mode="retrospective", release_eligible=False,
                hashes=hashes, source=source, stages=stages, cohorts=cohorts, reviewer_fits=0,
                fits_checked=sum(len(s["gradients"]) for s in stages.values()),
                probabilities=sum(s["probabilities"] for s in stages.values()), nonempty=n,
                bootstrap_draws=n*2*DRAWS, interval_endpoints=n*4*len(PAIRS), support_flags=n*len(PAIRS),
                limits="Checks supplied activity and notice tables, not original text extraction, "
                       "historical source availability, or prospective accuracy.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--report", required=True, type=Path)
    args = cli.parse_args()
    verification = review(args.root)
    with args.report.open("x") as f:
        json.dump(verification, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")
    print(verification["status"], verification["probabilities"], verification["fits_checked"])
