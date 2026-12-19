"""Render the stage study's locked comparisons and descriptive error review as Markdown."""
import argparse
import csv
from datetime import date, timedelta
import json
from pathlib import Path


def table(columns, rows):
    def render(row):
        print("| " + " | ".join(map(str, row)) + " |")
    render(columns)
    render(["---"] * len(columns))
    for row in rows:
        render(row)
    print()


def pair(q, key, spec=".6f"):
    return " → ".join(format(q[m][key], spec) for m in ("baseline", "model"))


def interval(bounds):
    return " to ".join(f"{x:+.7f}" for x in bounds)


def review_errors(root, stages, projection):
    """Diagnostic only. Choose largest squared error per direction and stage. No model selection."""
    chosen = []
    for s in stages:
        with (root / (s["id"] + ".tsv")).open(newline="") as stream:
            cases = list(csv.DictReader(stream, delimiter="\t"))
        for kind in ("miss", "false_alarm"):
            subset = [r for r in cases if r["threshold_error"] == kind]
            if subset:
                chosen.append((s["id"], min(subset, key=lambda r: (-float(r["model_squared"]), r["id"]))))
    wanted = {r["id"] for _, r in chosen}
    evidence = {}
    for c in (117, 118):
        for chamber in ("hr", "s"):
            with (projection / f"BILLSTATUS-{c}-{chamber}.jsonl").open() as stream:
                for line in stream:
                    row = json.loads(line)
                    if row["id"] in wanted:
                        evidence[row["id"]] = row
    print("## Largest errors at a 50% decision threshold\n")
    print("Post-score inspection of the highest squared error per target and direction, breaking ties by ID. "
          f"{len(chosen)} observations on {len(wanted)} bills. Resolution had no miss. "
          "Dates come from the pinned action projection. A later date can fall outside the scoring window. "
          "A blank record cannot establish legislative defeat. The bill links point to current Congress.gov actions. "
          "This diagnostic uses the original evidence and has no human adjudication.\n")
    rows = []
    for stage, case in chosen:
        bid = case["id"]
        r = evidence[bid]
        fields = {"intro_next": ["committee", "floor", "first"], "committee_next": ["floor", "first"],
                  "first": ["second"], "second": ["law"], "resolve": ["law"]}.get(stage, [r["chamber"].lower()])
        event = min((r[f] for f in fields if r[f]), default=None)
        checkpoint = case["checkpoint"]
        end = (date.fromisoformat(checkpoint) + timedelta(days=90)).isoformat()
        if int(bool(event and checkpoint < event <= end)) != int(case["observed"]):
            raise ValueError("Date mismatch for " + bid)
        name = bid.split("-")[0]
        bill = "house-bill/" + name[2:] if name.startswith("hr") else "senate-bill/" + name[1:]
        link = f"[{bid}](https://www.congress.gov/bill/{r['congress']}th-congress/{bill}/all-actions)"
        rows.append([stage, link, case["threshold_error"].replace("_", " "), checkpoint,
                     end, event or "None recorded", f"{float(case['baseline']):.5%}", f"{float(case['model']):.5%}"])
    table(["Target", "Bill", "Error", "Start", "Through", "Recorded target", "Reference", "Full"], rows)


def render(root, projection):
    stages = json.loads((root / "summary.json").read_bytes())["stages"]
    print("# Stage proxy v1 · Numerical appendix\n")
    print("Read the [execution receipt](../2026-12-18-stage-backtest.md) for eligibility, caveats and reproducibility. "
          "Click a target for every case and error. The arrow runs from the smoothed reference to the full model. "
          "The [machine-readable results](summary.json) include all 14 methods, reliability bins, cutoff ties and ranked IDs.\n")
    print("## Primary comparisons\n")
    print("Brier and log loss give each Congress half the weight. Gain is relative Brier reduction. "
          "The difference interval uses full minus reference. The practical upper bound uses full minus 98% of reference. "
          "Negative values favor the model. A sparse flag means fewer than ten observations of one outcome in a period.\n")
    rows = []
    for s in stages:
        tag = s["id"]
        boot = s["bootstrap"]
        rows.append([f"[{tag}]({tag}.tsv)", f"{s['train_events']:,} / {s['train_n']:,}",
                     f"{boot['families']:,}", pair(s["means"], "brier"), f"{s['skill']:+.2%}",
                     interval(s["ci"]), f"{boot['intervals']['practical'][1]:+.7f}", pair(s["means"], "log_loss"),
                     "Met" if s["practical_screen"] else "Missed", "Yes" if s["sparse"] else "No"])
    table(["Target", "Train events / N", "Test families", "Brier", "Gain", "95% difference interval",
           "Practical upper", "Log loss", "Screen", "Sparse"], rows)
    print("## Results by Congress\n")
    print("Expected events sum the probabilities. Top hits use the same number of slots for both methods. "
          "Cutoff ties give the number sharing the final selected score, including those outside the list. "
          "Canonical bill ID resolves ties, so large reference ties limit ranking comparisons.\n")
    table(["Target", "Congress", "Events / N", "Expected", "Brier", "Log loss", "Accuracy", "Top hits",
           "Slots", "Cutoff ties"],
          ([s["id"], q["congress"], f"{q['events']:,} / {q['n']:,}", pair(q, "expected", ".1f"),
            pair(q, "brier"), pair(q, "log_loss"), pair(q, "accuracy", ".2%"), pair(q, "top_hits", "d"),
            q["model"]["top_n"], pair(q, "cutoff_ties", "d")] for s in stages for q in s["periods"]))
    print("## Pooled classification and error by outcome\n")
    print("Pool individual observations across periods for this table. A probability of at least 50% predicts an event. "
          "Recall equals TP / (TP + FN). Class losses average squared errors separately for events and non-events. "
          "A high overall accuracy can coexist with many missed events.\n")
    rows = []
    for s in stages:
        q = s["pooled"]
        for arm in ("baseline", "model"):
            a = q[arm]
            rows.append([s["id"], arm, f"{q['events']:,} / {q['n']:,}", f"{a['expected']:.1f}",
                         f"{a['accuracy']:.2%}", *[a[k] for k in ("tp", "fp", "tn", "fn")],
                         f"{a['tp']/q['events']:.2%}", f"{a['positive_brier']:.6f}", f"{a['negative_brier']:.6f}"])
    table(["Target", "Method", "Events / N", "Expected", "Accuracy", "TP", "FP", "TN", "FN", "Recall",
           "Event Brier", "Non-event Brier"], rows)
    print("## All model comparisons\n")
    print("Equal-period Brier loss. Rate is a single smoothed frequency per target. Core fits chamber, time band "
          "and the day-30 reporting indicator. Policy adds current annotations and may have hindsight bias. "
          "The final column is full minus policy. A positive difference favors adding policy.\n")
    table(["Target", "Rate", "Reference", "Core", "Full", "Policy", "Difference", "95% interval"],
          ([s["id"], *[f"{s['means'][k]['brier']:.7f}" for k in ("rate", "baseline", "core", "model", "policy")],
            f"{s['policy_delta']:+.7f}", interval(s["bootstrap"]["intervals"]["policy"])] for s in stages))
    print("## Each group removed in turn\n")
    print("Omitted-model loss minus full-model loss, conditional on the other groups. Positive values favor inclusion. "
          "The direction column highlights the same sign in both periods with a pointwise interval excluding zero. "
          "These 81 comparisons overlap. No multiplicity adjustment was made.\n")
    rows = []
    for s in stages:
        for a in s["ablation"]:
            direction = "Helped" if a["ci"][0] > 0 and min(a["periods"]) > 0 else (
                "Hurt" if a["ci"][1] < 0 and max(a["periods"]) < 0 else "Unclear")
            rows.append([s["id"], a["label"], f"{s['means']['without_'+a['group']]['brier']:.7f}",
                         *[f"{x:+.7f}" for x in (*a["periods"], a["delta"])], interval(a["ci"]), direction])
    table(["Target", "Removed", "Brier without", "117th Δ", "118th Δ", "Mean Δ", "95% interval", "Direction"], rows)
    review_errors(root, stages, projection)
    print("All rates use the original locked probabilities. No threshold optimization was performed.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("export", type=Path)
    cli.add_argument("--projection", type=Path, default=Path("data/stage-study/projection3"))
    args = cli.parse_args()
    render(args.export, args.projection)
