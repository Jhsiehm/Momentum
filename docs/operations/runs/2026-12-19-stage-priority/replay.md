# Replay and execution record

This is the December 19, 2026 development run. Start from the repository root. The [pre-fit commit](https://github.com/Jhsiehm/Momentum/commit/8a1cc5b2090307186a1bd5ea29bec824f0cd5248) was pushed before fitting. The registration names its parent, 21aa6a6. The [plan](../../../research/STAGE_PRIORITY_20261219.md), exact code hashes, sealed files and timestamps establish a local sequence. There was no external timestamp witness. Use the final results commit for the added post-score review and reporting tools.

## Verify without downloaded data

```sh
P=docs/operations/runs/2026-12-19-stage-priority
(cd "$P" && shasum -a 256 -c SHA256SUMS)
python3 -B -m scripts.stage_priority_publish --check
```

The [checker](../../../../scripts/stage_priority_publish.py) verifies the pinned registration, forecast lock, eleven model files, all scored outputs and each paired case. It reconstructs the eleven pre-score prediction streams from the public per-target TSVs and matches their SHA-256 hashes byte for byte. Each row has an ID, stage, checkpoint, horizon, family, cohort, policy, type, observation, ten probabilities, ten squared errors and ten classification outcomes. The [comparison tables](comparisons.md) link each result, its feature evidence and coefficients. Use stage and bill ID as a compound key. Family keys are matching identifiers, not policy labels. Strata overlap and are not additive.

| Record | SHA-256 |
|---|---|
| [Registration](registration.json) | `24940848d0fcfe42d487c68111018fd1825ec51d1b53bd3622bb130e9011c446` |
| [Prediction lock](forecast-lock.json) | `eb95f7fd95b77b49dea843d45485a43c59c40bcfcd42effc2d9d0fd486658cf7` |
| [Fit manifest](fit-hashes.json) | `ccd890775b67a0a1ec4618a01a9a3faf3b99962f1dbfa075c2c004f8292db772` |
| [Result manifest](results-hashes.json) | `69388d8a4e2afb727064ad1c24df6e51e71008cc9db525cb89f67ae8513e5548` |
| [Full summary](summary.json) | `af77c3e5a276e624ab25ad6e8786bf5027440ea9138ae56b06eb740f54c7be88` |
| [Review with exceptions](review-continuation.json) | `a655998446d7867333b8b7101282fe6507099b20bc617049a2f154adfa80952a` |
| [Diagnostic replay](review-analysis.json) | `a2f62fc833616290e9ccbc8785bb05a550e918ad5300338fbd690d3f989c10c9` |

## Original data and execution

Use an isolated checkout with the retained snapshots and no pre-existing output paths. Do not delete an earlier run. The original [v1 study](../2026-12-18-stage-backtest.md) and [hierarchy reconstruction](../2026-12-19-stage-hierarchy/replay.md) supply the pinned bill, voting, prior-family, committee, training and partition files. The [source bindings](source-start.json), [feature manifest](feature-manifest.json), [House archive](notice-sources.json) and [registration](registration.json) identify the required hashes. The local congress-legislators Git history also needs commits 869220c8d07fd1edbe61c100219e636d08aa97a8 and 97261713f5dcd1b846050130cea77eded642268b. Ruby with YAML and JSON supports the roster extraction. The host source launcher requires NumPy. See [member features and XML audit](features.md), [30 selections](xml-review.json), [notice acquisition](notices.md), [join](../../../../scripts/stage_priority_inputs.py), [driver](../../../../scripts/stage_priority_docker.py) and [Dockerfile](../../../../Dockerfile.stage-backtest).

Use the original Linux ARM64 image, Python 3.12.16 and NumPy 2.2.6. The driver pins an image ID, disables networking, drops capabilities, runs as the non-root image user in a read-only filesystem, and separates write areas. The fit gets only three engine modules, training rows, unlabelled evaluation covariates and the nine frozen model files. Evaluation truth is mounted for scoring only after the lock. Source extraction and splitting necessarily handle the dated target records. Reacquiring current archives, Git history, House XML or HTTP headers may fail the identity checks. The [published derived files](notice-manifest.json) retain the House manifest, item dates and mappings. For an exact replay use the original four derived files, restoring the names without their notice- prefix. The raw response archive, local databases, machine paths and generated workbook stay outside Git.

```sh
set -e
P=docs/operations/runs/2026-12-19-stage-priority
B=data/priority-20261219
IMAGE=sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515
test "$(docker image inspect momentum-stage:v1 --format '{{.Id}}')" = "$IMAGE"
.venv/bin/python -B -m scripts.stage_priority_source
python3 -B scripts/stage_priority_features.py roles
python3 -B scripts/stage_priority_features.py build
python3 -B scripts/stage_priority_features.py verify
python3 -B scripts/review_priority_features.py > "$B/xml-review.json"
mkdir "$B/notices"
for f in house.tsv items.tsv sources.json manifest.json
do
  cp "$P/notice-$f" "$B/notices/$f"
done
python3 -B -m scripts.stage_priority_docker prepare
python3 -B -m scripts.stage_priority_docker seal
python3 -B -m scripts.stage_priority_docker fit
python3 -B -m scripts.stage_priority_docker score
```

The registration binds 83 input and nine code or plan entries, with additional source hashes inside the inputs. Registration was sealed at 05:54:04 UTC. [Fit start](fit-start.json) was 05:54:31. [All 92 fits](execution/fit.txt) finished before the prediction lock at 05:55:08.816 UTC. [Scoring](execution/score.txt) ran from 05:55:09 to 05:55:39. Replays have different timestamps and parent information, so the derived prediction and score hashes are the numerical comparison. The public exporter pins the original lock and registration only. The original [partition](execution/partition.txt), [training and evaluation hashes](partition-hashes.json) and [no-fit audit](no-fit-review.json) are retained.

The initial host convenience hard link was unsupported by Python 3.9 after successful Docker extraction. We removed this unused step and repeated extraction before registration, obtaining identical source file hashes. A concurrent verification rejected the temporarily absent path and then passed. There was no real-fit retry. The original review command below is expected to exit nonzero on the registered evidence. Run it separately.

```sh
python3 -B -m scripts.stage_priority_docker review
```

## Independent arithmetic checks and exceptions

The [original reviewer](../../../../scripts/review_stage_priority.py) stopped on [a notice flag disagreement](execution/review.txt). Its code and the original results remain unchanged. The [continuation](../../../../scripts/review_priority_boundaries.py) checks every literal decision against the stored bound and preserves all disagreements with a second ordering of the arithmetic. It rejects discrepancies outside the zero-variation introduction notice group, any loss boundary above four binary64 epsilons in magnitude, a probability difference above 64 epsilons, or failure to reproduce the original calculation within 1e−28. The original paired differences were averaged after subtraction. Subtracting averages instead gives intervals crossing zero for precisely two flags. Both are recorded in [review-continuation.json](review-continuation.json). This subsequent explanation does not turn the original failure into a pass.

The [separate diagnostic review](../../../../scripts/review_priority_analysis.py) replays matched weights, expected counts, conditional residual uncertainty, group scores and neutralization of each column. Largest absolute error in a neutralization gain was 6.38 × 10⁻¹⁶ or less. No reviewer fit any models. Independent implementations check arithmetic and eligibility on shared evidence. They cannot validate archival completeness, infer bargaining, or supply external validation.

The following commands use new empty review destinations. They assume the same working paths, image and original run. The analysis command can run without the projection and prior data mounts.

```sh
mkdir "$B/continuation" "$B/supplement"
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --memory 4g \
  -v "$PWD/scripts/review_stage_backtest.py:/study/scripts/review_stage_backtest.py:ro" \
  -v "$PWD/scripts/review_stage_hierarchy.py:/study/scripts/review_stage_hierarchy.py:ro" \
  -v "$PWD/scripts/review_stage_priority.py:/study/scripts/review_stage_priority.py:ro" \
  -v "$PWD/scripts/review_priority_boundaries.py:/study/scripts/review_priority_boundaries.py:ro" \
  -v "$PWD/$B/run1:/study/run:ro" -v "$PWD/$B/source:/study/source:ro" \
  -v "$PWD/data/hierarchy-20261219/run1:/study/previous:ro" \
  -v "$PWD/data/backtest-20261218/run1:/study/v1:ro" \
  -v "$PWD/data/stage-study/projection3:/study/projection:ro" \
  -v "$PWD/data/hierarchy-20261219/source119:/study/source119:ro" \
  -v "$PWD/$B/features/rows.jsonl:/study/features/rows.jsonl:ro" \
  -v "$PWD/$B/notices/house.tsv:/study/house.tsv:ro" \
  -v "$PWD/$B/continuation:/study/review" "$IMAGE" \
  scripts/review_priority_boundaries.py run --report review/report.json
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --memory 3g \
  -v "$PWD/scripts/review_stage_backtest.py:/study/scripts/review_stage_backtest.py:ro" \
  -v "$PWD/scripts/review_priority_analysis.py:/study/scripts/review_priority_analysis.py:ro" \
  -v "$PWD/$B/run1:/study/run:ro" -v "$PWD/$B/supplement:/study/review" "$IMAGE" \
  scripts/review_priority_analysis.py run --report review/analysis.json
python3 -B scripts/stage_priority_errors.py
python3 -B -m scripts.stage_priority_diagnosis
python3 -B -m scripts.stage_priority_publish --out "$B/public-replay"
```

The [post-score diagnosis](cluster-cases.tsv) examines every positive recent-action signal among fresh introductions. It also records [origin-chamber splits](cluster-summary.tsv) after first passage. This follow-up is descriptive. It uses the same locked probabilities. The publisher recreates derived evidence, comparison tables and sanitized execution records from the retained original run. It will refuse to overwrite an existing evidence ledger. Follow [workbook instructions](workbook.md) and [interface verification](ui-qa.md) separately.

## Validation

The preregistration check ran 42 synthetic checks under normal and optimized Python. A fixture initially omitted a chamber field and was fixed before registration. The first host suite ran 1,145 tests, then the final suite ran 1,148 including the continuation checks, with zero failures and one pre-existing skip in each for absent retained pilot data. The host emitted nine NumPy matrix multiply warnings on synthetic fixtures in the final run. The 64 focused checks below passed in the pinned Docker runtime under both interpreter modes with runtime warnings promoted to errors. No numerical warnings appeared in the real Docker fit or score. Formula and browser validation are separate from predictive testing.

```sh
set -e
for opt in '' '-O'; do
docker run --rm --network none --read-only --tmpfs /tmp:rw,noexec,size=128m -v "$PWD/engine:/study/engine:ro" -v "$PWD/tests:/study/tests:ro" -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/web:/study/web:ro" -v "$PWD/docs:/study/docs:ro" momentum-stage:v1 ${opt:+$opt} -W error::RuntimeWarning -m unittest tests.test_stage_priority tests.test_review_stage_priority tests.test_stage_priority_features tests.test_stage_floor_notices tests.test_stage_hierarchy tests.test_review_priority_analysis tests.test_review_priority_boundaries tests.test_stage_priority_errors tests.test_stage_backtest_http -q
done
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
  .venv/bin/python -B -m unittest discover -s tests -v
```

All published TSVs parsed with a consistent field count. Git's whitespace check identifies the final empty fields in 18 rows of [reciprocity.tsv](reciprocity.tsv). Each has no matched cell, zero matched counts and five null statistics. These trailing delimiters preserve rectangular records and the original score hash. The other changes passed the whitespace check.
