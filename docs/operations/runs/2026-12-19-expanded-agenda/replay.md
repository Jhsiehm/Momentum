# Reproducing expanded-agenda-v2

## Verify from a clone

Use the repository root and the pinned [container recipe](../../../../Dockerfile.stage-backtest) with Python 3.12.16, NumPy 2.2.6 and one BLAS thread. The published case replay needs only the repository and NumPy. It has no use for a live application or a database.

```sh
R=docs/operations/runs/2026-12-19-expanded-agenda
(cd "$R" && shasum -a 256 -c SHA256SUMS)
docker run --rm --network none --read-only --cap-drop ALL \
  --security-opt no-new-privileges \
  -v "$PWD/docs:/study/docs:ro" -v "$PWD/scripts:/study/scripts:ro" \
  momentum-stage:v1 -m scripts.replay_expanded_public
```

The [public verifier](../../../../scripts/replay_expanded_public.py) checks the ordered prediction hashes against each phase lock, including the original model weights and case tables. It recomputes calendar groups, family-exposure exclusions, the 77 target and population cells, both sets of paired intervals, and decisions without fitting. This validates arithmetic and export fidelity. It cannot verify the original raw labels or tell whether historical analysts could actually see every predictor at the stated time.

- The [score table](scores.tsv) has one row per cohort, target and arm. The [paired table](contrasts.tsv) holds the contrast weight, gains, family and calendar intervals and support flags. [Main metrics](summary.json) and [sensitivity metrics](strict.json) include top 20 IDs, tie information, all ten calibration bins, and loss by outcome. The [subgroups](subgroups.tsv) are descriptive and overlap. Do not sum panel rows.
- [Case ledgers](cases) have a row per eligible bill and target. The observed column is binary. `NA` marks unavailable estimates and dates. The 114th uses the early models and its own zero-based static index. The 117th–119th use the shared static indices, and only the 119th has rolling indices. The row ordering is recoverable using those indices. The family is the component identifier from the [graph ledger](inputs/source-families.tsv). The calendar block uses the whole Congress within a target. The subset block recomputes it within first-time and repeat IDs in 119. Recompute it again on the strict subset. [Selected mistakes](error-review.tsv) carry reconstructed dates, all missing slots and links to bill histories.
- The [registration](registration.json) pins full partition files, [weekly registration](weekly-registration.json), dated inputs, source manifests, historical model hashes, code, solver and study design. [Forecast start](early-start.json), [early](early-lock.json), [static](static-lock.json), [rolling](rolling-lock.json) and [score](score-lock.json) locks include the exact files or their binding. The [prediction reconstruction](stream-replay.json) can be compared to each model folder's `hashes.json`. Local timestamps and hashes do not independently attest publication time.

## Reconstruct the inputs

For a new execution, use a separate workspace at the registration revision, with the exact ignored vintages specified in the manifests. Retain the original evidence separately. Output writers refuse to overwrite sealed runs. Newly captured sources can differ and require their own registration. A fresh registration must be committed and pushed to the research branch before fitting. The existing results never require a new fit to view or check.

The [previous replay](../2026-12-19-stage-agenda/replay.md) describes the original historical archives, prior projections, member inputs, v1 calendar cache and builds. The new run uses the same source families and the full 108–119 span. [XML](inputs/extracted-manifest.json), [opportunity](inputs/source-manifest.json), [fixed values](inputs/fixed-manifest.json), [overlap](inputs/overlap-manifest.json) and [calendar join](partition-manifest.json) manifests name and hash the intermediate files. Raw archives, member histories, detailed training rows, downloaded pages and local logs remain in ignored storage. The [House](house.md), [Senate](senate.md), [action](actions.md), [seat](control.md) and [support](support.md) records describe the source checks, availability assumptions and exclusions.

The following shows the command order using the project virtual environment for host-side orchestration. Archive acquisition precedes offline extraction. Earlier House and Senate captures are reused. The House download flag permits missing public requests. Omit it to require a complete cache. Put the House capture and the prior BICAM locator archive under the directories specified in the House receipt. See each source receipt for the exact collection and audit steps.

```sh
B=data/expanded-20261219
R=docs/operations/runs/2026-12-19-expanded-agenda
PY=.venv/bin/python
mkdir -p "$B" "$R"
"$PY" -B -m scripts.expanded_extract
"$PY" -B -m scripts.expanded_actions
"$PY" -B -m scripts.expanded_control
mkdir -p "$R/inputs"
"$PY" -B -m scripts.expanded_source
cp "$B/source/families.tsv" "$R/inputs/source-families.tsv"
"$PY" -B -m scripts.expanded_design
"$PY" -B -m scripts.expanded_partition overlap
"$PY" -B -m scripts.expanded_support --output "$R/support.tsv"
"$PY" -B -m scripts.expanded_senate_capture
"$PY" -B -m scripts.expanded_senate
"$PY" -B -m scripts.review_expanded_senate --output "$R/senate-review.json"
"$PY" -B -m scripts.expanded_house_events --download
"$PY" -B -m scripts.expanded_house --publish "$R/house"
"$PY" -B -m scripts.expanded_house_audit
"$PY" -B -m scripts.expanded_coverage
"$PY" -B -m scripts.expanded_partition partition
"$PY" -B -m scripts.expanded_weekly prepare
"$PY" -B -m scripts.expanded_docker seal
```

Before the next block, review and publish the new code, protocols and registrations. The [driver](../../../../scripts/expanded_docker.py) checks pushed HEAD, immutable code and inputs before each fit, and all previous forecast locks. Every training container gets only its own labels, blind feature rows and the comparator when eligible. Time-ordered fits keep 114 labels out of early fitting and 117–118 labels out of static fitting. Forecasting and scoring use the read-only pinned image with networking off. Weekly modeling has independent inputs and locks and can proceed separately.

```sh
H=$(shasum -a 256 "$B/run1/registration.json" | cut -d' ' -f1)
for phase in early static rolling score review
do
  "$PY" -B -m scripts.expanded_docker "$phase" || exit 1
done
"$PY" -B -m scripts.expanded_report
"$PY" -B -m scripts.expanded_tables
for phase in fit score trace
do
  "$PY" -B -m scripts.expanded_weekly "$phase" --main-hash "$H" || exit 1
done
"$PY" -B -m scripts.review_expanded_weekly
```

## Pre-fit issues

- The host system Python lacked NumPy. The project interpreter supplied the host imports and the isolated Docker image supplied the numerical environment. An initial source-build attempt sent the short stage name to the nine-target feature builder. The corrected mapping uses the underlying next-stage name for the features and the 14-day rule for the label. The failed source attempt remains under ignored storage. It produced no model.
- The archived Senate package locator needed to accept a FrontMatter page. The [separate audit](senate-review.md) documents the independent reader's date parsing correction. The House, committee-action and control receipts record their own pre-fit issues, including evidence that carries no advance information.
- In an exploratory host-side comparison, some last bits of logarithms differed from Linux Docker because the libraries rounded differently. The registered Docker overlap check matched the reconstructed sparse values, policy, mechanism and checkpoint for all 103,949 common cases exactly. [The remaining 156 v1 cases](inputs/overlap-overlap.json) are outside the current split. An initial calendar partition exercise used the old House mask and expanded Senate solely to verify serialization and split checks while collection was ongoing. It never entered a fit.
- The control audit found two flags identical in all actual opportunities. The refits omit the redundant full-tie flag, with the original ten fields retained for diagnostics. Repeating the input-only parity check under the updated code produced a byte-identical overlap table. All of these changes preceded the registered fits.
### Structural checks on source exports

A standard Git whitespace check flags the last tab of 11,333 unselected [catalog](house/catalog.tsv) records and 25 [event](house/events.tsv) records without XML. Those tabs encode empty final fields in the captured TSV format. The files were preserved as hashed. Direct TSV parsing verified exactly five columns on each of 15,318 catalog lines and twelve on each of 3,985 event lines, including the headers. Validation of the remaining staged diff used the standard whitespace check.
## Recorded execution

All times are UTC on December 19, 2026. The [early fit](early-start.json) started at 07:15:39 and locked at 07:16:33. The [static fit](static-start.json) started at 07:16:36 and locked at 07:18:15. The [rolling fit](rolling-start.json) started at 07:18:18 and locked at 07:19:23. [Scores](score-lock.json) locked at 07:19:48. The [separate reviewer](independent-replay.json) completed at 07:24:34. The three [published forecast streams per target](stream-replay.json) reconstruct the original order and exact prediction bytes.

The [public stage replay](public-replay.json) ran with repository scripts and documentation mounted read-only. The [weekly public replay](weekly-public-replay.json) also ran without private sources. Both checks succeeded. See [weekly reproduction](weekly.md) for command details and the [post-score selection diagnosis](populations.md) for its separate command.

## Regression commands

The full suite ran on the host and the focused suite in Docker in both modes. The project virtual environment emitted 21 runtime warnings during synthetic matrix tests. It skipped one test with an unavailable local pilot. Both focused Docker runs treated runtime warnings as errors. The host-side logging wrapper initially attempted to assign zsh's read-only status variable after a passing synthetic run. The command was repeated with ordinary exit-status handling. No real fit or score was repeated.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python -B -m unittest discover -s tests -v
node --input-type=module --check < web/stage-expanded.js
node --input-type=module --check < web/stage-backtest.js
set -e
for opt in '' '-O'; do
docker run --rm --network none --read-only --tmpfs /tmp:rw,noexec,size=128m -v "$PWD/engine:/study/engine:ro" -v "$PWD/tests:/study/tests:ro" -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/web:/study/web:ro" -v "$PWD/docs:/study/docs:ro" sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515 ${opt:+$opt} -W error::RuntimeWarning -m unittest $(find tests -name "test_*expanded*.py" | sort | sed -e "s|/|.|g" -e "s|.py$||") tests.test_diagnose_agenda_margins tests.test_report_stage_agenda tests.test_agenda_actions tests.test_agenda_context tests.test_agenda_house tests.test_agenda_weekly tests.test_stage_agenda tests.test_review_stage_agenda tests.test_stage_priority tests.test_stage_backtest_http tests.test_review_stage_priority tests.test_stage_priority_errors tests.test_review_priority_boundaries tests.test_stage_hierarchy -q
done
```

The [Momentum UI checks](ui-qa.md) used loopback fixtures with the actual published research files and checked the prior study for regressions.
