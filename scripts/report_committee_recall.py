"""Read only the hash-pinned study summary and print the public tables. Never fits or ranks."""
from hashlib import sha256
import json
from pathlib import Path

SUMMARY = Path("docs/operations/runs/2026-12-19-committee-recall/summary.json")
PIN = "68fe4e42a639c1650facfc1fb79364ef67104534c41ed34b5c08b22561d83a67"
ARMS = ("expanded108", "pooled")
MASKS = {"named": "Any notice", "unnamed": "No notice", "0": "0 · None",
         "1": "1 · Hearing", "2": "2 · Markup", "3": "3 · Hearing + markup", "4": "4 · Other",
         "5": "5 · Hearing + other", "6": "6 · Markup + other", "7": "7 · All three"}


def table(*headers):
    print("\n| " + " | ".join(headers) + " |")
    print("|---|" + "---:|" * (len(headers) - 1))


def row(*values):
    print("| " + " | ".join(map(str, values)) + " |")


def percent(v):
    return "—" if v is None else f"{v*100:.3f}%"


def score(v):
    return "—" if v is None else f"{v:.9f}"


def compare(arms, key, render=score):
    return " → ".join(render(arms.get(arm, {}).get(key)) for arm in ARMS)


def interval(r, key, scale=100):
    return "—" if not r[key] else " to ".join(f"{x*scale:+.4f}" if scale == 100 else f"{x:+.9f}"
                                            for x in r[key])


def report():
    content = SUMMARY.read_bytes()
    if sha256(content).hexdigest() != PIN:
        raise ValueError("Summary does not match registered score receipt")
    groups = json.loads(content)["groups"]
    print("""# Committee recall by decision rule and notice category

Read every arrow as **expanded108 → pooled** on the same eligible bill-weeks. An alert is one bill selected on one Sunday. Hits and false alerts sum to workload. Hits and misses sum to observed event weeks. Recall divides hits by event weeks. Precision divides hits by alerts. Accuracy divides correct alerts and correct non-alerts by eligible weeks. Boundary ties count Sundays on which the last included and first excluded probability were equal. Each fixed-budget rule ranks within its own queue. Thresholds are uncapped. The 119th subset overlaps the full 119th.

Recall differences and intervals are percentage points. The two paired 95% intervals cluster separately on forecast Sunday and bill family. Mean squared probability error (Brier), natural-log loss and weighted absolute bin error (ECE) favor lower values. Brier gain subtracts pooled from expanded108. The mask rows partition each queue. The first two aggregate rows overlap these masks. Empty rows have no loss estimate. See the [full precision JSON](summary.json) for calibration bins, alert frequency, precision and workload intervals, threshold changes within arm and exact ratios. See the [protocol](../../../research/COMMITTEE_RECALL_20261219.md) for denominators and exclusions.
""")
    for name, label in (("119_unscored", "119th · earlier exclusion subset"), ("119", "Full 119th"),
                        ("118", "118th"), ("117", "117th")):
        g = groups[name]
        print(f"## {label}\n")
        print(f"{g['n']:,} bill-weeks, {g['events']:,} positives ({percent(g['prevalence'])}), "
              f"{g['weeks']} Sundays and {g['families']:,} families.")
        table("Rule", "Alerts", "Hits", "False alerts", "Misses", "Correct non-alerts", "Recall", "Precision",
              "Accuracy", "Tied Sundays")
        order = ("top20", "top5", "top10", "top50", "p50", "p25", "p10")
        for key in order:
            r = g["rules"][key]
            row(key, *(compare(r, metric, lambda v: f"{v:,}") for metric in ("alerts", "tp", "fp", "fn", "tn")),
                *(compare(r, metric, percent) for metric in ("recall", "precision", "accuracy")),
                compare(r, "tied_weeks", str) if key.startswith("top") else "—")
        table("Rule", "Recall change", "Sunday interval", "Family interval")
        for key in order:
            delta = g["rules"][key]["delta"]["recall"]
            row(key, f"{100*delta['estimate']:+.4f}", interval(delta, "week_ci95"), interval(delta, "family_ci95"))
        gain = g["brier_gain"]
        print(f"\nBrier gain was {gain['estimate']:+.9f}. The Sunday interval was "
              f"{interval(gain, 'week_ci95', 1)} and the family interval was {interval(gain, 'family_ci95', 1)}.")
        table("Category", "Weeks", "Events", "Event rate", "Mean forecast", "Brier", "Log loss", "ECE")
        for label, rec in [("All", g)] + [(desc, g["subsets"][k]) for k, desc in MASKS.items()]:
            row(label, f"{rec['n']:,}", f"{rec['events']:,}", percent(rec["prevalence"]),
                compare(rec["arms"], "mean_p", percent),
                *(compare(rec["arms"], metric) for metric in ("brier", "logloss", "ece")))
        if name != "117":
            print()


if __name__ == "__main__":
    report()
