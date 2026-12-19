# Reproducing the committee agenda study

The [registration commit](https://github.com/Jhsiehm/Momentum/commit/2ab6962f91f97a1f76794989aa28d9dd630a839d) was pushed and checked against the remote before either real fit. [Main registration](registration.json) and [weekly registration](weekly-registration.json) are separate. The [analysis plan](../../../research/STAGE_AGENDA_20261219.md) and [weekly plan](weekly-protocol.md) fix selection, information timing and decision rules. The archive records UTC times from the host. There is no external trusted timestamp. Earlier studies influenced this design.

## Public verification

From the repository root with Python 3.9 or later, run the following checks without a data directory. [The verifier](../../../../scripts/report_stage_agenda.py) checks the main registration link, exact prediction and result manifests, every published coefficient file, case table and summary, rebuilds the eleven ordered JSONL streams in memory and compares their SHA-256 hashes. Matching bytes do not establish predictive accuracy. The [file manifest](SHA256SUMS) covers the full evidence directory except itself.

```sh
set -e
D=docs/operations/runs/2026-12-19-stage-agenda
(cd "$D" && shasum -a 256 -c SHA256SUMS)
python3 -B -m scripts.report_stage_agenda verify
```

Each [case table](cases) contains the bill, stage, both family IDs, checkpoint, horizon, observed result, cluster label, meeting dates and ten forecast probabilities. The prediction index preserves issuance order within a target. The two [training](train-features.tsv) and [test](test-features.tsv) tables contain the 49 additional predictors without outcomes. The [all-arm metrics](metrics.tsv) and [contrasts](contrasts.tsv) use the same cohort and stage keys. See [weekly cases](weekly-cases.tsv) for the separate expanded-week representation and [weekly notes](weekly.md) for decoding. These public tables contain derived data. Raw records, downloaded archives, local logs, original rows and intermediate artifacts stay in ignored storage.

## Replaying the original execution

These are the execution steps for a fresh, isolated study workspace with the exact prior snapshots. The commands intentionally refuse overwriting results. For a replication, use a separate checkout and new registration and keep the original evidence intact. A new capture can change timestamps, source versions and hashes. Do not bypass a drift check or treat newly downloaded inputs as the original vintage. Refer to the [priority replay](../2026-12-19-stage-priority/replay.md) for the source query list, projections, archives and original train/test rows. The [main registration](registration.json) and [source manifest](start.json) record bindings to those files and to all committee extracts. Reuse the pinned Linux ARM64 image built from [Dockerfile.stage-backtest](../../../../Dockerfile.stage-backtest), Python 3.12.16 and NumPy 2.2.6. The execution uses one BLAS thread and a read-only root filesystem without networking. Acquisition of public notices precedes the offline calculations.

```sh
set -e
B=data/agenda-20261219
D=docs/operations/runs/2026-12-19-stage-agenda
python3 -B scripts/agenda_actions.py
python3 -B scripts/agenda_context.py
python3 -B -m scripts.agenda_house_capture --download
python3 -B -m scripts.agenda_house
python3 -B -m scripts.agenda_senate_capture
python3 -B -m scripts.agenda_senate
python3 -B scripts/review_agenda_senate.py --output "$B/senate-trace.json"
python3 -B scripts/agenda_weekly.py prepare
python3 -B -m scripts.agenda_docker prepare
python3 -B -m scripts.agenda_docker seal
```

The new study must publish its own two registrations, including the exact registered code and protocols, on a synchronized branch before the fit commands. The original [stage start](fit-start.json) and [weekly start](weekly-fit-start.json) identify the commit used here. In the registered run, the independent weekly and stage processes ran in parallel. The fit sees no evaluation labels, raw activity files or score-time meeting clusters. Scoring requires a verified [stage prediction lock](forecast-lock.json) or [weekly prediction lock](weekly-forecast-lock.json). The reviewer reads locked outputs and never fits a model.

```sh
set -e
HASH=$(shasum -a 256 "$B/run1/registration.json" | cut -d ' ' -f 1)
python3 -B -m scripts.agenda_docker fit
python3 -B -m scripts.agenda_docker score
python3 -B -m scripts.agenda_docker review
python3 -B scripts/agenda_weekly.py fit --main-hash "$HASH"
python3 -B scripts/agenda_weekly.py score --main-hash "$HASH"
python3 -B scripts/review_agenda_weekly.py
python3 -B -m scripts.report_stage_agenda
python3 -B -m scripts.tabulate_stage_agenda
```

The [main replay](../../../../scripts/review_stage_agenda.py) checks all recorded feature joins against the normalized extracts. The [weekly replay](../../../../scripts/review_agenda_weekly.py) expands consecutive Sundays and independently rejoins outcomes and forecast cells. Source evidence and caveats are in the [action](actions.md), [House](house.md), [Senate](senate.md), [Senate text review](senate-review.md) and [seat and election](context.md) receipts. Any earlier failures, unavailable review cases and discrepancies remain part of those records. A no-fit numerical replay cannot test undiscovered missing notices or revision history.


## Key file hashes

| Record | SHA-256 |
|---|---|
| [registration.json](registration.json) | `90f3b5d8f54cd2cba3c9edecfc6f1cbe1a936d7652d9efe68dc175e4227fbad5` |
| [weekly-registration.json](weekly-registration.json) | `20e3067686152907e9251653debd557ff2e3fa85e5b2de7e7e3084fa354bed1c` |
| [forecast-lock.json](forecast-lock.json) | `b9f63e135cbb014e8d05e0b657293acee3155ff20486ba2131f52b1a6212c448` |
| [fit-hashes.json](fit-hashes.json) | `e51d7bff3b7f388e628674936db9f1ec1d0be99e85c4208616a184835f8bdfa0` |
| [results-hashes.json](results-hashes.json) | `9aef9c36233d5469253328c8b0f7bc786841b308e9ee19149d9015a9000d7a2e` |
| [summary.json](summary.json) | `85f02485f8eaeacc60a1c2aabab448c611e44d7a3846af661da8117af187d8df` |
| [review.json](review.json) | `dc66115840b03655ea69cf3f4aae3c1aaff1a6c8bc1c0974d331c57095b672bb` |
| [weekly-forecast-lock.json](weekly-forecast-lock.json) | `72f8aad6bebefc8f7444a9f69b238e33bc5fa78354591654a47b66256f3eff86` |
| [weekly-summary.json](weekly-summary.json) | `432b2d549e02e7125344d8597a958752a948f0e9f90a76575df62a1ebfa81499` |
| [weekly-score-hashes.json](weekly-score-hashes.json) | `75a38c633e3322f57785894902ac7672db61d18825bbdfe8d23de4991c2902bd` |

The [post-score margin diagnostic](../../../../scripts/diagnose_agenda_margins.py) reads only published features, arm definitions and metrics. Run `python3 -B -m scripts.diagnose_agenda_margins` in the clean reproduction tree after the main exports. The diagnostic and the [comparison table builder](../../../../scripts/tabulate_stage_agenda.py) refuse to overwrite existing tables.

## Execution and validation

The [Docker driver](../../../../scripts/agenda_docker.py) records commands in ignored runtime logs. [Phase receipts](execution.json) retain UTC boundaries, exit status and file checksums. Paths in raw commands are local. The stage and weekly score launches came after their respective forecast locks. No time, cost or resource benchmark was run. The full host suite ran before the final post-score range test was added. One local-pilot integration test was skipped. The NumPy warnings occurred in host synthetic matrix products. Both standard and optimized focused container suites were run with runtime warnings fatal.
```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python -B -m unittest discover -s tests -v
set -e
for opt in '' '-O'; do
docker run --rm --network none --read-only --tmpfs /tmp:rw,noexec,size=128m -v "$PWD/engine:/study/engine:ro" -v "$PWD/tests:/study/tests:ro" -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/web:/study/web:ro" -v "$PWD/docs:/study/docs:ro" sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515 ${opt:+$opt} -W error::RuntimeWarning -m unittest tests.test_diagnose_agenda_margins tests.test_report_stage_agenda tests.test_agenda_actions tests.test_agenda_context tests.test_agenda_house tests.test_agenda_weekly tests.test_stage_agenda tests.test_review_stage_agenda tests.test_stage_priority tests.test_stage_backtest_http tests.test_review_stage_priority tests.test_stage_priority_errors tests.test_review_priority_boundaries tests.test_stage_hierarchy -q
done
```
