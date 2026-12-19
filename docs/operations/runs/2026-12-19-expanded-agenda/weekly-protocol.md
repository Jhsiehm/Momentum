# Weekly committee forecast v2

## Questions and pre-fit commitments

Test two changes independently on the same bill-weeks. First, does broader coverage of exact bill citations in dated schedules reduce next-week probability error when training years and representatives are fixed? Second, with expanded schedules held fixed, does extending training back through the 108th Congress improve the estimate? The primary comparison in each case is a paired reduction in Brier error. A larger positive reduction favors the change.

This is a retrospective comparison using the [weekly v1 design](../2026-12-19-stage-agenda/weekly-protocol.md) with expanded family screening and dated records. The estimates forecast recorded committee business. They cannot establish causation, whether a meeting took place as announced or whether a bill will pass. Prior analyses exposed some of these bills, source gaps and outcomes during design. No live forecast, production change or prospective release is authorized by this study.

## Population

Use only the H.R. and S. inventory selected by the [expanded source builder](../../../../scripts/expanded_source.py) for the 90-day introduction-to-activity target. Preserve its complete horizon and same-day exclusions, prior-publication screen, transitive family graph and controls for previous training and listings. Select the lexically smallest canonical bill ID within each eligible training family separately for the 115–116 and 108–116 spans. Select before constructing weeks. A representative with no eligible week has no replacement. The longer training set can therefore change individual representatives in addition to adding earlier families. Include all selected test bills. Verify no overlap of training and evaluation families.

Evaluate 117, 118 and 119 separately. Also show the subset of the 119th with `previously_scored=0`. This overlaps the full 119th. Its IDs were absent from the historical set of 32,588 test or excluded IDs assembled across stage targets and from the earlier 119th listing screen. The former set combines the earlier [stage tests](../2026-12-19-stage-agenda/test-features.tsv) and [split exclusions](../2026-12-19-stage-agenda/split.json). A related bill may still have appeared in earlier analyses. This designation does not establish blind design, prospectivity or independence.

The checkpoint is Sunday at close, beginning on the first Sunday on or after introduction and repeating weekly until either first floor consideration or first passage. If either has occurred by Sunday, no forecast is issued. Require the complete Monday–Sunday horizon to end before January 3 of the following Congress and by December 10, 2026. A first floor or passage during that horizon does not lead to dropping the forecast. A positive label requires a recorded hearing, explicit markup, committee consideration or order to report during the week and no later than that terminal day. Terminal-day committee work counts because only daily chronology is reliable here. Subcommittee referral alone cannot satisfy the target. The same bill can have several positive weeks.

## Estimates and exposure

Use the [expanded committee activity rules](actions.md) with the prior 114–119 records verified byte for byte. Prior state at Sunday close is no activity, subcommittee referral only, or at least one substantive committee event. The base cell is chamber of origin × prior state × calendar age in days (0–13, 14–41, 42–89, 90–179, 180–364, 365+). The cell's probability is `(y + 100g)/(n + 100)`, where n is the number of training bill-weeks, y their positive count and g the pooled event rate in that training span.

For a named notice require the exact bill ID, a documented availability date on or after introduction through the Saturday before the checkpoint, and a scheduled date inside the coming week. Preserve the upstream availability lag. Combine House and Senate citations. Hearing, markup and other business contribute bits 1, 2 and 4 to a three-bit mask. Multiple mentions of one kind do not increase it. Zero means no qualifying observation. Require the expanded set to include all old notices. Use no subsequent completion, postponement or attendance fields in the weekly estimates.

Within a base cell and notice mask, use `(y_mask + 10 × base)/(n_mask + 10)`. Use the exact base for a mask absent from training or a base cell containing fewer than two training masks. A zero mask can adjust the base only where both a zero and a nonzero mask occurred in training. Apply the same fixed smoothing to every newly fitted estimate. No tuning, threshold changes, weighting, substitution or updates from test outcomes.

| Estimate | Training and source |
|---|---|
| frozen | Archived v1 enhanced probability table with v1 notices, applied to the newly selected cases |
| base115 | No notice input, new 115–116 family representatives |
| old115 | Same representatives and prior notice archive |
| expanded115 | Same representatives and expanded notices |
| base108 | No notice input, new 108–116 representatives |
| expanded108 | Same 108–116 representatives and expanded notices |

The main pairs are old115 minus expanded115 (coverage) and expanded115 minus expanded108 (history). Additional descriptive pairs compare each newly fitted notice model with its corresponding base and the final expanded108 estimate with frozen v1. The frozen comparison includes changes in screening, selection and training composition. Do not attribute its entire difference to notices.

## Measurement and review

Give each eligible bill-week equal weight. Report counts, event prevalence, average forecast, Brier score (mean squared probability error), natural-log loss clipped only for logs to [1e−12, 1−1e−12], accuracy, missed events and false alarms using a positive threshold of 0.50. Report old named, expanded named, newly named and unnamed weeks, and all exact expanded masks including empty cells. The all-week estimates are primary. These subsets overlap.

For each all-week pair use 95% normal intervals with whole extended-family clusters and independently with whole Sunday-week clusters. Let d be the paired squared-loss reduction and D its mean. For each of G clusters sum d minus D across its rows, square that sum, then sum across clusters. Multiply by G/(G−1), take the square root and divide by total bill-weeks N to obtain the standard error. Use D ± 1.96 standard errors. With fewer than two clusters, omit that interval. Report observed cluster counts. Neither method simultaneously handles both dependencies, repeated shocks over time, model estimation, prior exposure, missing source coverage or multiple comparisons. Calendar weeks can contain many simultaneous meetings. No formal release or significance gate is based on these comparisons.

For each of the four evaluation groups, select the highest squared-loss miss and false alarm of expanded108. Resolve ties by canonical bill ID and then checkpoint date, both ascending. Retain empty slots without replacement. Trace the notice and event dates for every selected observation and compare reconstructed labels with the score ledger. Repeated selection across the overlapping 119th groups is possible. The sample is deliberately extreme.

## Isolation

Use [the registered script](../../../../scripts/expanded_weekly.py) and the pinned read-only container with networking disabled. The preparation pass may access dated source histories to form weekly features, windows and labels. Seal separate training totals, unlabelled feature runs and evaluation labels. Require the main registration to bind the weekly registration and verify that both registrations and implementation are on the pushed commit before fitting. Fit only with training totals. Apply the fitted tables and frozen estimates to unlabelled feature runs in a separate phase. Lock all predictions with their SHA-256 digests before mounting the held labels for scoring. Group only consecutive weeks with identical predictor values and preserve their exact outcome offsets in the scored ledger. Do not refit in a replay or overwrite a completed result. The public receipts are local cryptographic checksums without independent timestamp attestation.
