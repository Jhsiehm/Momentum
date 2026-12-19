# Legislative advancement studies

Momentum studies two distinct questions. Does a bill reach its next milestone within a fixed time, and can a forecast made before that milestone improve on a baseline? Start with the [latest paired results](../operations/runs/2026-12-19-stage-priority/comparisons.md). In Momentum, open **More tools → Stage backtest → Priority, scheduling and coalition results**. This research has no effect on live forecasts or release gates.

## Study register

| Date | Study and method | Main evidence | Decision |
|---|---|---|---|
| 2026-12-19 | [Priority and timing](STAGE_PRIORITY_20261219.md) · ten arms, six groups, 90 and 14 days | [Run](../operations/runs/2026-12-19-stage-priority.md) · [104,129 paired windows](../operations/runs/2026-12-19-stage-priority/comparisons.md) · [Errors](../operations/runs/2026-12-19-stage-priority/errors.md) · [Audit exceptions](../operations/runs/2026-12-19-stage-priority/review-continuation.json) | No practical gain established on new families. Recheck scheduling by date and origin chamber. |
| 2026-12-19 | [Policy hierarchy](STAGE_HIERARCHY_20261219.md) · partially pooled policy, bill mechanism and title detail | [Run](../operations/runs/2026-12-19-stage-hierarchy.md) · [Topic and text evidence](../operations/runs/2026-12-19-stage-hierarchy/topics.md) | No new-family target cleared the practical gain requirement. |
| 2026-12-19 | [Policy atlas](../operations/runs/2026-12-18-policy-atlas.md) · nested labels and timing-adjusted comparisons | [Classification review](../operations/runs/2026-12-18-policy-atlas/label-review.md) | Historical base rates vary. Sparse or ambiguous labels need explicit denominators. |
| 2026-12-18 | [Stage baselines](STAGE_PROXY_BACKTEST_V1.md) · later-Congress replay and refitted omissions | [Run](../operations/runs/2026-12-18-stage-backtest.md) · [Comparisons](../operations/runs/2026-12-18-stage-backtest/comparisons.md) | The full stage model remains the main research comparator. |
| 2026-12-18 | [Historical stages and member records](../operations/runs/2026-12-18-stage-trends.md) | [Case inventory](../operations/runs/2026-12-18-stage-cases/README.md) · [Passage audit](../operations/runs/2026-12-18-passage-performance-audit.md) | Descriptive estimates and eligibility checks. No prospective paired passage accuracy established. |

## Leads for a future registration

These hypotheses arose **after** examining the results. None is a new validated model. Freeze fresh evidence and a decision rule before testing.

1. **Hold out committee meeting dates together.** Eleven House introductions with same-day subcommittee referrals produced their next action in two batches, each five days later. [All 13 flagged introductions](../operations/runs/2026-12-19-stage-priority/cluster-cases.tsv) include two Senate calendar entries. Predict on disjoint meeting dates, cluster by panel and date as well as bill family, and separate simple referrals from posted hearing notices.
2. **Separate House and Senate routes after first passage.** [House posting coverage](../operations/runs/2026-12-19-stage-priority/cluster-summary.tsv) is strongly associated with chamber of origin and routine procedure. Test incremental value within chamber and procedure, using publication snapshots and an independently collected Senate series where available.
3. **Test short-horizon calendar calibration across election cycles.** Estimate effects on consecutive complete Congresses. Compare the fixed post-election proxy to dated sitting days and publicly announced adjournments. Evaluate event recall as well as loss. Zero post-election events in 179 new introduction windows limits inference.
4. **Separate political affinity from reciprocity.** [Matched stall estimates](../operations/runs/2026-12-19-stage-priority/reciprocity.tsv) lose many bills without comparable controls. Compare within sponsor, prior shared committees, policy and voting affinity. Predefine minimum overlap and a variance check. Treat mutual cosponsorship as observable collaboration. Individual exchanges would require separate corroboration.
5. **Audit labels and numerics before the next test.** Preserve timestamped bill versions, prior-day public actions and item revisions. Predeclare a zero-variation check and a numerical tolerance after the [two spurious notice flags](../operations/runs/2026-12-19-stage-priority/execution/review.txt). Keep both original flags and every failed audit available.
