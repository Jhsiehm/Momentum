"""Independent no-fit replay of expanded-agenda-v2 after all three forecast locks.

The only project imports are previous no-fit reviewers. No source or optimizer
module is imported. Run with the versioned study directories mounted read-only.
"""
import argparse
from collections import Counter, defaultdict
from datetime import date, datetime
from hashlib import sha256
import json
from math import isfinite, log1p
from pathlib import Path
from sys import intern

import numpy as np

if __package__:
    from . import review_stage_agenda as legacy
else:
    import review_stage_agenda as legacy


old, prior, check, close = legacy.old, legacy.prior, legacy.check, legacy.close
TAGS, SHORT = legacy.TARGETS, prior.SHORT
VERSION, DRAWS, SEED = "expanded-agenda-v2", 10_000, 20261222
COHORTS = ("119_unscored", "119_repeat", "119", "118", "117", "114")
IMAGE = "sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515"
RANGES = {"early": [[108,113],[114]], "static": [[108,116],[117,118,119]],
          "rolling": [[108,118],[119]]}
PAIRED = {
    "coverage": ("narrow", "coverage", 1.), "history": ("narrow", "history", 1.),
    "expanded": ("history", "both", 1.), "earlier": ("coverage", "both", 1.),
    "joint": ("narrow", "both", 1.), "short_margin": ("coverage", "short_control", 1.),
    "broad_margin": ("both", "broad_control", 1.), "broad": ("short_control", "broad_control", 1.),
    "static": ("frozen", "broad_control", 1.), "update": ("both", "rolling", 1.),
    "updated_control": ("broad_control", "candidate", 1.), "margin": ("rolling", "candidate", 1.),
    "notices": ("limited", "candidate", 1.), "total": ("frozen", "candidate", 1.),
    "practical": ("frozen", "candidate", .98),
}
EARLY = ("narrow", "coverage", "short_control", "history", "both", "broad_control")
STATIC = ("frozen", *EARLY)
ROLLING = ("rolling", "limited", "candidate")
PHASES = {"early": ("past", EARLY), "static": ("test", STATIC), "rolling": ("final", ROLLING)}
IDENTITY = ("id", "stage", "congress", "family", "checkpoint", "horizon", "policy", "bill_type")
PINS = {
    "previous/SHA256SUMS": "fb6d15a75125bc743dea7e0a9bd5221c2f42905a65c7176c882254f5adbea198",
    "source/manifest.json": "20d7c159648e896fd22c4b0f84815c30e60a7249a88d9ec78a3b82345efdc836",
    "actions/inventory.tsv": "3f2f9e385be0d0518cc6930072b8352b31494a3cfde972533b16d831064a39d5",
    "actions/events.tsv": "76a5c1a84df59fd7e0733036bae7d1b49a12c189f78b1584c8a8ecf95e520283",
    "control/days.tsv": "a30346cff579d807ff7bb58e6a11b7451a534837cca20f45ad632e020ec00800",
}


def ranking(bid):
    return -int(bid.rsplit("-", 1)[-1]), sha256(("stage-proxy-v1\n"+bid).encode()).digest()


def selection(rows, inventory114):
    """Take the latest eligible Congress and then the lowest hashed bill per family."""
    winners = {phase: {} for phase in PHASES}
    expected = {part: set() for part, _ in PHASES.values()}
    for bid, (family, role, rolling, when) in rows.items():
        c = int(bid.rsplit("-", 1)[-1])
        eligible = []
        if role == "train":
            check(108 <= c <= 116, "Invalid training period")
            eligible.append("static")
            if c <= 113 and family not in inventory114:
                eligible.append("early")
            if c == 114 and (when is None or "2016-08-01" <= when <= "2016-12-19"):
                expected["past"].add(bid)
        if role == "test":
            check(117 <= c <= 119, "Invalid evaluation period")
            expected["test"].add(bid)
            if c == 119:
                expected["final"].add(bid)
        if rolling:
            check(c <= 118, "Invalid rolling period")
            eligible.append("rolling")
        for phase in eligible:
            selected = winners[phase]
            if family not in selected or ranking(bid) < ranking(selected[family]):
                selected[family] = bid
    for phase, selected in winners.items():
        expected[phase] = set(selected.values())
        holdout = expected[PHASES[phase][0]]
        check(selected.keys().isdisjoint(rows[i][0] for i in holdout), "Within-stage family overlap")
    return expected


def plan(where):
    graph, later, last, early, exposed = {}, set(), set(), set(), set()
    for r in old.table(where/"source/families.tsv"):
        bid, family = r["id"], intern(r["family"])
        c = int(bid.rsplit("-", 1)[1])
        check(bid not in graph and family and 108 <= c <= 119, "Duplicate or invalid inventory")
        flags = tuple(int(r[k]) for k in ("rolling_train", "previously_scored", "previously_listed"))
        check(all(v in (0,1) for v in flags), "Malformed eligibility flags")
        graph[bid] = (family, intern(r["role"]), *flags)
        if c >= 117:
            later.add(family)
        if c == 119:
            last.add(family)
        if c == 114:
            early.add(family)
        if r["role"] == "prior_publication":
            exposed.add(family)
    check(len(graph) == 144388 and all(graph[f][0] == f for f, *_ in graph.values()), "Inventory mismatch")
    previous = where/"previous"
    used = {graph[r["id"]][0] for r in old.table(previous/"train-features.tsv")}
    seen = {r["id"] for r in old.table(previous/"test-features.tsv")}
    seen.update(r["id"] for r in old.read_json(previous/"split.json")["exclusions"])
    check(len(seen) == 32588, "Prior evaluation inventory changed")
    for bid, (family, role, rolling, scored, listed) in graph.items():
        c = int(bid.rsplit("-", 1)[1])
        check(scored == int(bid in seen), "Prior exposure mismatch")
        check(rolling == int(c <= 118 and family not in last and family not in exposed), "Rolling inventory violation")
        if family in exposed:
            expected = "prior_publication"
        elif c <= 116:
            expected = "future_family" if family in later else "train"
        elif family in used:
            expected = "frozen_training_family"
        elif listed and not scored:
            expected = "previously_listed"
        else:
            expected = "test"
        check(role == expected, "Wrong family role "+bid)
    return graph, early, used, {graph[bid][0] for bid in seen}


def window(row):
    c, stage = row["congress"], row["stage"]
    cut, end = [date.fromisoformat(row[k]) for k in ("checkpoint", "horizon")]
    check(row["id"].endswith("-"+str(c)) and stage in TAGS and
          date(1787+2*c,1,3) <= cut < end < date(1789+2*c,1,3) and end <= date(2026,12,10)
          and (end-cut).days == (14 if stage in SHORT else 90), "Invalid date window")
    if stage in SHORT and c in (117,118):
        check(date(1788+2*c,8,1) <= cut <= date(1788+2*c,12,19), "Autumn date outside window")
    if stage in SHORT and c == 119:
        check(date(2026,9,12) <= cut <= date(2026,11,26), "Late date outside window")


def training_subset(train, phase, arm):
    if arm in ("narrow", "coverage", "short_control"):
        return [r for r in train if r["congress"] >= (112 if phase == "early" else 115)]
    return train


def include(field, arm):
    group = field.split(":",1)[0]
    if group == "prior" or field == "margin:senate_full_tie":
        return False
    if group in ("old", "expanded"):
        return (group == "old") == (arm in ("narrow", "history", "limited"))
    if group == "margin":
        return arm in ("short_control", "broad_control", "limited", "candidate")
    return True


def matrix(rows, names):
    loc = {k:j for j,k in enumerate(names)}
    check(len(loc) == len(names), "Duplicate feature")
    values = np.zeros((len(rows), len(names)), dtype=np.float64)
    for i, row in enumerate(rows):
        for k,v in row["values"].items():
            if k in loc:
                values[i,loc[k]] = v
    check(np.isfinite(values).all(), "Nonfinite design")
    return values


def design(train, test, name, arm):
    """Use training values only for the vocabulary, bounds, centering and scale."""
    keys = sorted({k for row in train for k in row["values"] if include(k, name)})
    x = matrix(train, keys)
    use = np.any(x != x[0], axis=0)
    columns = [k for k, flag in zip(keys, use) if flag]
    check(columns == arm["columns"], "Wrong training features "+name)
    a = np.ascontiguousarray(x[:,use])
    b = matrix(test, columns)
    low, high = np.min(a,axis=0), np.max(a,axis=0)
    center = a.mean(axis=0)
    scale = np.maximum(np.sqrt(np.square(a-center).mean(axis=0)), .1)
    for key, expected in (("mean", center), ("scale", scale), ("low", low), ("high", high)):
        values = np.asarray(arm[key])
        check(values.shape == expected.shape and np.allclose(values, expected, rtol=1.e-12, atol=1.e-12),
              "Wrong training "+key+" "+name)
    clipped = 0
    for j,k in enumerate(columns):
        if k.startswith("margin:"):
            clipped += int(np.count_nonzero((b[:,j] < low[j]) | (b[:,j] > high[j])))
            b[:,j] = np.maximum(low[j], np.minimum(high[j], b[:,j]))
    return (a-center)/scale, (b-center)/scale, clipped


def frozen_arm(model, arm, test):
    source = model["arms"]["agenda"]
    fixed = model["columns"] + source["extra_columns"]
    names = ["prior:"+k for k in fixed]
    expected = dict(columns=names, coef=source["coef"], levels=source["levels"],
                    train_n=model["train_n"], train_events=model["train_events"],
                    mean=model["mean"]+source["extra_mean"], scale=model["scale"]+source["extra_scale"])
    check(arm == expected, "Changed frozen agenda-v1 model")
    b = (matrix(test, names)-expected["mean"])/expected["scale"]
    return prior.frozen_predictions(arm, test, b)


def replay_model(root, previous, phase, tag, train, test):
    folder = root/phase/tag
    model = old.read_json(folder/"model.json")
    old.check_stats(model, dict(version=VERSION, stage=tag, phase=phase), "Model identity")
    check(set(model["arms"]) == set(PHASES[phase][1]), "Missing arms")
    estimates, diagnostics = {}, {}
    for name, arm in model["arms"].items():
        if name == "frozen":
            baseline = old.read_json(previous/"models"/(tag+".json"))
            check(baseline["stage"] == tag and baseline["version"] == "stage-agenda-v1", "Frozen identity")
            estimates[name] = frozen_arm(baseline, arm, test)
            continue
        subset = training_subset(train, phase, name)
        old.check_stats(arm, dict(train_n=len(subset), train_events=sum(r["y"] for r in subset)),
                        phase+" "+tag+" "+name)
        x,z,clipped = design(subset, test, name, arm)
        scores, gradient, levels = prior.historical.check_arm("hierarchy", arm, subset, test, x, z)
        estimates[name] = scores
        diagnostics[name] = dict(gradient=gradient, levels=levels, training=len(subset),
                                 slopes=x.shape[1], margin_cells_clipped=clipped)
        del x,z
    stream = old.json_lines(folder/"predictions.jsonl")
    peak = 0.
    for i,r in enumerate(test):
        item = next(stream)
        p = item["p"]
        check(set(item) == {"id", "stage", "p"} and item["stage"] == tag and item["id"] == r["id"]
              and p.keys() == estimates.keys(), "Forecast ID or arm mismatch")
        for key, value in p.items():
            check(type(value) in (int,float) and 0 <= value <= 1, "Invalid forecast")
            err = abs(value - estimates[key][i])
            if err > peak:
                peak = err
            check(err <= 1.e-12, f"Forecast mismatch {phase} {tag} {key} {r['id']} {err}")
        r["p"] = p
    check(next(stream, None) is None, "Extra forecast")
    return dict(training=len(train), held=len(test), fits=diagnostics, max_error=peak,
                probabilities=len(test)*len(estimates))


def subset(rows, cohort):
    if cohort in ("119_unscored", "119_repeat"):
        return [r for r in rows if r["congress"] == 119 and r["seen"] == int(cohort == "119_repeat")]
    return [r for r in rows if r["congress"] == int(cohort)]


def summary_cell(report, rows, cohort, draws=DRAWS):
    n = len(rows)
    y = [r["observed"] for r in rows]
    ids = [r["id"] for r in rows]
    families = [r["family"] for r in rows]
    labels = legacy.components(rows)
    counts = Counter(labels)
    events = sum(y)
    sparse = min(events, n-events) < 10
    effective = n*n/sum(c*c for c in counts.values()) if n else 0.
    old.check_stats(report, dict(n=n, events=events, families=len(set(families)), blocks=len(counts),
                                 largest_block=max(counts.values(), default=0), effective_blocks=effective,
                                 sparse=sparse, days=14 if report["id"] in SHORT else 90), "Window")
    arms = EARLY if cohort == "114" else STATIC if cohort in ("117","118") else STATIC+ROLLING
    pairs = {k:v for k,v in PAIRED.items() if v[0] in arms and v[1] in arms}
    check(set(report["arms"]) == set(arms) and set(report["contrasts"]) == set(pairs),
          "Wrong score arms or comparisons")
    if not n:
        check(all(m is None for m in (*report["arms"].values(), *report["contrasts"].values()))
              and report["screen"] is False, "Nonempty metrics or screen on empty population")
        return dict(n=0, comparisons=0, max_interval_error=0.)
    metrics, losses = {}, {}
    for arm in arms:
        p = [r["p"][arm] for r in rows]
        metrics[arm] = old.metrics(ids, y, p)
        old.check_stats(report["arms"][arm], metrics[arm], "Metric "+arm)
        losses[arm] = [(value-event)**2 for value,event in zip(p,y)]
    peak = 0.
    supported = dict.fromkeys(pairs, not sparse and effective >= 20)
    for field, groups in (("date_ci", labels), ("family_ci", families)):
        intervals = prior.paired_intervals(groups, losses, pairs, seed=SEED, draws=draws)
        for key, values in intervals.items():
            contrast = report["contrasts"][key]
            check(len(contrast[field]) == 2, "Interval endpoints")
            for supplied, value in zip(contrast[field], values):
                close(supplied, value, key+" "+field)
                peak = max(peak, abs(supplied-value))
            supported[key] = supported[key] and values[0] > 1e-10
    for key, (a,b,factor) in pairs.items():
        contrast = report["contrasts"][key]
        close(contrast["delta"], factor*metrics[a]["brier"]-metrics[b]["brier"], "Contrast "+key)
        stored_rule = not sparse and effective >= 20 and min(contrast["date_ci"][0],contrast["family_ci"][0]) > 1e-10
        check(contrast["supported"] is supported[key] and stored_rule is supported[key], "Support "+key)
    passes = (supported.get("practical", False) and metrics["frozen"]["brier"] > 0 and
              metrics["candidate"]["log_loss"] <= metrics["frozen"]["log_loss"])
    check(report["screen"] is passes, "Practical screen")
    return dict(n=n, comparisons=len(pairs), max_interval_error=peak)


def attendance(where, prior_export):
    def posted(kind):
        source = where/"previous" if prior_export else where
        for body in ("house", "senate"):
            yield from old.table(source/body/(kind+".tsv"))

    return legacy.Activity(old.table(where/"actions/inventory.tsv"),
                           old.table(where/"actions/events.tsv") if prior_export else (),
                           posted("notices"), posted("panels"))


def notice_values(activity, expanded, bid, stamp):
    """Reconstruct the expanded risk set from elapsed panel assignments and postings."""
    cut = legacy.ordinal(stamp)
    _, initial = activity.openings[bid]
    known = initial.union(p for _, d, p in activity.own.get(bid, ()) if d <= cut and p != "unknown")
    direct = {(d,k) for a,d,k in expanded.named.get(bid, ()) if a < cut < d <= cut+14}
    scheduled = {pair for p in known for pair in expanded.future.get((p,cut), ())}
    output = {"named": int(bool(direct)), "panel_days": log1p(len(set(day for day,_ in scheduled)))}
    for prefix, entries in (("named",direct), ("panel",scheduled)):
        output[prefix+"_7"] = int(any(day <= cut+7 for day,k in entries))
        for kind in ("markup", "hearing", "other"):
            output[prefix+"_"+kind] = int(any(k == kind for d,k in entries))
    return output


def politics(x, counts):
    side = x["party"]
    h, s = counts["house_control"], counts["senate_control"]
    check(h in ("D","R") and s in ("D","R") and x["chamber"] in ("House","Senate"), "Control side")
    direction = int(side == "D") - int(side == "R")
    alignment = {"house": h, "senate": s}
    values = {"control:control=H "+h+" / S "+s: 1.,
              "margin:sponsor_controls_both": int(h == s == side)}
    for chamber, control in alignment.items():
        status = "Other" if direction == 0 else ("Majority" if side == control else "Minority")
        field = "alignment" if chamber == x["chamber"].lower() else "other_alignment"
        values["control:"+field+"="+status] = 1.
        d,r,v,u = (int(counts[chamber+"_"+k]) for k in ("d","r","vacant","unattached"))
        check(d+r+v+u == (435 if chamber=="house" else 100) and min(d,r,v,u) >= 0, "Daily seats")
        values["margin:"+chamber+"_gap"] = abs(d-r)
        values["margin:"+chamber+"_edge"] = direction*(d-r)
        values["margin:"+chamber+"_vacant"] = v
        if chamber == "house":
            values["margin:house_unattached"] = u
        else:
            values["margin:senate_tie"] = int(d == r)
            values["margin:senate_full_tie"] = int(d == r == 50)
    return values


def features(row, seats, previous, expanded):
    """Recreate the two predictor sets from the normalized input tables."""
    raw = {k:v for k,v in old.raw_covariates(row).items() if not k.startswith("policy:")}
    check(set(row["blocks"]) == prior.GROUPS, "Unexpected source groups")
    for group, data in row["blocks"].items():
        check(set(data) == set(prior.FIELDS[group].split()), "Unexpected source field")
        raw.update({group+":"+k:v for k,v in data.items()})
    common = {group+":"+field:v for group in ("meetings","batches") for field,v in previous[group].items()}
    raw.update(common)
    updated = {k:v for k,v in raw.items() if not k.startswith("control:")}
    updated.update(politics(row["x"], seats))
    updated.update({"old:"+k:v for k,v in previous["advance"].items()})
    updated.update({"expanded:"+k:v for k,v in expanded.items()})
    raw.update({"advance:"+k:v for k,v in previous["advance"].items()})
    return updated, {"prior:"+k:v for k,v in raw.items()}


def fingerprint(values):
    # Normalize equivalent int and float encodings without rounding any value.
    return sha256(json.dumps({k:float(v) for k,v in values.items() if v}, sort_keys=True,
                             allow_nan=False, separators=(",",":")).encode()).digest()


def replay_graph(where, graph):
    """Traversal labels can be external nodes. Relabel by the least actual bill ID."""
    def links():
        for c in range(108,120):
            for record in old.json_lines(where/"extracted"/(str(c)+".jsonl")):
                check(record["row"]["id"] == record["link"]["id"], "Mismatched linkage")
                yield record["link"]

    components = prior.historical.family_components(links())
    canonical = {}
    for bid in sorted(components):
        canonical.setdefault(components[bid],bid)
    check(components.keys() == graph.keys() and all(graph[i][0] == canonical[component]
          for i,component in components.items()), "Changed family components")
    return len(canonical)


def risks(where, c, graph):
    raw, expected = {}, {}
    for item in old.json_lines(where/"extracted"/(str(c)+".jsonl")):
        bill = item["row"]
        bid = bill["id"]
        check(bid not in raw and bill["congress"] == c and bid.endswith("-"+str(c)),
              "Invalid extracted row")
        _, role, rolling, _, _ = graph[bid]
        if not item["bill"] or (role not in ("train","test") and not rolling):
            continue
        check(item["bill"][0] == bid, "Changed bill identity")
        raw[bid] = item
        for tag in TAGS:
            entry = prior.window(bill,tag)
            if not entry:
                continue
            cut = entry[0]
            if tag in SHORT:
                if c in (117,118) and not f"{1788+2*c}-08-01" <= cut <= f"{1788+2*c}-12-19":
                    continue
                if c == 119 and cut < "2026-09-12":
                    continue
            expected[bid,tag] = entry
    return raw,expected


def elapsed_fields(item, row):
    """Replay timing, pre-checkpoint sponsor joins and the schedule block."""
    bill = item["row"]
    cut, tag = row["checkpoint"], row["stage"]
    intro, day = bill["intro"], legacy.ordinal(cut)
    actor = bill.get("party") or "Unknown"
    legal = [d for d,flag in item["days"] if intro <= d <= cut]
    cosponsors = {member: party for start,stop,member,party in item["members"]
                  if intro <= start <= cut and (not stop or cut < stop)}
    opposite = {"D":"R","R":"D"}.get(actor)
    opposition = sum(p == opposite for p in cosponsors.values()) if opposite else None
    sequence = ("intro","committee","floor","first","second","resolve")
    stage = {"intro_next":"intro","committee_next":"committee",
             "short_intro":"intro","short_committee":"committee"}.get(tag,tag)
    previous = sequence if stage == "day30" else sequence[:sequence.index(stage)]
    earlier = [bill[k] for k in previous if bill[k] and intro <= bill[k] <= cut]
    base = dict(chamber=bill["chamber"],party=actor,month=intro[5:7],
                referrals=sorted(set(bill.get("referrals") or ())),age_days=day-legacy.ordinal(intro),
                days_left=legacy.ordinal(str(1789+2*row["congress"])+"-01-03")-day,
                cosponsors=len(cosponsors),opposition=opposition,bipartisan=None if not opposite else int(opposition>0),
                actions=len(legal),action_days=len(set(legal)),actions_30=sum(day-legacy.ordinal(d)<30 for d in legal),
                reported=int(any(flag for d,flag in item["days"] if intro<=d<=cut)),
                recency=day-legacy.ordinal(max(legal)) if legal else None,
                previous_interval=day-legacy.ordinal(max(earlier)) if earlier else None)
    for k in ("committee","calendar","floor"):
        base[k] = int(bool(bill[k] and intro <= bill[k] <= cut))
    if row["congress"] < 115:
        base.update(chair="Unknown",control="Unknown",alignment="Unknown",other_alignment="Unknown")
    check(all(row["x"][k] == value for k,value in base.items()), "Dated feature mismatch "+row["id"])
    check((row["policy"],row["bill_type"]) == (bill["policy"],bill["bill_type"]), "Changed group label")
    observations = item["bill"][-1]
    recency = {key:min((day-d for d in days if d <= day),default=None) for key,days in observations.items()}
    actions = {name:int(recency.get(k) is not None) for name,k in (
        ("heard","hearing"),("marked_up","markup"),("ordered_report","ordered"),
        ("rule_or_suspension","rule"),("cloture_or_proceed","proceed"))}
    for k in ("report","calendar","committee","hearing"):
        age = recency.get(k)
        actions["recent_"+k] = int(age is not None and age <= 14)
        if k != "report":
            actions["days_since_"+k+"_log"] = log1p(age or 0)
    actions["action_burst"] = sum(day-6 <= d <= day for d in observations.get("activity", ()))
    check(actions == row["blocks"]["schedule"], "Checkpoint schedule mismatch "+row["id"])


def source_records(where, counts):
    """Compact one-pass source replay. Keep only fingerprints, labels and identity."""
    graph, inventory114, used, seen = plan(where)
    components = replay_graph(where,graph)
    seats = {r["day"]:r for r in old.table(where/"control/days.tsv")}
    check(len(seats)==10204, "Daily seats incomplete")
    activity, expanded = [attendance(where, prior_export) for prior_export in (True,False)]
    source = {tag:{} for tag in TAGS}
    metadata = {tag:{} for tag in TAGS}
    observed = {tag:{} for tag in TAGS}
    for c in range(108,120):
        print("Reconstructing source", c, flush=True)
        records, eligible = risks(where,c,graph)
        for row in old.json_lines(where/"source"/(str(c)+".jsonl")):
            bid, tag, cut = row["id"], row["stage"], row["checkpoint"]
            window(row)
            check(eligible.pop((bid,tag),None) == (cut,row["horizon"],row["y"]),
                  "Risk set or outcome mismatch "+bid+" "+tag)
            elapsed_fields(records[bid],row)
            check(row["congress"] == c and bid not in source[tag] and
                  (row["family"],row["role"],row["rolling"],row["seen"]) == graph[bid][:4],
                  "Duplicate opportunity or family mismatch "+bid)
            check(row["role"] in ("train", "test") or row["rolling"], "Unexpected source case")
            meta = (row["family"],row["role"],row["rolling"],cut if tag in SHORT else None)
            metadata[tag][bid] = meta
            raw, original = features(row, seats[cut], activity.values(bid,cut),
                                     notice_values(activity,expanded,bid,cut))
            observed[tag][bid] = tuple(int(bool(raw[k])) for k in
                                      ("old:named","expanded:named","old:panel_days","expanded:panel_days"))
            label = old.binary(row["y"])
            identity = (row["id"], tag, c, row["family"], cut, row["horizon"],
                        row["policy"], row["bill_type"])
            dates = tuple(sorted(activity.dates.get(bid,set()) | expanded.dates.get(bid,set())))
            source[tag][bid] = (identity, fingerprint(raw), fingerprint(original) if c >= 117 else None,
                                label, row["seen"], dates)
        check(not eligible, "Missing normalized opportunities "+str(c))
        del eligible,records
    expected = {tag:selection(rows, inventory114) for tag,rows in metadata.items()}
    dated = {}
    actual = dict(rows={},families={},dates={},gaps=dict(expanded.excluded))
    for role in (*PHASES, "past", "test", "final"):
        values, families = set(), set()
        for tag, splits in expected.items():
            sums = [0,0,0,0]
            for bid in splits[role]:
                families.add(graph[bid][0])
                for j,v in enumerate(observed[tag][bid]):
                    sums[j] += v
                identity, _, _, _, _, dates = source[tag][bid]
                check(all(legacy.within(bid,d) for d in dates), "Out-of-term clustering date")
                values.update(dates or (identity[4],))
            actual["rows"][role+"/"+tag] = dict(n=len(splits[role]),old_named=sums[0],named=sums[1],
                                                 old_panel=sums[2],panel=sums[3])
        actual["families"][role] = len(families)
        actual["dates"][role] = dict(n=len(values),first=min(values),last=max(values))
        dated[role] = values
    check(counts == actual, "Wrong partition coverage or activity dates")
    for phase,(group,_) in PHASES.items():
        check(max(dated[phase]) < min(dated[group]), "Overlapping stage dates "+phase)
        fitted = {graph[i][0] for rows in expected.values() for i in rows[phase]}
        held = {graph[i][0] for rows in expected.values() for i in rows[group]}
        check(not fitted.intersection(held), "Cross-stage family overlap "+phase)
    activity.values.cache_clear()
    return source, expected, used, seen, components


def partition(path, tag, role, ids, source):
    training = role in PHASES
    schema = set(IDENTITY) | {"values"} | ({"y"} if training else set())
    rows, remaining = [], ids.copy()
    for r in old.json_lines(path/role/(tag+".jsonl")):
        i = r["id"]
        check(i in remaining and set(r) == schema and r["stage"] == tag,
              f"Unexpected or duplicate case {role} {tag} {i}")
        remaining.remove(i)
        identity, feature_hash, frozen_hash, y, seen, dates = source[i]
        check(tuple(r[k] for k in IDENTITY) == identity, "Source identity mismatch "+i)
        if training:
            check(old.binary(r["y"]) == y, "Training outcome mismatch "+i)
        values = r["values"]
        check(isinstance(values, dict) and all(type(v) in (float,int) and isfinite(v) and v != 0
                                               for v in values.values()), "Expected sparse, finite values")
        current = {k:v for k,v in values.items() if not k.startswith("prior:")}
        reference = {k:v for k,v in values.items() if k.startswith("prior:")}
        check(fingerprint(current) == feature_hash, f"New feature mismatch {tag} {role} {i}")
        if role == "test":
            check(fingerprint(reference) == frozen_hash, "Historical features mismatch "+i)
        else:
            check(not reference, "Frozen-only feature in training or standalone forecast")
        r["values"] = {intern(k):v for k,v in values.items()}
        rows.append(r)
    check(not remaining, f"Missing cases {role} {tag}")
    return rows


def truth_rows(path, tag, source, expected):
    actual = {}
    for r in old.json_lines(path/"truth"/(tag+".jsonl")):
        i = r["id"]
        check(set(r) == {"id","stage","y","dates","seen"} and r["stage"] == tag and i not in actual,
              "Truth schema")
        _, _, _, y, seen, dates = source[i]
        check(old.binary(r["y"]) == y and old.binary(r["seen"]) == seen and tuple(r["dates"]) == dates,
              "Date block, exposure or truth mismatch "+i)
        actual[i] = dict(observed=y,seen=seen,dates=list(dates))
    check(actual.keys() == expected["test"] | expected["past"], "Truth coverage")
    return actual


def exports(path, tag, rows):
    for cohort in COHORTS:
        sample = subset(rows,cohort)
        for r, label in zip(sample,legacy.components(sample)):
            if cohort in ("119_unscored", "119_repeat"):
                r["subset_block"] = label
            else:
                r["date_block"] = label
                if cohort != "119":
                    r["subset_block"] = label
    remaining = {r["id"]: r for r in rows}
    check(len(remaining) == len(rows), "Duplicate export identity")
    for data in old.table(path/(tag+".tsv")):
        check(data["id"] in remaining, "Extra or duplicated export")
        item = remaining.pop(data["id"])
        for key in (*IDENTITY, "observed","seen","date_block","subset_block","static_index","rolling_index"):
            old.same(data[key],item[key],"Export "+key)
        check(data["meeting_dates"] == ("|".join(item["dates"]) or "NA"), "Exported dates")
        for key in STATIC+ROLLING:
            if key in item["p"]:
                check(float(data[key]) == item["p"][key], "Exported forecast")
            else:
                check(data[key] == "NA", "Forecast for unavailable arm")
    check(not remaining, "Missing exported case")


def bindings(root, where):
    """Refuse to open outcome records until all three forecast locks verify."""
    location = Path("data/expanded-20261219")
    reg_path = root/"registration.json"
    stamp = old.file_hash(reg_path)
    reg = old.read_json(reg_path)
    old.check_claims(reg)
    old.check_stats(reg, dict(version=VERSION,seed=SEED,draws=DRAWS,max_stage_fits=165,
                              primary="119_unscored",sensitivity="119_strict",image=IMAGE,
                              training_ranges_and_tests=RANGES,externally_timestamped=False,
                              release_eligible=False,prospective=False,development_only=True), "Registration")
    for name in ("review_expanded_agenda","review_stage_agenda","review_stage_priority",
                 "review_stage_hierarchy","review_stage_backtest"):
        path = Path("scripts")/(name+".py")
        check(old.file_hash(where/path) == reg["code"][str(path)], "Reviewer version "+name)
    when = datetime.fromisoformat(reg["utc"])
    hashes = {"registration":stamp}
    for phase in (*PHASES, "score"):
        if phase != "score":
            started = old.read_json(root/(phase+"-start.json"))
            check(started["registration"] == stamp and started["pushed"], "Wrong start "+phase)
            begin = datetime.fromisoformat(started["utc"])
            check(when <= begin, "Out-of-order phase "+phase)
            when = begin
        lockfile = root/(phase+"-lock.json")
        lock = old.read_json(lockfile)
        check(lock["registration"] == stamp and when <= datetime.fromisoformat(lock["utc"]),
              "Forecast registration or lock order "+phase)
        when = datetime.fromisoformat(lock["utc"])
        folder = root/("results" if phase == "score" else phase)
        files = {str(location/"run1"/folder.name/p.relative_to(folder)):old.file_hash(p)
                 for p in folder.rglob("*") if p.is_file()}
        check(files and files == lock["files"], "Forecast lock changed "+phase)
        hashes[phase+"_lock"] = old.file_hash(lockfile)
        hashes[folder.name] = old.check_hashes(folder)
    hashes["partition"] = old.check_hashes(root/"partition")
    inputs = reg["inputs"]
    for folder in ("control","actions","source","extracted"):
        file = Path(folder)/"manifest.json"
        check(old.file_hash(where/file) == inputs[str(location/file)], "Changed manifest "+folder)
    for chamber in ("house", "senate"):
        for item in ("panels.tsv", "notices.tsv"):
            check(old.file_hash(where/chamber/item) == inputs[str(location/chamber/item)],
                  "Changed schedule "+chamber+" "+item)
    part = root/"partition"
    for p in part.rglob("*"):
        if p.is_file():
            check(old.file_hash(p) == inputs[str(location/"run1/partition"/p.relative_to(part))],
                  "Changed registered input "+str(p))
    return hashes


def verify_evidence(where):
    for name, pin in PINS.items():
        check(old.file_hash(where/name) == pin, "Changed external reference "+name)
    previous = where/"previous"
    checked = dict(line.split("  ",1)[::-1] for line in (previous/"SHA256SUMS").read_text().splitlines())
    required = ["train-features.tsv", "test-features.tsv", "split.json"]
    required += ["models/"+tag+".json" for tag in TAGS]
    required += ["cases/"+tag+".tsv" for tag in TAGS]
    required += [ch+"/"+kind+".tsv" for ch in ("house","senate") for kind in ("notices","panels")]
    for name in required:
        check(old.file_hash(previous/name) == checked[name], "Changed historical evidence "+name)
    manifest = old.read_json(where/"source/manifest.json")
    for c in range(108,120):
        name = f"extracted/{c}.jsonl"
        check(old.file_hash(where/name) == manifest["inputs"]["data/expanded-20261219/"+name],
              "Changed extracted record "+name)
    for name,pin in manifest["outputs"].items():
        relative = Path(name).relative_to("data/expanded-20261219/source")
        check(old.file_hash(where/"source"/relative) == pin, "Changed opportunity file "+name)


def review_tag(root, where, tag, source, expected):
    truth = truth_rows(root/"partition",tag,source,expected)
    reports, cases = {}, {}
    for phase, (role, _) in PHASES.items():
        train = partition(root/"partition",tag,phase,expected[phase],source)
        held = partition(root/"partition",tag,role,expected[role],source)
        reports[phase] = replay_model(root,where/"previous",phase,tag,train,held)
        for index,row in enumerate(held):
            i = row["id"]
            row.pop("values")
            if phase == "rolling":
                check(i in cases and all(cases[i][k] == row[k] for k in IDENTITY)
                      and cases[i]["congress"] == 119, "Static/rolling identity mismatch")
                cases[i]["p"].update(row["p"])
                cases[i]["rolling_index"] = index
            else:
                check(i not in cases, "Duplicate time split")
                cases[i] = dict(row,static_index=index,rolling_index="NA",**truth[i])
        del train,held
    check(cases.keys() == truth.keys(), "Forecast coverage")
    rows = list(cases.values())
    overlap, maximum = 0, 0.
    for previous in old.table(where/"previous/cases"/(tag+".tsv")):
        i = previous["id"]
        if i in cases:
            item = cases[i]
            check(item["seen"] and item["checkpoint"] == previous["checkpoint"] and
                  item["observed"] == int(previous["observed"]), "Wrong historical case replay")
            delta = abs(float(previous["agenda"])-item["p"]["frozen"])
            check(delta <= 1.e-12, "Changed historical forecast "+i)
            maximum = max(maximum, delta)
            overlap += 1
    reports["static"].update(replayed_legacy_cases=overlap,maximum_legacy_error=maximum)
    exports(root/"results",tag,rows)
    return reports, rows


def summary_cells(path):
    summary = old.read_json(path)
    old.check_claims(summary)
    old.check_stats(summary, dict(version=VERSION,release_eligible=False,mode="retrospective",
                                  seed=SEED,draws=DRAWS,fits=165), "Summary")
    check(tuple(group["id"] for group in summary["cohorts"]) == COHORTS, "Invalid cohort keys")
    lookup = {}
    for group in summary["cohorts"]:
        tags = [c["id"] for c in group["stages"]]
        check(len(tags) == len(TAGS) and set(tags) == set(TAGS), "Missing or repeated target")
        for cell in group["stages"]:
            lookup[group["id"],cell["id"]] = cell
    strict = old.read_json(path.parent/"strict.json")
    old.check_claims(strict)
    check(strict["id"] == "119_strict" and len(strict["stages"]) == len(TAGS)
          and {s["id"] for s in strict["stages"]} == set(TAGS), "Wrong strict cohort")
    for cell in strict["stages"]:
        lookup["119_strict",cell["id"]] = cell
    return [*summary["cohorts"],strict], lookup


def review(root, where=Path(".")):
    hashes = bindings(root,where)
    verify_evidence(where)
    cohorts, lookup = summary_cells(root/"results/summary.json")
    source, expected, used, seen, components = source_records(where,old.read_json(root/"partition/counts.json"))
    stage_report, totals, bills = {}, Counter(), defaultdict(set)
    observed, cells, fit_count, comparisons, probabilities = 0,0,0,0,0
    overlap, source_n = 0, sum(map(len,source.values()))
    highest, max_gradient, interval_error = 0.,0.,0.
    for tag in TAGS:
        print("Verifying models and outcomes",tag,flush=True)
        reports, rows = review_tag(root,where,tag,source.pop(tag),expected.pop(tag))
        overlap += reports["static"]["replayed_legacy_cases"]
        for entry in reports.values():
            fit_count += len(entry["fits"])
            probabilities += entry["probabilities"]
            highest = max(highest,entry["max_error"])
            max_gradient = max(max_gradient, *(v["gradient"] for v in entry["fits"].values()))
        stage_report[tag] = dict(phases=reports,cohorts={})
        observed += len(rows)
        for cohort in (*COHORTS, "119_strict"):
            sample = ([r for r in subset(rows,"119_unscored") if r["family"] not in seen]
                      if cohort == "119_strict" else subset(rows,cohort))
            totals[cohort] += len(sample)
            bills[cohort].update(r["id"] for r in sample)
            replay = summary_cell(lookup[cohort,tag],sample,cohort)
            replay["prior_training_family_cases"] = sum(r["family"] in used for r in sample)
            replay["prior_evaluation_family_cases"] = sum(r["family"] in seen for r in sample)
            stage_report[tag]["cohorts"][cohort] = replay
            comparisons += replay["comparisons"]
            interval_error = max(interval_error,replay["max_interval_error"])
            cells += int(bool(sample))
        del rows,sample
    for report in cohorts:
        k = report["id"]
        old.check_stats(report,dict(cases=totals[k],bills=len(bills[k])), "Cohort "+k)
    check(fit_count == 165 and totals["119_unscored"]+totals["119_repeat"] == totals["119"]
          and sum(totals[key] for key in ("114","117","118","119")) == observed, "Aggregate coverage")
    check(overlap == 103949 and observed == 150565 and probabilities == 1155904,
          "Changed common or held forecast coverage")
    return dict(version=VERSION,status="replayed",mode="retrospective",release_eligible=False,
                replayed_legacy_cases=overlap, normalized_windows=source_n,
                reviewer_fits=0, fits_checked=fit_count, inventory=144388, components=components, unique_stage_cases=observed,
                probabilities=probabilities, cohorts=dict(totals), nonempty=cells, draws_per_resample=DRAWS,
                comparisons=comparisons,interval_endpoints=comparisons*4, maximum_interval_error=interval_error,
                maximum_prediction_error=highest, maximum_gradient=max_gradient,
                hashes=hashes, stages=stage_report,
                limits="Starts at normalized title hashes, links, actions, sponsor records, policy labels, "
                       "priority and coalition blocks, notices and seat histories. Checks derived windows and outcomes, "
                       "joins, temporal separation and arithmetic. "
                       "No reclassification, external timestamping, prospective test or causal identification.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("--report",required=True,type=Path)
    args = cli.parse_args()
    result = review(args.root)
    with args.report.open("x",encoding="utf-8") as handle:
        json.dump(result,handle,sort_keys=True,indent=2,allow_nan=False)
        handle.write("\n")
    print(result["status"], result["fits_checked"], result["probabilities"])
