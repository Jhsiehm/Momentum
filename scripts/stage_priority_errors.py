"""Trace the largest full-model miss and false alarm in every registered evaluation cell.

Read only completed, forecast-locked score files and the pinned event projections.
No fitting, substitution, tuning or reclassification.
"""
from collections import Counter
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import csv
import io
import json
import re
import subprocess
import sys
import tempfile


RUN = Path("data/priority-20261219/run1")
PROJ = Path("data/stage-study/projection3")
REG, LOCK, RESULTS = RUN/"registration.json", RUN/"forecast-lock.json", RUN/"results"
SELF = Path("scripts/stage_priority_errors.py")
DOCS = Path("docs/operations/runs/2026-12-19-stage-priority")
IMAGE = "sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515"
INDEX = "62e18e31972292dc53491e7993103a7c25db873eae0696e4fb610a2c65066dda"
LONG = ("intro_next", "committee_next", "floor", "first", "second", "resolve", "intro", "committee", "day30")
SHORT = ("short_intro", "short_committee")
COHORTS = {"fresh": LONG, "returning": LONG, "prior119": LONG, "historical": LONG,
           "late": SHORT, "autumn": SHORT}
KINDS = ("miss", "false_alarm")
FIELDS = ("cohort", "stage", "days", "kind", "case_n", "error_n", "tied_at_max", "status", "id",
          "checkpoint", "horizon", "observed", "full", "full_squared", "hierarchy", "recommended",
          "replay_checkpoint", "replay_horizon", "event", "event_date", "replay_y", "date_check",
          "interpretation", "url")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def pred(tag):
    return RUN/"fit"/tag/"predictions.jsonl"


def sources():
    """Refuse pre-lock, incomplete and changed inputs before sampling any outcomes."""
    record, lock = read(REG), read(LOCK)
    check(record["version"] == "stage-priority-v1" and record["image"] == IMAGE and
          record["last_outcome"] == "2026-12-10" and not record["release_eligible"]
          and lock["registration"] == digest(REG), "Invalid forecast lock")
    scores = read(RESULTS/"hashes.json")
    inputs = [SELF, REG, LOCK, RESULTS/"hashes.json", PROJ/"index.json"]
    check(digest(PROJ/"index.json") == INDEX == record["inputs"][str(PROJ/"index.json")],
          "Changed projection inventory")
    index = read(PROJ/"index.json")
    for c in range(117, 120):
        for kind in ("hr", "s"):
            p = PROJ/f"BILLSTATUS-{c}-{kind}.jsonl"
            check(digest(p) == index["files"][p.name] == record["inputs"][str(p)], "Changed projection")
            inputs.append(p)
    for tag in LONG+SHORT:
        path = pred(tag)
        check(digest(path) == lock["files"][str(path)], "Changed prediction")
        inputs.append(path)
    for name in ["summary.json", *[tag+".tsv" for tag in LONG+SHORT]]:
        path = RESULTS/name
        check(digest(path) == scores[name], "Changed scores")
        inputs.append(path)
    return inputs


def kind(p, y):
    return "correct" if (p >= .5) == y else ("miss" if y else "false_alarm")


def sample():
    summary = read(RESULTS/"summary.json")
    check(summary["version"] == "stage-priority-v1" and summary["release_eligible"] is False
          and summary["mode"] == "retrospective", "Unexpected study")
    cells = {(c["id"], s["id"]): s for c in summary["cohorts"] for s in c["stages"]}
    check(set(cells) == {(c, t) for c in COHORTS for t in COHORTS[c]}, "Missing cohort or target")
    check(sum(len(c["stages"]) for c in summary["cohorts"]) == len(cells), "Duplicate cell")
    seen, counts, errors, selection, ties = set(), Counter(), Counter(), {}, Counter()
    for tag in LONG+SHORT:
        with (RESULTS/(tag+".tsv")).open(newline="") as f, pred(tag).open() as forecasts:
            for r in csv.DictReader(f, delimiter="\t", strict=True):
                ident, cohort = r["id"], r["cohort"]
                k = (cohort, tag)
                check(k in cells and (ident, tag) not in seen and r["stage"] == tag, "Repeated or unknown row")
                seen.add((ident, tag))
                counts[k] += 1
                locked = json.loads(next(forecasts))
                check(all(str(locked[field]) == r[field] for field in
                          ("id", "stage", "congress", "family", "checkpoint", "cohort")), "Wrong locked case")
                for arm in ("full", "recommended", "hierarchy"):
                    check(0 <= float(r[arm]) == locked["p"][arm] <= 1, "Wrong locked probability")
                y, p = int(r["observed"]), float(r["full"])
                err, loss = kind(p, y), (p-y)**2
                check(y in (0, 1) and err == r["full_error"] and loss == float(r["full_squared"]),
                      "Incorrect full error or squared loss")
                if err == "correct":
                    continue
                group = cohort, tag, err
                errors[group] += 1
                if group not in selection or loss > selection[group][0]:
                    selection[group], ties[group] = (loss, r), 1
                elif loss == selection[group][0]:
                    ties[group] += 1
                    if ident < selection[group][1]["id"]:
                        selection[group] = loss, r
            check(next(forecasts, None) is None, "Unmatched locked prediction")
    rows = []
    for c, tags in COHORTS.items():
        for tag in tags:
            n, s = counts[c, tag], cells[c, tag]
            check(s["n"] == n, "Missing scores")
            for err, metric in zip(KINDS, ("fn", "fp")):
                key = c, tag, err
                check(errors[key] == (s["arms"]["full"][metric] if n else 0), "Incorrect error count")
                entry = dict(cohort=c, stage=tag, days=14 if tag in SHORT else 90, kind=err,
                             case_n=n, error_n=errors[key], tied_at_max=ties[key])
                if key in selection:
                    item = selection[key][1]
                    entry.update(status="selected", **{field: item[field] for field in FIELDS[8:16]})
                else:
                    entry["status"] = "no cases" if not n else "no errors of this kind"
                    entry["url"] = "NA"
                rows.append(entry)
    return rows


def evidence(r, item):
    """Independently reconstruct the target date and both ends of the eligible interval."""
    tag = item["stage"]
    intro = r["intro"]
    own = "house" if r["id"].startswith("hr") else "senate"
    chambers = sorted(x for x in (r["house"], r["senate"]) if x)
    first = chambers[0] if chambers else None
    second = chambers[1] if len(chambers) == 2 else None
    day30 = (date.fromisoformat(intro)+timedelta(days=30)).isoformat() if intro else None
    starts = dict(intro=intro, committee=r["committee"], floor=r["floor"], first=first, second=second,
                  resolve=r["resolve"], day30=day30, intro_next=intro, committee_next=r["committee"],
                  short_intro=intro, short_committee=r["committee"])
    start = starts[tag]
    if tag in ("intro_next", "short_intro", "committee_next", "short_committee"):
        options = [("floor consideration", r["floor"]), ("first passage", first)]
        if tag in ("intro_next", "short_intro"):
            options.insert(0, ("committee work", r["committee"]))
        target = " / ".join(name for name, _ in options)
    else:
        if tag in ("second", "resolve"):
            target, event = "enactment", r["law"]
        elif tag == "first":
            target, event = "second passage", second
        else:
            target, event = own.title()+" passage", r[own]
        options = [(target, event)]
    when = min((value for _, value in options if value), default=None)
    event = " and ".join(name for name, dt in options if dt and dt == when) if when else target
    horizon = (date.fromisoformat(start)+timedelta(days=item["days"])).isoformat() if start else ""
    y = int(bool(start and when and start < when <= horizon))
    ok = (start == item["checkpoint"] and horizon == item["horizon"] and y == int(item["observed"])
          and horizon <= "2026-12-10" and horizon < f"{1789+2*r['congress']}-01-03"
          and (not when or when > start) and not (tag == "day30" and when == horizon)
          and (tag != "resolve" or bool(second and start >= second)))
    if not ok:
        text = "Date or label disagreement. Retain for review."
    elif not when:
        text = "No qualifying event in the frozen record."
    elif when > horizon:
        days = (date.fromisoformat(when)-date.fromisoformat(horizon)).days
        text = f"Event recorded {days} day{'s' if days != 1 else ''} after the horizon."
    else:
        days = (date.fromisoformat(when)-date.fromisoformat(start)).days
        text = f"Event recorded on day {days} of {item['days']}."
    _, number, congress = re.fullmatch(r"(hr|s)([1-9][0-9]*)-(11[789])", r["id"]).groups()
    return dict(replay_checkpoint=start, replay_horizon=horizon, event=event, event_date=when,
                replay_y=y, date_check="match" if ok else "disagreement", interpretation=text,
                url=f"https://www.congress.gov/bill/{congress}th-congress/{own}-bill/{number}/all-actions")


def trace(rows):
    wanted = {r["id"] for r in rows if r["status"] == "selected"}
    found = {}
    for c in range(117, 120):
        for kind_ in ("hr", "s"):
            with (PROJ/f"BILLSTATUS-{c}-{kind_}.jsonl").open() as stream:
                for line in stream:
                    bill = json.loads(line)
                    if bill["id"] in wanted:
                        check(bill["id"] not in found, "Duplicate selected projection")
                        found[bill["id"]] = bill
    check(set(found) == wanted, "Missing selected projection")
    for r in rows:
        if r["status"] == "selected":
            r.update(evidence(found[r["id"]], r))
    return rows


def format_reports(rows):
    tab = io.StringIO(newline="")
    writer = csv.DictWriter(tab, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    ledger = tab.getvalue().encode()
    selected = [r for r in rows if r["status"] == "selected"]
    empty = sum(r["status"] == "no cases" for r in rows)
    distinct = len({r["id"] for r in selected})
    matched = sum(r["date_check"] == "match" for r in selected)
    misses = sum(r["kind"] == "miss" for r in selected)
    late = sum(r["kind"] == "false_alarm" and bool(r["event_date"])
               and r["event_date"] > r["horizon"] for r in selected)
    lines = [
        "# Largest full-model classification errors by target",
        "",
        f"**{matched} of {len(selected)} sampled errors matched the frozen event dates.** "
        f"The sample contains {misses} misses and {len(selected)-misses} false alarms on {distinct} distinct bills. "
        f"Of {len(rows)} requested slots, {empty} had no evaluation cases and "
        f"{len(rows)-len(selected)-empty} had cases but no errors of the requested kind. No replacements were made.",
        "",
        f"Of the sampled false alarms, {late} had a qualifying event recorded after the horizon. "
        "This separates a timing error from an absence of recorded action through the snapshot. "
        "A missing event does not demonstrate permanent failure. The sample cannot determine why a bill advanced or stalled.",
        "",
        "## Rule and interpretation",
        "",
        "The [registered rule](../../../research/STAGE_PRIORITY_20261219.md#evaluation-and-error-review) selects "
        "one miss and one false alarm for each of 40 cohort and target combinations. A full-model probability "
        "of at least 50% predicts an event. A miss is an event predicted below 50%. A false alarm is a forecast "
        "at or above 50% without a recorded event in the window. The highest squared error in each group is selected "
        "using the unrounded forecast, with equal maxima broken by ascending canonical bill ID. "
        "The [case table](errors.tsv) preserves full probabilities, the number of tied maxima, denominators, "
        "both comparator probabilities, source dates, reconstructed labels and all missing slots.",
        "",
        "The 90-day cohorts are fresh and returning 119th Congress families from July 3 through September 11, 2026, "
        "the earlier 119th evaluation through July 2 and the pooled historical 117th–118th evaluation. "
        "Returning families appeared in the earlier 119th evaluation. The 14-day cohorts are the late 119th and "
        "the autumn 117th–118th comparisons. The shorter targets remain separate throughout.",
        "",
        "An introduction-to-activity event is the earliest substantive committee work, floor consideration or "
        "first passage. A committee-to-activity event is the earliest floor consideration or first passage. "
        "Floor, introduction, committee and day 30 otherwise target origin passage. First passage targets the "
        "other chamber. Second passage and resolution target enactment. A qualifying event must come after the "
        "checkpoint and by the horizon, including the final day except the excluded day-30 boundary cases. "
        "Dates shown after a horizon are descriptive only, including any recorded after the December 10 evaluation cutoff.",
        "",
        "The review independently recalculates dates from the existing event projection. It does not independently "
        "classify raw legislative action text, establish archival completeness or validate the model. These extremes "
        "are deliberately unrepresentative. A bill can appear in several targets. The study is retrospective, and "
        "the review adds no fitted model, reclassification, parameter change or issued forecast.",
        "",
        "## Sample coverage",
        "",
        "| Cohort | Days | Targets | Cases | All misses | All false alarms | Selected | No cases | No such error | Date disagreements |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for c, tags in COHORTS.items():
        subset = [r for r in rows if r["cohort"] == c]
        nums = [subset[0]["days"], len(tags), sum(r["case_n"] for r in subset if r["kind"] == "miss")]
        nums += [sum(r["error_n"] for r in subset if r["kind"] == err) for err in KINDS]
        nums += [sum(r["status"] == status for r in subset) for status in
                 ("selected", "no cases", "no errors of this kind")]
        nums.append(sum(r.get("date_check") == "disagreement" for r in subset))
        lines.append("| "+c+" | "+" | ".join(f"{n:,}" for n in nums)+" |")
    lines.extend(["", "## Date traces and shortfalls", "",
                  "Counts show all errors of that kind over all cases for that target and cohort. "
                  "A dash indicates an unavailable value. Bill links open the full Congress.gov actions page. "
                  "The frozen projection governs the replay if a live page changes.", ""])
    for c in COHORTS:
        lines.extend(["### "+c, "",
                      "| Target | Error | Count | Bill | Full probability | Loss | Checkpoint | Horizon | Recorded event and interpretation |",
                      "|---|---|---:|---|---:|---:|---|---|---|"])
        for r in (r for r in rows if r["cohort"] == c):
            label = r["kind"].replace("_", " ")
            count = f'{r["error_n"]:,}/{r["case_n"]:,}' if r["case_n"] else "—"
            base = f'| {r["stage"]} | {label} | {count} | '
            if r["status"] != "selected":
                lines.append(base+"— | — | — | — | — | "+r["status"].capitalize()+". |")
                continue
            detail = (r["event"].capitalize()+" on "+r["event_date"]+". ") if r["event_date"] else ""
            lines.append(base+f'[{r["id"]}]({r["url"]}) | {float(r["full"]):.3%} | {float(r["full_squared"]):.7f} | '
                         f'{r["checkpoint"]} | {r["horizon"]} | {detail}{r["interpretation"]} |')
        lines.append("")
    lines.extend(["## Reproduction", "",
                  "Run `python3 -B scripts/stage_priority_errors.py`"
                  " from the repository root with the original locked run, score hashes, "
                  "pinned projections and study image available. The [review utility](../../../../scripts/stage_priority_errors.py) "
                  "verifies the registration, prediction files, score inputs and projection hashes before selecting cases. "
                  "It checks all locked full, hierarchy and recommended probabilities against the score records and "
                  "all full-model error counts against the summary. The read-only, network-disabled container "
                  "receives no training records. It writes to a temporary directory and preserves existing reports with different bytes.",
                  "", "| Artifact | SHA-256 |", "|---|---|"])
    for title, h in [("Registration", digest(REG)), ("Forecast lock", digest(LOCK)),
                     ("Score hashes", digest(RESULTS/"hashes.json")), ("Projection index", INDEX),
                     ("Review utility", digest(SELF)), ("Case table", sha256(ledger).hexdigest())]:
        lines.append(f"| {title} | `{h}` |")
    return {"errors.tsv": ledger, "errors.md": ("\n".join(lines)+"\n").encode()}


def launch():
    inputs = sources()
    command = ["docker", "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
               "--security-opt", "no-new-privileges"]
    for p in inputs:
        command.extend(["--mount", f"type=bind,source={p.resolve()},target=/study/{p},readonly"])
    with tempfile.TemporaryDirectory(dir=RUN) as tmp:
        output = Path(tmp)
        subprocess.run(command + ["--mount", f"type=bind,source={output.resolve()},target=/study/out",
                                  IMAGE, "-O", str(SELF), "_inside"], check=True)
        for name in ("errors.tsv", "errors.md"):
            path, raw = DOCS/name, (output/name).read_bytes()
            if path.exists():
                check(path.read_bytes() == raw, f"Refusing to replace changed report {name}")
            else:
                with path.open("xb") as f:
                    f.write(raw)
            print(digest(path), path)


if __name__ == "__main__":
    if sys.argv[1:] == ["_inside"]:
        sources()
        for name, data in format_reports(trace(sample())).items():
            (Path("out")/name).write_bytes(data)
    else:
        launch()
