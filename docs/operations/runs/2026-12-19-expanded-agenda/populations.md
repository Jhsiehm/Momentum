# Coverage, exclusions and forecasting populations

The input universe is **144,388 H.R. and S. IDs** across the 108th–119th Congresses. The [24 bulk archive and projection hashes](inputs/extracted-manifest.json), [parsed counts](inputs/extracted-counts.json), [source manifest](inputs/source-manifest.json) and [selection ledger](inputs/source-families.tsv) account for the input universe. No resolutions are in scope. Earlier than the 108th, we could reconstruct seats but could not obtain the same bill, parent and date schema. See [political context](control.md) and [dated actions](actions.md).

## Selection

The [protocol](../../../research/EXPANDED_AGENDA_20261219.md) fixes cutoffs, features and chronological order. The graph includes relatives in other Congresses regardless of the target. Graph membership determines eligibility and clustering. Earlier member and coalition histories can still refer to related work. This is a restriction on fitting and selection of bill examples, not a claim of wholly unfamiliar topics, members or historical context.

| Congress | Inventory | Prior-publication family | Frozen training family | Earlier listing | Test role | At least one eligible window | Windows |
|---|---:|---:|---:|---:|---:|---:|---:|
| 117 | 15,066 | 3,158 | 19 | 0 | 11,889 | 11,740 | 38,138 |
| 118 | 16,213 | 3,104 | 23 | 0 | 13,086 | 13,055 | 41,832 |
| 119 | 17,628 | 1,803 | 190 | 1,483 | 14,152 | 14,147 | 43,136 |

The earlier 114th inventory has 10,074 IDs. Remove 521 with a prior-publication relative and 1,515 with a 117th–119th relative. Of the 8,038 left, 8,029 have a window, contributing 27,459. The 114th is a separate earlier test. All 114th relatives are purged from that fit. Its outcomes are used only in later phases after its own lock. The old 115th–116th predictor cannot serve as a temporal comparator in 114.

Of the 14,152 accepted 119th IDs, 6,134 had no prior stage-test flag. Removing five without windows leaves **6,129 first-time IDs and 18,478 windows**. The other 8,018 IDs supply 24,658 windows. Before eligibility, only 42 first-time IDs in 36 components had no prior evaluation relative. The stricter subset covers **37 IDs and 104 windows**. Only 34 survive for each introduction test with 90-day horizons, 33 for the day-30 test and three for the 14-day introduction test. There is no strict evidence after committee, at floor or after passage. An ID can be unseen during fitting and still be very similar to an earlier test ID.

[Selection reasons by Congress and stage](inputs/source-counts.json) cover stage absence, prior or same-day advancement, short or immature windows, reserved numbers, date boundaries, unavailable sponsor or source records and target-specific exclusions. Those counts describe source construction before representative selection. The [fixed partition](inputs/fixed-counts.json) resolves each training target by family. Counts by stage can overlap. The union of all four held Congresses contains **46,971 distinct IDs and 150,565 windows**.

| Phase | Training range | Training windows | Training families | Held range | Test windows | Test families | Latest training group date | First held group date |
|---|---|---:|---:|---|---:|---:|---|---|
| Early | 108–113 | 137,991 | 30,100 | 114 | 27,459 | 6,373 | 2014-12-16 | 2015-01-06 |
| Static | 108–116 | 205,445 | 44,375 | 117–119 | 123,106 | 22,668 | 2020-12-18 | 2021-01-04 |
| Rolling | 108–118 | 246,747 | 55,287 | 119 | 43,136 | 11,300 | 2024-12-19 | 2025-01-03 |

[Partition counts](partition-counts.json) use recorded and named planned dates, or a fallback checkpoint when neither exists. A later planned meeting can enter an evaluation cluster, including dates through December 14, 2026, while all outcomes still end by December 10. Dates outside the forecast window never change the label. The model receives only the checkpoint-visible calendar fields. Overlap is prohibited within each phase across training and test. The same 119th opportunities are evaluated by both static and rolling arms, and are counted once in totals.

## Parent committee coverage

The [roster](committee-coverage.json) covers 49 current and eight historical parent bodies, including special, select, joint, caucus and commission codes from the [pinned snapshot](https://github.com/unitedstates/congress-legislators/tree/97261713f5dcd1b846050130cea77eded642268b). Each code has a [row in every Congress](committee-coverage.tsv), including zeroes. A zero can reflect an inactive body or missing evidence. Historical renames use the latest available label for that code. The coverage flags are not estimates of calendar completeness.

| Bodies | Roster | Initial association | Dated work | Hearing | Markup | Planned day | Named, v1 | Named, expanded |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| House | 31 | 21 | 19 | 18 | 19 | 27 | 1 | 19 |
| Senate | 21 | 18 | 20 | 20 | 18 | 20 | 15 | 17 |
| Joint | 5 | 0 | 1 | 1 | 0 | 4 | 0 | 0 |
| Total | 57 | 39 | 40 | 39 | 37 | 51 | 16 | 36 |

Introduced counts use unique bills with an initial recorded referral or original measure report, excluding 3,018 IDs without a mapped initial association. Work, hearing and markup counts use unique bills with the respective dated activity for that parent, even if originally associated elsewhere. Four work records have no assignable parent. Scheduled counts use distinct parent and planned day. Named counts use unique bills linked to the event's parent during their term and after introduction. One link outside a bill's life was dropped. Multiple parents can be associated with a bill or meeting, so parent counts are not additive.

The [House archive](house.md) grew from 1,242 to 6,086 named bill–meeting links across 4,835 distinct bills. The [Senate archive](senate.md) grew from 2,570 to 4,110 links across 2,869 bills. Many have too little lead or fall far from a stage checkpoint. One of 80 sampled excluded House meetings contained four timely references. Some Senate entries combine business and hearings. The model does not infer that each named bill received the stated meeting type.

### 119th calendar evidence at forecast time

| Checkpoint and target | Windows | Named v1 | Named expanded | Panel v1 | Panel expanded |
|---|---:|---:|---:|---:|---:|
| Introduction → next | 13,092 | 0 | 0 | 985 | 1,626 |
| Committee → next | 1,299 | 0 | 6 | 128 | 244 |
| Floor → origin passage | 40 | 0 | 0 | 4 | 7 |
| First → second passage | 326 | 0 | 0 | 24 | 65 |
| Both → law | 33 | 0 | 0 | 2 | 3 |
| Resolving → law | 5 | 0 | 0 | 0 | 0 |
| Introduction → origin passage | 13,115 | 0 | 0 | 986 | 1,628 |
| Committee → origin passage | 1,299 | 0 | 6 | 128 | 244 |
| Day 30 → origin passage | 12,826 | 4 | 19 | 851 | 1,423 |
| Introduction → next, 14 days | 1,019 | 0 | 0 | 37 | 74 |
| Committee → next, 14 days | 82 | 0 | 0 | 1 | 2 |

A bill cannot have an eligible direct notice at introduction under the strict availability rule. Improved introduction predictions could reflect committee-level calendars or changes in learned coefficients. [Weekly forecasts](weekly.md) allow a bill to be scored again closer to a meeting.
## Why no early passage events appeared in first-time 119th IDs

This section is a **post-score diagnostic**. It uses the unaltered risk rules on all 17,628 119th records and reports enrollment and positive counts before and after exposure filters. No probability, fit, threshold or cohort definition changed. The [code](../../../../scripts/diagnose_expanded_selection.py) verifies the normalized file and case digests. The [complete output](selection-audit.tsv) contains 66 stage-by-selection groups. Host and optimized, network-disabled Docker results matched at SHA-256 `65f8fde2e85551f2e1603b54e7aaa873e7a86e47eb4635cd77ba2046335c381e`.

| Window | All eligible | Events | Scored | Events | First-time scored | Events |
|---|---:|---:|---:|---:|---:|---:|
| Introduction → next | 15,646 | 1,394 | 13,092 | 899 | 5,861 | 172 |
| Introduction → origin passage | 15,690 | 309 | 13,115 | 130 | 5,874 | 0 |
| Committee → next | 2,074 | 352 | 1,299 | 169 | 329 | 0 |
| Day 30 → origin passage | 15,330 | 297 | 12,826 | 128 | 5,828 | 0 |

Of 309 observed introduction-to-origin passages, 142 were in the previously listed exclusion, 36 in prior-publication families, one in a prior training family and all remaining 130 among previously scored IDs. Earlier lists included the [stage examples](../2026-12-18-stage-examples.json) and [bills selected by milestone](../2026-12-18-stage-cases/stages.tsv), as shown in the [historical builder](../../../../scripts/stage_hierarchy_inputs.py). The 716 excluded, previously listed and otherwise eligible bills had a 19.8% event rate. The 7,241 repeat IDs had a 1.8% event rate. The 5,874 first-time IDs had zero. Restricting exposure disproportionately removed advancing bills. The joint 119th test also has a much lower observed event share than the entire eligible census. These samples cannot estimate general prospective accuracy.

The correct follow-up is to freeze forecasts on all eligible future checkpoints before observing outcomes or sampling by subsequent stage. Never select a prospective test on whether a bill was mentioned in an outcome-based casebook. Retain a screened family-disjoint analysis as a separate sensitivity check.

```sh
.venv/bin/python -B -m scripts.diagnose_expanded_selection data/selection-replay.tsv
cmp data/selection-replay.tsv docs/operations/runs/2026-12-19-expanded-agenda/selection-audit.tsv
```
