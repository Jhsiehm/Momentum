# Which bills advance most often?

**December 18–19, 2026 · Policy atlas v1.** The leading category depends on the outcome. Among the 29 broad policy areas meeting the ranking criteria, bills about Native Americans had the highest recorded movement rate, Emergency Management had the highest originating-chamber passage rate and Government Operations and Politics had the highest enactment rate. Post office naming bills accounted for **280 of the 393 laws** in the last group. Removing them in a post hoc diagnostic lowered its rate from **8.93% to 2.91%**. In the separate, already-fitted model, adding current policy area produced no clear overall improvement on any of the nine targets.

[All policy areas and high/low comparisons](2026-12-18-policy-atlas/rankings.md) · [Individual classifications and outcomes](2026-12-18-policy-atlas/bills.tsv) · [90-day comparisons](2026-12-18-policy-atlas/windows.tsv) · [Predictive effect of adding policy](2026-12-18-policy-atlas/sensitivity.md) · [Evidence hashes](2026-12-18-policy-atlas/SHA256SUMS)

Open **More tools → Stage backtest → Policy and topic comparisons** in Momentum. Choose a level, select the outcome, sort high or low and search the group name or code. A checkbox reveals smaller and fallback categories with a warning. These are retrospective rates for a bill’s own Congress. The adjacent forecast comparison uses a separate 90-day population.

## Questions and design

The [analysis plan](../../research/STAGE_POLICY_ATLAS_20261218.md) specifies an exploratory comparison of recorded movement, passage and enactment by increasingly specific categories. The [classifier methods](../../research/STAGE_TAXONOMY_20261218.md) and [rules](../../../scripts/stage_taxonomy.py) document the labels. The later [policy sensitivity](2026-12-18-policy-atlas/sensitivity.md) compares the original full model with the original full-plus-policy variant on the same observations. This follow-up used prior results and an already-exposed design. It performed **no new fit, tuning or test on additional outcomes**. The [stage backtest](2026-12-18-stage-backtest.md) documents the 108 original fits, original predictions, all errors, label limitations and registration. The new groups were never fed back into that experiment.

- We joined 56,626 H.R. and S. records by ID across the 115th–118th Congresses. The [bill register](2026-12-18-policy-atlas/bills.tsv) includes every record with family, chamber, dated stages, disposition, policy, mechanism, industry or public domain, narrower sector, official subjects, initial committee codes and rule basis. Removing 20 reserved numbers left 56,606 introductions in 29,526 constructed families. Same-day advances, short windows and prior research exposure remain in this **historical census**. Own-bill laws include 177 signed or recorded on or after January 3 at the end of their Congress.
- Movement means substantive committee work, floor consideration or passage. A routine referral alone does not count. The chamber of introduction determines origin passage. Both chambers must have passed the same bill. Enactment requires its recorded law date. Resolution activity was observed on 219 bills and is optional. No subject, committee or missing label drops the bill.
- The [historical table](2026-12-18-policy-atlas/rates.tsv) contains 16,003 rows, including the overall row, across 1,225,243 memberships. The [90-day table](2026-12-18-policy-atlas/windows.tsv) contains 67,435 observed target and category combinations across the nine original targets. It uses all 76,379 held-out observations on 23,312 bills. It reports pooled events, predicted counts, mean squared probability errors and 50% threshold mistakes. The original model comparison weights each Congress equally. Multi-subject and multi-referral groups overlap. Never add their counts to reconstruct the census.
- For high and low lists, a group needed at least 200 bills overall, 30 per Congress and 100 families. The rule excludes labels beginning with Unknown, Other, General, Mixed, Unclassified, Unspecified or Unclear and the mixed and general sector suffixes. This also omits broad residual labels such as Other statutory amendment. The unfiltered files preserve every group. Of 16,002 non-total groups, 829 met the screen. Tied extremes are shown together. A zero rate is a sample outcome and should never be read as impossibility.
- The comparison rate for each group is the all-bill rate weighted to that group’s mix of Congress, chamber and quarter of the two-year term. The first two days of the final January map to quarter eight. The gap is the observed share minus this in-sample expectation. Calendar adjustment does not control for sponsor influence, competing priorities, substitutions or political intent. The nominal Wilson intervals describe binomial sampling precision for a single rate. The table also provides a family-clustered standard error using within-family residual sums and the finite-family correction, blank for degenerate shares or fewer than two families. No adjustment covers selection among thousands of groups, indexing bias or common time shocks.

## Historical results

Of 56,606 bills, **8,797 (15.54%)** moved, **4,224 (7.46%)** passed their originating chamber, **1,404 (2.48%)** passed both and **1,377 (2.43%)** became law. Own-bill enactment fell from 417/11,199 (3.72%) in Congress 115 to 269/16,204 (1.66%) in Congress 118. The [numerical appendix](2026-12-18-policy-atlas/rankings.md) includes all 34 policy labels, both time periods, group denominators, all ranking ties, uncertainty and the nine windows.

| Comparison | High | Low |
| --- | --- | --- |
| Policy, movement | Native Americans 352/812 (43.35%) | Taxation 116/4,224 (2.75%) |
| Policy, origin passage | Emergency Management 161/763 (21.10%) | Taxation 53/4,224 (1.25%) |
| Policy, both chambers | Government Operations and Politics 395/4,401 (8.98%) | Housing and Community Development 1/838 (0.12%) |
| Policy, enactment | Government Operations and Politics 393/4,401 (8.93%) | Housing and Community Development 1/838 (0.12%) |
| Mechanism, origin passage | Post office designation 318/524 (60.69%) | Tax credits, deductions and exclusions 15/1,935 (0.78%) |
| Mechanism, enactment | Post office designation 280/524 (53.44%) | Penalties, offenses or civil liability 0/373 (0.00%) |
| Industry or public domain, enactment | Public administration 412/5,026 (8.20%) | Housing and community development 1/838 (0.12%) |
| Sector, origin passage | Postal services 331/724 (45.72%) | Nutrition and assistance 2/490 (0.41%) |
| Official subject, enactment | Congressional tributes 394/1,013 (38.89%) | Federal preemption 2/329 (0.61%) |

The enactment gap after accounting for the chamber and calendar mix was +6.47 percentage points for Government Operations and Politics and −2.19 points for Housing. Their unadjusted Wilson intervals were 8.12–9.81% and 0.02–0.67%. Post office designations became law in 148/240 cases in the earlier two Congresses and 132/284 later. Across those periods Emergency Management fell from 105/382 to 56/381 for originating passage. Taxation went from 37/2,110 to 16/2,114. The evidence shows changing base rates even for the leading categories.

**Coverage is highly selective.** The [coverage log](2026-12-18-policy-atlas/coverage.json) covers the entire inventory, including reserved numbers. Among actual introductions, 190 lacked policy and 16,602 lacked topics. Missing subjects rose from 413/11,199 (3.69%) in Congress 115 to 10,183/16,204 (62.84%) in Congress 118. Only 7/16,602 untagged bills passed their originating chamber and 1 became law. For the 40,004 tagged bills those counts were 4,217 and 1,376. Topic rankings are conditional on indexing. Using a missing subject or a current annotation as a historical predictor risks learning what received attention after the checkpoint.

**Type, subject and final legislation can differ.** For example, [S. 2938 as introduced](https://www.govinfo.gov/app/details/BILLS-117s2938is) concerned naming a courthouse. The [enacted text](https://www.govinfo.gov/content/pkg/PLAW-117publ159/html/PLAW-117publ159.htm) also included the Bipartisan Safer Communities Act. The register keeps the introduced mechanism, the current policy classification and the same-bill outcome separate. A policy provision may also pass in an entirely different bill. This analysis does not trace provisions across text versions.

## Where bills stopped

The mutually exclusive counts are 47,809 without substantive movement, 4,573 with movement short of first passage, 2,820 with one chamber, 27 with both but no recorded law and 1,377 laws. Absence of action does not identify why a committee or leadership did not proceed. A failed vote does not necessarily end a bill.

A **post hoc evidence check** examined explicit failed-passage or veto markers under the [existing source rules](../../../scripts/stage_trends.py). It did not change categories, eligibility or forecasts. We scanned every frozen projection and rechecked the first indicated dates for all 44 marked bills against their raw GovInfo XML. The source-9 codes were 9000 and 18000 for passage failures, and 31000 or an explicit veto prefix for vetoes. This check does not cover every procedural defeat, failed cloture motion, adverse markup, scheduling choice or omitted record.

- Of 55,229 nonlaws, 25 had a recorded failure without passage in that chamber, two had vetoes, and ten passed the relevant chamber on or after the failure date but did not become law. **55,192** had neither marker. Seven bills with a marker ultimately became law. Calendar-day precision cannot order same-day actions.
- [All 44 evidence records](2026-12-18-policy-atlas/adverse.tsv) link individual Congress.gov actions. [Group counts](2026-12-18-policy-atlas/adverse-groups.tsv) use the same keys as the historical table. For a separate, smaller docket investigation see the [prior receiving-chamber review](2026-12-18-stage-stalls.md). None of these observations establishes motive or cause.

## Did policy improve predictions?

The [comparison code](../../../scripts/stage_policy_sensitivity.py) joined the original model and full-plus-policy forecasts to the same held-out cases. The historical census is larger and answers a different question. On the 90-day introduction-to-origin target, for example, Taxation had 4/1,530 events versus 34.36 expected under the original full model. In Emergency Management there were 16/277 against 20.38 expected. The first-action outcome had 29/1,528 and 70/273 events respectively. Outcomes are reconstructed, and use of an undated broad policy tag is a sensitivity analysis only.

Across all cases, adding policy reduced Brier error on four of nine targets. All four paired 95% intervals included zero. Five worsened. Three intervals lay entirely on the unfavorable side, for both committee targets and for second-chamber passage. The [full sensitivity report](2026-12-18-policy-atlas/sensitivity.md) lists the before and after scores, every period, subgroup and threshold. No tradeoff was optimized after the results.

- Of 306 possible target and policy pairs, 267 had at least one case and 234 had both periods. In 74, adding policy helped in both Congresses, in 65 it hurt in both and 95 were mixed or tied. Eight signs changed under pooling. The [276-row file](2026-12-18-policy-atlas/policy-sensitivity.tsv) includes nine overall rows. Empty interval fields for unsupported groups are intentional.
- Only 30 pairs met the minimum of 100 cases, 50 families and at least 10 of each outcome per period. Across 300,000 valid paired family draws, 20 nominal intervals spanned zero, four favored policy and six favored omission. The four favorable cells were first movement in Commerce, Health, Immigration and Transportation and Public Works. The unfavorable cells were first movement in Crime and Law Enforcement, Energy and Finance, both committee outcomes in Government Operations and Politics and day-30 passage in International Affairs. These comparisons were unadjusted for multiplicity. No narrow-sector or topic model was fitted. The results establish neither causal effects nor deployment readiness.

## Independent checks and shortfalls

The [classifier assessment](2026-12-18-policy-atlas/label-review.md) covers every selected bill and every assignment. A reviewer separate from the classifier author used a predeclared deterministic 30-ID sample plus 25 coverage cases, without examining outcomes. Of the substantive assignments, 42/47 mechanisms, 53/53 broad domains and 34/42 sectors were supported. Across the 55 records there were five wrong assignments, eight ambiguous and two missed opportunities for specificity. The five incorrect assignments involved H.R. 8499 (117th), S. 4713 (116th), H.R. 6434 (117th), S. 3284 (117th) and S. 1166 (118th). Every sampled policy and subject set matched XML. The review reached only 39 of 147 named sectors and was enriched for coverage. It cannot estimate population-wide classification accuracy. The frozen rules and known errors were preserved.

The [independent numerical review](2026-12-18-policy-atlas/group-review.md) reconciled all 56,626 IDs, 16,003 historical rows, 67,435 window groups and their 2,715,419 overlapping memberships in normal original-source and optimized public Docker replays. The [reconstruction](../../../scripts/stage_policy_atlas.py) produced byte-identical rates and window tables from the public register. The [supplementary marker check](../../../scripts/stage_policy_adverse.py) reproduced its group file from the public exceptions. The [policy comparison](2026-12-18-policy-atlas/sensitivity.md#validation-and-reproduction) reconciled all 276 rows in a separate SQL calculation by its author. Computational agreement cannot establish source completeness, the correctness of every sector label or historical availability.

Two setup problems were retained. Conflicting introduced titles first stopped classification at H.R. 1449 (116th). Normalization resolved punctuation variants, while 77 distinct conflicts remained Unknown. The first aggregation launch failed on a shell-expanded Docker mount before reading the bill inventory. Bracing the shell variable fixed the mount. The first completed aggregation was retained. No outcome-based replacement or reclassification followed.
## Reproduction

[Checksum inventory](2026-12-18-policy-atlas/SHA256SUMS) · [Preliminary plan](../../research/STAGE_POLICY_ATLAS_20261218.md) · [Source hashes](2026-12-18-stage-backtest/train-source.json) · [Test source hashes](2026-12-18-stage-backtest/test-source.json) · [Frozen probabilities](2026-12-18-stage-backtest/forecast-lock.json) · [All policy data](2026-12-18-policy-atlas/)

Use the repository root and the [original Docker image build](2026-12-18-stage-backtest.md#verification-and-reproduction). The image used Python 3.12.16, NumPy 2.2.6 and one BLAS thread. Its observed ID was `sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515`. These public-only replays need no network, raw bill database or account. Use a new directory for every run. The [Markdown table generator](../../../scripts/stage_policy_tables.py) also calculates the postal and missing-tag diagnostics.

```sh
set -e
atlas=docs/operations/runs/2026-12-18-policy-atlas
out=data/backtest-20261218/public-replay
mkdir -p data/backtest-20261218
mkdir "$out"
shasum -a 256 -c "$atlas/SHA256SUMS"
run_atlas_check() {
  docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
    -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/docs:/study/docs:ro" \
    -v "$PWD/${out}:/study/out" momentum-stage:v1 "$@"
}
run_atlas_check -O scripts/stage_policy_atlas.py out --bills "$atlas/bills.tsv"
run_atlas_check -O scripts/stage_policy_adverse.py "$atlas" out --public
run_atlas_check -O scripts/stage_policy_sensitivity.py --public --out out/policy-sensitivity.tsv
run_atlas_check -O scripts/review_stage_policy_atlas.py "$atlas"
run_atlas_check scripts/stage_policy_tables.py "$atlas" > "$out/rankings.md"
for file in rates.tsv windows.tsv adverse-groups.tsv policy-sensitivity.tsv rankings.md; do
  cmp "$atlas/$file" "$out/$file"
done
```

To recreate the register from XML, restore the exact December ZIPs and derived projections in the [earlier receipt](2026-12-18-stage-trends.md), run the [classification steps](../../research/STAGE_TAXONOMY_20261218.md#offline-replay), then execute the following. The [sample reviewer](../../../scripts/review_stage_taxonomy_sample.py) reproduces the qualitative review’s evidence and ordering, without assigning judgments. Only derived research summaries and code are in Git. The pinned source files, classification intermediates, Docker logs and spreadsheet remain local.

```sh
base=data/backtest-20261218
out="$base/xml-replay"
mkdir "$out"
run_atlas_source() {
  docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
    -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/docs:/study/docs:ro" \
    -v "$PWD/data/stage-study/projection3:/study/data/stage-study/projection3:ro" \
    -v "$PWD/data/stage-bulk:/study/data/stage-bulk:ro" \
    -v "$PWD/$base/taxonomy:/study/$base/taxonomy:ro" \
    -v "$PWD/${out}:/study/out" momentum-stage:v1 "$@"
}
run_atlas_source scripts/stage_policy_atlas.py out
run_atlas_source scripts/stage_policy_adverse.py out out
run_atlas_source scripts/review_stage_policy_atlas.py out --sources
python3 scripts/review_stage_taxonomy_sample.py
for file in bills.tsv rates.tsv windows.tsv adverse.tsv adverse-groups.tsv; do
  cmp "$atlas/$file" "$out/$file"
done
```
## Workbook and interface checks

The [six-sheet Excel builder](../../../scripts/stage_policy_workbook.mjs) reads the pinned public tables. The local workbook `data/backtest-20261218/Policy comparisons.xlsx` contains 34 policy rows, 829 groups that met the screen, nine stage summaries, 267 policy-window rows, 267 sensitivity comparisons and definitions. All 56,626 individual records are in [bills.tsv](2026-12-18-policy-atlas/bills.tsv), including the excluded IDs. The workbook SHA-256 for this export is `16288c4865c07979cd31ead71d8f37cddc406d08151377f448f662e4a45403e8`. Rebuilds can differ in package metadata.

The workbook uses the bundled Codex artifact-tool runtime, version 26.1130.11929. Set R to the runtime's dependencies directory and SKILL to the Spreadsheets skill directory. Run the following from the repository root in a workspace with those dependencies.

```sh
D=data/backtest-20261218/policy-workbook
mkdir -p "$D"
ln -sfn "$R/node/node_modules" "$D/node_modules"
cp scripts/stage_policy_workbook.mjs "$D/"
"$R/node/bin/node" "$D/stage_policy_workbook.mjs" "$R/python/bin/python3" "$SKILL/container_tools"
```

The first verifier assumed shared-string headers. It was corrected to accept inline text and the export passed. Checks included all exported values and formula caches, 4,843 formulas, zero error cells, five filters, panes, five native hyperlinks, worksheet order and style. All six sheets were rendered and the 22-page LibreOffice proof was spot-checked. The workbook was not opened in native Excel.

The [read-only category endpoint](../../../engine/server.py) returned the expected 26 fields for all 16,002 non-total rows across eight dimensions. The [Momentum view](../../../web/stage-backtest.js) passed desktop and mobile comparisons for four outcomes, ordering, pagination, smaller-group inclusion, delayed responses, search and failure recovery. An initial fixed-delay test could complete before navigation. Holding the response until after navigation confirmed that the stale view could not replace the current page. These headless Chromium checks used temporary storage and stubbed unrelated services. They did not exercise a live user database.

## Additional question about features within each category

The [post hoc plan](../../research/STAGE_GROUP_OMISSIONS_20261219.md) was written after the historical rankings, overall omission results and policy sensitivity were known. It reused the locked forecasts to compare inputs across all eight dimensions. It did not use current topics as predictors or fit subgroup models. The [support table](2026-12-18-policy-atlas/group-support.tsv) lists 67,426 observed target–category pairs excluding nine all-bill totals. Only 377 met the policy sensitivity count thresholds in both periods. Those comprised 201 for first movement, 23 for committee-to-floor or passage, three for second passage, 89 for originating passage from introduction, 23 from committee work and 38 at day 30. No floor, both-chamber or resolving-differences category qualified.

Each of the [3,393 contrasts](2026-12-18-policy-atlas/group-omissions.tsv) uses average squared error without an input group minus the full model's error on the same cases. The two Congresses receive equal weight. Including the input reduced error in both periods for 1,105 comparisons, increased it in both for 840 and gave a mixed or tied result for 1,448. These figures count overlapping groups. No confidence test, post-result feature selection or causal explanation is attached to the signs.

For first movement, 16 broad policy areas qualified. The number improving in both periods was 13 for chair status, 11 for referrals, eight each for cosponsorship and prior sponsorship, seven for activity, three for timing, one each for party control and voting, and zero for sponsor party alone. The same feature can point in opposite directions. For Health, initial referrals helped by +0.003975 Brier units, while for Energy they hurt by −0.012218. Coalition features helped for Commerce by +0.006972 and hurt for Health by −0.000826. The examples were selected after inspecting results.

The [independent SQL check](../../../scripts/review_stage_group_omissions.py) reproduced 30 broad-policy cells × nine groups × three estimates, all 810 values within 7 × 10⁻¹⁸ absolute error. It verified the 76,379 score joins and compared all policy eligibility counts against the separate sensitivity analysis. Other dimensions were covered by the general membership and window checks, without a second numerical review of their omission deltas. [Reaggregation code](../../../scripts/stage_group_omissions.py) runs with the same public-only Docker helper defined above.

```sh
run_atlas_check scripts/stage_group_omissions.py "$atlas" out
run_atlas_check -O scripts/review_stage_group_omissions.py
cmp "$atlas/group-omissions.tsv" "$out/group-omissions.tsv"
cmp "$atlas/group-support.tsv" "$out/group-support.tsv"
```
## Final test record

The initial 1,049-test run during concurrent analyses had one error, an existing collection and session roundtrip exceeded its 15-second HTTP timeout, plus a missing retained-pilot skip. The same test passed alone with the timeout unchanged. The full rerun below ran **1,049 tests with one existing skip and no failures**. The skip requires evidence for an older bill-context pilot. All 43 focused tests passed in both Docker modes. This did not supply any missing research labels. Neither setup attempts nor synthetic tests were counted as study fits.

```sh
.venv/bin/python -m unittest tests.test_product_integration.ProductIntegrationTests.test_http_collection_session_roundtrip -v
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
  .venv/bin/python -m unittest discover -s tests -q
for flag in '' '-O'; do
  docker run --rm --network none --read-only --tmpfs /tmp:rw,noexec,size=128m \
    -v "$PWD/engine:/study/engine:ro" -v "$PWD/tests:/study/tests:ro" \
    -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/web:/study/web:ro" \
    -v "$PWD/docs:/study/docs:ro" momentum-stage:v1 $flag -m unittest \
    tests.test_stage_backtest tests.test_stage_backtest_data tests.test_review_stage_backtest \
    tests.test_stage_backtest_http tests.test_stage_taxonomy tests.test_stage_policy_atlas -q
done
```

The commands above reproduced the original-source and public-only tables byte for byte. The sensitivity TSV deliberately retains four empty trailing fields in each of 237 rows without supported intervals. Strict tabular validation confirmed 30 fields in every row and no leading or trailing spaces in field values. A plain Git whitespace check interprets these required separators as trailing tabs.
