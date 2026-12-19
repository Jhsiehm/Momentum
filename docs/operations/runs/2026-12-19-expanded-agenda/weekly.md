# Did broader schedules improve the next week's committee forecast?

**Yes, within these retrospective tests.** With 115th–116th training bills held fixed, expanded bill-specific notices reduced average squared probability error by **1.40%, 6.15% and 11.50%** in the 117th, 118th and 119th Congresses. Holding the broader schedule archive fixed and extending training to 108–116 reduced the remaining error by **1.10%, 2.93% and 3.64%**. Both 95% intervals for coverage improvement exclude zero in each Congress. For the history comparison, the interval grouped by week includes zero in the 117th.

In the overlapping 119th subset of 5,861 previously unscored IDs, coverage reduced Brier error by 8.44%, then longer history reduced it by 3.00%. The final result was 10.37% below frozen v1 on those same bill-weeks. The frozen estimate differs from the short-history refit, so the last percentage does not compound the first two. Both intervals exclude zero for all three comparisons in this subset. The effect concerns recorded committee work during one week. Passage and enactment would require separate tests.

**The strongest limitation is how often the signal is available.** Across the three full evaluation groups, exact bill citations increased from 706 to 1,520 of 2,215,795 bill-weeks, or 0.069% after expansion. Adding 814 newly covered weeks brought in 658 positive weeks. In the previously unscored subset, 59 of 61 newly covered weeks had an event. Yet at a 50% threshold the final model found only 45 of 383 events, missed 338, and issued three false alarms. Frozen v1 found three, missed 380 and issued none. The corresponding accuracies, 99.918% and 99.909%, obscure the low event detection rates of both estimates.

The change also had costs. On the 231 weeks already named in the 117th, broadening the schedule archive increased Brier error by 0.082415 per week. On the 148 newly covered weeks, it reduced error by 0.282699 per week. The coverage comparison increased overall false alarms from zero to 46 there, with only 36 additional true positives. Longer training slightly worsened error on weeks without a qualifying notice in all three full Congresses, by 0.00000106, 0.00000149 and 0.00000395 per week. These are descriptive subset checks from the registered summaries. No rules were changed in response.

## Population and measurement

The [weekly protocol](weekly-protocol.md) compares changes in schedule coverage and training history. The [main registration](registration.json) binds the [separate weekly registration](weekly-registration.json). The [preparation script](../../../../scripts/expanded_weekly.py) used the [dated action records](actions.md), the [Senate archive and its gaps](senate-review.md), and the [House records](house/notices.tsv). These forecasts concern next-week committee activity. They cannot establish whether the scheduled meeting happened, whether that particular meeting addressed the bill, or whether the bill passed.

The study used H.R. and S. candidates eligible for the upstream 90-day introduction-to-activity task. The source screen requires a valid nonreserved introduction, no substantive committee, floor or passage milestone on or before the introduction date and a complete 90-day horizon. It also applies transitive family and prior publication screens. As a result, the weekly sample omits late introductions even if some would permit a seven-day forecast. The final study is retrospective, with prior work on overlapping bills and outcomes.

The pool has 111,953 candidates, including 75,724 training candidates and 36,229 test candidates. Each training span independently selected the lexically first ID per eligible family before forming weeks. There were 8,696 shared representatives, with 1,154 short-span representatives replaced in the longer span. See [training IDs and included weeks](weekly-representatives.tsv), [coverage by span and Congress](weekly-coverage.json), [training totals](weekly-train.tsv) and [fitted estimates](weekly-model.tsv).

Test groups include all eligible IDs. The 119 unscored subset overlaps the full 119th. Its bills were absent from the previous set of 32,588 stage evaluation and exclusion IDs across targets and from selected listings. The independent check found no overlap of that subset with the earlier weekly ID list. The screen cannot remove design exposure to related bills or events. Do not add the subset to the main groups.

Start at the first Sunday on or after introduction. Forecast each following Monday through Sunday while first floor action and first passage remain in the future. Require the whole forecast week to end within the term and by December 10, 2026. A hearing, explicit markup, committee consideration or order to report in the target week counts through the first floor or passage date inclusive. A subcommittee referral alone is insufficient. A bill can contribute many weeks and several events. Each eligible bill-week has equal weight. Empty training or test intervals have no replacement.

| Span or group | Selected IDs | No eligible week | IDs with weeks | Bill-weeks | Old named | Expanded named | Newly named | Added kinds on already named weeks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 115–116 | 9,850 | 15 | 9,835 | 574,118 | 69 | 299 | 230 | 0 |
| 108–116 | 43,095 | 175 | 42,920 | 2,570,147 | 58 | 579 | 521 | 0 |
| 117 | 11,034 | 17 | 11,017 | 694,710 | 231 | 379 | 148 | 0 |
| 118 | 12,103 | 17 | 12,086 | 749,880 | 294 | 592 | 298 | 0 |
| 119 | 13,092 | 13 | 13,079 | 771,205 | 181 | 549 | 368 | 0 |
| 119 unscored | 5,861 | 0 | 5,861 | 416,996 | 67 | 128 | 61 | 0 |

Old schedules use the earlier [House](../2026-12-19-stage-agenda/house/notices.tsv) and [Senate](../2026-12-19-stage-agenda/senate/notices.tsv) archives. Expanded schedules retain their rows. Availability must fall on or after introduction and no later than Saturday before the Sunday checkpoint. Meeting dates must be in the next Monday–Sunday week. A zero mask records no qualifying citation in these sources. Historical coverage and delayed metadata vary considerably, including zero retained Senate notices in the 108th–110th and no usable House meetings before the 113th. See the [House audit](house.md). A sampled omitted House meeting on Friday, October 15, 2021 had four bill documents available Tuesday, October 12. There was no intervening Sunday eligible to use them.

## Paired probability error

A gain subtracts the second estimate’s Brier score from the first estimate’s on the identical bill-weeks. Positive numbers favor the second estimate. The relative change divides the gain by the first estimate’s score. Changed counts weeks with unequal probabilities. The two 95% normal intervals group all observations separately by extended bill family and by checkpoint Sunday. They condition on fitted tables and do not jointly account for both dependencies, model estimation, calendar trends, missing sources or multiple comparisons.

| Group | Pair | First → second | Gain | Relative change | Changed | Family interval | Week interval |
|---|---|---|---:|---:|---:|---|---|
| 117 | coverage | old115 → expanded115 | +0.00003342 | +1.400% | 457,564 | [+0.00001568, +0.00005115] | [+0.00000076, +0.00006607] |
| 117 | history | expanded115 → expanded108 | +0.00002584 | +1.098% | 694,710 | [+0.00001646, +0.00003521] | [-0.00000056, +0.00005223] |
| 117 | prior_notice | base115 → old115 | +0.00005510 | +2.257% | 417,749 | [+0.00004205, +0.00006814] | [+0.00000621, +0.00010398] |
| 117 | notice115 | base115 → expanded115 | +0.00008851 | +3.625% | 613,606 | [+0.00006579, +0.00011123] | [+0.00002697, +0.00015005] |
| 117 | notice108 | base108 → expanded108 | +0.00011534 | +4.722% | 676,119 | [+0.00008568, +0.00014499] | [+0.00003003, +0.00020065] |
| 117 | vs_frozen | frozen → expanded108 | +0.00003834 | +1.621% | 694,710 | [+0.00001649, +0.00006019] | [-0.00000248, +0.00007915] |
| 118 | coverage | old115 → expanded115 | +0.00015840 | +6.148% | 502,320 | [+0.00013400, +0.00018281] | [+0.00008320, +0.00023361] |
| 118 | history | expanded115 → expanded108 | +0.00007078 | +2.927% | 749,880 | [+0.00005933, +0.00008223] | [+0.00003322, +0.00010835] |
| 118 | prior_notice | base115 → old115 | +0.00006876 | +2.599% | 382,486 | [+0.00005562, +0.00008190] | [+0.00002198, +0.00011555] |
| 118 | notice115 | base115 → expanded115 | +0.00022717 | +8.588% | 669,033 | [+0.00019829, +0.00025604] | [+0.00013131, +0.00032302] |
| 118 | notice108 | base108 → expanded108 | +0.00029845 | +11.280% | 732,557 | [+0.00026108, +0.00033581] | [+0.00016935, +0.00042755] |
| 118 | vs_frozen | frozen → expanded108 | +0.00020512 | +8.036% | 749,880 | [+0.00017274, +0.00023751] | [+0.00010244, +0.00030780] |
| 119 | coverage | old115 → expanded115 | +0.00023574 | +11.499% | 512,254 | [+0.00020658, +0.00026490] | [+0.00015285, +0.00031863] |
| 119 | history | expanded115 → expanded108 | +0.00006601 | +3.638% | 771,205 | [+0.00005627, +0.00007575] | [+0.00003537, +0.00009665] |
| 119 | prior_notice | base115 → old115 | +0.00003668 | +1.758% | 312,519 | [+0.00002718, +0.00004618] | [+0.00000421, +0.00006915] |
| 119 | notice115 | base115 → expanded115 | +0.00027242 | +13.054% | 694,971 | [+0.00024122, +0.00030363] | [+0.00017901, +0.00036583] |
| 119 | notice108 | base108 → expanded108 | +0.00034225 | +16.370% | 755,635 | [+0.00030370, +0.00038079] | [+0.00022110, +0.00046340] |
| 119 | vs_frozen | frozen → expanded108 | +0.00028745 | +14.119% | 771,205 | [+0.00025191, +0.00032300] | [+0.00018076, +0.00039415] |
| 119 unscored | coverage | old115 → expanded115 | +0.00007595 | +8.440% | 270,915 | [+0.00005217, +0.00009974] | [+0.00004034, +0.00011156] |
| 119 unscored | history | expanded115 → expanded108 | +0.00002476 | +3.004% | 416,996 | [+0.00001610, +0.00003341] | [+0.00000167, +0.00004784] |
| 119 unscored | prior_notice | base115 → old115 | +0.00002251 | +2.441% | 158,870 | [+0.00001184, +0.00003318] | [-0.00001115, +0.00005618] |
| 119 unscored | notice115 | base115 → expanded115 | +0.00009846 | +10.675% | 366,267 | [+0.00007248, +0.00012445] | [+0.00004654, +0.00015038] |
| 119 unscored | notice108 | base108 → expanded108 | +0.00012281 | +13.320% | 408,442 | [+0.00009058, +0.00015504] | [+0.00005045, +0.00019517] |
| 119 unscored | vs_frozen | frozen → expanded108 | +0.00009248 | +10.372% | 416,996 | [+0.00006416, +0.00012081] | [+0.00004927, +0.00013570] |

The coverage comparison fixes the 115th–116th training bills and changes the notice archive in both fitting and prediction. History fixes the expanded notice archive and extends the training span to 108–116, including the changes in family representatives above. Each new base uses only origin chamber, prior work status and age band. The three new notice arms add the exact mask with the [registered smoothing and fallback](weekly-protocol.md#estimates-and-exposure). Frozen applies [v1’s fixed enhanced probabilities](../2026-12-19-stage-agenda/weekly-model.tsv) using its old notices on this evaluation set. Comparisons against frozen also reflect different training membership.

## Counts and full metrics

Brier is mean squared probability error. Log loss is the mean negative natural log probability of the observed class with clipping only for logarithms. Accuracy uses a 50% positive threshold. A miss is a positive week below threshold. A false alarm is a negative week at or above it. A high accuracy can coexist with very few correctly anticipated events.

| Group | Weeks | Event weeks | Observed | Family clusters | Week clusters | Old named hits / weeks | New-only hits / weeks | Expanded hits / weeks | Events with expanded notice |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 117 | 694,710 | 1,706 | 0.246% | 8,699 | 103 | 83 / 231 | 88 / 148 | 171 / 379 | 10.023% |
| 118 | 749,880 | 2,002 | 0.267% | 9,567 | 102 | 188 / 294 | 243 / 298 | 431 / 592 | 21.528% |
| 119 | 771,205 | 1,620 | 0.210% | 10,458 | 100 | 102 / 181 | 327 / 368 | 429 / 549 | 26.481% |
| 119 unscored | 416,996 | 383 | 0.092% | 4,428 | 100 | 24 / 67 | 59 / 61 | 83 / 128 | 21.671% |

| Group | Estimate | Mean forecast | Brier | Log loss | Accuracy | Misses | False alarms | True positives |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 117 | frozen | 0.269% | 0.00236548 | 0.01540345 | 99.756% | 1,694 | 0 | 12 |
| 117 | base115 | 0.271% | 0.00244149 | 0.01598727 | 99.754% | 1,706 | 0 | 0 |
| 117 | old115 | 0.264% | 0.00238639 | 0.01551104 | 99.754% | 1,706 | 0 | 0 |
| 117 | expanded115 | 0.257% | 0.00235298 | 0.01507743 | 99.753% | 1,670 | 46 | 36 |
| 117 | base108 | 0.268% | 0.00244248 | 0.01599072 | 99.754% | 1,706 | 0 | 0 |
| 117 | expanded108 | 0.275% | 0.00232714 | 0.01496013 | 99.761% | 1,602 | 58 | 104 |
| 118 | frozen | 0.275% | 0.00255249 | 0.01582121 | 99.734% | 1,991 | 1 | 11 |
| 118 | base115 | 0.276% | 0.00264531 | 0.01662007 | 99.733% | 2,002 | 0 | 0 |
| 118 | old115 | 0.270% | 0.00257655 | 0.01590436 | 99.733% | 2,002 | 0 | 0 |
| 118 | expanded115 | 0.267% | 0.00241815 | 0.01470267 | 99.736% | 1,955 | 23 | 47 |
| 118 | base108 | 0.286% | 0.00264581 | 0.01663749 | 99.733% | 2,002 | 0 | 0 |
| 118 | expanded108 | 0.298% | 0.00234736 | 0.01451187 | 99.752% | 1,829 | 30 | 173 |
| 119 | frozen | 0.263% | 0.00203587 | 0.01334542 | 99.791% | 1,614 | 0 | 6 |
| 119 | base115 | 0.264% | 0.00208685 | 0.01369498 | 99.790% | 1,620 | 0 | 0 |
| 119 | old115 | 0.255% | 0.00205017 | 0.01334999 | 99.790% | 1,620 | 0 | 0 |
| 119 | expanded115 | 0.259% | 0.00181443 | 0.01164669 | 99.802% | 1,522 | 6 | 98 |
| 119 | base108 | 0.270% | 0.00209067 | 0.01378389 | 99.790% | 1,620 | 0 | 0 |
| 119 | expanded108 | 0.284% | 0.00174842 | 0.01147032 | 99.815% | 1,413 | 11 | 207 |
| 119 unscored | frozen | 0.219% | 0.00089167 | 0.00704103 | 99.909% | 380 | 0 | 3 |
| 119 unscored | base115 | 0.218% | 0.00092241 | 0.00724576 | 99.908% | 383 | 0 | 0 |
| 119 unscored | old115 | 0.209% | 0.00089990 | 0.00701001 | 99.908% | 383 | 0 | 0 |
| 119 unscored | expanded115 | 0.205% | 0.00082395 | 0.00634207 | 99.912% | 367 | 0 | 16 |
| 119 unscored | base108 | 0.213% | 0.00092200 | 0.00721947 | 99.908% | 383 | 0 | 0 |
| 119 unscored | expanded108 | 0.213% | 0.00079919 | 0.00625889 | 99.918% | 338 | 3 | 45 |

### Bill citations and meeting type

Each column gives event weeks divided by forecast weeks. Mask bits indicate hearing (1), markup (2) and other business (4). Combination masks record multiple types. Type refers to the schedule entry, which can cover several purposes. Zero rows stay visible. All six estimates and every pair are listed for each populated subset in the [full summary](weekly-summary.json).

| Expanded mask | Meaning | 117 | 118 | 119 | 119 unscored |
|---|---|---:|---:|---:|---:|
| 0 | No notice | 1,535 / 694,331 | 1,571 / 749,288 | 1,191 / 770,656 | 300 / 416,868 |
| 1 | Hearing | 115 / 285 | 128 / 195 | 177 / 231 | 45 / 68 |
| 2 | Markup | 33 / 38 | 199 / 209 | 225 / 247 | 33 / 52 |
| 3 | Hearing and markup | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 4 | Other | 23 / 56 | 104 / 188 | 27 / 71 | 5 / 8 |
| 5 | Hearing and other | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 6 | Markup and other | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 7 | All three | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

## Extreme errors

Of eight requested slots, 8 were populated and 0 were empty. There are 8 different bill-weeks among the populated slots. Each row shows the maximum squared-loss error for expanded108 among all misses or all false alarms in that group. Ties use ascending canonical ID and then Sunday. Empty slots remain empty. Cases may recur across the overlapping 119th groups. No replacements or parameter changes followed the review.

| Group | Type | Errors | Tied at maximum | Bill | Sunday | Through | Predicted | Actual | Squared loss | Old / new mask | First event |
|---|---|---:|---:|---|---|---|---:|---:|---:|---:|---|
| 117 | miss | 1,602 | 11 | [hr1095-117](https://www.congress.gov/bill/117th-congress/house-bill/1095/all-actions) | 2022-04-03 | 2022-04-10 | 0.02210% | 1 | 0.9995581 | 0 / 0 | 2022-04-06 |
| 117 | false alarm | 58 | 18 | [hr1221-117](https://www.congress.gov/bill/117th-congress/house-bill/1221/all-actions) | 2021-05-02 | 2021-05-09 | 68.54099% | 0 | 0.4697867 | 0 / 1 | NA |
| 118 | miss | 1,829 | 1 | [hr3971-118](https://www.congress.gov/bill/118th-congress/house-bill/3971/all-actions) | 2024-06-23 | 2024-06-30 | 0.02024% | 1 | 0.9995952 | 0 / 1 | 2024-06-27 |
| 118 | false alarm | 30 | 11 | [hr1241-118](https://www.congress.gov/bill/118th-congress/house-bill/1241/all-actions) | 2023-04-16 | 2023-04-23 | 68.54099% | 0 | 0.4697867 | 1 / 1 | NA |
| 119 | miss | 1,413 | 1 | [hr1391-119](https://www.congress.gov/bill/119th-congress/house-bill/1391/all-actions) | 2026-03-15 | 2026-03-22 | 0.02024% | 1 | 0.9995952 | 0 / 1 | 2026-03-18 |
| 119 | false alarm | 11 | 1 | [hr5360-119](https://www.congress.gov/bill/119th-congress/house-bill/5360/all-actions) | 2025-11-30 | 2025-12-07 | 68.54099% | 0 | 0.4697867 | 1 / 1 | NA |
| 119 unscored | miss | 338 | 1 | [s291-119](https://www.congress.gov/bill/119th-congress/senate-bill/291/all-actions) | 2026-02-01 | 2026-02-08 | 0.02646% | 1 | 0.9994709 | 0 / 0 | 2026-02-04 |
| 119 unscored | false alarm | 3 | 2 | [hr1655-119](https://www.congress.gov/bill/119th-congress/house-bill/1655/all-actions) | 2025-11-16 | 2025-11-23 | 62.78444% | 0 | 0.3941886 | 2 / 2 | NA |

The [selected runs](weekly-selected.json) and [dated event traces](weekly-errors.tsv) include every slot. Each notice shows archive, chamber, source entry ID, availability, scheduled date, type and whether eligible. Action records show day, panel, kind and whether counted. A missing action means no qualifying action recorded under this definition. It cannot establish cancellation, lack of deliberation or a reason for failure.

### What happened in the eight examples

I reopened the eight individual BILLSTATUS XML members and the linked House or Senate schedules. All eight official date checks agreed with the scored outcomes. The extreme cases illustrate three different limits.

- **Too late to use.** The [H.R. 1095 meeting](https://docs.house.gov/meetings/GO/GO00/20220406/114625/HMKP-117-GO00-20220406.xml) was already listed on April 1, 2022, but that bill document was published April 5, after the April 3 checkpoint. Consideration, markup and an order to report were recorded April 6. For S. 291, the [February 2, 2026 notice](https://www.govinfo.gov/content/pkg/CREC-2026-02-02/html/CREC-2026-02-02-pt1-PgE91-2.htm) first qualified on February 3, after the February 1 checkpoint. The committee recorded a markup and order on February 4.
- **A timely notice with little training support.** [H.R. 3971](https://docs.house.gov/meetings/II/II10/20240627/117444/HHRG-118-II10-20240627.xml) and [H.R. 1391](https://docs.house.gov/meetings/VR/VR00/20260318/119040/HHRG-119-VR00-20260318.xml) were named in time. Both had hearings on the scheduled dates. Their common cell covered House bills at least 365 days old, with no prior work or subcommittee referral, and a hearing notice. It held only one long-history training week and zero positive events. The smoothed 0.02024% estimate was even lower than the 0.02226% base. H.R. 3971's subcommittee referral came the day after the checkpoint.
- **Named business without a qualifying record that week.** The posted hearing records list [H.R. 1221](https://docs.house.gov/meetings/IF/IF03/20210505/112550/HHRG-117-IF03-20210505.xml), [H.R. 1241](https://docs.house.gov/Committee/Calendar/ByEvent.aspx?EventID=115750) and [H.R. 5360](https://docs.house.gov/Committee/Calendar/ByEvent.aspx?EventID=118714). Their cell had 26 events in 28 training weeks, producing a 68.54% estimate after smoothing. H.R. 5360's recorded markup on December 11 came after the forecast ended December 7. The [H.R. 1655 markup agenda](https://docs.house.gov/Committee/Calendar/ByEvent.aspx?EventID=118685) was timely. That cell recorded 20 events in 22 training weeks. The bill's June hearing was prior activity, with no qualifying November action in the week studied. None of these four negatives proves that the item was dropped or that the committee did not discuss it.

To check these examples locally, use the ID, Sunday and horizon in the trace table. For each ID such as hr1095-117, open BILLSTATUS-117hr1095.xml in the 117th House ZIP recorded in the [action manifest](actions/manifest.json). Compare actions and dated committee activities after Sunday through the horizon with the [action evidence](actions/evidence.tsv). The House event IDs also index the [document publication clocks](house/documents.tsv). The [Senate entry index](senate/entries.tsv) provides issue, availability, meeting and normalized text digest.

## Per-case ledger, validation and replay

The [case ledger](weekly-cases.tsv) contains 204,898 runs of consecutive weeks whose observed predictors stayed fixed. Expand each row into weeks indexed from zero through `weeks − 1`. Add seven times the index in days to `sunday`. A week is positive exactly when its index appears in the vertical-bar separated `positive_offsets` cell. NA means no positive offsets. Each estimate applies to every week in the row. A row boundary can reflect a change in past activity. Run lengths, future states and positive offsets were never predictors.

The [separately implemented replay](../../../../scripts/review_expanded_weekly.py) reconstructed all 111,953 eligible IDs from the dated projections and supplied graph roles, repeated the lexical selections, checked training totals, expanded every test run, and validated all six probability lookups, labels, paired differences, cluster intervals and error selections. It checked 52 group and subset combinations including empty masks and reported 0 mismatches. All 10,013 archived weekly representatives were included in the 11,279 earlier stage-training IDs. No extended family represented there appeared in this test. See the [replay receipt](weekly-independent.json). This review shared source captures and family assignments. It verifies reproducibility under the specified rules and cannot independently establish data completeness or label semantics.

The [eight implementation tests](../../../../tests/test_expanded_weekly.py) and [synthetic end-to-end replay](../../../../tests/test_review_expanded_weekly.py) passed on the host and in the pinned container with optimized Python and networking disabled. The synthetic replay exercised all twelve Congresses and detected a deliberately changed outcome, a wrong forecast hash and missing terminal records. During development two synthetic fixtures initially failed because the historical term boundary and the equal 115–116 arm counts in the fixtures were incorrect. Both fixtures were corrected before the registration.

Registered commit `9f44d43c03fca5b3e912ee3cab01f8fc774fb0f8` was verified against the upstream branch. The main and weekly registrations, fitted tables and pre-score forecasts were checked by digest. Each forecast phase used a separate read-only, network-disabled container with individual input mounts. The training phase received aggregate training counts. Prediction received unlabelled features and rates. The evaluation labels were mounted for scoring only after the [forecast lock](weekly-forecast-lock.json). Checksums are local and lack independent timestamp attestation.

### Public replay

From a repository clone, run this standard-library [public verifier](../../../../scripts/replay_weekly_public.py). It requires neither the ignored runtime data nor a model fit.

```sh
python3 -B -m scripts.replay_weekly_public
```

The [public replay receipt](weekly-public-replay.json) records zero discrepancies and zero fits. The host and optimized, network-disabled Docker run with only scripts and documents mounted returned identical bytes. It reconstructs the exact hashes of the registered feature, label and forecast streams from the scored case ledger. It verifies the [published candidates](inputs/source-weekly.tsv), [family assignments](inputs/source-families.tsv), old and new schedules and action data against registration, then independently computes the weekly risk intervals from those sources. It checks all training counts, held-out probabilities, metrics, confidence intervals and extreme-error selections using the same independent reviewer as the full-archive replay.

The [terminal-day table](weekly-stops.tsv) contains 6,323 first floor or passage dates for selected training representatives and held-out IDs through the in-term cutoff. For these selected representatives and test IDs, no row means neither event was recorded by that cutoff. The table is a post-score derivative of the registered projections, which remain in local storage. It can be recreated after the private checks with `python3 -B -m scripts.replay_weekly_public --export-stops` on a workspace without a prior terminal export. The public replay takes this table, the upstream eligibility screen and the family graph as given. The archive replay separately verifies the dates and eligibility against the source projections.

### Local evidence replay

Replay the completed study without fitting from the repository root with the retained inputs and sealed outputs. The last two commands compare the independent result byte for byte.

```sh
python3 -B -m unittest -v tests.test_expanded_weekly tests.test_review_expanded_weekly
mkdir -p data/expanded-20261219/work/weekly
python3 -B scripts/review_expanded_weekly.py > data/expanded-20261219/work/weekly/replay.json
cmp data/expanded-20261219/work/weekly/replay.json docs/operations/runs/2026-12-19-expanded-agenda/weekly-independent.json
```

During publication, the preliminary write of the Markdown tables stopped because the public replay receipt did not yet exist. The final document was generated after that replay. No forecast or score was regenerated.

The original execution commands below identify the recorded run. They are creation-only and refuse replacement. A new study would require its own registration and authorization.

```sh
python3 -B scripts/expanded_weekly.py prepare
python3 -B scripts/expanded_weekly.py fit --main-hash 63f72e7e33408cbf980773b308408183e758547f3e528d2a5fdaf01a1cbe5b6d
python3 -B scripts/expanded_weekly.py score --main-hash 63f72e7e33408cbf980773b308408183e758547f3e528d2a5fdaf01a1cbe5b6d
python3 -B scripts/expanded_weekly.py trace --main-hash 63f72e7e33408cbf980773b308408183e758547f3e528d2a5fdaf01a1cbe5b6d
```

| Artifact | SHA-256 |
|---|---|
| [registration.json](registration.json) | `63f72e7e33408cbf980773b308408183e758547f3e528d2a5fdaf01a1cbe5b6d` |
| [weekly-cases.tsv](weekly-cases.tsv) | `dea2091ae5c06419b98089ed0e108b74b4de540de204e6b6a09334f124a51de1` |
| [weekly-coverage.json](weekly-coverage.json) | `54031ce6e00ed4ab426d88fad28c8eca18428c3169685f4b68815c539fa086bf` |
| [weekly-errors.tsv](weekly-errors.tsv) | `653f940d0840a61a48a3ba65ba578d04e51d84756a3fe83af4fb3ed343bd6fe3` |
| [weekly-fit-start.json](weekly-fit-start.json) | `db614bcf11055b35f11af783a8ffbdf23fb9c5baf2a06d0505208b6ed47ff635` |
| [weekly-forecast-lock.json](weekly-forecast-lock.json) | `26714a11c54c79c95e92576f0d59a8fe9180cdf5761d6ae432a4a1c42c1eea08` |
| [weekly-independent.json](weekly-independent.json) | `b6ea29e62fd33b5d3f61398432824a352a473fd9559f0783814706fd8bb3681d` |
| [weekly-model.tsv](weekly-model.tsv) | `2c737b00d2255aaa5c1cdcfe8958fdde644008cc1506cca95fa73d58144d9821` |
| [weekly-protocol.md](weekly-protocol.md) | `b078f4f900db34ca125c465edd5ab26506f2ea0e6d9359ab45ee94432e0eb51f` |
| [weekly-public-replay.json](weekly-public-replay.json) | `48e862f1759bcac1b12f48a9c6304d5ab05febdf1c77a59928b3650725b66722` |
| [weekly-registration.json](weekly-registration.json) | `952e249f271b21457c97b4f49cc52194fe026dca02c852c212842ca877ae0e40` |
| [weekly-representatives.tsv](weekly-representatives.tsv) | `4163d8049a8b3c208dd5a2f00186fa58e1fe73a42db9669dd780803ec8be324d` |
| [weekly-score-hashes.json](weekly-score-hashes.json) | `46a3ad940c1247f88c8b05e49e0c61cc1f720c4e337bca3d10ced2200e36e4b9` |
| [weekly-selected.json](weekly-selected.json) | `7c61ebcc5d1e3256a9fc4f37a7c03a1fa161e74579d7b3fb16e2275905b4d2bb` |
| [weekly-stops.tsv](weekly-stops.tsv) | `dc6d8febf946841832008703c0ae28652b1e12c2d037b39db2a9cab5d88f4930` |
| [weekly-summary.json](weekly-summary.json) | `7322d22e5d030b31a1a42723661e0e826d4f7d6045490abb218c4077f6940061` |
| [weekly-trace-hashes.json](weekly-trace-hashes.json) | `6755f71611162e5c774d1ef02f4b61a433675d015328b1443cb6b84b24c3e4c6` |
| [weekly-train.tsv](weekly-train.tsv) | `d68b56c7c91092dda2e5d17d945934dcc99ee6d4817d1d91a60d98da43d74656` |
| [expanded_weekly.py](../../../../scripts/expanded_weekly.py) | `294215d95d554e0c7d52e532420e50e230fa0d5b4563b3832f072483d7a84e8a` |
| [review_expanded_weekly.py](../../../../scripts/review_expanded_weekly.py) | `8f299fb408adac158117fcfc25bc224cbf013bd834a9a8024f4fe5d8ed9c061f` |
| [replay_weekly_public.py](../../../../scripts/replay_weekly_public.py) | `7ad9e0cd5800da080d3b1a7f87d31682acd01abfc43f10a5a29110b5841d864b` |
| [test_expanded_weekly.py](../../../../tests/test_expanded_weekly.py) | `6de55f4b856c52d37704ec36bcc84889f4100f445af591a9d233d231cdcc7e8c` |
| [test_review_expanded_weekly.py](../../../../tests/test_review_expanded_weekly.py) | `79ccd65df5f64b0f8d44fc01d6a5eaac53ea75814db69ef70ece544c80ffee90` |
