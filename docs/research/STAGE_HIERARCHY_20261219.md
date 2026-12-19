# Stage hierarchy v1 · December 19, 2026

## Question and comparator

Does partial pooling by policy, mechanism and their combination improve 90-day probability estimates against the **full** [stage-proxy-v1](STAGE_PROXY_BACKTEST_V1.md) model for new bill families? Does the finer introduced-title taxonomy add information beyond that hierarchy? This is an exploratory, retrospective, paired Docker experiment. Lock this plan, source hashes, code, training data and label-separated split before any real fit. Lock forecasts before mounting evaluation truth for scoring. No prospective or certified claim. No changes to live forecasts, original evidence, Passage90, historical release thresholds or protected evaluations.

## Selection and exposure

Use the nine v1 targets and checkpoint rules unchanged. From end of the checkpoint day through the next 90 days inclusive, observe the following actions on the same H.R. or S. bill.

1. Introduction to substantive committee work, floor action or first passage.
2. Committee work to floor consideration or first passage.
3. Floor consideration to originating-chamber passage.
4. First passage to passage in the other chamber.
5. Second passage to enactment.
6. Resolving differences to enactment on this optional path.
7. Introduction to originating-chamber passage.
8. Committee work to originating-chamber passage.
9. Day 30 after introduction to originating-chamber passage, excluding early passage and the v1 ambiguous boundary days 30 and 120.

Same-day and already-completed transitions are excluded as in v1. Record every missing stage, reserved number and immature interval. Require the complete horizon even for an observed success. Zero means no qualifying event recorded within the window. Do not infer legislative death or a reason for it.

- Reuse the v1 training records from 115–116 exactly, including one representative per retained family per target, prior-publication exclusions and the 117–118 family screen. Reuse the full feature set, columns, centering, scales and frozen coefficients for the comparator. No training on later Congresses. Prior member passage and party-agreement histories roll forward by one Congress. Initial referrals, calendar, sponsor party and alignment, chair position, coalition and activity follow v1. For 119 use the latest available prior Eastern-day panel membership snapshot at introduction, with no backfilling of missing panels.
- Primary evaluation uses all 119th Congress records in the pinned December snapshot with checkpoint by July 2, 2026 and horizon through September 30. Extend both title keys and explicit companion, identical and reintroduction edges transitively across **all** 115–119 records and linked IDs. Omit every 119th component containing any earlier inventory bill, even one without eligible windows. Preserve all remaining bills together within their families for uncertainty. The new bills were withheld from fitting. Some were present in prior descriptive studies. Repeat on the subset outside all extended families of 119th IDs in the preceding stages.tsv and stage-examples.json lists. This checks identifiable prior coverage only.
- Secondary comparison reuses v1's 117–118 evaluation records and original family labels. The full 119 extension creates bridges between some historical families. Count and disclose these without changing the old comparison set. Report each Congress separately and pool observations for this comparison. This differs from v1's equal-Congress headline. These outcomes informed design. Do not treat them as untouched. Do not pool cohorts together.
- Current public renditions can contain corrected metadata, retrospective policy codes and links. Historical availability is unverified. The split cannot eliminate every reintroduction, similar policy, selective indexing, macro shock or prior exposure. The policy-free type-only variant checks sensitivity to current policy assignment. No outcome-based tuning or feature screening.

## Estimation

Fit three fixed alternatives independently per target, exactly 27 fits. In each jointly estimate v1 slopes and intercept and the following zero-centered Gaussian group logit offsets. Use training-only support. Unknown levels receive zero offset. Unclear mechanism has no type or interaction offset. Unknown policy has no policy or interaction offset. There is no sharing of outcomes across targets.

* Hierarchy uses policy (SD 0.50), bill mechanism (0.75) and policy × mechanism (0.35). Bill type means the introduced-title mechanism in the [existing taxonomy](STAGE_TAXONOMY_20261218.md). Chamber is already in v1.
* Type only uses the same mechanism offset and no policy or cell.
* Specific uses the hierarchy plus overlapping title signals (0.35 each) observed on at least five retained training bills for the target. Use only official and short titles explicitly typed as introduced. Apply the frozen [terms](../../scripts/hierarchy_detail.py) and [geographic rules](../../scripts/stage_geography.py) separately per title, then union the labels for each bill. Use issue, action, region, subgroup, country or territory, direct area and same-title country × action. These are crossed branches under the existing broad classifications. No matching term yields no extra offset. No later titles, subjects, summaries or legislative-body extracts enter these features.

The objective is mean logistic loss plus 0.005/2 times the squared standardized slope norm and the sum of squared offsets divided by twice the training count and the respective prior variance. Intercept unpenalized. Fixed scales reflect stronger shrinkage of intersections and detailed terms, with no estimated variance or search. Use zero-initialized damped Newton, 80 iterations, maximum absolute gradient at most 1e−7, Armijo 0.0001 with up to 30 trials halving from one. Require both training classes. Any failed fit stops the run and stays on record. No additional fit or calibration.

## Evaluation and review

Use the pinned v1 image and configuration, isolated networking and read-only inputs. The fit container receives only model code, v1 model files, train and label-free test features. Score saved probabilities after their hash lock. Primary metric is mean squared probability error (Brier). Report relative skill 1 − candidate/current, log loss, mean probability and expected counts, class Briers, calibration bins, threshold accuracy and all confusion counts at ≥0.5, and the top 20 by probability with ID tie-breaks (all if fewer). Keep per-case probabilities and all errors. Never pool different targets into one accuracy.

Use 10,000 paired draws of sorted whole test families with replacement per target and cohort, NumPy default_rng seed 20261219, weighting every bill in each drawn family. Use linear 2.5th and 97.5th percentiles for Brier differences hierarchy − current, hierarchy − 0.98 × current, type − current, hierarchy − type, specific − current, specific − hierarchy and specific − 0.98 × current. Require 9,000 valid draws, at least ten events and ten non-events, positive baseline Brier, at least 2% relative reduction, a negative upper bound for the 0.98 contrast and no worse log loss for the practical screen. Apply it separately to hierarchy and specific against current. An interval excluding zero for specific − hierarchy describes incremental evidence. Mark single-class and sparse cases. No multiple-comparison correction, prospective success or deployment.

Report grouped paired losses and observed fractions with nominal Wilson intervals for descriptive exploration. Flag groups with fewer than 100 cases, 50 families or 10 of either outcome. Groups overlap. Same-title co-mentions cannot establish targeting. Separately index other metadata and available versioned legislative bodies from GovInfo for descriptive search. Distinguish full-text mentions, introduced titles and later indexing. Never infer adversary status from geography, support from mention, or a new ban from a reference to an existing one. Verify the math and joins by independent code with zero reviewer fits. Retain input, forecast and score hashes, exclusions, failure evidence and any sampled errors in the receipt.
