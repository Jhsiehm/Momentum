# Legislative advancement studies

Momentum studies two distinct questions. Does a bill reach its next milestone within a fixed time, and can a forecast made before that milestone improve on a baseline? Start with the [latest paired results](../operations/runs/2026-12-19-expanded-agenda/comparisons.md). In Momentum, open **More tools → Stage backtest → Expanded committee coverage and longer training history**. This research has no effect on live forecasts or release gates.

See the [weekly committee recall comparison](../operations/runs/2026-12-19-committee-recall.md) for fixed review budgets and the [new-bill ledger](../operations/runs/2026-12-19-committee-recall/freeze.md) for first-observation research. The two tasks have different endpoints and evaluation status.

## Study register

| Date | Study and method | Main evidence | Decision |
|---|---|---|---|
| 2026-12-19 | [New-bill freeze](BILL_FREEZE_20261219.md) · first-observation research | [Fit and operation](../operations/runs/2026-12-19-committee-recall/freeze.md) · [First scan](../operations/runs/2026-12-19-committee-recall/activation.json) | Enabled locally. No new bills at activation and no prospective score. |
| 2026-12-19 | [Committee recall](COMMITTEE_RECALL_20261219.md) · one pooled weekly estimator | [Run](../operations/runs/2026-12-19-committee-recall.md) · [All rules](../operations/runs/2026-12-19-committee-recall/results.md) · [Replay](../operations/runs/2026-12-19-committee-recall/review.md) | At fixed capacity 91 → 92 of 383 events. Inconclusive. No model promotion. |
| 2026-12-19 | [Expanded committee reach and 108–119 history](EXPANDED_AGENDA_20261219.md) · 165 stage fits and six weekly estimates | [Run](../operations/runs/2026-12-19-expanded-agenda.md) · [150,565 windows](../operations/runs/2026-12-19-expanded-agenda/comparisons.md) · [Selection](../operations/runs/2026-12-19-expanded-agenda/populations.md) · [Weekly](../operations/runs/2026-12-19-expanded-agenda/weekly.md) | Keep research-only. Test on an outcome-independent future intake. |
| 2026-12-19 | [Committee agendas and political context](STAGE_AGENDA_20261219.md) · whole meeting dates held together | [Run](../operations/runs/2026-12-19-stage-agenda.md) · [104,105 windows](../operations/runs/2026-12-19-stage-agenda/comparisons.md) · [Weekly study](../operations/runs/2026-12-19-stage-agenda/weekly.md) · [Replay](../operations/runs/2026-12-19-stage-agenda/replay.md) | No 2% stage screen passed. Collect more weekly notices and train on narrower party margins before retesting. |
| 2026-12-19 | [Priority and timing](STAGE_PRIORITY_20261219.md) · ten arms, six groups, 90 and 14 days | [Run](../operations/runs/2026-12-19-stage-priority.md) · [104,129 paired windows](../operations/runs/2026-12-19-stage-priority/comparisons.md) · [Errors](../operations/runs/2026-12-19-stage-priority/errors.md) · [Audit exceptions](../operations/runs/2026-12-19-stage-priority/review-continuation.json) | No practical gain established on new families. Recheck scheduling by date and origin chamber. |
| 2026-12-19 | [Policy hierarchy](STAGE_HIERARCHY_20261219.md) · partially pooled policy, bill mechanism and title detail | [Run](../operations/runs/2026-12-19-stage-hierarchy.md) · [Topic and text evidence](../operations/runs/2026-12-19-stage-hierarchy/topics.md) | No new-family target cleared the practical gain requirement. |
| 2026-12-19 | [Policy atlas](../operations/runs/2026-12-18-policy-atlas.md) · nested labels and timing-adjusted comparisons | [Classification review](../operations/runs/2026-12-18-policy-atlas/label-review.md) | Historical base rates vary. Sparse or ambiguous labels need explicit denominators. |
| 2026-12-18 | [Stage baselines](STAGE_PROXY_BACKTEST_V1.md) · later-Congress replay and refitted omissions | [Run](../operations/runs/2026-12-18-stage-backtest.md) · [Comparisons](../operations/runs/2026-12-18-stage-backtest/comparisons.md) | The full stage model remains the main research comparator. |
| 2026-12-18 | [Historical stages and member records](../operations/runs/2026-12-18-stage-trends.md) | [Case inventory](../operations/runs/2026-12-18-stage-cases/README.md) · [Passage audit](../operations/runs/2026-12-18-passage-performance-audit.md) | Descriptive estimates and eligibility checks. No prospective paired passage accuracy established. |

## After the first recall comparison

1. Keep the first-observation ledger separate from certified day-30 work. Verify missed scans, available observation dates and retroactive action changes before adjudicating any live cohort.
2. Test notice coverage on future weeks. Of 383 events in the earlier exclusion subset, 300 had no qualifying notice. Archive first appearances and revisions, then evaluate indirect references under frozen timing rules.
3. Evaluate markup calibration and a fixed tie rule on fresh evidence. Both models encountered ties on 95 of 100 primary top-20 boundaries. Retain the reference and report equal-workload comparisons.

## Earlier recommendations after the expanded agenda study

1. **Resolve selection first.** In the 119th, all 130 scored 90-day introduction-to-passage events were on previously tested IDs. Freeze consecutive future intake before outcomes, include unresolved bills through maturity, and report whole cohorts separately from new families.
2. **Check calibration and recall.** The 119th first-time committee-week estimates expected about 888 events against 383 observed. Compare a predeclared prior for rare hearing and markup groups with the locked weekly model on new weeks. Evaluate recall at a fixed review capacity alongside probability error.
3. **Close source gaps.** A deterministic audit of 80 excluded House meetings recovered four missed bill links in one hearing. Archive first postings, changes and cancellations across all meeting titles. Separate mixed Senate business sessions from individual hearings. Collect earlier narrow majorities with equivalent metadata before interpreting control effects.

## Earlier recommendations after the first agenda study

1. **Expand the weekly notice sample.** Capture first publications, cancellations and revisions with timestamps across additional House panels. Separate business session items from adjacent hearings. Evaluate calibration and event recall on later, wholly unseen weeks before proposing an alert.
2. **Check the training range before fitting political variables.** Every [held House margin](../operations/runs/2026-12-19-stage-agenda/margin-support.tsv) fell outside its training range. Bring in narrow and tied historical Congresses and predefine a fallback for unsupported conditions. Include full Senate primary schedules and candidacy records before drawing individual conclusions.
3. **Predefine outside events.** The [four title-based comparisons](../operations/runs/2026-12-19-stage-agenda/current-events.tsv) have one to six pre-event bills each. Test an independently timestamped event feed, a frozen policy map and comparison topics before using news in a predictor.

## Earlier hypotheses from the priority study

These hypotheses arose **after** examining the results. None is a new validated model. Freeze fresh evidence and a decision rule before testing.

1. **Hold out committee meeting dates together.** The [agenda comparison](../operations/runs/2026-12-19-stage-agenda.md) tested this lead. Eleven House introductions with same-day subcommittee referrals produced their next action in two batches, each five days later. [All 13 flagged introductions](../operations/runs/2026-12-19-stage-priority/cluster-cases.tsv) include two Senate calendar entries. Predict on disjoint meeting dates, cluster by panel and date as well as bill family, and separate simple referrals from posted hearing notices.
2. **Separate House and Senate routes after first passage.** [House posting coverage](../operations/runs/2026-12-19-stage-priority/cluster-summary.tsv) is strongly associated with chamber of origin and routine procedure. Test incremental value within chamber and procedure, using publication snapshots and an independently collected Senate series where available.
3. **Test short-horizon calendar calibration across election cycles.** Estimate effects on consecutive complete Congresses. Compare the fixed post-election proxy to dated sitting days and publicly announced adjournments. Evaluate event recall as well as loss. Zero post-election events in 179 new introduction windows limits inference.
4. **Separate political affinity from reciprocity.** [Matched stall estimates](../operations/runs/2026-12-19-stage-priority/reciprocity.tsv) lose many bills without comparable controls. Compare within sponsor, prior shared committees, policy and voting affinity. Predefine minimum overlap and a variance check. Treat mutual cosponsorship as observable collaboration. Individual exchanges would require separate corroboration.
5. **Audit labels and numerics before the next test.** Preserve timestamped bill versions, prior-day public actions and item revisions. Predeclare a zero-variation check and a numerical tolerance after the [two spurious notice flags](../operations/runs/2026-12-19-stage-priority/execution/review.txt). Keep both original flags and every failed audit available.
