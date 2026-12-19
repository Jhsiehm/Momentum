# Can a named meeting notice improve the next week's committee forecast?

**Probability estimates improved in each of the three evaluation Congresses.** Relative Brier error fell by 2.76% in the 117th, 3.75% in the 118th and 2.20% in the 119th. The 119th interval that keeps all bills from each forecast week together includes zero. Every family-clustered interval and the 117th and 118th week-clustered intervals exclude zero. This is retrospective evidence for a narrow scheduling signal. It does not demonstrate an improvement in passage predictions.

Named notices were rare. They covered 511 of 1,240,690 evaluation bill-weeks, about four in ten thousand. Weeks with a qualifying notice accounted for 99.97%, 99.55% and 99.25% of the total decrease in squared loss within their respective Congresses. These shares divide the named subset's sum of paired loss reductions by the corresponding all-week sum. The largest limitation is reach. Only 4.52%, 9.86% and 6.31% of event weeks carried a qualifying notice.

The base estimate predicted no events at a 50% threshold. Adding notices caught 5 of 929 events in the 117th Congress, 9 of 1,684 in the 118th and 3 of 1,237 in the 119th. There was one false alarm. An accuracy above 99% mainly reflects how rarely any specific bill receives committee attention in any specific week.

## Test design

This [registered comparison](weekly-protocol.md) supplements the [stage study](../../../research/STAGE_AGENDA_20261219.md). It uses the locked 90-day introduction-to-next-activity inventory and a stricter family exclusion for evaluation. It inherits omitted same-day advances, incomplete 90-day windows and other original exclusions. From 30,426 held-out candidate bills, 13 belonged to previously published families, 7,625 to other components with a training-Congress bill, and 37 had no forecast opportunity. The remaining 22,751 bills represent 17,187 distinct extended families across the three Congresses. The same family can appear in multiple evaluation Congresses. The separate per-Congress rows below therefore do not sum to the number of distinct families. Congresses 115–116 supplied 10,000 training bills. No evaluation outcomes updated the fitted estimates.

At each Sunday close, the question was whether the bill would receive a recorded hearing, explicit markup, committee consideration or order to report during the following Monday–Sunday. Begin on the first Sunday on or after introduction, stop issuing forecasts at first floor consideration or passage and count work up through that terminal day. A terminal event during the coming week is never used to drop the forecast. The whole forecast week must end within the Congress and by December 10, 2026. Counts of event weeks allow multiple positive weeks per bill. A week has only one label even if several kinds of work occurred. A subcommittee referral can inform the next estimate, but cannot by itself satisfy the target.

The reference estimate pools equal-weight training weeks by chamber of origin, previous procedural work and age band. It smooths each rate toward the overall training frequency with weight 100. The second estimate adds the exact combination of scheduled hearing, markup or other notices naming the bill, available after or on introduction and by Saturday. It smooths that rate toward the base estimate with weight 10. Unseen masks and cells without training variation retain the base estimate. A zero notice mask can still have a different probability when that cell contained other masks in training. All group definitions and smoothing weights were fixed before fitting.

The [committee action](actions.md), [House](house.md) and [Senate](senate.md) records describe the evidence and exclusions. The House input covers selected Energy and Commerce dates only. Senate coverage uses the Monday and Wednesday Congressional Record schedules. The last Senate issue searched was November 25, 2026, while the outcome cutoff extends into December. Some eligible late weeks have particularly limited notice coverage. Senate availability takes the later of issue day plus one and package creation date. Recorded timestamps, source revisions and retrospective links cannot establish real-time availability. Both absence of a qualifying announcement and absence of a recorded event are imperfect observations.

**Reading the tables.** Brier score is mean squared probability error. Here the change is the estimate with notices **minus** the baseline, so lower is better. The main stage comparison displays gains with the reverse sign. Intervals use paired cluster sums and a two-sided normal approximation, separately grouping by extended family or entire forecast week. Log loss is the mean negative natural log probability assigned to the observed class. Lower is better. Accuracy counts probabilities of at least 0.50 as positive. The denominators are bill-weeks. An eligible long-lived bill contributes more observations than a bill reaching the floor quickly.

## Eligibility and coverage

| Congress | Source bills | Prior publication | Earlier family | Training duplicates | No complete opportunity | Included bills | Bill-weeks | Named weeks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 115 | 5,249 | 0 | 0 | 0 | 10 | 5,239 | 314,156 | 66 |
| 116 | 4,764 | 0 | 0 | 0 | 3 | 4,761 | 263,102 | 38 |
| 117 | 11,062 | 7 | 5,033 | 0 | 11 | 6,011 | 317,142 | 142 |
| 118 | 12,131 | 6 | 2,592 | 0 | 13 | 9,520 | 569,196 | 255 |
| 119 | 7,233 | 0 | 0 | 0 | 13 | 7,220 | 354,352 | 114 |

The training set has 577,258 bill-weeks with 1,736 events (0.3007%). Of these, 104 weeks carried a named notice and 93 of those had a qualifying event. Of the 288 possible cells, 54 are occupied and 42 use the mask adjustment. Others retain the unmodified base rate.

## All eligible weeks

| Congress | Events / weeks | Prevalence | Baseline Brier | With notices | Change | Family 95% interval | Week 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 117 | 929 / 317,142 | 0.2929% | 0.00290672 | 0.00282663 | -0.00008010 | -0.00010634 to -0.00005386 | -0.00014730 to -0.00001289 |
| 118 | 1,684 / 569,196 | 0.2959% | 0.00292965 | 0.00281973 | -0.00010992 | -0.00013125 to -0.00008858 | -0.00018919 to -0.00003065 |
| 119 | 1,237 / 354,352 | 0.3491% | 0.00345744 | 0.00338153 | -0.00007591 | -0.00009964 to -0.00005218 | -0.00015512 to 0.00000330 |

| Congress | Families | Weeks | Forecasts changed | Named weeks | Named events | Share of all events |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 117 | 5,018 | 103 | 211,994 | 142 | 42 | 4.5210% |
| 118 | 7,701 | 102 | 340,008 | 255 | 166 | 9.8575% |
| 119 | 6,032 | 100 | 172,186 | 114 | 78 | 6.3056% |

| Congress | Estimate | Mean forecast | Log loss | Accuracy | Misses | False alarms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 117 | base | 0.3141% | 0.01835229 | 99.7071% | 929 | 0 |
| 117 | enhanced | 0.3066% | 0.01782240 | 99.7086% | 924 | 0 |
| 118 | base | 0.2930% | 0.01814471 | 99.7041% | 1,684 | 0 |
| 118 | enhanced | 0.2877% | 0.01720320 | 99.7055% | 1,675 | 1 |
| 119 | base | 0.3247% | 0.02129777 | 99.6509% | 1,237 | 0 |
| 119 | enhanced | 0.3154% | 0.02075974 | 99.6518% | 1,234 | 0 |

## Named notices and exact categories

The named row combines all nonzero masks and overlaps their individual rows. Each exact mask, including zero, is mutually exclusive. Empty groups have no metric. Changed counts include differences in either direction.

| Congress | Mask | Weeks | Events | Prevalence | Changed | Base Brier | With notices | Change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 117 | named | 142 | 42 | 29.5775% | 133 | 0.29180308 | 0.11297222 | -0.17883086 |
| 117 | 0 | 317,000 | 887 | 0.2798% | 211,861 | 0.00277731 | 0.00277729 | -0.00000003 |
| 117 | 1 | 125 | 26 | 20.8000% | 116 | 0.20690987 | 0.07465247 | -0.13225740 |
| 117 | 2 | 0 | 0 | — | 0 | — | — | — |
| 117 | 3 | 0 | 0 | — | 0 | — | — | — |
| 117 | 4 | 17 | 16 | 94.1176% | 17 | 0.91601785 | 0.39473510 | -0.52128276 |
| 117 | 5 | 0 | 0 | — | 0 | — | — | — |
| 117 | 6 | 0 | 0 | — | 0 | — | — | — |
| 117 | 7 | 0 | 0 | — | 0 | — | — | — |
| 118 | named | 255 | 166 | 65.0980% | 189 | 0.64229277 | 0.39804819 | -0.24424458 |
| 118 | 0 | 568,941 | 1,518 | 0.2668% | 339,819 | 0.00264308 | 0.00264259 | -0.00000050 |
| 118 | 1 | 92 | 47 | 51.0870% | 88 | 0.50340567 | 0.21988589 | -0.28351978 |
| 118 | 2 | 20 | 20 | 100.0000% | 7 | 0.97408987 | 0.91397093 | -0.06011894 |
| 118 | 3 | 0 | 0 | — | 0 | — | — | — |
| 118 | 4 | 143 | 99 | 69.2308% | 94 | 0.68524152 | 0.44051306 | -0.24472846 |
| 118 | 5 | 0 | 0 | — | 0 | — | — | — |
| 118 | 6 | 0 | 0 | — | 0 | — | — | — |
| 118 | 7 | 0 | 0 | — | 0 | — | — | — |
| 119 | named | 114 | 78 | 68.4211% | 66 | 0.67375611 | 0.43956974 | -0.23418636 |
| 119 | 0 | 354,238 | 1,159 | 0.3272% | 172,120 | 0.00324172 | 0.00324115 | -0.00000057 |
| 119 | 1 | 47 | 21 | 44.6809% | 36 | 0.44178950 | 0.13992560 | -0.30186390 |
| 119 | 2 | 36 | 35 | 97.2222% | 3 | 0.95228879 | 0.93795300 | -0.01433579 |
| 119 | 3 | 0 | 0 | — | 0 | — | — | — |
| 119 | 4 | 31 | 22 | 70.9677% | 27 | 0.70199010 | 0.31510128 | -0.38688883 |
| 119 | 5 | 0 | 0 | — | 0 | — | — | — |
| 119 | 6 | 0 | 0 | — | 0 | — | — | — |
| 119 | 7 | 0 | 0 | — | 0 | — | — | — |

## Failures, concentration and uncertainty

The profile changed greatly from the 104 named training weeks, 93 of which recorded an event. Among named evaluation weeks, the mean enhanced forecasts were 20.51%, 21.60% and 19.83%, while observed event frequencies were 29.58%, 65.10% and 68.42%. Calibration was poor on this selected subset. The number of named weeks that retained the baseline unchanged was 9, 66 and 48. Of those unchanged weeks, 1, 44 and 32 respectively were positive. In the 119th Congress, 35 of 36 weeks with markup notices had substantive work, yet 33 of those 36 had no adjustment, including 32 positive weeks. Many exact cells lack useful training support. No smoothing weight or fallback was changed after scoring.

The 142, 255 and 114 named observations were spread across only 20, 21 and 19 Sunday checkpoints. In the 118th, 59 named observations shared the November 17, 2024 checkpoint. A shared agenda or a meeting affecting many bills can produce apparent replication. The week interval holds whole weeks together and the family interval holds related bills together. Neither covers both dependencies jointly, serial dependence in adjacent weeks, incomplete notices, uncertainty from fitting, simultaneous comparisons or the selection of this design after earlier studies. Intervals with a small number of influential weeks are tentative.

A post-score check inspected every enhanced-model false alarm at 0.50, exactly one case. For [S. 2695 in the 118th Congress](https://www.congress.gov/bill/118th-congress/senate-bill/2695/all-actions), the [April 10 schedule](https://www.govinfo.gov/content/pkg/CREC-2024-04-10/html/CREC-2024-04-10-pt1-PgE328.htm) named an April 17 hearing. On April 14, the baseline gave 0.109% and the enhanced estimate 60.04%. No committee event was recorded on April 15–21. An [April 17 issue](https://www.govinfo.gov/content/pkg/CREC-2024-04-17/html/CREC-2024-04-17-pt1-PgE365-4.htm) then named a May 1 hearing. The April 28 estimate was again 60.04%, and a hearing was recorded May 1. This illustrates timing risk. The record does not establish why the first forecast missed. No additional narrative error sample was registered for the weekly supplement. All misses and false alarms can be reconstructed from the case ledger.

## Lock, independent calculation and reproduction

The [weekly registration](weekly-registration.json) and [main registration](registration.json) were committed and pushed in [2ab6962](https://github.com/Jhsiehm/Momentum/commit/2ab6962f91f97a1f76794989aa28d9dd630a839d) before the fit. The driver checked local and upstream commit equality, both published registration hashes, registered code and input bytes. The [fit receipt](weekly-fit-start.json) records the starting commit. The [forecast lock](weekly-forecast-lock.json) binds both the 288-cell probability table and the complete unlabelled forecast ledger. These are local seals without external timestamp verification. No model was selected from these results, and no prospective forecast or release decision was made.

The offline preparation container built separate training totals, unlabelled feature runs, held-out labels and coverage. An isolated fit saw only the training totals and registered script. Another process applied those probabilities to the unlabelled runs. Scoring first mounted the held-out labels after the forecast lock. The compressed forecasts were formed using equal predictor values, never by aligning runs to event labels. The raw source build necessarily uses later events for weekly labels and risk boundaries. The fit and forecast stages have separate read-only inputs.

The [independent calculation](../../../../scripts/review_agenda_weekly.py) was written separately by the weekly study implementer, without importing or calling the production estimator. It checked both seals, screened the raw held-out cases again and rebuilt every Sunday with direct date comparisons. Across 22,788 candidate bills after family exclusions, it verified all 1,240,690 issued weeks, including the 37 bills producing none, all 125,382 compressed rows and the 30 Congress-by-group summaries. All reconstructed feature cells, event labels, locked probabilities, counts, Brier scores, log losses, accuracy and reported interval endpoints agreed within numerical tolerances. No substitution or refitting occurred. This tests implementation and consistency with the selected event data. It does not re-establish notice chronology or validate the raw text semantics. Nine weekly synthetic tests and five separate committee extraction tests passed locally and in the pinned optimized Python container.

Use the original sealed environment for the read-only replay command below. The review also ran with network access disabled and read-only mounts for registered code, inputs, the main registration and the weekly run.

```sh
python3 -B -m unittest tests.test_agenda_actions tests.test_agenda_weekly -v
python3 -B scripts/review_agenda_weekly.py
```

The original execution sequence follows. Rebuilding the estimates is a separate reproduction in a fresh environment. Do not overwrite the sealed run. Preparation writes a new timestamp, so an independent new execution requires its own matching, published registrations and main hash. The original frozen main hash and paths are recorded here. The archived ledger and [scores](weekly-summary.json) can be inspected without fitting.

```sh
python3 -B scripts/agenda_actions.py
python3 -B scripts/agenda_weekly.py prepare
# After sealing the main study and publishing both registration files
main=90f3b5d8f54cd2cba3c9edecfc6f1cbe1a936d7652d9efe68dc175e4227fbad5
python3 -B scripts/agenda_weekly.py fit --main-hash "$main"
python3 -B scripts/agenda_weekly.py score --main-hash "$main"
```

## Inspecting individual forecasts

The [case ledger](weekly-cases.tsv) is a lossless compression of all held-out bill-weeks. Each row starts on the listed Sunday and repeats every seven days for the specified number of weeks, with identical predictors and both model probabilities. For zero-based offset t, add 7t days to Sunday to recover the checkpoint. The forecast window is the following Monday through Sunday. The last column lists offsets with a positive label, separated by vertical bars. NA means all labels in that row are zero. For example, offsets 0 and 2 in a run of three observations imply outcomes 1, 0, 1. Squared loss is the square of forecast minus label.

The origin codes hr and s identify House and Senate bills. The prior states none, referral and work mean no observed event, subcommittee referral only and at least one substantive committee event through Sunday, respectively. Age bands 0–5 represent 0–13, 14–41, 42–89, 90–179, 180–364 and at least 365 days. Add mask bits 1 for a hearing, 2 for a markup and 4 for another named session. The [training cells](weekly-model.tsv) record the count n, positive weeks y and whether the mask adjustment applies.

## Output checksums

| File | SHA-256 |
| --- | ---: |
| [weekly-registration.json](weekly-registration.json) | `20e3067686152907e9251653debd557ff2e3fa85e5b2de7e7e3084fa354bed1c` |
| [weekly-coverage.json](weekly-coverage.json) | `23e53910ea45d6b7fb08bda70f6cc0fc17d7cda7c8b069f52ee3c97b25416913` |
| [weekly-fit-start.json](weekly-fit-start.json) | `29e00e5df591fdd6cbda9aaeca0ccab9363c99eea5d3a6bb287a348870745ea3` |
| [weekly-model.tsv](weekly-model.tsv) | `21672a76307949eeebed60f6c2d0578127b7bf7dbcaeaedfffe8580844badbc8` |
| [weekly-forecast-lock.json](weekly-forecast-lock.json) | `72f8aad6bebefc8f7444a9f69b238e33bc5fa78354591654a47b66256f3eff86` |
| [weekly-summary.json](weekly-summary.json) | `432b2d549e02e7125344d8597a958752a948f0e9f90a76575df62a1ebfa81499` |
| [weekly-cases.tsv](weekly-cases.tsv) | `65cd4007867e5210d8da46181bece6835c71ee93f68abc16f83459a0ead471ab` |
| [weekly-score-hashes.json](weekly-score-hashes.json) | `75a38c633e3322f57785894902ac7672db61d18825bbdfe8d23de4991c2902bd` |
| [weekly-protocol.md](weekly-protocol.md) | `c2aacda39c2bc501aa87146f9cb9e56af856207d714865e41e00e4834b0dda83` |
| [agenda_weekly.py](../../../../scripts/agenda_weekly.py) | `12dab02c2fa1fd5e9a024b3b081b01cb8a10c47445028530dbc284ce1f34b5ee` |
| [review_agenda_weekly.py](../../../../scripts/review_agenda_weekly.py) | `b1e8b71f5bb778ccb7dad73db3c9ed531e5ae5a3ded146f63c7dfb7133ca0efa` |
| [test_agenda_weekly.py](../../../../tests/test_agenda_weekly.py) | `0c244a13b18533c39dc7e03831d1bda4a10a762b513499a6f3ebe248f545d642` |
