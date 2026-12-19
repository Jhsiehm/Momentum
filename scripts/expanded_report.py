"""Produce inspectable evaluation tables and reconcile every ordered forecast with its locked digest."""
from collections import defaultdict, Counter
import csv
from datetime import date, timedelta
from hashlib import sha256
import shutil

from engine import expanded_agenda as study, stage_backtest as v1
from scripts.expanded_docker import RUN, ORDER, DOCS, PART, REG, digest, lock, inventory
from scripts.expanded_extract import ROOT, read, verify, check, save
from scripts.expanded_source import table

EXAMINE = ("114", "117", "118", "119_repeat", "119_unscored", "119_strict")
TERMS = (114, 117, 118, 119)


def export(path, rows):
    items = iter(rows)
    row = next(items)
    with path.open("x") as f:
        writer = csv.DictWriter(f, list(row), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerow(row)
        writer.writerows(items)


def pair(cohort):
    return ("narrow" if cohort == "114" else "frozen",
            "candidate" if cohort.startswith("119") else "broad_control")


def scores(groups):
    for group in groups:
        for s in group["stages"]:
            for name, item in s["arms"].items():
                m = item or {}
                yield dict(cohort=group["id"], stage=s["id"], days=s["days"], n=s["n"], events=s["events"],
                           families=s["families"], blocks=s["blocks"], effective_blocks=s["effective_blocks"],
                           sparse=int(s["sparse"]), candidate_screen=int(s["screen"]) if name == "candidate" else "NA", arm=name,
                           **{k: m.get(k, "NA") for k in ("brier", "log_loss", "accuracy", "tp", "fp",
                               "tn", "fn", "expected", "top_hits", "top_n", "precision")})


def contrasts(groups):
    for group in groups:
        for s in group["stages"]:
            for name, item in s["contrasts"].items():
                a, b = study.PAIRS[name]
                v = item or dict(date_ci=("NA", "NA"), family_ci=("NA", "NA"), delta="NA", supported=False)
                yield dict(cohort=group["id"], stage=s["id"], n=s["n"], events=s["events"],
                           contrast=name, left=a, weight=.98 if name == "practical" else 1., right=b,
                           delta=v["delta"], date_low=v["date_ci"][0], date_high=v["date_ci"][1],
                           family_low=v["family_ci"][0], family_high=v["family_ci"][1],
                           supported=int(v["supported"]) if item else "NA")


def verify_stream(rows, phase, tag, expected):
    index = "rolling_index" if phase == "rolling" else "static_index"
    arms = study.PHASES[phase][1]
    h = sha256()
    for i, r in enumerate(sorted(rows, key=lambda x: int(x[index]))):
        check(int(r[index]) == i and r["stage"] == tag, "Prediction index")
        data = dict(id=r["id"], stage=tag, p={k: float(r[k]) for k in arms})
        h.update((v1.encode(data)+"\n").encode())
    check(h.hexdigest() == expected, "Forecast lock replay failed "+phase+" "+tag)
    return h.hexdigest()


def review(case, raw):
    tag = case["stage"]
    own = raw["house" if case["id"].startswith("hr") else "senate"]
    passages = sorted(d for d in (raw["house"], raw["senate"]) if d)
    first = passages[0] if passages else None
    second = passages[1] if len(passages) == 2 else None
    keys = dict(intro=raw["intro"], intro_next=raw["intro"], short_intro=raw["intro"],
                committee=raw["committee"], committee_next=raw["committee"], short_committee=raw["committee"],
                floor=raw["floor"], first=first, second=second, resolve=raw["resolve"],
                day30=str(date.fromisoformat(raw["intro"])+timedelta(days=30)))
    start = keys[tag]
    horizon = str(date.fromisoformat(start)+timedelta(days=14 if tag in study.prior.SHORT else 90))
    if tag in ("intro_next", "short_intro", "committee_next", "short_committee"):
        options = {"floor": raw["floor"], "first": first}
        if tag in ("intro_next", "short_intro"):
            options["committee"] = raw["committee"]
    elif tag in ("second", "resolve"):
        options = {"enactment": raw["law"]}
    elif tag == "first":
        options = {"second": second}
    else:
        options = {"origin": own}
    when = min((d for d in options.values() if d), default=None)
    y = int(bool(when and start < when <= horizon))
    agrees = (start == case["checkpoint"] and horizon == case["horizon"] and y == int(case["observed"])
              and (not when or when > start) and not (tag == "day30" and when == horizon)
              and (tag != "resolve" or bool(second and start >= second)))
    kind = ("outside horizon" if when and when > horizon else "inside horizon" if when else "absent in snapshot")
    chamber, number = ("house", raw["id"][2:]) if raw["id"].startswith("hr") else ("senate", raw["id"][1:])
    num, c = number.split("-")
    return dict(event="|".join(k for k, d in options.items() if when and d == when) or "NA",
                date=when or "NA", replay_checkpoint=start, replay_horizon=horizon, replay_y=y,
                review=kind if agrees else "DISAGREEMENT", sponsor=raw["sponsor"] or "NA",
                source=f"https://www.congress.gov/bill/{c}th-congress/{chamber}-bill/{num}/all-actions")


def error_slots(cohort, tag, rows, records):
    left, right = pair(cohort)
    for y, name in ((1, "miss"), (0, "false alarm")):
        candidates = [r for r in rows if int(r["observed"]) == y and (float(r[right]) >= .5) != bool(y)]
        slot = dict(cohort=cohort, stage=tag, error=name, model=right, pool=len(candidates))
        if not candidates:
            yield dict(slot, **{k: "NA" for k in "id checkpoint horizon observed baseline probability event date "
                                 "replay_checkpoint replay_horizon replay_y review sponsor source".split()})
            continue
        row = min(candidates, key=lambda r: (-(float(r[right])-y)**2, r["id"]))
        yield dict(slot, id=row["id"], checkpoint=row["checkpoint"], horizon=row["horizon"], observed=y,
                   baseline=row[left], probability=row[right], **review(row, records[row["id"]]))


def strata(row, raw, control, features):
    for panel in features["panels"] or ["unknown"]:
        yield "panel", panel
    yield "control", "H "+control["house_control"]+" / S "+control["senate_control"]
    yield "party", raw["party"] or "Unknown"
    yield "chamber", raw["chamber"]
    yield "policy", row["policy"]
    yield "mechanism", row["bill_type"]
    yield "notice", ("direct" if "expanded:named" in features["values"] else "no direct record")


def categories(cohort, tag, rows, records, seats, features):
    a, b = pair(cohort)
    groups = defaultdict(Counter)
    for row in rows:
        raw = records[row["id"]]
        y, l, r = int(row["observed"]), float(row[a]), float(row[b])
        for key in strata(row, raw, seats[row["checkpoint"]], features[row["id"]]):
            g = groups[key]
            g.update(dict(n=1, y=y, left=(l-y)**2, right=(r-y)**2, a=int((l >= .5) == bool(y)),
                          b=int((r >= .5) == bool(y))))
    for (name, level), g in sorted(groups.items()):
        n = g["n"]
        yield dict(cohort=cohort, stage=tag, field=name, level=level, n=n, events=g["y"],
                   sparse=int(min(g["y"], n-g["y"]) < 10), baseline=a, estimate=b,
                   baseline_brier=g["left"]/n, estimate_brier=g["right"]/n, gain=(g["left"]-g["right"])/n,
                   baseline_accuracy=g["a"]/n, estimate_accuracy=g["b"]/n)


def inputs():
    for phase in ORDER:
        lock(phase, digest(REG))
    check(read(RUN/"score-lock.json")["files"] == inventory(RUN/"results"), "Changed scoring")
    for name in ("source", "extracted", "fixed"):
        verify(read(ROOT/name/"manifest.json")["outputs"])
    verify(read(REG)["inputs"])


def publish():
    inputs()
    summary = read(RUN/"results/summary.json")
    groups = [*summary["cohorts"], read(RUN/"results/strict.json")]
    used = {r["family"] for r in table(ROOT/"source/families.tsv") if r["previously_scored"] == "1"}
    records = {r["row"]["id"]: r["row"] for c in TERMS for r in v1.lines(ROOT/"extracted"/f"{c}.jsonl")}
    seats = {r["day"]: r for r in table(ROOT/"control/days.tsv")}
    cases = DOCS/"cases"
    cases.mkdir()
    evidence, audit, errors = [], {}, []
    for phase in ORDER:
        folder = DOCS/"models"/phase
        folder.mkdir(parents=True)
        for tag in study.prior.TARGETS:
            shutil.copyfile(RUN/phase/tag/"model.json", folder/(tag+".json"))
        shutil.copyfile(RUN/phase/"hashes.json", folder/"hashes.json")
        for suffix in ("start", "lock"):
            name = phase+"-"+suffix+".json"
            shutil.copyfile(RUN/name, DOCS/name)
    for tag in study.prior.TARGETS:
        print("Exporting", tag, flush=True)
        file = cases/(tag+".tsv")
        shutil.copyfile(RUN/"results"/file.name, file)
        rows = list(table(file))
        for phase in ORDER:
            selected = [r for r in rows if (r["congress"] == "114" if phase == "early" else
                         r["congress"] == "119" if phase == "rolling" else r["congress"] != "114")]
            expected = digest(RUN/phase/tag/"predictions.jsonl")
            audit[phase+"/"+tag] = verify_stream(selected, phase, tag, expected)
        selected_ids = {r["id"] for r in rows}
        features = {r["id"]: dict(panels=r["panels"], values={}) for r in v1.lines(ROOT/"fixed"/(tag+".jsonl"))
                    if r["id"] in selected_ids}
        for role in ("test", "past"):
            for r in v1.lines(PART/role/(tag+".jsonl")):
                if "expanded:named" in r["values"]:
                    features[r["id"]]["values"]["expanded:named"] = 1
        for group in groups:
            cohort = group["id"]
            sample = [r for r in rows if r["congress"] == cohort[:3]]
            if cohort in ("119_unscored", "119_repeat", "119_strict"):
                sample = [r for r in sample if int(r["seen"]) == int(cohort == "119_repeat")
                          and (cohort != "119_strict" or r["family"] not in used)]
            cell = next(s for s in group["stages"] if s["id"] == tag)
            check((len(sample), sum(int(r["observed"]) for r in sample)) == (cell["n"], cell["events"]),
                  "Cohort drift")
            evidence.extend(categories(cohort, tag, sample, records, seats, features))
            if cohort in EXAMINE:
                errors.extend(error_slots(cohort, tag, sample, records))
    export(DOCS/"scores.tsv", scores(groups))
    export(DOCS/"contrasts.tsv", contrasts(groups))
    export(DOCS/"subgroups.tsv", evidence)
    export(DOCS/"error-review.tsv", errors)
    save(DOCS/"stream-replay.json", audit)
    print("Error slots", Counter(r["review"] for r in errors))
    for src, dst in ((PART/"hashes.json", "partition-hashes.json"), (PART/"counts.json", "partition-counts.json"),
                     (RUN/"partition-manifest.json", "partition-manifest.json"), (RUN/"score-lock.json", "score-lock.json"),
                     (RUN/"results/hashes.json", "score-hashes.json"), (RUN/"results/summary.json", "summary.json"),
                     (RUN/"results/strict.json", "strict.json")):
        shutil.copyfile(src, DOCS/dst)
    check(not any(r["review"] == "DISAGREEMENT" for r in errors), "Inspect retained review disagreements")


if __name__ == "__main__":
    publish()
