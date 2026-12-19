"""Generate the policy appendix from the derived public tables. No new estimates are fitted."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path

if __package__:
    from .stage_policy_atlas import read, EVENTS, LEVELS
else:
    from stage_policy_atlas import read, EVENTS, LEVELS

TITLES = ("Policy area", "Bill mechanism", "Industry or public domain", "Sector within domain",
          "Official subject", "Initial committee code", "Mechanism within policy", "Subject within policy")
LABELS = ("Movement", "Origin passage", "Both chambers", "Law")


def table(head, rows):
    for row in (head, ["---"]*len(head), *rows):
        print("| " + " | ".join(str(x).replace("|", "&#124;") for x in row) + " |")
    print()


def fraction(k, n):
    return f"{k:,} / {n:,} ({k/n:.2%})" if n else "No cases"


def detail(row, event):
    e = event + "_"
    early = int(row["n_115"]) + int(row["n_116"])
    n = int(row["n"])
    return [" · ".join(filter(None, (row["parent"], row["category"]))), fraction(int(row[e+"events"]), n),
            f"{float(row[e+'low']):.2%}–{float(row[e+'high']):.2%}", f"{100*float(row[e+'gap']):+.2f}",
            fraction(int(row[e+"events_115_116"]), early), fraction(int(row[e+"events_117_118"]), n-early)]


def render(root):
    records = list(read(root / "rates.tsv"))
    policies = sorted((r for r in records if r["dimension"] == "policy"), key=lambda r: r["category"])
    print("# Policy, mechanism and topic comparisons\n")
    print("See the [execution receipt](../2026-12-18-policy-atlas.md) for methods and limitations. "
          "The [complete table](rates.tsv) contains all groups. Categories overlap. Rates describe recorded "
          "passage of the same bill. A topic tag can appear after action, and an industry label can be imprecise.\n")
    print("## All policy areas\n")
    print("Each event count uses the N shown. The final column compares bills with the same Congress, chamber "
          "and quarter of introduction. A positive gap means the group recorded more laws than this mix would suggest. "
          "Missing policy stays separate. Screen applies to rankings only.\n")
    table(["Area", "Screen", "N", "No movement", "Origin passage", "Both chambers", "Law", "Law gap, pp"],
          ([r["category"], "Include" if int(r["rankable"]) else "Exclude", f"{int(r['n']):,}",
            f"{int(r['stop_no_movement']):,}",
            *[f"{int(r[e+'_events']):,} ({float(r[e+'_rate']):.2%})" for e in EVENTS[1:]],
            f"{float(r['law_gap'])*100:+.2f}"] for r in policies))
    print("## High and low observed rates by level\n")
    print("The extremes include ties. Each group needed 200 bills, at least 30 in each Congress and 100 "
          "families. Fallback groups are excluded. The intervals are nominal 95% Wilson intervals for a single "
          "rate. They do not account for selection, family dependence or multiple comparisons. "
          "The gap is observed minus expected share in percentage points. Do not add rows together.\n")
    for dim, label in zip(LEVELS, TITLES):
        eligible = [r for r in records if r["dimension"] == dim and int(r["rankable"])]
        total = sum(r["dimension"] == dim for r in records)
        print(f"### {label} · {len(eligible):,} of {total:,} groups ranked\n")
        results = []
        for event, caption in zip(EVENTS, LABELS):
            values = [float(r[event+"_rate"]) for r in eligible]
            for extreme, group in ((max(values), "High"), (min(values), "Low")):
                for r in sorted(eligible, key=lambda x: (x["category"], x["parent"])):
                    if float(r[event+"_rate"]) == extreme:
                        results.append([caption, group, *detail(r, event)])
        table(["Outcome", "End", "Group", "Count / N", "95% interval", "Gap, pp", "115–116", "117–118"], results)
    print("## Composition and missing data\n")
    print("These post-score diagnostics examine postal designations inside Government Operations and Politics "
          "and the completeness of subject indexing. The original estimates and labels are unchanged.\n")
    bins = defaultdict(Counter)
    for b in read(root / "bills.tsv"):
        if b["status"] != "included":
            continue
        keys = ["All bills", b["congress"], "Subjects absent" if b["topics"] == "Unknown" else "Subjects present"]
        if b["policy"] == "Government Operations and Politics":
            keys += ["Government operations", "Government operations · " +
                     ("postal naming" if b["bill_type"] == "Post office designation" else "excluding postal naming")]
        for k in keys:
            bins[k].update(n=1, missing=int(b["topics"] == "Unknown"), moved=int(b["stop"] != "no_movement"),
                           passed=int(bool(b["first"])), law=int(bool(b["law"])))
    table(["Slice", "Subjects missing", "Movement", "Origin passage", "Law"],
          ([key, *[fraction(c[k], c["n"]) for k in ("missing", "moved", "passed", "law")]]
           for key, c in sorted(bins.items())))
    print("## Nine 90-day windows by policy area\n")
    print("This population uses only the original held-out cases. Each entry gives observed outcomes and eligible N. "
          "An em dash means no case was scored. Windows exclude same-day advances. Introduction and committee "
          "movement permit a skipped stage. The last three targets predict originating passage. "
          "The [full tables](windows.tsv) provide reference and full-model expectations, Brier and threshold errors.\n")
    windows = {(r["category"], r["stage"]): fraction(int(r["events"]), int(r["n"]))
               for r in read(root / "windows.tsv") if r["dimension"] == "policy"}
    fields = ("intro_next", "committee_next", "floor", "first", "second", "resolve", "intro", "committee", "day30")
    table(["Policy", "Intro → action", "Committee → floor or passage", "Floor → origin", "First → second",
           "Second → law", "Resolution → law", "Intro → origin", "Committee → origin", "Day 30 → origin"],
          ([r["category"], *[windows.get((r["category"], s), "—") for s in fields]] for r in policies))
    print("The [policy sensitivity analysis](sensitivity.md) separately tests whether the label improved predictions.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    render(parser.parse_args().directory)
