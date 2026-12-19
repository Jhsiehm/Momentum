# Which political conditions occur in training?

**The earlier histories cover more combinations of chamber control, but every 117th–119th House gap remains below both static training ranges.** Adding the 117th and 118th to rolling training brings most 119th gaps into range. A three-seat gap still falls below every 90-day training minimum. The rolling fit can learn from tied Senates, but no 119th evaluation checkpoint tests that condition.

This is a pre-fit check of predictors under the [expanded protocol](../../../research/EXPANDED_AGENDA_20261219.md). The [full table](support.tsv) contains all 198 target, training span and evaluation group combinations. The audit checked 345,462 unique bill and target records against the [daily calendar](control.md). It discarded the outcome suffix before JSON decoding, used no outcomes and made no predictions. No accuracy, causal effect or independent replication follows from this check.

## What changes with the training span?

The first letter denotes House control and the second Senate control. Gaps are absolute differences between the Democratic and Republican caucus counts. The table gives the envelope across targets. Some individual targets have narrower ranges.

| Phase and training Congresses | Control patterns | Changes | House gap | Senate gap | Evaluation |
|---|---|---:|---:|---:|---|
| Early 112–113 | RD | 0 | 31–52 | 5–10 | 114 had RR and gaps of 56–61 in the House. All House gaps are clipped. |
| Early 108–113 | DD, RD, RR | 2 | 21–81 | 1–20 | All 114 margins fall within their respective ranges. |
| Static 115–116 | DR, RR | 1 | 34–48 | 1–6 | No DD or RD examples. Every 117–119 House gap is clipped. |
| Static 108–116 | All four | 4 | 21–81 | 1–20 | Every 117–119 House gap is still clipped. Observed gaps span 3–13. |
| Rolling 108–118 | All four | 6 | 4–81 | 0–20 | The House minimum is 5 for the 14-day targets and 4 for the others. All 119 checkpoints have RR control. |

Changes count transitions between successive observed checkpoint dates for a given training target. Calendar events between checkpoints may go unseen. Gaps, organizing party and sponsor alignment are different variables. Independent sponsors receive zero signed edge under the recorded-party rule, even when their caucus contributes to a chamber count.

For the 90-day introduction-to-next target, the early comparison expands training from 9,047 to 29,355. It reduces House clipping from 7,699 of 7,699 to zero for the 114th. In the 117th, 10,766 of 11,034 checkpoints had a 50–50 Senate and DD control. Both static histories have **zero** tied training examples. The tie flag is constant and drops out, while the Senate gap is clipped to the observed minimum. The longer static history covers DD and the RD arrangement seen at all 12,103 corresponding 118th checkpoints.

## Why exclude the second tie flag?

The [ledger](control/days.tsv) distinguishes a tied chamber from a full 50–50 chamber. Neither the four 49–49 days at the start of the 108th nor any other partial tie contributes an eligible checkpoint. The two indicators coincide in every training and evaluation sample. Keeping both would weaken the effective ridge penalty for that one signal. The pre-fit decision keeps both in descriptive evidence and excludes `senate_full_tie` from the model before dropping constants. Nine margin fields remain eligible. All nine vary in each rolling training set. These data cannot distinguish a full tie from a partial one at a bill checkpoint.

## Rolling model and 119th bills without a prior score

Training ties count bill checkpoints, often on the same day. They represent one tied period in the 117th. The final column removes every family linked to a prior evaluation or listed exclusion. The strict subset overlaps the first-time group. Empty groups have no implied rate.

| Target | Training | Tied Senate in training | First-time | House gap clipped | Strict |
|---|---:|---:|---:|---:|---:|
| Introduction to next | 53,587 | 5,153 | 5,861 | 1,265 (21.6%) | 34 |
| Committee to next | 10,301 | 924 | 329 | 19 (5.8%) | 0 |
| Floor to first passage | 1,075 | 187 | 2 | 2 (100%) | 0 |
| First to second passage | 6,312 | 541 | 0 | — | 0 |
| Second passage to enactment | 2,391 | 162 | 0 | — | 0 |
| Resolving differences to enactment | 411 | 22 | 0 | — | 0 |
| Introduction to first passage | 53,769 | 5,158 | 5,874 | 1,265 (21.5%) | 34 |
| Committee to first passage | 10,306 | 924 | 329 | 19 (5.8%) | 0 |
| Day 30 to first passage | 51,240 | 5,051 | 5,828 | 889 (15.3%) | 33 |
| Introduction to next, 14 days | 48,157 | 864 | 255 | 0 (0%) | 3 |
| Committee to next, 14 days | 9,198 | 121 | 0 | — | 0 |

For introduction to next over 90 days, 564 of 7,231 repeat IDs and 1,829 of 13,092 total IDs require House clipping. The strict subset has 5 of 34. Relative to the static analysis, rolling also changes recency and family composition. The counts do not separate these influences.

## Table definitions and reproduction

Each target has two early comparisons, two static spans with six held groups each, and one rolling span with four groups. The rolling candidate and limited-calendar arms share the same political inputs. Counts are bill checkpoints within a row. Do not sum across stages, training spans or overlapping cohorts. `*_outside_n` uses the raw ranges of all ten candidates. `*_clipped_n` counts held values beyond the range of a varying, eligible field. `*_dropped_shift_n` counts held values that differ from a constant training field. Neither latter count includes the excluded duplicate. The `any_*` counts use unions across fields. `unseen_control_n` counts held rows whose chamber-control pair never occurs in training. Rates divide by `held_n` and use NA when it is zero. These are marginal checks. A value inside a range need not have been observed jointly with the other predictors.

Run the [audit](../../../../scripts/expanded_support.py) against the retained runtime data from the repository root with a new output path. The [tests](../../../../tests/test_expanded_support.py) cover clipping, constant shifts, chamber alignment, family partitions and outcome removal. Regular and optimized Python 3.12.16 runs in the offline study image produced byte-identical output. The combined support, control and independent review suites passed 17 tests in each mode.

```sh
python3 -B scripts/expanded_support.py --output data/expanded-20261219/support-replay.tsv
cmp data/expanded-20261219/support-replay.tsv docs/operations/runs/2026-12-19-expanded-agenda/support.tsv
python3 -B -m unittest tests.test_expanded_support tests.test_expanded_control tests.test_review_expanded_agenda
```

| Input or output | SHA-256 |
|---|---|
| Study image | `aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515` |
| Fixed manifest, with hashes of all 11 input files | `602a7c651b6a3bf28a2990f8abba2fdb25d829f1508a1006bb6ad88c6ee327cd` |
| Family ledger | `81b1db15b4918ceea8cc2b7188d54defb208258718f63745ec54ab464791c6ce` |
| Chamber calendar | `a30346cff579d807ff7bb58e6a11b7451a534837cca20f45ad632e020ec00800` |
| Support audit | `b5f8cb406be3a938617e65f422776e850ee9bea47849e68fc1d1b56b2aa7812e` |
| Support tests | `4a1ffc60fe3cf758e36d9575e9715b72b706fe61a7e3cbb064257ab503831161` |
| Final support table | `1e78b3283bfe4e4c1b5105df53dee0a2575d183f070c4fda1e4449820cb61dcd` |

The first descriptive pass, retained under local `diagnostics/support.tsv` with SHA-256 `b054fc15fa3217b2b7691b3f6d28680aa3f92349cb650acdf01f71ea2419b521`, counted both flags among the candidates. The final table distinguishes eligibility after the pre-fit duplicate check. No source record, prior model or outcome changed.
