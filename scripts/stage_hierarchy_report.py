"""Derived, read-only score tables and a fixed diagnostic selection from the locked predictions."""
from collections import Counter
import csv
from datetime import date, timedelta
import json
from pathlib import Path

from scripts.stage_backtest_docker import digest, verify

ROOT = Path("data/hierarchy-20261219/run1")
PROJECTION = Path("data/stage-study/projection3")
ARMS = ("current", "hierarchy", "type_only", "specific")
NAMES = ("Current", "Hierarchy", "Type only", "Detailed")
LABELS = dict(intro_next="Introduction → activity", committee_next="Committee → floor or passage",
              floor="Floor → first passage", first="First → second passage", second="Both → law",
              resolve="Resolution → law", intro="Introduction → first passage",
              committee="Committee → first passage", day30="Day 30 → first passage")


def span(values):
    return " to ".join(f"{v:+.8f}" for v in values)


def tab(path):
    with path.open() as src:
        yield from csv.DictReader(src, delimiter="\t", strict=True)


def append_table(lines, headers, rows):
    lines.extend(["", "| "+" | ".join(headers)+" |", "|"+"|".join(["---"]*len(headers))+"|"])
    lines.extend("| "+" | ".join(map(str, row))+" |" for row in rows)
    lines.append("")


def compare(summary, out):
    lines = ["# Paired results by checkpoint", "",
             "Each target has its own risk set. Repeated bills across targets cannot be summed as unique bills. "
             "Brier is the mean squared probability error. Lower Brier and log loss are better. "
             "Accuracy and the four confusion counts use a 50% threshold. Expected is the sum of probabilities. "
             "Top shows hits among the 20 highest scores, or all bills if fewer. Ties use ascending ID.",
             "", "Each difference subtracts the second arm. The limits are paired 95% family bootstrap percentiles. "
             "The practical contrasts subtract 98% of current loss. The same stage in both earlier Congresses "
             "is pooled by bill. Separate Congress tables follow below."]
    for group in summary["cohorts"]:
        lines += ["", "## "+group["label"], "",
                  f'{group["cases"]:,} evaluations on {group["bills"]:,} bills.']
        if group["id"] == "unlisted":
            lines += ["", "Earlier case lists selected bills by recorded stages. Removing their families "
                      "eliminates four risk sets and leaves four other outcomes entirely negative. "
                      "Only the introduction-to-activity outcome contains both classes."]
        rows, intervals = [], []
        for s in group["stages"]:
            tag = s["id"]
            if not s["n"]:
                rows.append([LABELS[tag], "No cases"] + ["—"]*11)
                continue
            for arm, label in zip(ARMS, NAMES):
                m = s[arm]
                rows.append([f'[{LABELS[tag]}]({tag}.tsv)', label, f'{s["events"]}/{s["n"]}', s["families"],
                             f'{m["expected"]:.2f}', f'{m["brier"]:.8f}', f'{m["log_loss"]:.6f}',
                             f'{m["accuracy"]:.2%}', *[m[k] for k in ("tp", "fp", "tn", "fn")],
                             f'{m["top_hits"]}/{m["top_n"]}'])
            intervals.append([LABELS[tag], f'{s["skill"]:+.2%}', f'{s["specific_skill"]:+.2%}',
                              *[span(s["intervals"][k]) for k in ("raw", "type_vs_current", "policy_increment",
                                "specific_vs_current", "specific_vs_hierarchy", "practical", "specific_practical")],
                              "Single class" if s["single_class"] else "Sparse" if s["sparse"] else "Both ≥10"])
        append_table(lines, ["Target", "Model", "Events / N", "Families", "Expected", "Brier", "Log loss",
                      "Accuracy", "TP", "FP", "TN", "FN", "Top"], rows)
        append_table(lines, ["Target", "Hierarchy skill", "Detailed skill", "Hierarchy − current", "Type − current",
                      "Hierarchy − type", "Detailed − current", "Detailed − hierarchy", "Hierarchy practical",
                      "Detailed practical", "Support"], intervals)
        if group["id"] == "historical":
            for congress in group["congresses"]:
                lines += [f"### Congress {congress}"]
                rows = []
                for s in group["stages"]:
                    r = next(p for p in s["periods"] if p["congress"] == congress)
                    rows.append([LABELS[s["id"]], f'{r["events"]}/{r["n"]}'] +
                                [f'{r[k]["brier"]:.7f} · {r[k]["accuracy"]:.2%}' for k in ARMS])
                append_table(lines, ["Target", "Events / N"]+[a+" loss · accuracy" for a in NAMES], rows)
    (out/"comparisons.md").write_text("\n".join(lines).strip()+"\n")


def target(bill, tag):
    keys = {"intro_next": ("committee", "floor", "first"), "committee_next": ("floor", "first"),
            "first": ("second",), "second": ("law",), "resolve": ("law",)}
    return min((bill[k] for k in keys.get(tag, (bill["chamber"].lower(),)) if bill.get(k)), default=None)


def errors(out):
    # One most-confident failure of each sign per target. This is deliberately not representative.
    dates = {}
    for kind in ("hr", "s"):
        with (PROJECTION/f"BILLSTATUS-119-{kind}.jsonl").open() as src:
            for line in src:
                r = json.loads(line)
                dates[r["id"]] = r
    rows, gaps = [], []
    seen = Counter()
    for tag, name in LABELS.items():
        cases = [r for r in tab(ROOT/"results"/(tag+".tsv")) if r["congress"] == "119"]
        for r in cases:
            at = target(dates[r["id"]], tag)
            horizon = (date.fromisoformat(r["checkpoint"])+timedelta(days=90)).isoformat()
            if int(bool(at and r["checkpoint"] < at <= horizon)) != int(r["observed"]):
                raise ValueError("Projection mismatch "+r["id"])
            seen[tag] += 1
        for reason in ("miss", "false_alarm"):
            pool = [r for r in cases if r["hierarchy_error"] == reason]
            if not pool:
                gaps.append(name+" · "+reason.replace("_", " "))
                continue
            r = min(pool, key=lambda v: (-float(v["hierarchy_squared"]), v["id"]))
            k = r["id"]
            bill = dates[k]
            title = " ".join((bill["title"] or "Untitled").split()).replace("|", "/")
            chamber = bill["chamber"].lower()
            number = k.split("-")[0].lstrip("hrs")
            url = f"https://www.congress.gov/bill/119th-congress/{chamber}-bill/{number}/all-actions"
            horizon = (date.fromisoformat(r["checkpoint"])+timedelta(days=90)).isoformat()
            rows.append([name, reason.replace("_", " "), len(pool), f"[{k}]({url})", title,
                         r["checkpoint"], horizon, target(bill, tag) or "No recorded event",
                         *[f'{float(r[a]):.3%}' for a in ARMS]])
    lines = ["# Review of high-confidence threshold errors", "",
             f"After scoring, checked the 90-day target against the saved dated projection for all {sum(seen.values()):,} "
             "new cases. These are the same underlying records used by the study. No independent negative labels "
             "were established. The table selects the highest squared loss in each nonempty hierarchy error class "
             "within each target, breaking ties by bill ID. It is intentionally enriched for extreme errors. "
             "Titles here are display labels for review only. Each ID links to Congress.gov actions.",
             "", f"Selected {len(rows)} of 18 possible cells. Empty cells were {', '.join(gaps)}. "
             "A false alarm can be followed by later passage outside the window. A missing event does not establish "
             "that legislators killed a bill. No replacements or refits."]
    append_table(lines, ["Target", "Error", "Pool", "Bill", "Title", "Checkpoint", "Through", "Event", *NAMES], rows)
    (out/"errors.md").write_text("\n".join(lines).strip()+"\n")


if __name__ == "__main__":
    dest = ROOT.parent/"reports"
    dest.mkdir(exist_ok=False)
    if digest(ROOT/"registration.json") != json.loads((ROOT/"forecast-lock.json").read_bytes())["registration"]:
        raise ValueError("Registration changed")
    verify(json.loads((ROOT/"registration.json").read_bytes())["inputs"])
    verify({str(ROOT/"results"/k): v for k, v in json.loads((ROOT/"results/hashes.json").read_bytes()).items()})
    compare(json.loads((ROOT/"results/summary.json").read_bytes()), dest)
    errors(dest)
