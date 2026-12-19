# Stage priority workbook · December 19, 2026

The [builder](../../../../scripts/stage_priority_workbook.mjs) exports this [registered study](../../../research/STAGE_PRIORITY_20261219.md) to `data/priority-20261219/Stage priority.xlsx`. The Excel file and intermediate previews stay in ignored local storage. The builder checks the SHA-256 hashes of [summary.json](summary.json), [variables.tsv](variables.tsv), [reciprocity.tsv](reciprocity.tsv) and [strata.tsv](strata.tsv) before use. It reads aggregate results only and performs no model fitting or new predictive test.

| Worksheet | Rows | Contents |
| --- | ---: | --- |
| Stage results | 40 | Six cohorts, their 90-day or 14-day targets, case counts, Brier scores, screens and supported feature groups |
| Model scores | 400 | Ten variants per target, Brier, log loss, expected events, 50% threshold counts and accuracy, recall, top-list performance |
| Comparisons | 520 | Thirteen paired contrasts per target, reference scale, Brier gain, family-bootstrap bounds, original support and timing warnings |
| Reciprocity | 76 | Two observable cosponsorship patterns per nonempty target, raw and matched stall rates, control weighting and clustered standard errors |
| Variables | 2,128 | Fifty-six predictors per nonempty target, slope, variation and sensitivity to replacing one feature by its training mean |
| Subgroups | 11,049 | Overlapping groups, denominators, outcomes, family counts and Brier, correct and expected event counts for five variants |
| Definitions | 34 | Cohort boundaries, labels, assumptions, interpretation and seven source links |

The fresh cohort has zero eligible cases for both chambers to law and resolving differences to law. The overview, score and comparison rows preserve those gaps. Undefined numeric fields remain blank. Diagnostics cover the 38 nonempty combinations. The workbook calculates event rates, threshold accuracy and stall rates and gaps from row counts. The remaining scores are fixed study results. A stall means missing the specified target inside the window. Reciprocal participation can reflect shared interests and cannot establish vote trading.

## Notice timing exception

A [House posting](notices.md) must be available on or after introduction and before the checkpoint. That leaves no possible variation at introduction. The registered test nevertheless returned raw support for historical introduction to activity at `3.8445920735085324e-18` and the corresponding 14-day autumn target at `3.2597389541657692e-18`. Both reflect rounding. Comparisons retains the values and flags. All ten introduction notice contrasts and 40 affected variable rows carry “No variation at introduction”. Stage results excludes these artifacts from the supported gains column. This is the same treatment as in the [Momentum view](ui-qa.md).

## Reproduction

From the repository root, with the bundled runtime and Spreadsheets tools installed, run the following. Adjust the tool paths for the local versions if necessary.

```sh
D="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies"
S="$HOME/.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.1130.11929/skills/spreadsheets/container_tools"
W="data/priority-20261219/workbook"
mkdir -p "$W"
test -e "$W/node_modules" || ln -s "$D/node/node_modules" "$W/node_modules"
cp scripts/stage_priority_workbook.mjs "$W/"
"$D/node/bin/node" --max-old-space-size=6144 "$W/stage_priority_workbook.mjs" "$D/python/bin/python3" "$S"
shasum -a 256 "data/priority-20261219/Stage priority.xlsx"
```

## Checks and limits

The builder checked case totals, confusion matrices, accuracy, contrast directions, support flags and both screens against the saved summary. It checked subgroup totals and matched stall differences against the supplied diagnostics. After recalculation and export, the [workbook verifier](../../../../scripts/stage_xlsx_finish.py) and builder checked every data row, headers, blank cells, numeric column totals, cached formula values, frozen panes, filters and seven hyperlink targets. The style, print settings, formula and worksheet-order checks passed. The saved workbook contains 735 formulas with cached results and no Excel error cells.

A separate read of the saved worksheet XML checked the exact scale and signs of both rounding artifacts, their raw flags, the timing labels, headline exclusions and the count of unmatched reciprocity rows. I visually reviewed the full overview and definitions, plus the header and first ten records on each detail sheet. The first preview formatted two tiny losses inconsistently. The final build uses scientific notation for nonzero losses below one millionth. Native Excel, physical printing, external link availability and assistive technology were not tested.

The SHA-256 of this delivery is `94d7a6d7f41a3280d36a8e9c3c6b6c7e2de4ed71e656c2ee023d6c3170052da4`. The builder SHA-256 is `1e7bf0ec27aa3abec459f3fb87a2ecd8d2a7b960ecce7b563324384a6229da74`. A fresh export may change package metadata and the resulting file hash.
