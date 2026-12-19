# Reproduce the hierarchy comparison

Use the repository root on the registered branch. This is an offline development experiment. Never direct it to a live store. All timing and byte pins refer to the original run. The [pre-fit commit](https://github.com/Jhsiehm/Momentum/commit/f0870d2582c0b8f0839ff8bfc421207f5aaec780) freezes the [protocol](../../../research/STAGE_HIERARCHY_20261219.md), [research model](../../../../engine/stage_hierarchy.py), [partition](../../../../scripts/stage_hierarchy_inputs.py), [Docker driver](../../../../scripts/stage_hierarchy_docker.py), registration and label rules. The delivery commit adds the public registers, reporting code, UI and secondary checks.

## Check the published results without raw data

The [public checker](../../../../scripts/check_stage_hierarchy_public.py) checks registered hashes, model files, every target's saved case losses, accuracy, expected counts, confusion counts, family counts, screen decisions and bill-to-version coverage. The [mention checker](../../../../scripts/check_stage_mentions.py) recomputes 287 focal cells from public files. These do not reconstruct raw documents or refit models.

```sh
pub=docs/operations/runs/2026-12-19-stage-hierarchy
(cd "$pub" && shasum -a 256 -c SHA256SUMS)
python3 -B -m scripts.check_stage_hierarchy_public "$pub"
python3 -B -O -m scripts.check_stage_mentions | cmp - "$pub/mention-check.json"
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
  -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/docs/operations/runs/2026-12-19-stage-hierarchy:/study/public:ro" \
  momentum-stage:v1 -O scripts/check_stage_hierarchy_public.py public
```

## Reconstruct the original study

Use a fresh local checkout with the exact retained inputs. Keep sealed directories intact. The prior [stage study](../2026-12-18-stage-trends.md), [v1 experiment](../2026-12-18-stage-backtest.md) and [policy atlas](../2026-12-18-policy-atlas.md) document production of the input projections, vote history, bill-status archives, chair history repository, original training and test records, model files, prior case lists and atlas. Obtain the same December archive bytes and use the [v1 container recipe](../../../../Dockerfile.stage-backtest) with its pinned wheel. A later public archive may differ and will fail the hash checks. Exact source replay needs the ignored inputs. This repository deliberately contains no runtime ZIPs, database or raw member-vote files.

Use image `sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515`, tagged `momentum-stage:v1`, Linux ARM64, Python 3.12.16 and NumPy 2.2.6. The driver checks the image ID. The fit sees only the model code, old coefficients, labeled training rows and unlabeled evaluation rows. Truth is mounted only for preparation, separate scoring and subsequent checks. The fit, scoring and review runs use independent write locations, network disabled, read-only roots, no extra capabilities and a single BLAS thread. A registered run cannot be overwritten. Use a separate checkout and empty output paths for a rebuild. New wall-clock stamps, run paths and Git parents change registration and lock file hashes. Compare the nested input, model, prediction and score hashes.

```sh
set -e
python3 -B scripts/hierarchy_holdout.py chairs
python3 -B scripts/hierarchy_holdout.py build
base=data/hierarchy-20261219
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
-v "$PWD/scripts/hierarchy_documents.py:/study/documents.py:ro" -v "$PWD/data/stage-bulk:/study/data/stage-bulk:ro" \
-v "$PWD/${base}:/study/out" momentum-stage:v1 documents.py out/documents > "$base/documents.log" 2>&1 || { tail -15 "$base/documents.log"; exit 1; }
tail -5 "$base/documents.log"
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/data/hierarchy-20261219/documents:/study/source:ro" -v "$PWD/data/hierarchy-20261219:/study/out" momentum-stage:v1 -m scripts.hierarchy_detail source out/detail > data/hierarchy-20261219/detail.log 2>&1
python3 -B -m scripts.stage_hierarchy_docker prepare
python3 -B -m scripts.stage_hierarchy_docker seal
# The registration was committed and pushed at this point on the original run.
python3 -B -m scripts.stage_hierarchy_docker fit
# The driver writes forecast-lock.json before the next step.
python3 -B -m scripts.stage_hierarchy_docker score
python3 -B -m scripts.stage_hierarchy_docker review
python3 -B -m scripts.stage_hierarchy_report
```

The [119 source](source119.json), [title channels](document-manifest.json), [detail fields](detail-manifest.json), [split](partition-hashes.json), [fit start](fit-start.json), [prediction seal](forecast-lock.json), [fit file hashes](fit-hashes.json), [score hashes](score-hashes.json) and [review](review.json) bind the individual steps. The [independent replay](../../../../scripts/review_stage_hierarchy.py) uses a second design, sparse offset summation and gradient calculation. Its family bootstrap explicitly selects families and applies their counts to the original bills. It uses no producer fitting code and it performs zero fits. [Tables and error list](../../../../scripts/stage_hierarchy_report.py) check the pinned split and use the stored projections.

## Category and body analyses after the lock

The [grouping code](../../../../scripts/hierarchy_category_scores.py) reads a sealed run and creates the [category table](category-scores.tsv). The [SQL check](../../../../scripts/check_hierarchy_categories.py) instead uses prediction JSONL, truth and introduced fields from the metadata file. It does not read scored case TSVs or fine.tsv to rebuild observations. The full [XML capture and offline scan instructions](ui-text-qa.md) are a separate required step before the descriptive [mention atlas](../../../../scripts/stage_mention_atlas.py). No version scan is mounted at fitting or scoring.

```sh
set -e
B=data/hierarchy-20261219
pub=docs/operations/runs/2026-12-19-stage-hierarchy
mkdir "$B/grouped"
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
  -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/$B/run1:/study/run:ro" \
  -v "$PWD/$B/grouped:/study/output" momentum-stage:v1 -m scripts.hierarchy_category_scores run output
cmp "$B/grouped/category-scores.tsv" "$pub/category-scores.tsv"
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
  -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/$B/run1:/study/run:ro" \
  -v "$PWD/$B/detail/metadata.jsonl:/study/metadata.jsonl:ro" \
  -v "$PWD/$pub/category-scores.tsv:/study/category-scores.tsv:ro" \
  momentum-stage:v1 -m scripts.check_hierarchy_categories run category-scores.tsv metadata.jsonl \
  > "$B/category-review.json"
# After the version extraction and scan documented in ui-text-qa.md
set -e
B=data/hierarchy-20261219
mkdir "$B/mention-atlas"
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
 -v "$PWD/scripts:/study/scripts:ro" \
 -v "$PWD/data/stage-study/projection3:/study/data/stage-study/projection3:ro" \
 -v "$PWD/data/stage-bulk:/study/data/stage-bulk:ro" \
 -v "$PWD/docs/operations/runs/2026-12-18-policy-atlas/bills.tsv:/study/docs/operations/runs/2026-12-18-policy-atlas/bills.tsv:ro" \
 -v "$PWD/$B/detail:/study/$B/detail:ro" -v "$PWD/$B/text-scan:/study/$B/text-scan:ro" \
 -v "$PWD/$B/mention-atlas:/study/$B/mention-atlas" \
 momentum-stage:v1 -m scripts.stage_mention_atlas > "$B/mention-build.log" 2>&1 || { tail -8 "$B/mention-build.log"; exit 1; }
tail -1 "$B/mention-build.log"
for file in mentions.tsv body-versions.tsv mention-rates.tsv; do
  cmp "$B/mention-atlas/$file" "$pub/$file"
done
```

The [review sample and hashes](mention-review.md), [source error cases](diagnosis.md), [application checks](ui-text-qa.md) and [workbook builder and checks](workbook.md) have their own steps. Public copies preserve the original bytes. Copy results/*.tsv, results/summary.json and the partition inventory files into the public run directory, and each fitted model JSON to the models folder under the target name. The model file must match the lock before export. The raw case data, logs, extracts, input bodies and generated workbook stay under ignored data/.

## Software checks

```sh
set -e
for opt in '' '-O'; do
docker run --rm --network none --read-only --tmpfs /tmp:rw,noexec,size=128m -v "$PWD/engine:/study/engine:ro" -v "$PWD/tests:/study/tests:ro" -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/web:/study/web:ro" -v "$PWD/docs:/study/docs:ro" momentum-stage:v1 ${opt:+$opt} -m unittest tests.test_stage_hierarchy tests.test_hierarchy_holdout tests.test_stage_geography tests.test_review_stage_hierarchy tests.test_stage_text_mentions tests.test_hierarchy_category_scores tests.test_stage_mention_atlas tests.test_stage_backtest_http -q
done
node --check web/stage-backtest.js
node --check scripts/stage_hierarchy_workbook.mjs
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
  .venv/bin/python -B -m unittest discover -s tests -q
```

The public app routes serve only fixed experiment files. The UI uses the aggregate JSON, 28-column category register and per-version text tags. The development model does not issue live forecasts.
