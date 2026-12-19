"""Render the locked estimates and uncertainty as readable tables. No fitting or selection."""
from scripts.agenda_docker import PUBLIC, read
from scripts.report_stage_agenda import recover, table, write

LABELS = {"intro_next": "Introduction → activity", "committee_next": "Committee → floor or passage",
          "floor": "Floor → origin passage", "first": "First → second passage", "second": "Both → law",
          "resolve": "Differences → law", "intro": "Introduction → origin passage",
          "committee": "Committee → origin passage", "day30": "Day 30 → origin passage",
          "short_intro": "Introduction → activity", "short_committee": "Committee → floor or passage"}
GROUPS = ("meetings", "batches", "advance", "margin", "election", "politics")


def render():
    recover(PUBLIC)
    summary = read(PUBLIC/"summary.json")
    sensitivity = {(r["cohort"], r["stage"]): r for r in table(PUBLIC/"drop-date.tsv")}
    contrasts, metrics = [], []
    lines = [
        "# Committee agenda comparison by Congress",
        "",
        "Positive gain means lower Brier score after the change. A gain of 0.001 is a reduction of 0.001 "
        "in mean squared probability error. Accuracy uses 0.50. Each probability table links to every scored bill. "
        "The forecast windows overlap, so the rows should not be added to estimate an overall benefit.",
        "",
        "The [full metrics](metrics.tsv) include natural-log loss, confusion counts, expected events and top hits. "
        "[All contrasts](contrasts.tsv) give both 95% intervals. See the [full summary](summary.json) for calibration bins "
        "and top IDs. [Errors](errors.tsv) preserve sample shortfalls. The [decision rules](../../../research/STAGE_AGENDA_20261219.md) "
        "were fixed before fitting. No screen changes a live forecast.",
        "",
    ]
    for c in summary["cohorts"]:
        lines += [f"## {c['label']} · {c['days']} days", "",
                  f"{c['cases']:,} windows on {c['bills']:,} bills. Stage is the earlier stage-proxy model. "
                  "Core is the priority model with the hierarchy, member coalition, scheduling and floor signals. "
                  "Both adds margins and election timing to Agenda.", "",
                  "| Target | Events / N | Stage Brier | Core Brier | Agenda Brier | Both Brier | Core → Agenda accuracy | Relative Brier gain | 2% screen |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
        extra, dates = [], []
        for s in c["stages"]:
            stage, n = s["id"], s["n"]
            pair = f"[{LABELS[stage]}](cases/{stage}.tsv)"
            meta = dict(cohort=c["id"], stage=stage, days=c["days"], n=n, events=s["events"],
                        train=s["train_n"], training_events=s["train_events"], families=s["families"],
                        blocks=s["blocks"], effective_blocks=s["effective_blocks"], largest_block=s["largest_block"])
            for k, item in s["arms"].items():
                flat = {a: v for a, v in (item or {}).items() if not isinstance(v, list)}
                metrics.append(dict(meta, arm=k, **flat))
            for k, item in s["contrasts"].items():
                values = {} if not item else dict(gain=item["delta"], date_lo=item["date_ci"][0],
                    date_hi=item["date_ci"][1], family_lo=item["family_ci"][0],
                    family_hi=item["family_ci"][1], supported=item["supported"])
                contrasts.append(dict(meta, comparison=k, **values))
            if not n:
                lines.append(f"| {pair} | 0 / 0 | — | — | — | — | — | — | Unavailable |")
                continue
            a = s["arms"]
            core, agenda = a["core"], a["agenda"]
            change = s["contrasts"]["agenda"]
            value = ("{:+.2%}".format(change["delta"]/core["brier"]) if core["brier"] else "—")
            verdict = "Yes" if s["agenda_screen"] else "No"
            lines.append(f"| {pair} | {s['events']:,} / {n:,} | {a['current']['brier']:.6f} | "
                         f"{core['brier']:.6f} | {agenda['brier']:.6f} | {a['combined']['brier']:.6f} | "
                         f"{core['accuracy']:.2%} → {agenda['accuracy']:.2%} | {value} | {verdict} |")
            row = [LABELS[stage]]
            for k in GROUPS:
                part = s["contrasts"][k]
                num = f"{part['delta']:+.7f}"
                row.append("**"+num+"**" if part["supported"] else num)
            extra.append("| "+" | ".join(row)+" |")
            d = sensitivity[c["id"], stage]
            value = f"{float(d['min_after_drop']):+.7f}" if d["min_after_drop"] != "NA" else "—"
            intervals = [f"[{lo:+.7f}, {hi:+.7f}]" for lo, hi in (change["date_ci"], change["family_ci"])]
            dates.append(f"| {LABELS[stage]} | {s['blocks']:,} / {s['effective_blocks']:.1f} | "
                         f"{s['largest_block']:,} | {change['delta']:+.7f} | {intervals[0]} | {intervals[1]} | {value} |")
        lines += ["", "### Component contributions", "",
                  "Meeting history, batches and advance notices compare a refit omitting that group with Agenda. "
                  "The political columns add the specified fields to Agenda. **Bold** meets the exploratory support rule. "
                  "Group contributions overlap. Empty targets have no comparison.", "",
                  "| Target | Meeting history | Batches | Advance notices | Margins | Elections | Both political groups |",
                  "|---|---:|---:|---:|---:|---:|---:|", *extra, "", "### Agenda against Core", "",
                  "Whole date clusters and whole bill families are resampled separately. "
                  "The last column removes each date cluster in turn and shows the smallest remaining gain. "
                  "Small effective counts or many tied observations weaken inference.", "",
                  "| Target | Date groups / effective | Largest | Brier gain | Date interval | Family interval | Worst after dropping one group |",
                  "|---|---:|---:|---:|---|---|---:|", *dates, ""]
    write(PUBLIC/"metrics.tsv", metrics)
    write(PUBLIC/"contrasts.tsv", contrasts)
    with (PUBLIC/"comparisons.md").open("x") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    render()
