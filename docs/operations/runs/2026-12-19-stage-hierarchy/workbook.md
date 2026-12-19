# Stage hierarchy workbook

**Neither Hierarchy nor Specific met the registered practical improvement screen on any of the nine targets.** The opening sheet shows each target separately. The [study protocol](../../../research/STAGE_HIERARCHY_20261219.md) describes the 90-day outcomes, family exclusions, models and evaluation rules. The workbook reports the retrospective scores and does not fit a model, select a winner, issue a forecast or certify a release.

## Contents

The ignored local file is `data/hierarchy-20261219/Stage hierarchy.xlsx`. It contains six filterable sheets. Key columns and all rows through the field headings stay visible while scrolling. The layout follows the [previous policy workbook](../../../../scripts/stage_policy_workbook.mjs).

| Sheet | Rows | Unit and inclusion |
|---|---:|---|
| Stage results | 27 | All nine targets for each of three cohorts. Counts, rates, family counts, four Brier scores, relative error reductions and both practical screens. |
| Model scores | 180 | Four models for every target in each cohort and separately in the 117th and 118th Congresses. Includes threshold accuracy, confusion counts, log loss, expected events, class errors and top-ranked hits. |
| Intervals | 189 | The seven registered differences per target and cohort. Each available interval uses the 2.5th and 97.5th percentiles of 10,000 paired resamples of test families. |
| Focus | 630 | Five countries, five action labels and all 25 country and action pairs, each across two cohorts and nine targets. Contains all 432 empty combinations. |
| Other categories | 4,522 | Every other observed row for policy, mechanism, issue, action, geographic region, subregion, direct area, country or country and action. |
| Definitions | 36 | Scope, timing, rules, limitations and five source links. |

The 119th new-family population consists of 6,402 bills in 20,615 windows. The historical comparison pools 76,379 windows from 23,312 bills, weighting each window equally within a target. The 119th subset outside prior case lists covers 5,349 of the 6,402 bills in 16,058 windows. Four subset targets have no cases and four others have no events. Only the introduction-to-activity target has both outcomes in that subset. Do not add these cohorts or treat repeated windows as different bills.

A blank score indicates no applicable observations. Zero cases are preserved, as are measured zero rates. A blank offset means the Specific model had no direct fitted term for that level. Threshold accuracy counts correct classifications at a probability of 50% or higher for predicting an event. It can look strong when events are unusual. The first tab reports positive skill for an error reduction. The Intervals sheet subtracts the scaled second score from the first, so a negative difference favors the first model. The protocol also requires a 2% improvement, a negative upper 95% bound for the comparison against 98% of Current, adequate draws and outcome counts, and no worse log loss.

## Category coverage

The [full category table](category-scores.tsv) contains 69,228 rows across 3,846 levels, nine targets and two cohorts. The workbook retains 5,152 rows across the two category sheets. This selection depends on labels and case presence, independent of the size and direction of any model improvements. The overall rows are available in the stage results. The complete table retains the policy by mechanism and policy by mechanism by action intersections, and every empty cell outside Focus. There is no separate unlisted category table.

The five countries are China, Taiwan, Ukraine, Russia and Iran. The action labels are export bans, export controls and licensing, appropriations, making appropriations and authorization of appropriations. A pair requires both labels in a single introduced title. The [mention review](mention-review.md) documents ambiguities and omissions. A reference to a rule may propose to repeal it. A country may be mentioned in a different clause. The labels do not establish legal effect or an adversarial relationship.

| Cohort | Focus rows with cases | Focus rows meeting size criteria | Other rows with cases | Other rows meeting size criteria |
|---|---:|---:|---:|---:|
| 119th new families | 73 of 315 | 0 | 1,760 | 65 |
| 117th and 118th pooled | 125 of 315 | 7 | 2,762 | 194 |

Category size criteria require 100 cases, 50 families and 10 of each outcome. The evidence field shows “Both outcomes” when these criteria are met. The model and stage sheets use the 10-per-outcome threshold only. The category limits are nominal Wilson bounds for the observed event fraction and ignore within-family dependence. They are different from the paired model intervals. The groups overlap. No subgroup significance analysis or multiple-testing correction was performed.

## Reproduction

Use the repository root and the bundled workspace Node and Python runtimes. The original run used bundle `26.1130.11929`, Node `v24.22.3` and Python `3.12.16`. Change only the runtime and skill locations for another installation.

```sh
set -e
D="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies"
S="$HOME/.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.1130.11929/skills/spreadsheets"
DIR=$(mktemp -d /tmp/stage-20261219.XXXXXX)
ln -s "$D/node/node_modules" "$DIR/node_modules"
cp scripts/stage_hierarchy_workbook.mjs "$DIR/"
"$D/node/bin/node" --max-old-space-size=5000 "$DIR/stage_hierarchy_workbook.mjs" \
  "$D/python/bin/python3" "$S/container_tools"
shasum -a 256 "data/hierarchy-20261219/Stage hierarchy.xlsx"
```

The [builder](../../../../scripts/stage_hierarchy_workbook.mjs) verifies the source digests before reading the typed JSON and tab-separated records. It checks aggregate counts, confusion totals, pooled Brier values against per-Congress values, the practical screen conditions and overall category records. It then uses the bundled `@oai/artifact-tool` to write, recalculate, inspect and render the workbook. The [shared finisher](../../../../scripts/stage_xlsx_finish.py) inserts Excel filter and link relationships. The builder applies the skill formatter and runs the saved style, formula and worksheet-order checks. Inspect the six PNG files in the ignored workbook directory to review the opening views.

### Verification


The final export passed all saved-workbook checks. The verifier reconciled every table header, every populated body cell, all intended blank values and all numeric column sums against the source-derived matrices. It found 5,114 formulas with cached results, no error cells, six native filters, six matching freeze panes and five matching link relationships. The saved style and print-configuration checker returned no violations. The formula and worksheet-order checks passed. All six opening views were reviewed visually and the two revised captions and interval definition were checked again after the final export.

These checks test the saved file and the bundled spreadsheet engine. Native Excel interaction, recalculation, external link availability and physical print output were not tested. The wide category tables work best with horizontal scrolling and filters. Rebuilding may change ZIP metadata, so compare results and settings as well as hashes.

| Artifact | SHA-256 |
|---|---|
| Final workbook, 757,166 bytes | `426c2800277d545199b75f7c15a32d07d9fc5d61f5a855bbdc6a73b0fdabf5fd` |
| Builder | `3122f7b770978bd7aa93a8dfa403c3a9a832f20b2d15f3ca6e1f456909b9420d` |
| Shared finisher | `c93ae8907391eba5c284d08f20400001b8fb3bd5b1dc9f34ac97f0f1750c1351` |
| [Scores](summary.json) | `f84697782da739ecb494f730060c5dc8fe9fd82ec1a47c42553d0752e53f3e81` |
| [Category definitions](category-manifest.json) | `ce610f43e2bb3b0cbdc77828d29dcdc33ffd7152b93303ea020036ed94646938` |
| [Category scores](category-scores.tsv) | `68c9941bf817ddcc949b1e30babac9ab476af20adc023cf5fc53e3a50bcfd354` |
