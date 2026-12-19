# Reproduce the committee recall comparison

Use the repository root. The [original run](../2026-12-19-committee-recall.md) used Docker image `sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515` with Python 3.12.16 and NumPy 2.2.6, network disabled, read-only root, dropped capabilities and no new privileges. See the [Dockerfile](../../../../Dockerfile.stage-backtest). A rebuilt image with different bytes is a different environment. Do not relabel or substitute it silently.

## Recheck the existing evidence without fitting

```sh
set -e
shasum -a 256 -c docs/operations/runs/2026-12-19-committee-recall/SHA256SUMS
python3 -B -m scripts.report_committee_recall | cmp - docs/operations/runs/2026-12-19-committee-recall/results.md
```

Run the [independent Docker command](review.md#reproduction) with a fresh ignored output path. That command uses the committed historical tables and calendars. It re-creates training counts, exposure, masks, outcomes, scores, queues, uncertainty and case selection with no new fit. See the [review result](review.json), [24 selections](errors.tsv), [manual review](trace.md) and [evidence digests](trace-sources.tsv). Raw-source checks additionally require the preserved prior downloads. Nothing is inferred from the mere presence of links.

## Original producer sequence

These were the phases of the one registered candidate fit. The study is closed. Do not repeat a real fit in the original ledger. Reproduction of the reported results uses the independent path above.

1. Using the [registered implementation](https://github.com/Jhsiehm/Momentum/commit/f22a34ddecd4376fb6a5259a04976c4eb7dcf807) on its parent, verified the [weekly v2 archive](../2026-12-19-expanded-agenda/weekly-registration.json) and separated its training counts, label-free runs and held outcome offsets. The historical archive itself was previously exposed. The preparation step checks outcomes, ordering and identities. These checks do not make the exercise blind to earlier research.
2. Published the [registration](registration.json) after preparation and before fit. Checked staged code hashes and equality with the GitHub branch. The guard binds the code, input bytes and derived inputs to that registration. It fails on changed hashes and refuses to reuse existing phase outputs.
3. The training container received the aggregate training table and code. The prediction container received the frozen model and label-free inputs. Neither received the held offsets. The [forecast lock](forecast-lock.json) includes the estimates, ranked IDs, tie pools and predictions. Only after that lock did the scoring container receive the offsets. The [trace step](trace-hashes.json) checked the selected records. All hashes refer to the original bytes. No data-dependent fit, threshold change or replacement followed scoring.

```sh
# At preparation, before the registration was committed
python3 -B -m scripts.committee_recall prepare
# After push and remote verification at f22a34ddecd4376fb6a5259a04976c4eb7dcf807
reg=e577547b22e11b4b08528b09d529ee2ba85881dba3a4470fa9207ebbdf0165f1
python3 -B -m scripts.committee_recall fit --registration "$reg"
python3 -B -m scripts.committee_recall score --registration "$reg"
python3 -B -m scripts.committee_recall trace --registration "$reg"
```

The trace phase also publishes the derived evidence. The public [case file](cases.tsv) adds the positive offsets to each compressed forecast run. The [independent replay](review.md) verifies reconstruction of the exact pre-score forecast hash. The arrival model has its [own registered fit and instructions](freeze.md).

## Validation performed

- The original registration passed 19 focused synthetic checks in normal and optimized offline Docker. The [preflight review](review-preflight.md) documents a corrected synthetic fixture problem. The later [independent replay](review.md) documents one failed shell mount attempt before processing and the resolved last-bit rounding on 16 empty cells, with maximum difference 1.11 × 10⁻¹⁶. All 136 paired contrasts, 40,500 ranking positions, 3,240 budget boundaries, 204,898 runs and 24 error selections reconciled.
- The final combined Docker checks below passed all 184 tests in each mode with runtime warnings treated as errors. These include new-bill capture, rollback on installer failure, prior stage studies, consumer and HTTP regressions. The host suite ran 1,285 tests with one retained-local-pilot integration skip. It emitted 21 numerical runtime warnings in pre-existing synthetic stage matrix routines (expanded agenda, agenda, hierarchy, priority and priority review). Those warnings were absent from the focused Docker checks. Host test success does not establish statistical accuracy.
- Node syntax checks passed. Browser checks at 1,280 and 390 pixels covered all 28 combinations, JSON export, status and failure states. See [UI receipt](ui-qa.md). The first two login worker starts failed to import the checkout. Installation under Application Support resolved this. See [activation notes](freeze.md#activation-on-december-19).
- The [case report generator](../../../../scripts/report_committee_recall.py) is a post-score formatter. It checks the pinned summary and does not perform model selection or scoring.

```sh
set -e
for opt in '' '-O'; do
docker run --rm --cap-drop ALL --security-opt no-new-privileges --network none --read-only --tmpfs /tmp:rw,noexec,size=128m -v "$PWD/engine:/study/engine:ro" -v "$PWD/tests:/study/tests:ro" -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/web:/study/web:ro" -v "$PWD/docs:/study/docs:ro" sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515 ${opt:+$opt} -W error::RuntimeWarning -m unittest $(find tests -name "test_*expanded*.py" | sort | sed -e "s|/|.|g" -e "s|.py$||") tests.test_diagnose_agenda_margins tests.test_report_stage_agenda tests.test_agenda_actions tests.test_agenda_context tests.test_agenda_house tests.test_agenda_weekly tests.test_stage_agenda tests.test_review_stage_agenda tests.test_stage_priority tests.test_stage_backtest_http tests.test_review_stage_priority tests.test_stage_priority_errors tests.test_review_priority_boundaries tests.test_stage_hierarchy tests.test_consumer tests.test_committee_recall tests.test_review_committee_recall tests.test_arrival_model tests.test_bill_freeze tests.test_install_bill_freeze -q
done
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python -B -m unittest discover -s tests -v
node --check web/stage-backtest.js
node --check web/committee-recall.js
git diff --cached --check
```
