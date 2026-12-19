# Does broad policy help predict legislative progress?

**Adding policy reduced average Brier error for four of nine outcomes. All four intervals included zero.** It increased average error for five outcomes. For both committee outcomes and for passage in the second chamber, the entire pointwise interval favored the original model. These results come from bills held out of fitting in Congresses 117 and 118. They do not establish a benefit in later Congresses.

## Comparison and coverage

This December 18, 2026 follow-up asks whether a broad policy indicator improved the [stage-proxy-v1 backtest](../../../research/STAGE_PROXY_BACKTEST_V1.md) overall and within each recorded policy area. The original [registration](../2026-12-18-stage-backtest/registration.json), [forecast lock](../2026-12-18-stage-backtest/forecast-lock.json), [results](../2026-12-18-stage-backtest/summary.json) and [per-bill files](../2026-12-18-stage-backtest/) were already available. The subgroup question and minimum counts were fixed locally after seeing the original study but before running this policy breakdown. There was no new fitting, tuning, feature selection, calibration, resplitting or scoring of previously unseen outcomes.

The comparison uses the full structured logistic model (`model`) and its separately fitted sensitivity arm (`policy`). Both originally used Congresses 115–116 for training with one representative per retained proxy family, standardized training features and ridge slope penalty 0.005. The sensitivity arm added indicators for broad policy using the training vocabulary. All coefficients could change during those original fits. The measured difference includes that change. It is neither an intervention on a bill's subject nor an estimate of the causal effect of legislative priority. Policy is a current annotation whose historical availability at the checkpoint was not established.

All **76,379 scored bill–endpoint records for 23,312 distinct bills** joined one-to-one to the label-free test data on endpoint, bill ID, Congress, family component and checkpoint. No score was dropped or replaced. Broad policy was consistent across endpoints for each bill. The 34 labels include 33 named areas and Unknown, which covers 136 records from 42 bills. These observations overlap across endpoints. The train, test and exclusion counts belong to the [original split](../2026-12-18-stage-backtest/selection-counts.json). A recorded zero means no qualifying event appeared in the source window. Independent verification of every negative is unavailable.

## All nine outcomes

Brier error is the mean squared difference between the forecast probability and the observed binary outcome. Each delta is **full-model Brier minus Brier with policy**. Positive means less error with policy. The primary estimate averages the two Congress-specific losses with equal weight. The pooled column gives each case equal weight. Differences use unrounded estimates. The 95% intervals below are the [original family resampling results](../2026-12-18-stage-backtest/interval-review.json), verified separately across all nine endpoints. These are raw Brier units.

| Checkpoint and event in the next 90 days | Events / cases | Full | With policy | Delta 117 | Delta 118 | Pooled delta | Equal delta | 95% interval for equal delta |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Introduction to committee work or further | 2,215 / 23,193 | 0.0763035 | 0.0762169 | +0.0000683 | +0.0001049 | +0.0000874 | +0.0000866 | −0.0002513 to +0.0004164 |
| Committee work to floor action or first passage | 498 / 3,125 | 0.1460430 | 0.1513671 | −0.0074980 | −0.0031503 | −0.0051871 | −0.0053242 | −0.0077317 to −0.0028934 |
| Floor action to passage in the originating chamber | 331 / 352 | 0.0646282 | 0.0655926 | −0.0014927 | −0.0004361 | −0.0011385 | −0.0009644 | −0.0085483 to +0.0072764 |
| One chamber to second-chamber passage | 152 / 1,248 | 0.1195896 | 0.1237707 | −0.0054806 | −0.0028818 | −0.0043103 | −0.0041812 | −0.0076290 to −0.0007429 |
| Both chambers to enactment | 233 / 245 | 0.0659808 | 0.0649103 | −0.0053629 | +0.0075039 | −0.0013716 | +0.0010705 | −0.0093066 to +0.0108344 |
| Resolving differences to enactment | 31 / 35 | 0.1318187 | 0.1321035 | −0.0000939 | −0.0004756 | −0.0002139 | −0.0002847 | −0.0009745 to +0.0000998 |
| Introduction to originating-chamber passage | 449 / 23,275 | 0.0189062 | 0.0188487 | +0.0000431 | +0.0000719 | +0.0000582 | +0.0000575 | −0.0000599 to +0.0001774 |
| Committee work to originating-chamber passage | 489 / 3,125 | 0.1444093 | 0.1494808 | −0.0072201 | −0.0029228 | −0.0049360 | −0.0050715 | −0.0074970 to −0.0026343 |
| Day 30 to originating-chamber passage | 360 / 21,781 | 0.0154156 | 0.0154028 | −0.0000251 | +0.0000506 | +0.0000144 | +0.0000128 | −0.0001191 to +0.0001454 |

At the two introduction endpoints, error declined in both periods by less than 0.00011 in each. For enactment after both chambers, the direction reverses between periods and between equal and pooled weighting. The 35 resolving-differences cases are particularly sparse. Same-day advancement and insufficient follow-up exclude many late-stage bills. The day-30 endpoint excludes passage on the date-only boundaries at days 30 and 120. None of these labels is an adjudicated Passage90 result.

## Differences by broad policy

The [complete machine-readable results](policy-sensitivity.tsv) contain nine overall summaries and 267 observed endpoint–area combinations. Filter `scope` to `policy` before adding counts within an endpoint. Of 306 possible combinations, 39 had no cases. Another 33 appeared in just one Congress, so their equal-weight fields are blank. Among the 234 combinations observed in both periods, 74 had lower error with policy in both, 65 had higher error in both and 95 changed direction or tied. The equal-period delta favored adding policy in 118 of the 234. Eight cells changed sign when weighted by pooled case counts.

| Endpoint key | Observed areas | One period only | Lower error in both | Higher error in both | Eligible for intervals |
| --- | ---: | ---: | ---: | ---: | ---: |
| intro_next | 34 | 0 | 13 | 8 | 16 |
| committee_next | 33 | 3 | 4 | 12 | 2 |
| floor | 28 | 10 | 4 | 5 | 0 |
| first | 32 | 3 | 12 | 10 | 0 |
| second | 26 | 8 | 7 | 3 | 0 |
| resolve | 13 | 6 | 3 | 2 | 0 |
| intro | 34 | 0 | 15 | 7 | 6 |
| committee | 33 | 3 | 3 | 11 | 2 |
| day30 | 34 | 0 | 13 | 7 | 4 |

A subgroup interval required at least 100 observations, 50 distinct families, 10 events and 10 non-events **in each Congress**. Only 30 of the 267 observed combinations qualified, covering 31,264 score records. The other 237 retain their point estimates and every applicable reason in `interval_status`. Missing-period counts are zero, with undefined means and intervals left blank. Among the qualifying cells, 8 improved in both periods, 13 worsened in both and 9 were mixed or tied. Twenty of the 30 intervals crossed zero.

The following table lists all ten intervals excluding zero. Four favored the additional policy indicators and six favored the original model. **These are pointwise intervals across many overlapping comparisons.** No adjustment for multiple testing was applied. The table cannot identify reliable policy-area winners. Intervals for the other 20 eligible cells remain in the complete table.

| Endpoint | Area | Events / cases | Delta 117 | Delta 118 | Equal delta | Pointwise 95% interval |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| intro_next | Commerce | 113 / 811 | +0.0024492 | +0.0002041 | +0.0013267 | +0.0002260 to +0.0024943 |
| intro_next | Crime and Law Enforcement | 66 / 1,322 | −0.0008161 | −0.0009285 | −0.0008723 | −0.0015223 to −0.0001422 |
| intro_next | Energy | 73 / 750 | −0.0142529 | −0.0054638 | −0.0098583 | −0.0129390 to −0.0067957 |
| intro_next | Finance and Financial Sector | 101 / 932 | −0.0023160 | −0.0015954 | −0.0019557 | −0.0033652 to −0.0004567 |
| intro_next | Health | 131 / 2,979 | +0.0013395 | +0.0007509 | +0.0010452 | +0.0005750 to +0.0015289 |
| intro_next | Immigration | 50 / 793 | +0.0048689 | +0.0013398 | +0.0031044 | +0.0000857 to +0.0061039 |
| intro_next | Transportation and Public Works | 72 / 992 | +0.0029526 | +0.0026262 | +0.0027894 | +0.0015001 to +0.0040289 |
| committee_next | Government Operations and Politics | 116 / 467 | −0.0042135 | −0.0091264 | −0.0066699 | −0.0110488 to −0.0020985 |
| committee | Government Operations and Politics | 115 / 467 | −0.0042606 | −0.0090834 | −0.0066720 | −0.0110558 to −0.0020877 |
| day30 | International Affairs | 36 / 1,377 | −0.0001653 | −0.0009885 | −0.0005769 | −0.0010670 to −0.0001160 |

Each qualifying cell resampled its distinct proxy families with replacement 10,000 times, using PCG64 seed 20261218 reset per cell and sorted family IDs. Each draw carries all observations from those families in both periods, reusing each bill's paired errors. It recomputes the two period means, averages them equally, and uses linearly interpolated 2.5th and 97.5th percentiles. A missing period invalidates a draw, with at least 9,000 valid required. All 300,000 subgroup draws were valid. The method holds fitted weights fixed and cannot capture training variability, missing family links, common sponsor influences or changing congressional conditions. Passing a count threshold does not establish representativeness.

## Validation and reproduction

The [script](../../../../scripts/stage_policy_sensitivity.py) verifies the pinned manifests and every input digest. The original join on the held-out feature file and the optimized public rerun using [published bill metadata](../2026-12-18-stage-cases/opportunities.tsv) produced identical bytes in Docker with Python 3.12.16 and NumPy 2.2.6. The public join uses the canonical bill ID and Congress, with Unassigned mapped to Unknown. The script matched both arms' period and pooled counts and Brier losses, and all nine published policy deltas. A separate SQL calculation by the same reviewer verified all 276 output rows, including counts, per-period and pooled losses, equal means, undefined fields and interval eligibility. It independently computed each difference as the mean of (p − q)(p + q − 2y), with p the original forecast, q the policy forecast and y the observed outcome. No human certification of the bill labels, policy assignments or completeness of family groups occurred.

From the repository root, reproduce the full table offline using the existing pinned image. If an identical file already exists, the script compares bytes and exits without rewriting it. For the original join, remove `--public` and add a read-only mount of `data/backtest-20261218/run1/partition/test.jsonl` at the corresponding path under `/study`.

```sh
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
  --mount type=bind,source="$PWD/scripts/stage_policy_sensitivity.py",target=/study/check.py,readonly \
  --mount type=bind,source="$PWD/docs/operations/runs/2026-12-18-stage-backtest",target=/study/docs/operations/runs/2026-12-18-stage-backtest,readonly \
  --mount type=bind,source="$PWD/docs/operations/runs/2026-12-18-stage-cases/opportunities.tsv",target=/study/docs/operations/runs/2026-12-18-stage-cases/opportunities.tsv,readonly \
  --mount type=bind,source="$PWD/docs/operations/runs/2026-12-18-policy-atlas",target=/study/report \
  momentum-stage:v1 -O check.py --public --out report/policy-sensitivity.tsv
```

| Evidence | SHA-256 |
| --- | --- |
| Container image | `aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515` |
| [Score manifest](../2026-12-18-stage-backtest/score-hashes.json) | `1c6a6a477fc88af0be2b3e0724c3a7ccd8ee48a3d90310584a7ebb9c96fa9b71` |
| [Partition manifest](../2026-12-18-stage-backtest/partition-hashes.json) | `6c812cb8f97a135f6b89df9851b454a272ff0690b1e2fe8e2b92032f7712d659` |
| Original label-free test features | `d5aa31a220d96000d7d333f50f6ccb58e9a06ee674a897340715f2da8e93e4fa` |
| Public bill metadata | `939930e72fd6ed8ae23d94ae99a848e3d975c324eb5437bb9092d7f74dfcd9e6` |
| Script | `b76f4cf111fe1b01b33651909e04a4d3c6ab591a0e1e365bbffe04709415435e` |
| Policy sensitivity TSV | `6275922b250d835624065efe03ba9279201f18aabbd7e102b70d00ba68215f9e` |
