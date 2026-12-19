# Weekly committee alerts and the new-bill research ledger

December 19, 2026 · Momentum · committee-recall-v1 and bill-freeze-v1

**At the same 2,000 reviews, the candidate found 92 of 383 event weeks. The current model found 91.** The gain of 0.261 percentage points is inconclusive. Both paired 95% intervals include zero. A threshold of 50% found 29 more events with 52 extra alerts and 23 extra false positives. Keep the weekly baseline. Preserve the pooled model as a research comparison. There was no release, certified passage forecast or decision to retune after scoring.

**New-bill capture is enabled on the research Mac.** The [initial scan](2026-12-19-committee-recall/activation.json) matched 11,572 H.R. and 6,056 S. IDs. Zero new bills were present. The census, ledger and worker were checked. No genuine new issue or prospective accuracy observation was available. [Runtime, activation, fit, failure recovery and stop instructions](2026-12-19-committee-recall/freeze.md) are separate from the weekly test.

Open **More tools → Stage backtest** in Momentum. Select **Weekly committee alerts** for the historical comparison or **New bill estimates** for the current local ledger. Both views are read-only. See [UI checks](2026-12-19-committee-recall/ui-qa.md).

## What changed

The [question and statistical protocol](../../research/COMMITTEE_RECALL_20261219.md) asks whether sharing evidence across sparse categories of named committee business improves next-week recall under an unchanged review budget. The [pre-fit registration](2026-12-19-committee-recall/registration.json) and [independent review design](2026-12-19-committee-recall/review-preflight.md) were pushed in [f22a34d](https://github.com/Jhsiehm/Momentum/commit/f22a34ddecd4376fb6a5259a04976c4eb7dcf807). The primary rule is at most 20 bills per forecast Sunday ranked within the 119th earlier exclusion subset. Its 2,000 reviews belong to a hypothetical dedicated queue. They do not represent that subset's share of a combined national queue.

- **Reference** uses the exact [weekly v2 expanded108 enhanced predictions](2026-12-19-expanded-agenda/weekly-model.tsv) from the [previous study](2026-12-19-expanded-agenda/weekly.md). Every archived probability had to match before proceeding.
- **Candidate** keeps the same inputs, risk sets, dates and scores in the absence of a qualifying notice. For named weeks it starts at the Jeffreys estimate for all named training weeks. It pools first by exact notice combination, then additionally by chamber, prior committee state and age, with weights 20, 20, 10 and 10. Empty cells inherit the parent. [All 288 cells](2026-12-19-committee-recall/model.tsv) and the [inference code](../../../engine/committee_recall.py) are public.
- **Decision** ranks by descending score then ascending canonical bill ID. Capacities 5, 10 and 50 and uncapped probability thresholds 0.50, 0.25 and 0.10 are secondary. Threshold workload can change between models. These are reports of prespecified alternatives, with no outcome-driven threshold selection.
- **Separate first-observation task** uses the [arrival registration](../../research/BILL_FREEZE_20261219.md), [estimation code](../../../scripts/build_arrival_model.py), [lookup](../../../engine/arrival_model.py) and [journal](../../../engine/bill_freeze.py). It forecasts first work within seven days, first advancement and originating-chamber passage within 90 days, starting the following Eastern day and capped at the last full day of Congress. It handles arbitrary arrival days. The Sunday experiment forecasts repeatable next-week work. Its performance cannot be transferred to new-bill issuance.

## Evidence and exclusions

The [inherited weekly protocol](2026-12-19-expanded-agenda/weekly-protocol.md) derives the [eligible roster](2026-12-19-expanded-agenda/inputs/source-weekly.tsv) and [connected families](2026-12-19-expanded-agenda/inputs/source-families.tsv). The study starts with H.R. and S. bills eligible for the prior 90-day introduction-to-activity design. It excludes same-day initial movement, insufficient follow-up and shared training families under those rules. One lexical member per training family remains. Of 43,095 representatives from the 108th–116th Congresses, 175 had no eligible week. The other 42,920 supplied 2,570,147 training bill-weeks.

From the first Sunday on or after introduction until floor consideration or passage, each week predicts a hearing, explicit markup, consideration or order to report from Monday through Sunday, including activity on the first floor or passage date. A referral is insufficient. Require a full week within term and through December 10, 2026. A named notice needs a direct citation on or after introduction, available by Saturday for a meeting in the forecast week. Inputs include origin, prior activity, calendar age and hearing, markup and other notice flags. A bill may contribute multiple weeks. Neither a missing notice nor a negative week establishes that no meeting existed or that the bill died.

The [coverage ledger](2026-12-19-committee-recall/coverage.json) contains 36,182 evaluation bills, 2,215,795 distinct bill-weeks, 5,328 event weeks and 204,898 consecutive runs. The subset previously outside the older stages and selected listings was already scored in weekly v2. It overlaps the full 119th. These later Congresses were excluded from fitting. Earlier outcomes and current-rendition schedules were available during study design. This is a retrospective diagnostic with exposed labels, not an untouched prospective experiment.

## Matched review workload

Both models received the same number of reviews within each queue. Hits divided by recorded positive bill-weeks give recall. Hits divided by reviews give precision. Intervals below are in percentage points for pooled minus reference recall.

| Queue | Bills / bill-weeks | Events | Reviews | Hits | Recall | Precision | 95% by Sunday | 95% by family |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 119th earlier exclusion subset | 5,861 / 416,996 | 383 | 2,000 | 91 → 92 | 23.76% → 24.02% | 4.55% → 4.60% | −0.634 to +1.156 | −0.881 to +1.403 |
| Full 119th | 13,079 / 771,205 | 1,620 | 2,000 | 384 → 395 | 23.70% → 24.38% | 19.20% → 19.75% | −0.713 to +2.071 | −0.201 to +1.559 |
| 118th | 12,086 / 749,880 | 2,002 | 2,040 | 350 → 347 | 17.48% → 17.33% | 17.16% → 17.01% | −0.638 to +0.338 | −1.084 to +0.784 |
| 117th | 11,017 / 694,710 | 1,706 | 2,060 | 186 → 191 | 10.90% → 11.20% | 9.03% → 9.27% | −0.150 to +0.736 | −0.208 to +0.794 |

The primary result exchanged two recovered events for one loss. False alerts went from 1,909 to 1,908 and misses from 292 to 291. Both arms tied at the review cutoff on 95 of 100 Sundays. In the primary group the candidate gained zero hits at capacities 5 and 10 and two at 50. Tied candidates are common, so the lexical rule can matter. The intervals condition on that rule. They cluster separately on week and family, without joint adjustment for both dependencies, estimation error, selection, archive uncertainty or multiple comparisons.

## When workload can change

| Primary queue trigger | Alerts | Hits | False alerts | Misses | Recall | Precision |
|---|---:|---:|---:|---:|---:|---:|
| At least 50% | 48 → 100 | 45 → 74 | 3 → 26 | 338 → 309 | 11.75% → 19.32% | 93.75% → 74.00% |
| At least 25% | 93 → 125 | 70 → 81 | 23 → 44 | 313 → 302 | 18.28% → 21.15% | 75.27% → 64.80% |
| At least 10% | 112 → 128 | 80 → 83 | 32 → 45 | 303 → 300 | 20.89% → 21.67% | 71.43% → 64.84% |

At 50% the gain of 7.572 points has intervals of +3.891 to +11.252 by week and +4.953 to +10.191 by family. Workload more than doubled. For context, the unchanged reference at 25% already caught 70 events with 93 alerts. That is a different rule and does not establish superiority at a matched budget. The [complete tables](2026-12-19-committee-recall/results.md) give every population, cutoff, category, confusion matrix and recall interval. The [full results](2026-12-19-committee-recall/summary.json) add within-arm threshold comparisons, alert rates, calibration bins and all paired intervals.

## Why the candidate struggled

Of 383 primary positives, 300 had no qualifying notice. Those probabilities stayed identical. Only 128 eligible weeks had a notice, including 83 positives. On 68 hearing-only weeks (45 events), Brier score improved from 0.22421 to 0.15632. On 52 markup-only weeks (33 events), it worsened from 0.23718 to 0.34391. The candidate averaged 95.61% for these markups against 63.46% observed. Eight other-only weeks (five positive) improved from 0.44164 to 0.20327. No mixed masks occurred in this subset.

The primary Brier score, the mean squared difference between probability and label, moved from 0.000799190 to 0.000796856. Both intervals for the gain included zero. Natural-log loss worsened from 0.006258893 to 0.006287116. Weighted absolute calibration-bin error improved from 0.001357169 to 0.001345200. The sum of predictions rose from about 888 to 933 against just 383 recorded events. The candidate increased overall overprediction. At an event rate of 0.092%, accuracy above 99% alone says little about detection.

The [case review](2026-12-19-committee-recall/trace.md) covers all 24 registered slots. For each queue the largest-loss misses and false alarms at 50% and top 20 were selected alongside a recovery and a loss. Overlap left 15 unique bill-weeks, 12 positive and three negative, with no missing slots. Five notices were too late and two selected weeks had no matching notice. H.R. 5699 in the 119th rose from 64.5% to 77.2% yet dropped from rank 2 to 21. All four sampled top-20 recoveries had at most one training case in the exact cell. Trace checks support the selected records only. They cannot estimate population-wide coding accuracy, causes of stalling or the effect of holding a meeting.

## Decision and next test

Keep expanded108 for weekly comparisons and retain the new-bill census. A useful next hypothesis is that earlier, versioned agenda postings plus evidence beyond explicit bill numbers could reach some of the 300 missed-by-notice positives. Independently test a conservative markup calibration rule and a prespecified tie policy on untouched future weeks. Maintain a matched review budget and a full cohort with unresolved follow-up shown separately. These ideas arose after looking at results. No change was tuned or promoted.

## Evidence map

- [Registration](2026-12-19-committee-recall/registration.json), [fit start](2026-12-19-committee-recall/fit-start.json), [forecast lock](2026-12-19-committee-recall/forecast-lock.json), [score hashes](2026-12-19-committee-recall/score-hashes.json), [trace hashes](2026-12-19-committee-recall/trace-hashes.json) and [SHA-256 manifest](2026-12-19-committee-recall/SHA256SUMS).
- [Case ledger](2026-12-19-committee-recall/cases.tsv), [all top-50 selections](2026-12-19-committee-recall/rankings.tsv), [all budget boundaries](2026-12-19-committee-recall/cutoffs.tsv), [error selection](2026-12-19-committee-recall/selected.json), [24 traced slots](2026-12-19-committee-recall/errors.tsv) and [original evidence hashes](2026-12-19-committee-recall/trace-sources.tsv). In each run the first Sunday is offset zero. Increment by seven days for the listed week count. Positive offsets give the event weeks. NA means none.
- [Independent no-fit replay](2026-12-19-committee-recall/review.md), [machine checks](2026-12-19-committee-recall/review.json), [reproduction and validation](2026-12-19-committee-recall/replay.md), [Docker driver](../../../scripts/committee_recall.py), [separate verifier](../../../scripts/review_committee_recall.py) and [report generator](../../../scripts/report_committee_recall.py).
- [Arrival fit and operation](2026-12-19-committee-recall/freeze.md), [fitted arrival table](2026-12-19-committee-recall/arrival-model.json), [local activation evidence](2026-12-19-committee-recall/activation.json) and [worker installer](../../../scripts/install_bill_freeze.py). Local hashes and Git publication cannot independently attest issuance times.
