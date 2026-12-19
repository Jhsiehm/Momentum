# Can Momentum predict passage? Evidence audit, December 18, 2026

**There are zero paired passage forecasts to score in the retained study.** Passage accuracy, calibration, Brier skill, ranking quality and predictive gain remain unknown. Zero scored bills does not mean zero accuracy. A separate exposed historical **enactment** comparison shows a small and inconclusive improvement over a strong action-milestone reference. It does not answer the passage question.

This read-only audit started from `c52f312e750258799c4a048be3a51e5cf637161f`. It covers recorded studies and local research artifacts in this checkout. We found one retained passage source-pilot ledger and no application database or other saved probability files under `data/` at inspection. We performed no new model fitting, calibration, tuning, forecast issuance, new-cohort predictive test, holdout access, source acquisition, or promotion in this audit. The calculations below replay **already published** historical probabilities. The separate analysis of current and historical bill stages does not supply checkpoint forecasts or audited outcome labels for either study.

## First passage in the originating chamber

The [Passage90 v1 protocol](../../research/PASSAGE90_PROTOCOL_V1.md) asks whether a frozen structured model reduces mean squared probability error by at least 2% over a training-only stage, chamber and time-remaining reference. The target is first passage of that H.R. or S. bill by its chamber of origin in the 90 days **after** day 30. The bill must still be at risk at the checkpoint and the full horizon must precede Congress end. Repassage, another vehicle, second-chamber passage and enactment are different outcomes. The reference smooths stage/chamber rates toward a Beta(1,1) global rate and time cells toward the parent rate with weight five. There is no trained passage challenger or paired test. The protocol's primary contrast, uncertainty interval, log loss, class-specific scores, calibration bins and top-20 scores are all undefined.

We reran the [independent offline verifier](../../../scripts/verify_passage90_pilot_v1.py) on all [20 pilot cases and their source hashes](20261112-passage90-foundation.md#every-selected-case), in normal and optimized Python. The sampling frame contained 10,564 House and 5,649 Senate bills in Congress 118. The pilot took the first ten in each chamber after sorting by a fixed salted identity hash. No outcome substitutions, exclusions, retries or missing bodies. All 20 had full calendar windows. The narrow recognition rule uses Library of Congress source 9 and House code 8000 or Senate code 17000 with matching text. A missing code cannot establish a negative.

| Origin | Selected | Candidate inside window | Later passage, earlier coverage unverified | No recognized passage | Certified labels | Paired forecasts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| House | 10 | 0 | 1 | 9 | 0 | 0 |
| Senate | 10 | 1 | 1 | 8 | 0 | 0 |
| Total | 20 | 1 | 2 | 17 | 0 | 0 |

S.4367 reached the recorded Senate milestone on August 1, 2024, between its June 19 checkpoint and September 17 horizon. H.R.6229 and S.2861 first showed recognized passage after their respective horizons. The two later events do not certify that earlier histories are complete. None of the 20 rows has certified historical feature eligibility. No externally attested captures were present. The pilot tests evidence collection, so the one candidate out of 20 cannot measure predictive performance or establish a population rate.

Both replays verified seven frozen bindings, 45 receipt hashes and 22 preserved responses totaling 7,962,656 bytes. A separate read-only ledger query counted one registration, 22 starts and 22 completed sources, with no forecast entries. The [original independent review](../../research/reviews/20261112-passage90-plan-review.md) also reports rejection of tampered inputs, reordered cases and invented negatives. We did not repeat those mutations. No qualified independent human source or family certification occurred. These results establish local replay integrity, with no independent time witness.

The [older day-30 benchmark](../../SEQUENTIAL_BENCHMARK.md) asks about passage **by Congress end**. The [source audit](20261105-passage-evidence.md) covered 820 fixed candidates, including 700 exposed bills and the first 20 bill numbers per chamber in each Congress 110–112. Eighteen HTTP 404s left 802 completed audits. There were 64 corroborated positives, 584 day-30 publication proxies and 32 with both. The [follow-up](20261105-negative-passage-audit.md) reviewed 738 unresolved records with 64 positive controls and identified 12 narrow House-only pending-calendar negatives, ten with day-30 publication proxies. The other 726 remained unresolved. The 12 negative labels became available only at modern adjudication, so they cannot enter earlier training folds. Human-certified negatives remained zero. These legacy counts come from the receipts, whose original ignored source files are absent here. The [official benchmark remained unscored](20261105-sequential-passage-benchmark.md).

Review gates remain open for time-correct evidence, first-passage and complete negative coverage, family separation, frozen model artifacts, independent custody and timestamps. A new day-30 checkpoint in December 2026 cannot fit another 90 days before this Congress ends. The suggested Congress 120 cohort and November 15, 2027 analysis are conditional proposals in the [forecasting plan](../../research/FORECASTING_FIRST_PLAN_V1.md), with no launch or scheduled work implied.

## Separate historical check on enactment

We checked whether the published November 11 probability table reproduces the original comparison and how many eventual enactments a 20-bill shortlist would have contained per Congress. The shortlist analysis is **post hoc**, with no new registration, no threshold search and no confirmatory claim. It uses a fixed 20 to illustrate a review workload. All source rows and outcome labels were public within the repository before this audit. Neither current bill examples nor the latest stage cohorts entered these scores.

The [original question, per-bill predictions and evidence](20261111-action-context-resolution.md) concern enactment of the same bill strictly after day 180 and before Congress end. [Fit v1](../../research/ACTION_CONTEXT_DIAGNOSTIC_FIT_V1.md) and [the v2 amendment](../../research/ACTION_CONTEXT_DIAGNOSTIC_FIT_V2.md) used 2,000 hash-selected current GovInfo records per Congress 113–118, excluding 695 protected or previously scored identities before sampling. Of 12,000 source records, 1,905 failed feature eligibility (1,884 unreachable checkpoints, 20 pre-introduction actions, one unsupported container). Family selection reduced 10,095 rows to 8,205. Label or risk-set rules excluded a further 931, including 851 missing updates, seven unsupported signing cases and 73 corroborated but outside the risk window or ambiguous. The amendment recovered 151 positives from 231 audited contract cases. Earlier publication selection had excluded all 333 public-law-assertion records. The separate action-based design retained 292. Both [earlier](20261109-official-context-diagnostic.md) [halts](20261109-action-context-diagnostic.md) remain recorded.

The original development model trained on 5,221 bills in Congresses 113–116, with 105 positive labels. The baseline used action milestone and chamber. The context arm added active cosponsorship, number of referred committees, recency and three missingness indicators. Both used a single logistic fit with slope L2 of 0.05, training-only imputation and scaling, and no calibration. Other comparators were the Beta(1,1) training rate and an action-milestone rate with five prior observations. This replay changed none of the features, outcomes, selection or fitted coefficients.

The [replay script](../../../scripts/replay_enactment_receipt.py) checks the exact receipt hash, unique IDs, period counts, binary outcomes, all four probabilities and 4,106 printed squared errors. It recomputes all losses from the published 12-place probabilities. Brier is the mean of squared probability minus outcome differences. Log loss is mean negative binary log likelihood, clipping probabilities only for the logarithm at 10⁻¹⁵ and 1 − 10⁻¹⁵. Smaller values are better. Expected events sum each arm's probabilities. The aggregate gives each Congress equal weight.

| Congress | Enacted / evaluated | Arm | Brier | Log loss | Expected enactments |
| --- | ---: | --- | ---: | ---: | ---: |
| 117 | 25 / 944 | Training rate | 0.025820 | 0.123175 | 19.16 |
| 117 | 25 / 944 | Two-column baseline | 0.024605 | 0.109897 | 17.97 |
| 117 | 25 / 944 | Action-milestone reference | 0.023973 | 0.108128 | 16.51 |
| 117 | 25 / 944 | Context | 0.023638 | 0.099422 | 18.58 |
| 118 | 21 / 1,109 | Training rate | 0.018579 | 0.093916 | 22.51 |
| 118 | 21 / 1,109 | Two-column baseline | 0.017264 | 0.080102 | 21.70 |
| 118 | 21 / 1,109 | Action-milestone reference | 0.016961 | 0.077282 | 19.90 |
| 118 | 21 / 1,109 | Context | 0.016958 | 0.075244 | 19.91 |

| Arm | Equal-period Brier | Equal-period log loss | Relative Brier reduction from using context |
| --- | ---: | ---: | ---: |
| Training rate | 0.02219962 | 0.10854579 | 8.565% |
| Two-column baseline | 0.02093470 | 0.09499942 | 3.040% |
| Action-milestone reference | 0.02046725 | 0.09270487 | 0.825% |
| Context | 0.02029832 | 0.08733305 | — |

Relative reduction is one minus the ratio of context Brier to comparator Brier. Against the action-milestone reference this was 1.398% in 117 and only 0.0163% in 118. The original 10,000-draw paired global-family bootstrap (seed 20261108, all draws valid) put the descriptive 95% interval for context minus milestone Brier at −0.000691 to +0.000382. Zero is inside. Original intervals were −0.001073 to −0.000240 against the two-column baseline and −0.003040 to −0.000927 against the training rate. We did not rerun the bootstrap. The [original review](../../research/reviews/20261111-action-label-amendment-review.md) documents the validation scope. The original [evidence receipt](20261111-action-context-resolution.md#uncertainty-validation-and-limits) records full numerical replay and warning resolution.

Across both Congresses, context forecast 38.50 expected enactments versus 46 observed. The strongest context estimate was 35.05%. A 50% cutoff would classify all 2,053 bills as negatives, matching 2,007 proxies (97.76%) while missing all 46 enactments. This illustrates why raw classification accuracy can be misleading here. The [class-specific losses and reliability bins](20261111-action-context-resolution.md#reliability-bins) show that context improved positive-class loss over the simple baseline but worsened negative-class loss in both periods. Positive-class Brier for context was 0.86322 and 0.86278, worse than the action-milestone reference's 0.86208 and 0.83682.

### Retrospective review workload

We sorted each arm by descending printed probability and then ascending canonical bill ID. Precision divides hits by 20. Recall divides hits by all enactments in that period. Lift divides precision by the observed period event rate. The last column holds the **possible** hit counts when only the order among ties at the cutoff changes. It is not a confidence interval. Every training-rate probability is identical within a period, so its ordering carries no information.

| Congress | Arm | Hits / 20 | Precision | Recall | Lift | Tied at cutoff / slots | Possible hits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 117 | Training rate | 0 | 0% | 0% | 0.00× | 944 / 20 | 0–20 |
| 117 | Two-column baseline | 4 | 20% | 16% | 7.55× | 22 / 11 | 4–8 |
| 117 | Action-milestone reference | 2 | 10% | 8% | 3.78× | 31 / 20 | 0–8 |
| 117 | Context | 7 | 35% | 28% | 13.22× | 1 / 1 | 7 |
| 118 | Training rate | 0 | 0% | 0% | 0.00× | 1,109 / 20 | 0–20 |
| 118 | Two-column baseline | 7 | 35% | 33.33% | 18.48× | 23 / 11 | 5–8 |
| 118 | Action-milestone reference | 3 | 15% | 14.29% | 7.92× | 31 / 20 | 0–7 |
| 118 | Context | 6 | 30% | 28.57% | 15.84× | 1 / 1 | 6 |

The two context shortlists together found **13 of 46 enactments** and included 27 negative proxies. Precision was 13/40 (32.5%), recall 13/46 (28.3%). The simple baseline found one more enactment than context under the specified sort in 118. In both periods the best attainable action-milestone tie order could exceed the context hit count. The resulting comparison is sensitive to arbitrary identifier order. The rank check does not demonstrate an operational or predictive advantage.

### Every context selection and missed enactment

Here 1 means observed own-bill enactment and 0 is an uncertified negative proxy. The [original table](20261111-action-context-resolution.md#every-evaluation-case) contains each of the 2,053 cases, four probabilities and two squared errors. The [full replay output](../../../data/stage-study/performance.json) also lists the 160 selections across models and periods, counting overlaps. No fresh legal judgment or manual bill review was performed.

| Rank | 117 bill | Probability | Outcome | 118 bill | Probability | Outcome |
| ---: | --- | ---: | ---: | --- | ---: | ---: |
| 1 | hr6015-117 | 24.72% | 0 | s3706-118 | 35.05% | 1 |
| 2 | s89-117 | 22.37% | 0 | hr288-118 | 17.31% | 0 |
| 3 | hr256-117 | 21.40% | 0 | hr423-118 | 16.87% | 1 |
| 4 | hr7903-117 | 19.98% | 1 | hr7909-118 | 16.78% | 0 |
| 5 | hr8226-117 | 19.48% | 1 | hr1176-118 | 16.68% | 0 |
| 6 | s2771-117 | 18.01% | 1 | s460-118 | 16.47% | 0 |
| 7 | hr6201-117 | 17.82% | 0 | hr6245-118 | 16.13% | 0 |
| 8 | s3510-117 | 17.39% | 1 | s3938-118 | 15.52% | 1 |
| 9 | hr4996-117 | 17.04% | 0 | hr8292-118 | 15.42% | 0 |
| 10 | s812-117 | 16.73% | 1 | s3419-118 | 14.80% | 1 |
| 11 | hr3755-117 | 16.72% | 0 | hr8084-118 | 14.36% | 0 |
| 12 | hr4026-117 | 16.47% | 0 | hr6960-118 | 13.89% | 1 |
| 13 | hr3616-117 | 16.19% | 0 | s4235-118 | 13.46% | 0 |
| 14 | hr7180-117 | 15.10% | 0 | hr835-118 | 13.08% | 0 |
| 15 | hr2062-117 | 15.02% | 0 | hr676-118 | 12.39% | 0 |
| 16 | hr7132-117 | 15.01% | 1 | hr5283-118 | 12.30% | 0 |
| 17 | hr7735-117 | 13.27% | 1 | s1387-118 | 12.20% | 0 |
| 18 | hr4089-117 | 12.71% | 0 | hr6276-118 | 10.86% | 0 |
| 19 | hr446-117 | 11.61% | 0 | s3687-118 | 10.54% | 0 |
| 20 | hr2931-117 | 11.54% | 0 | s1608-118 | 10.40% | 1 |

The 18 missed in 117 were s3826-117, s3655-117, s3470-117, hr3359-117, hr5809-117, hr735-117, hr8026-117, s2687-117, s2490-117, hr91-117, hr263-117, hr1193-117, hr6427-117, hr4693-117, hr5943-117, hr3539-117, hr3508-117 and hr441-117.

The 15 missed in 118 were s1858-118, hr3797-118, s474-118, hr4467-118, s670-118, hr6324-118, hr8413-118, hr3947-118, hr6188-118, hr1505-118, hr3608-118, hr4581-118, s1351-118, hr5799-118 and hr5536-118.

This exposed diagnostic has only 46 events across two periods. Whole-history source filtering, modern records, incomplete families, label exclusions, proxy negatives and adaptive design decisions limit inference. Feature event dates do not establish what was actually available at issue time. This audit did not independently verify historical inputs, refit coefficients, check the omitted source XML, or obtain a new external or human review. It measures reproduction of the public table and a descriptive shortlist, with no implication that a live model can forecast enactment or passage.

## Reproduction and integrity

From the repository root, run the following read-only checks. The passage verifier requires the original ignored pilot folder. The enactment replay and its three tests need only tracked files and standard Python. JSON goes to standard output so reruns do not overwrite the local record.

```sh
pilot=data/research-runs/passage90-source-pilot-v1-20261112
python3 -m scripts.verify_passage90_pilot_v1 "$pilot"
python3 -O -m scripts.verify_passage90_pilot_v1 "$pilot"
python3 -m unittest tests.test_passage90 tests.test_forecast_ledger tests.test_passage90_source_pilot tests.test_sequential -q
python3 -O -m unittest tests.test_passage90 tests.test_forecast_ledger tests.test_passage90_source_pilot tests.test_sequential -q
python3 -m unittest tests.test_replay_enactment_receipt -q
python3 -O -m unittest tests.test_replay_enactment_receipt -q
python3 -m scripts.replay_enactment_receipt
python3 -O -m scripts.replay_enactment_receipt | shasum -a 256
```

Both interpreter modes passed the 77 focused passage/ledger/sequential tests and the three [new replay checks](../../../tests/test_replay_enactment_receipt.py). The latter compare all eight period-by-model rows with printed Brier and log losses within 10⁻¹² and expected counts within 10⁻⁹, reject an altered receipt and exercise ties and zero-event recall. Normal and optimized JSON were byte-identical. An additional regex extraction confirmed all 40 context selections in order. These checks assess the audit mechanics. We made no new claims about runtime, cost or independent predictive validation.

| Artifact | SHA-256 |
| --- | --- |
| [Passage90 protocol](../../research/PASSAGE90_PROTOCOL_V1.md) | `4caeb76b109a36a099bfaa9ccd6da2d1a3bb24a474813665269aa98216fdb59b` |
| [Pilot registration](../../../data/research-runs/passage90-source-pilot-v1-20261112/registration.json) | `63bcaa56f46899bf97e75661a9c3528eaece58844c64e7c4a5de7e26dd8dffd2` |
| [Frozen sample](../../../data/research-runs/passage90-source-pilot-v1-20261112/sample.json) | `fd3df19b3e4cf062be9ad845abd99fdef0c651bf8b57d71d6324c0a1ba10f5bf` |
| [Pilot result](../../../data/research-runs/passage90-source-pilot-v1-20261112/result.json) | `a702124589deeacdbdfdaa87238a36ed7bd388319d84947a7260802da3ea190e` |
| Pilot ledger head | `176224e3103ed3dbf19b98d139ead437fbaeb617e197167f58f6d229b76b3e0a` |
| [Original independent replay](../../../data/research-runs/passage90-source-pilot-v1-20261112/independent-verification.json) | `0d7ef33bbb891c4f443e322ccfc88a476d1bb741b8f6c043d8e54a736593f7bb` |
| [Enactment protocol amendment](../../research/ACTION_CONTEXT_DIAGNOSTIC_FIT_V2.md) | `b3c41dc1ad20592bb31a817b30d022b7325485d66e1842d657e9b0d6af9e5335` |
| [Published enactment table](20261111-action-context-resolution.md) | `b0052c652567d9cdefe88b56d87bc4feb2d643e3a7fefa8e4f534e3a55fff0ad` |
| [Replay script](../../../scripts/replay_enactment_receipt.py) | `640b0cdf4ff418c13f11a3a1351074dfa6507f8027837c16a9644c180bbdcc57` |
| [Replay output](../../../data/stage-study/performance.json) | `020a3c6eadb26356924da7a20b96f7ebc3df46a77d2732fd4fac480c2a10dca6` |

The [original enactment artifact manifest](20261111-action-context-resolution.md#exact-artifacts-code-and-reproduction) records registration `a64e3698372467c6bc540a83ccb9fc76061c5c18f77a2a0b4afa191171953ed1`, result `cc88b8c446f07901fd6988859c37f338e4cffacda168e0012f34be90a626ca22`, full-precision probabilities `97e7156f89f8541b17dcfbc39db14f7d4f576522a78f109c150d9b6ff5e564f3` and review records. These original November 11 runtime files were absent here. We verified the tracked Markdown receipt instead. Local links under `data/` require retained ignored files and do not distribute runtime evidence.
