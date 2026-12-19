"""Render legible, directly linked tables from the immutable expanded-agenda score exports."""
from scripts.expanded_report import DOCS, read, pair, table

NAMES = {"119_unscored": "119th · first-time stage-test IDs", "119_strict": "119th · no prior evaluation relative",
         "119_repeat": "119th · previously scored", "119": "119th · all", "118": "118th",
         "117": "117th", "114": "114th · historical replication"}


def pct(n):
    return f"{n*100:.2f}%"


def delta(n):
    return f"{n:+.6f}"


def label(s):
    tag = s["id"]
    return f'[{s["label"]} → {s["target"]} · {s["days"]}d](cases/{tag}.tsv)'


def contrast(cell):
    if not cell:
        return "—"
    return delta(cell["delta"])+(" **✓**" if cell["supported"] else "")


def interval(bounds):
    return " to ".join(map(delta, bounds))


def paired(cohort):
    a, b = pair(cohort["id"])
    if cohort["id"] == "114":
        b, key = "both", "joint"
    else:
        key = "static" if b == "broad_control" else "total"
    yield f'## {NAMES[cohort["id"]]}'
    yield ""
    yield (f'{cohort["bills"]:,} distinct bills and {cohort["cases"]:,} windows. '
           f'The left arm is **{a}** and the right arm is **{b}**.')
    yield ""
    yield "| Forecast | Events / windows | Families | Date groups / effective | Brier | Log loss | Accuracy | Gain | Date 95% | Family 95% | Screen |"
    yield "|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|"
    for s in cohort["stages"]:
        if not s["n"]:
            yield f'| {label(s)} | 0 / 0 | 0 | 0 | — | — | — | — | — | — | Empty |'
            continue
        c = s["contrasts"][key]
        def side(k, formatter):
            return " → ".join(formatter(s["arms"][name][k]) for name in (a, b))
        def decimal(v):
            return f"{v:.6f}"
        def ci(k):
            return interval(c[k]) if k in c else "—"
        screen = ("Pass" if s["screen"] else "No") if b == "candidate" else "—"
        if s["sparse"]:
            screen += " · sparse"
        yield (f'| {label(s)} | {s["events"]:,} / {s["n"]:,} | {s["families"]:,} | '
               f'{s["blocks"]:,} / {s["effective_blocks"]:.1f} | {side("brier", decimal)} | '
               f'{side("log_loss", decimal)} | {side("accuracy", pct)} | {contrast(c)} | '
               f'{ci("date_ci")} | {ci("family_ci")} | {screen} |')
    yield ""
    keys = ["joint", "coverage", "expanded", "history", "earlier", "broad", "short_margin", "broad_margin"]
    if b == "candidate":
        keys += ["notices", "margin", "updated_control", "practical"]
    yield "| Forecast | "+" | ".join(keys)+" |"
    yield "|---|"+"---:|"*len(keys)
    for s in cohort["stages"]:
        yield f'| {s["id"]} | '+" | ".join(contrast(s["contrasts"][k]) for k in keys)+" |"
    yield ""


def comparisons(groups):
    yield "# Stage results and controlled comparisons"
    yield ""
    yield ("Lower Brier and log loss are better. Higher accuracy at 0.50 is better. Positive gain is the "
           "decrease in mean squared probability error. A check mark requires adequate support and positive "
           "lower bounds in both 10,000-draw intervals. The 119th screen additionally requires at least "
           "2% relative improvement by both bounds and no worse log loss. No arm was promoted. "
           "The 114th uses the combined history and coverage contrast, holding margins off. "
           "Its subgroup and error files use broad_control to inspect the model with margins.")
    yield ""
    yield ("All cells use matched cases. Cohorts and targets overlap. **Sparse** indicates fewer than ten "
           "events or fewer than ten negatives. Effective date groups below 20 also preclude support. "
           "Links open every case within a target. Filter on Congress and exposure as described in [replay](replay.md). "
           "See [all metrics](scores.tsv), [paired intervals](contrasts.tsv), [subgroups](subgroups.tsv), "
           "[errors](errors.md) and the [registered design](../../../research/EXPANDED_AGENDA_20261219.md).")
    yield ""
    yield ("**joint** extends training and notices from narrow to both. **coverage** and **expanded** isolate "
           "notices on the short and longer spans. **history** and **earlier** isolate years under original and "
           "expanded notices. **broad** extends years with margins. **short_margin** and **broad_margin** add "
           "margins at fixed dates. **notices** and **margin** isolate each in the latest fit. **updated_control** "
           "adds the 117th and 118th with margins, also changing eligible family composition. **practical** "
           "uses 98% of frozen loss as the left side.")
    yield ""
    for k in NAMES:
        yield from paired(next(c for c in groups if c["id"] == k))


def review(rows):
    yield "# Review of large misses and false alarms"
    yield ""
    chosen = [r for r in rows if r["pool"] != "0"]
    yield (f'Selected **{len(chosen)} of {len(rows)} requested slots** across '
           f'{len({r["id"] for r in chosen})} distinct IDs. {len(rows)-len(chosen)} had no qualifying '
           "error. Each group and target contributes at most one miss and one false alarm at 0.50. "
           "Select the largest squared error, then lexical ID. The strict group overlaps the first-time group. "
           "No substitutes were used. The normalized-source check rederives start, end and event dates, "
           "including both passage dates and procedural bypasses, without attributing motives or certifying "
           "the source history. Links point to the official record, which can change after the snapshot.")
    yield ""
    yield ("The [review ledger](error-review.tsv) includes every pool, shortfall, baseline probability, "
           "sponsor and replay result. The sample is deliberately extreme and cannot estimate error prevalence.")
    yield ""
    for k, name in NAMES.items():
        block = [r for r in rows if r["cohort"] == k]
        if not block:
            continue
        yield "## "+name
        yield ""
        yield "| Target | Error | Pool | Bill | Forecast | Observed | Checkpoint to horizon | First event | Replay |"
        yield "|---|---|---:|---|---:|---:|---|---|---|"
        for r in block:
            prefix = f'| {r["stage"]} | {r["error"]} | {r["pool"]} |'
            if r["pool"] == "0":
                yield prefix+" — | — | — | — | — | No eligible error |"
                continue
            event = (r["event"].replace("|"," + ")+" "+r["date"]) if r["date"] != "NA" else "—"
            yield (prefix+f' [{r["id"]}]({r["source"]}) | {pct(float(r["probability"]))} | {r["observed"]} | '
                   f'{r["checkpoint"]} to {r["horizon"]} | {event} | {r["review"]} |')
        yield ""


def render():
    groups = [*read(DOCS/"summary.json")["cohorts"], read(DOCS/"strict.json")]
    for name, lines in (("comparisons", comparisons(groups)), ("errors", review(list(table(DOCS/"error-review.tsv"))))):
        with (DOCS/(name+".md")).open("x") as f:
            f.write("\n".join(lines).rstrip()+"\n")


if __name__ == "__main__":
    render()
