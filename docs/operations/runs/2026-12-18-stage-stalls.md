# What happened after one chamber passed a bill?

**Of 1,000 recently passed bills from completed Congresses, 304 had a second passage record and 696 did not.** The receiving chamber recorded a clear adverse floor vote on just three of the 696 under the checks below. In 555 of the 696 (79.7%), the last recognized receiving step was a Senate committee referral or a hold at the House desk. Five source histories explicitly describe another legislative vehicle. A bill can stop moving under its original number even when Congress enacts its provisions elsewhere.

This December 18, 2026 examination of the [completed first-passage cohort](../../research/STAGE_TRENDS_20261218.md) was requested after preliminary results were visible. It is a targeted, retrospective review with no new forecast, model fit, causal test or adjustment to the original stage labels. The [per-bill ledger](2026-12-18-stage-stalls.tsv) keeps the first-passage date, terminal pattern, supporting date and description, latest action date and type, links to enacted relatives, and Congress.gov actions page for every case. The [review code](../../../scripts/stage_stalls.py) reads each underlying XML record.

## Selection and observed patterns

The completed cohort selects the 1,000 distinct H.R. and S. bills most recently recording a first passage in Congresses through the 118th, with the original study’s deterministic within-day ordering. Of 677 House-origin bills, 492 did not show second passage (72.7%). Of 323 Senate-origin bills, 204 did not show second passage (63.2%). The 696 include 34 from the 117th and 662 from the 118th. No ongoing 119th bills enter this review. The parent study’s separate House-passage and Senate-passage cohorts overlap and are not added here.

| Last recognized step or stronger evidence | House origin | Senate origin | All | Share of 696 |
|---|---:|---:|---:|---:|
| Senate committee referral | 353 | 0 | 353 | 50.7% |
| Held at the House desk | 0 | 202 | 202 | 29.0% |
| Senate calendar placement | 69 | 0 | 69 | 9.9% |
| Receipt with no further receiving step found | 47 | 1 | 48 | 6.9% |
| No receiving step identified | 14 | 0 | 14 | 2.0% |
| Explicit transfer into another vehicle | 4 | 1 | 5 | 0.7% |
| Senate hearing | 2 | 0 | 2 | 0.3% |
| Senate passage failed | 1 | 0 | 1 | 0.1% |
| Senate cloture failed | 1 | 0 | 1 | 0.1% |
| Senate tabled the motion to proceed | 1 | 0 | 1 | 0.1% |
| **Total** | **492** | **204** | **696** | **100%** |

Percentages are rounded. Of the 696, 159 had first passage no more than 30 calendar days before the January 3 boundary, 34 had 31–90 days and 503 had over 90. Their denominators among the original 1,000 were 228, 56 and 716, respectively. These are calendar differences. Available floor days, agenda pressure, political intent and reasons for inaction are unknown.

## What the adverse votes show

- [H.R. 662](https://www.congress.gov/bill/118th-congress/house-bill/662/all-actions) failed Senate passage on November 1, 2023, 43–53, under an order requiring 60 affirmative votes. This is the one explicit receiving-chamber defeat on passage.
- [H.R. 7024](https://www.congress.gov/bill/118th-congress/house-bill/7024/all-actions) received 48–44 on August 1, 2024, on cloture on the motion to proceed. Cloture was not invoked. The later item is a motion to reconsider that vote.
- [H.R. 6126](https://www.congress.gov/bill/118th-congress/house-bill/6126/all-actions) had its motion to proceed tabled by the Senate, 51–48, on November 14, 2023. The pending cloture motion became moot. Counting this as failed cloture or a final passage vote would give the wrong reason.

The two hearing cases are [H.R. 2717](https://www.congress.gov/bill/118th-congress/house-bill/2717/all-actions) and [H.R. 2811](https://www.congress.gov/bill/118th-congress/house-bill/2811/all-actions). A hearing may be the final recorded receiving step after calendar placement. The other categories are observations about the latest recognizable procedure. Committee inaction, a leadership decision, the sponsor’s preferences, lack of votes and explicit rejection cannot be treated as equivalent.

## Other vehicles and related measures

The House rule governing [H.R. 8034](https://www.congress.gov/bill/118th-congress/house-bill/8034/all-actions), [H.R. 8035](https://www.congress.gov/bill/118th-congress/house-bill/8035/all-actions), [H.R. 8036](https://www.congress.gov/bill/118th-congress/house-bill/8036/all-actions) and [H.R. 8038](https://www.congress.gov/bill/118th-congress/house-bill/8038/all-actions) packaged their House-passed texts in [H.R. 815](https://www.congress.gov/bill/118th-congress/house-bill/815/all-actions). The four originals were tabled April 23, 2024. The combined vehicle became [Public Law 118-50](https://www.govinfo.gov/app/details/PLAW-118publ50) the next day. Separately, on July 27, 2023 the Senate recorded incorporating [S. 2226](https://www.congress.gov/bill/118th-congress/senate-bill/2226/all-actions) in [H.R. 2670](https://www.congress.gov/bill/118th-congress/house-bill/2670/all-actions) and postponed the original indefinitely. H.R. 2670 became [Public Law 118-31](https://www.govinfo.gov/app/details/PLAW-118publ31). These steps do not establish that every provision survived later amendments.

A second, overlapping review of explicitly linked H.R. and S. bills found 54 cases with an enacted “Related bill” including the five above, and six more with an enacted “Identical bill” relationship. These six were S. 2514 → H.R. 7872, H.R. 537 → S. 91, H.R. 6248 → S. 4107, S. 499 → H.R. 1105, S. 305 → H.R. 1096 and S. 758 → H.R. 1568, all in the 118th. The linked law numbers were checked against the target XML. Relationships apply to recorded versions. Neither tag verifies substantive equivalence at enactment. The 636 remaining cases had no such qualifying link in this screen. No comprehensive text comparison was attempted.

## How the source review worked

The code checks bill and cohort hashes, confirms originating passage and the absence of a recognized second passage, and scans actions from the first-passage day inclusively. It gives the observable vote and explicit alternate-vehicle cases priority, then uses reverse source order to identify the latest receiving step, including same-day receipt. Source phrasing is specific to this sample. In the preliminary screen [H.R. 8282](https://www.congress.gov/bill/118th-congress/house-bill/8282/all-actions) and [H.R. 6976](https://www.congress.gov/bill/118th-congress/house-bill/6976/all-actions) were recorded as receipt only. Each had a separate later reading and referral. Recognizing that wording changed referral from 351 to 353 and receipt alone from 50 to 48. Preliminary outputs remain local. This was an after-inspection coding correction.

Separately counting the literal latest actions yielded 349 full-committee referrals, 202 desk holds, 68 calendar placements, 47 receipts, 9 motions to reconsider tabled, 6 subcommittee referrals, 4 bills tabled, 3 technical corrections, 2 hearings and one each for title amendment, corrected printing, reconsideration motion filed, moot cloture, printing ordered and passage failed. The six late subcommittee entries were House records on H.R. 2, 485, 497, 589, 1108 and 3033. They are not Senate committee steps. Late technical processing on H.R. 3843 likewise does not supersede a Senate referral. The 14 without an identified receiving step were H.R. 1, 589, 1023, 1163, 3799, 4367, 4691, 5378, 5947, 6046, 7176, 8361, 8752 and 9488, all in the 118th. Tabling a reconsideration motion after approval does not table the underlying bill.

All 696 source hashes and identities were retained. The targeted review screened all 696 and inspected the unusual procedural and transfer cases. It did not commission a separate human reading of every action, determine exact historical publication times, certify complete negatives or measure cost. Historical source revisions, unrecorded holds, alternative vehicles and the late-session selection limit interpretation.

## Replay

Use the retained [source archives](2026-12-18-stage-sources.md) and the original runtime outputs. The script compares outputs byte for byte when the files exist. Normal and optimized Python produced identical outputs.

The five [supplementary tests](../../../tests/test_stage_role_audit.py) passed under normal and optimized Python. They check separate receipt and referral events, tabling of reconsideration, second-passage exclusion, ambiguous party switches and withdrawal or rejoining counts. These are synthetic logic checks. They do not establish historical completeness.

```sh
python3 -m unittest tests.test_stage_role_audit -v
python3 -O -m unittest tests.test_stage_role_audit -v
python3 -m scripts.stage_stalls
python3 -O -m scripts.stage_stalls
```

| Item | SHA-256 |
|---|---|
| Review script | `455d9168db68c811fe4934db75220b7f6638a0f8b5672dc3c179a1df55ee55a5` |
| Input bills | `9627b65105b6c7844439e212e70008fa87b56650a9328d61004cd78f94d0e29f` |
| Input memberships | `5b2f446821083c757002adfc215e7c798135d621937b84f7989f87fe8e2d1c4d` |
| [Public case log](2026-12-18-stage-stalls.tsv) | `072d691127fa8a024fde737fde254d09fe468a18ea1c7d68463750356cacf8e7` |
| [Local latest-action detail](../../../data/stage-study/stalls.json) | `66ccfc44b0eb30c179faa2d88b1041574ddfa5171e146b6834e6c361859528e9` |
