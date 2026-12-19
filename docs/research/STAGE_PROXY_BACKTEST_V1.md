# Stage proxy backtest v1 · December 18, 2026

This is a separate retrospective development experiment proposed after examining the [stage study](../operations/runs/2026-12-18-stage-trends.md). It uses current renditions of public metadata. The historical frequencies, variables and cases are design-exposed. The user authorized fitting and scoring a new model on bills withheld from training, using Docker. No historical snapshot, adjudicated label, qualified family review, independent timestamp, issued forecast, prospective registration, protected annotations or live model promotion is claimed. The [Passage90 protocol](PASSAGE90_PROTOCOL_V1.md), enactment studies, original evidence, prospective cohort and release gates remain unchanged. Never send these proxy cases to their evaluators.

## Fixed questions and population

Does a structured logistic model reduce Brier error against a smoothed stage, chamber and time-remaining reference on later-Congress bill families? Which groups improve errors when included, conditional on the other groups? Every comparison is exploratory. The practical benchmark is a 2% relative Brier reduction, with a negative upper 95% paired bound for the model minus 0.98 times the reference, and lower Brier and no worse log loss separately in both periods. This is a descriptive screen only. No result confers independent success.

Use every H.R. and S. record of Congresses 115–118 from the December archive and original projection. Keep one disposition for each bill and target. Start at end of the first checkpoint date, through day 90 inclusive. Require the full window before January 3 of the next Congress. Exclude reserved, missing, advanced, same-day and short observations explicitly. A zero means no qualifying action was recorded. It cannot certify complete event coverage. The nine separately fitted targets are fixed.

1. Introduction to substantive committee work, floor action or first passage, whichever comes first.
2. First substantive committee work to floor consideration or first passage.
3. Floor consideration to first originating-chamber passage.
4. Passage in one chamber to passage of that bill in the other.
5. Both chambers passed to enactment of that bill.
6. Resolving differences to that bill's enactment. This is an optional path.
7. Introduction to originating-chamber passage.
8. First committee work to originating-chamber passage.
9. Day 30 after introduction to originating-chamber passage. Exclude events on days 30 and 120 due to date ambiguity, and any earlier passage. This auxiliary diagnostic is distinct from certified Passage90.

Use current dated action rules from the [December plans](STAGE_CORRELATES_20261218.md). Select by entry into the stage before ranking, never by final success. Death, subsequent law status, final co-sponsor counts, undated text, latest actions, bill numbers and identity fields cannot enter the primary features. A stage milestone such as a floor vote can itself select an unusual subpopulation when same-day advances are removed.

## Split, fit and exposure

Build transitive family components across all inventory, including ineligible cases. Link normalized official introduced titles (or a display-title fallback), introduced short titles with at least three distinct substantive words and explicit identical, companion or reintroduction links. Strip year numbers, leading boilerplate and punctuation. Exclude all 115–116 training families appearing anywhere in the 117–118 inventory. Screen both sides for families with canonical bill IDs mentioned in November 2026 public run markdown files, including the prior scored enactment table and source pilot. Training exclusions prioritize future families, then public mentions, then duplicates. This screen does not purge all prior projects, detect every reintroduction or make December cases blind. It can change the sample. Do not inspect protected evaluation files.

For each stage take one eligible 115–116 training representative per retained family, minimizing SHA-256 of stage-proxy-v1, newline and canonical ID. All eligible remaining 117 and 118 IDs enter scoring, with repeated evaluation families kept together in uncertainty estimates. One fixed training set per stage, no refitting on 117 for 118. Prior-Congress summary features roll forward with the calendar, so 118 features may use 117 history. Raw historical label timestamps are unavailable. Freeze inputs, partition, code, training labels and targets before any real optimizer call. Fit container receives only the selected training rows and label-free evaluation features and hashes for those files. Save and hash every prediction before a separate container joins the test outcomes. Run with pinned Python 3.12.16 and NumPy 2.2.6, one BLAS thread, networking disabled, read-only code and inputs. The local seal records container image ID, code and source artifacts. It has no external time witness.

The reference uses the training event rate with Beta(1,1) smoothing. Within a target, shrink the chamber rate toward that rate with five observations. Day 30 additionally conditions the parent cell on origin reporting by the checkpoint. Within each parent shrink the remaining-time cell toward its parent with weight five, splitting at 365 days. Save the global rate as another comparator. All comparisons use the same rows.

Standardize using training means and population standard deviations floored at 0.1. One-hot dictionaries come from training alone. Unknown levels produce zeros before centering. Use only information recorded by the checkpoint and previous-Congress history. The core includes origin, time band and the day-30 reporting flag. Add nine groups.

- Calendar and pace use introduction month indicators, days remaining divided by 730, log1p age and previous interval plus a missing flag.
- Party uses the sponsor's recorded party.
- Control uses chamber majorities and sponsor alignment in each at introduction. The handful of political configurations cannot identify a causal effect per seat.
- Chair uses the sponsor's chair status on an initial receiving panel, including unknown.
- Referrals use day-of-introduction committee indicators, count and missingness.
- Sponsorship uses prior-Congress log1p bill count, (passed+1)/(bills+10) and no-bills indicator.
- Voting uses prior log1p comparable vote count, (agreements+9)/(comparisons+10) and fewer than ten comparisons. Direct votes, same-party peer majority excluding self and no tied peers follow the [member plan](STAGE_MEMBER_HISTORY_20261218.md).
- Coalition uses log1p active and opposite-party cosponsors at cutoff, bipartisan presence and unknown status.
- Activity uses log1p actions, distinct days, last 30 days' actions and recency with missingness, plus committee, calendar, floor and reporting flags. On day 30 the reporting flag belongs only to core, to avoid double weighting. This adjustment was made during pre-fit review. No action after the checkpoint qualifies.

Current broad policy is a separate sensitivity only. It can have been assigned later. Exclude granular retrospective topics, free text, party seat margins, raw member IDs, voting on the eventual result and post-checkpoint actions. Committee histories, titles, party codes and corrected public records may still reflect hindsight. The model measures recorded outcomes, not legislative motives or individual vote preferences.

For each stage run exactly 12 logistic fits, comprising core alone, full model, full plus policy and nine full-model leave-one-group-out refits. Total budget 108. Minimize mean binary log loss plus 0.005/2 times squared slope norm, unpenalized intercept, zero start. Damped Newton, 80 iterations, up to 30 backtracking halvings, Armijo constant 0.0001, maximum absolute gradient at most 1e-7. Require both training classes and nonempty evaluation in both periods per stage before fitting. Stop on failure. No optimizing hyperparameters, calibration, outcome-selected features, additional fits, reranking or resampling of the population. A failed attempt is retained.

## Reporting

Report 117 and 118 separately, primary equal-period mean losses and pooled secondary metrics. Brier is mean squared probability error. Log loss clips only the log argument at 1e-15. Include expected counts, both class Briers, accuracy and confusion counts at 0.5, 10 fixed reliability bins, top 20 per period (or all if fewer), hits, precision and recall. Break ties by ascending canonical ID. Show the rate, smoothed reference, all fitted arms, all errors and scored cases. Positive omission delta means leaving the group out increased Brier. Policy sensitivity uses main minus augmented. Use 10,000 paired resamples of whole test components per target with NumPy default_rng seed 20261218, both periods retained together, invalid when a period is absent, linear 2.5th and 97.5th percentiles, at least 9,000 valid for interpretation. Save intervals for absolute and practical primary differences and each group delta. No multiple-comparison correction or confirmatory claim. Prioritize signs consistent across both periods and cautious interpretation of intervals. Explicitly flag small and single-class samples. No pooled top-20 ordering across targets.

Retain the original failure logs, inputs, model coefficients, designs and prediction seals under ignored data. Publish reproducible code, per-case derived outputs, summary, all dispositions, evidence hashes and review in the dated operations receipt. Independent replay is computational only. Do not use the dashboard to issue or replace live predictions.
