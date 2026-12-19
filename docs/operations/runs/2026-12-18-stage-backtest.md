# Predicting 90-day legislative advancement in Docker

**December 18, 2026 · Stage proxy v1.** The full model cleared the exploratory benchmark on **five of nine targets**, including the first two steps after introduction. It lost to the smoothed reference on all four later stages. The most informative negative result is passage in the second chamber, where error increased in both test Congresses and the paired difference interval excluded zero. This was a real retrospective fit on separate bill families. Historical case outcomes already influenced the design. No prospective result, certified negative label, independent historical validation or live-model change follows.

[Full tables and reviewed errors](2026-12-18-stage-backtest/comparisons.md) · [All scores and calibration bins](2026-12-18-stage-backtest/summary.json) · [Bill inventory and all exclusions](2026-12-18-stage-backtest/inventory.tsv) · [Checksums](2026-12-18-stage-backtest/SHA256SUMS)

## Question, registration and chronology

Can structured information available by the recorded checkpoint improve estimates of a qualifying action in the next 90 days, relative to stage, chamber and time remaining? Which groups of inputs reduce error when retained, holding the rest fixed? We specified the [development protocol](../../research/STAGE_PROXY_BACKTEST_V1.md) after the [prior study](2026-12-18-stage-trends.md). The [previous audit](2026-12-18-passage-performance-audit.md) had zero pairs eligible for certified passage scoring. Its different day-180 enactment results cannot serve as this experiment’s before-score.

- [Source start](2026-12-18-stage-backtest/source-start.json), [training manifest](2026-12-18-stage-backtest/train-source.json), [later-period manifest](2026-12-18-stage-backtest/test-source.json) and [registration](2026-12-18-stage-backtest/registration.json) bind inputs and code. The registration identifies the parent checkout 9f53757. Commit [829302a](https://github.com/Jhsiehm/Momentum/commit/829302ab4343ab9aa1fa98a668047d0b84e9600d) recorded the new files and registration before any real fit. SHA-256 of the registration is `bb3a193da597aad0571cc4e786d1cad97c884074a82b5378cfe0faf8f604f75f`.
- [Fit start](2026-12-18-stage-backtest/fit-start.json) was at 23:45:50 Eastern on December 18. The [forecast lock](2026-12-18-stage-backtest/forecast-lock.json) was written at 23:46:04, before the scoring container started at 23:46:05. Lock SHA-256 is `2b89b6981212f2ac5b5751dacbd9b6614d300c326ecf700b1b3a351b92d44ce4`. The local UTC clock was already on December 19. No external time witness was used.
- The non-root Docker fit could read the fixed model source, selected training rows with labels, and unlabeled later features. The scoring container read the locked fit directory and separate labels. Both used no network, a read-only root and explicit read-only inputs. [Partition checksums](2026-12-18-stage-backtest/partition-hashes.json), [fit checksums](2026-12-18-stage-backtest/fit-hashes.json), [score checksums](2026-12-18-stage-backtest/score-hashes.json) and [fitted transforms and coefficients](2026-12-18-stage-backtest/models/) cover all nine targets. Summary SHA-256 is `592bee5f28391826b7e92d33bb6588671edd1dbf6cd7d0aee52122fc4d3083a6`. Runtime logs, matrices and raw sources remain local.

## Selection and exposure

The December GovInfo BILLSTATUS archive covered 56,626 H.R. and S. records, 11,199 in the 115th Congress, 14,148 in the 116th, 15,066 in the 117th and 16,213 in the 118th. The dated projections also use the 114th for prior history. The [source procedure](../../../scripts/stage_backtest_data.py) retains one disposition for every record and target. Of 509,634 possible observations, 314,057 lacked a checkpoint, 180 were reserved-number entries, 144 had already advanced, 4,187 advanced that day, 8,411 had short follow-up, 5,840 had incomplete day-30 follow-up, 621 passed before day 30 and 28 had ambiguous day-30 boundaries. We retained 176,166 eligible observations. The end-of-day rule excludes most same-day floor passages and makes later-stage populations highly selective.

Transitive components connected normalized introduced titles, qualifying short titles and explicit identical, companion or reintroduction links. The [prior ID list](2026-12-18-stage-backtest/prior-ids.txt) covers 3,155 distinct IDs mentioned in the November 2026 public receipts and 2,990 inventory families. We could not certify absence from all earlier projects or recover all hidden relationships. Across the inventory there were 29,546 components, including 18,942 with a later record. The family screen uses future inventory to exclude overlaps and thus changes the training population.

- [Selection counts](2026-12-18-stage-backtest/selection-counts.json) show 30,572 earlier observations removed for later family overlap, 20,830 observations removed across both sides for prior public exposure and 13,106 redundant earlier representatives removed. One training case per eligible target and family was chosen by minimum fixed hash. Test families may have several bills.
- Training used 35,279 observations on 10,768 distinct bills from Congresses 115 and 116. Evaluation used 76,379 observations on 23,312 distinct bills, including 11,118 from the 117th and 12,194 from the 118th. No bill or constructed family crossed from fitting to evaluation. No update followed the 117th. Previous-Congress history advances with the calendar, so 118 features can include 117 history.
- Reconstructed dates are evidence proxies. A zero means no qualifying recorded event in the specified window. It does not establish that a bill died, that its provisions failed elsewhere or that every source was complete at the cutoff. This historical exercise cannot be used to certify the separate [Passage90 protocol](../../research/PASSAGE90_PROTOCOL_V1.md).

## Prediction rules and assessment

The first six targets follow the requested stages, allowing skips at the first two steps. The final three ask specifically about originating-chamber passage. Day 30 excludes passage on days 30 and 120, an earlier passage or incomplete follow-up. Other windows count days 1–90 inclusive, before the next Congress. Resolution is optional. The same enrolled bill can become law without a recorded resolution stage.

For each target, the primary reference starts from the Beta(1,1)-smoothed training rate, shrinks the chamber cell toward that rate with weight five, and shrinks the time-left cell toward the chamber with weight five. The cutoff is more than 365 days. Day 30 also conditions the parent on reporting. We retained the global rate and a fitted core comparator. The full model adds calendar and pace, sponsor party, control and alignment in both chambers, sponsor chair status on an initial receiving panel, initial referrals, prior sponsorship, prior voting, active and opposite-party cosponsorship and procedural activity. Prior history uses the immediately preceding Congress. The voting measure is agreement with a same-party peer majority on direct recorded passage votes, excluding self and ties. It does not model each legislator’s future vote. Exact seat margins, current bill’s final vote, raw IDs and retrospective topic tags were excluded. Current policy area entered only a separate sensitivity fit.

The [engine](../../../engine/stage_backtest.py) learned training-only one-hot columns and standardized using population deviations floored at 0.1. The fixed objective was mean binary log loss plus 0.005/2 times squared slope norm, unpenalized intercept. Damped Newton used zero start, 80 iterations maximum and 1e−7 maximum absolute gradient tolerance. All 108 real fits completed on the first registered run, 12 per target including core, full, full plus policy and nine leave-one-group-out refits. No hyperparameter search, post-result adjustment, recalibration or additional model fit occurred.

Brier is mean squared probability error. Binary log loss clips only the log argument at 1e−15. For each, average the two Congress losses equally. Gain is 1 − full Brier / reference Brier. The screen requires at least 2% relative gain, a negative upper 95% bound for full minus 0.98 times reference, lower Brier and no worse log loss in **each** Congress, both outcomes in each period and at least 9,000 valid draws. There were 10,000 valid paired family resamples per target, using seed 20261218 and linear percentiles. Intervals are pointwise. They hold fitted models fixed and cannot capture training uncertainty, future political shifts or multiple testing.

| Checkpoint → recorded outcome · all cases | Events / N | Reference → full Brier | Relative gain | Pooled accuracy at 50%, reference → full | Top hits, reference → full |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Introduction → substantive work, floor or passage](2026-12-18-stage-backtest/intro_next.tsv) | 2,215 / 23,193 | .087707 → .076303 | +13.00% | 90.45% → 90.67% | 2 → 35 / 40 |
| [Committee work → floor or passage](2026-12-18-stage-backtest/committee_next.tsv) | 498 / 3,125 | .162808 → .146043 | +10.30% | 84.06% → 77.89% | 8 → 15 / 40 |
| [Floor → originating passage](2026-12-18-stage-backtest/floor.tsv) | 331 / 352 | .058784 → .064628 | −9.94% | 94.03% → 94.32% | 40 → 40 / 40 |
| [One chamber → other chamber](2026-12-18-stage-backtest/first.tsv) | 152 / 1,248 | .109033 → .119590 | −9.68% | 87.82% → 83.17% | 6 → 10 / 40 |
| [Both chambers → law](2026-12-18-stage-backtest/second.tsv) | 233 / 245 | .059341 → .065981 | −11.19% | 95.10% → 94.69% | 36 → 37 / 40 |
| [Resolving differences → law](2026-12-18-stage-backtest/resolve.tsv) | 31 / 35 | .126774 → .131819 | −3.98% | 88.57% → 88.57% | 28 → 27 / 31 |
| [Introduction → originating passage](2026-12-18-stage-backtest/intro.tsv) | 449 / 23,275 | .019740 → .018906 | +4.23% | 98.07% → 98.06% | 3 → 12 / 40 |
| [Committee work → originating passage](2026-12-18-stage-backtest/committee.tsv) | 489 / 3,125 | .161716 → .144409 | +10.70% | 84.35% → 78.08% | 7 → 16 / 40 |
| [Day 30 → originating passage](2026-12-18-stage-backtest/day30.tsv) | 360 / 21,781 | .017041 → .015416 | +9.54% | 98.22% → 98.11% | 10 → 19 / 40 |

Each target links every prediction, family, checkpoint, outcome, squared loss and threshold classification. Top hits combine separate top 20 lists per Congress, using all 11 when fewer were available. Large tied reference cells were broken by canonical ID, making the ranking contrast sensitive to the tie rule. The model’s first-action list found 35 events in 40 entries, only 1.58% of all 2,215 events. Pooled accuracy is the percentage of correct classifications across all test cases for that target. The [appendix](2026-12-18-stage-backtest/comparisons.md) includes both Congresses, class-specific losses, expected events, intervals, confusion counts and all 81 group comparisons.

## What helped, what failed

Positive omission differences mean the full model had lower Brier error than the version without that group. The following signals improved both periods and had a positive pointwise lower bound.

- At introduction, initial committee referrals contributed +0.004855 for first movement, sponsor chair status +0.002459, coalition +0.001087 and procedural activity +0.000060. Sponsor party, party control and prior voting hurt that target in both periods. Chair status hurt both committee targets. A feature can be useful at one checkpoint and counterproductive at another.
- After committee work, coalition and prior sponsorship contributed +0.003694 and +0.002212 for floor or passage, +0.003828 and +0.002504 for passage alone. At introduction, sponsor history helped direct passage by +0.000344 and activity by +0.000050. On day 30, activity, control and sponsor history helped by +0.000745, +0.000364 and +0.000136 respectively.
- Procedural activity helped at the floor, coalition helped second passage, and timing and coalition helped after both chambers. The **full** models still lost on all three. No clear improvement survived both checks for resolution. The floor, both-chambers and resolution targets had fewer than ten examples of one outcome in at least one test period. Resolution training had only three non-events.
- Sponsor voting and party alone showed no stable positive increment under this criterion. The two training Congresses both had Republican Senate majorities. Only 270 of 23,312 test bills shared an observed training control configuration, compared with 10,848 introduced under Democratic control of both chambers and 12,194 under Republican House and Democratic Senate control. Unknown indicator levels contribute zero before centering. These data cannot isolate the causal impact of changing a seat or member.
- The policy sensitivity harmed committee-to-floor or passage by 0.005324, committee-to-passage by 0.005071 and second passage by 0.004181. The other six intervals crossed zero. Differences in raw category frequencies can coexist with little extra information after controlling for referrals, coalitions and other features. Current tags can also reflect hindsight.

The 50% threshold generated 3,417 misses and 1,232 false alarms across overlapping targets. The model predicted 724.2 expected originating passages at introduction against 449 observed, and correctly flagged only seven. At the committee-to-floor checkpoint it expected 845.5 against 498 observed. For second passage it expected 255.9 against 152. Resolution probabilities called all 35 positive. The [17 diagnostic error cases](2026-12-18-stage-backtest/comparisons.md#largest-errors-at-a-50-decision-threshold) cover the highest squared error in each available direction and target across 14 bills. H.R. 3746 in the 118th passed the other chamber the next day despite a 1.02% estimate. H.R. 1734 was assigned 99.98% for law by September 20, 2023 and became law on December 19 instead. These were post-score checks against the same projection with no manual adjudication or tuning.
## Verification and reproduction

The [source census](2026-12-18-stage-backtest/source-review.md) rechecked 56,626 XML bills, 509,634 disposition windows, 176,166 eligible outcomes and 2,994,822 comparisons of 17 dated features with zero mismatches. The source author wrote a second implementation. Committee, floor and resolution still rely on the original text-rule projection. This review did not re-adjudicate those milestones, sponsor roles or members’ histories.

The [separate computational reviewer](../../../scripts/review_stage_backtest.py) [reconciled](2026-12-18-stage-backtest/review.json) the full split, features, transforms, convergence, 1,069,306 probabilities, 252 period and 126 pooled metric sets and 81 omissions. A [second algorithm](../../../scripts/check_stage_intervals.py) [reproduced all 216 interval endpoints](2026-12-18-stage-backtest/interval-review.json) across 90,000 valid draws to a maximum absolute difference of 2.73 × 10⁻¹⁶ or less. It used the same seed, proxy families and labels. Locked-input and public-table replays matched. These are computational checks, with no second model fit or independent confirmation of the historical ground truth.

The [read-only application route](../../../engine/server.py) and [Momentum view](../../../web/stage-backtest.js) display the saved report under **More tools → Stage backtest**. A temporary loopback fixture in headless Chromium at 1280 × 780 and 390 × 844 checked all nine targets, 36 period-method rows, 108 pooled display values, three sparse warnings, selection, keyboard return, download and error states. It stubbed unrelated settings, chat and monitoring calls. No live database integration or formal accessibility audit was performed. The repository suite ran 1,037 tests successfully with one existing skip for missing retained bill-context pilot evidence. All 31 focused tests passed in Docker under ordinary and optimized Python. Synthetic test fits are separate from the 108 real fits.

Run from the repository root. [Dockerfile](../../../Dockerfile.stage-backtest) pins the Python 3.12.16 base by digest and NumPy 2.2.6 by wheel hash. The observed ARM64 image ID was `sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515`. The original build context contained both accepted architecture wheels. Image IDs and local timestamps may differ on rebuild. The actual study and checks used one BLAS thread.

```sh
set -e
base=data/backtest-20261218
pub=docs/operations/runs/2026-12-18-stage-backtest
shasum -a 256 -c "$pub/SHA256SUMS"
mkdir -p "$base/wheels"
for arch in arm64 amd64; do
  docker run --platform "linux/$arch" --rm -v "$PWD/$base/wheels:/w" python:3.12.16-slim \
    python -m pip download numpy==2.2.6 --only-binary=:all: --no-deps -d /w
done
docker build --network=none --platform linux/arm64 -t momentum-stage:v1 \
  -f Dockerfile.stage-backtest "$base/wheels"
docker run --rm --network none --read-only -v "$PWD/scripts:/study/scripts:ro" \
  -v "$PWD/$pub:/study/public:ro" momentum-stage:v1 -O scripts/check_stage_intervals.py public --public
```

That interval check needs only the public files and image. For exact extraction, the [earlier source study](2026-12-18-stage-trends.md) documents the December archive and derived projections. The source builder requires the exact checksummed GovInfo ZIPs, projection3 index and JSONL files, prior member-period data and dated public tables listed in the two source manifests. These inputs remain in ignored storage. A later download can differ and should fail the pins. Reproduce into a fresh path, never overwrite a sealed run. The original used `data/backtest-20261218/run1`.

```sh
fresh="$base/fresh"
for phase in sources partition seal fit score review; do
  python3 scripts/stage_backtest_docker.py "$phase" --run "$fresh"
done
python3 scripts/publish_stage_backtest.py "$fresh" "$base/fresh-public"
python3 scripts/stage_backtest_tables.py "$base/fresh-public" > "$base/fresh-tables.md"
# Census of the original sealed run, requiring the original retained files
python3 scripts/review_stage_backtest_source.py
.venv/bin/python -m unittest discover -s tests -q
for flag in '' '-O'; do
  docker run --rm --network none --read-only --tmpfs /tmp:rw,noexec,size=128m \
    -v "$PWD/engine:/study/engine:ro" -v "$PWD/tests:/study/tests:ro" \
    -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/web:/study/web:ro" \
    -v "$PWD/docs:/study/docs:ro" momentum-stage:v1 $flag -m unittest \
    tests.test_stage_backtest tests.test_stage_backtest_data tests.test_review_stage_backtest tests.test_stage_backtest_http -q
done
```

The [orchestrator](../../../scripts/stage_backtest_docker.py), [reviewed export](../../../scripts/publish_stage_backtest.py) and [table renderer](../../../scripts/stage_backtest_tables.py) keep operations separate. The [original projection checks](../../../scripts/review_stage_backtest_source.py) deliberately bind to the original registration. Rebuilds against modified inputs, changed plans or future code are separate studies.
