# Independent check of passage dates and early attention

December 18, 2026. A separate agent checked the [stage study](../../research/STAGE_TRENDS_20261218.md) against all six retained H.R. and S. XML archives from the 117th to 119th Congresses. The [verification script](../../../scripts/stage_examples_review.py) reads XML directly without importing the study parser. Its [case-level review](2026-12-18-stage-examples-review.json) includes every difference found by the targeted screens below, with IDs, dates and examples of administrative text. No probability or model was fitted or evaluated.

## Outcome

The corrected projection agreed on 48,907 of 48,907 records for the two chamber passage dates and the reviewed floor rule. All recognized successful source-9 passage actions had matching chamber text prefixes. The separate reconstruction matched all 31,279 analysis dispositions in the 117th and 118th. Among 27,731 at-risk records, the event flags, committee work, calendar placement and opposite-party cosponsorship matched row by row. These checks verify the implemented choices within this scope. Both implementations use the same source family, similar text rules and the same Library of Congress codes. They cannot establish that every true event was reported or that an unobserved event was absent.

| Congress | Origin | XML records | At risk | Passage in days 31–119 | No cosponsor items among at risk | Generic floor code alone | Earlier floor date from generic code | Committee flag restored |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 117 | House | 9,709 | 8,661 | 235 | 1,633 | 16 | 2 | 0 |
| 117 | Senate | 5,357 | 4,740 | 50 | 765 | 0 | 0 | 3 |
| 118 | House | 10,564 | 9,366 | 111 | 1,652 | 29 | 1 | 5 |
| 118 | Senate | 5,649 | 4,964 | 39 | 831 | 0 | 0 | 7 |
| 119 | House | 11,572 | — | — | — | 33 | 0 | — |
| 119 | Senate | 6,056 | — | — | — | 0 | 0 | — |

Day 30 and day 120 passage dates are boundary cases in the primary attention analysis. The 119th was checked for dates and procedural coding only. The two periods contain 2,398 and 2,483 at-risk records without a cosponsor item, respectively. The negative group means no qualifying record was found. Precise absence of support or complete historical coverage cannot be inferred.

## Errors and policy boundaries

- The first review of the preliminary projection identified 78 measures with a generic House floor code H8D000 and no other qualifying floor evidence, plus 3 where it produced an earlier date. For example, [H.R. 783 in the 117th](https://www.congress.gov/bill/117th-congress/house-bill/783/all-actions) has a sponsorship change. The corrected projection no longer takes that code by itself.
- The first projection also lost 15 at-risk committee flags when earlier, pre-introduction work displaced a later qualifying event in the first 30 days. Of the restored cases, zero of three had an in-window passage in the 117th and two of twelve did in the 118th. The corrected indicator requires any qualifying action between introduction and day 30, inclusive. This changed the 117th early-committee group from 127/590 to 127/593 and the 118th group from 92/797 to 94/809. The comparison groups moved from 158/12,811 to 158/12,808 and from 58/13,533 to 56/13,521.
- A separate search for concurrence language found [S. 1383](https://www.congress.gov/bill/119th-congress/senate-bill/1383/all-actions), [S. 1353](https://www.congress.gov/bill/119th-congress/senate-bill/1353/all-actions) and [S. 4668](https://www.congress.gov/bill/119th-congress/senate-bill/4668/all-actions) with both passages and motions to concur classified as floor actions, outside the formal resolving codes. This is a coverage limitation of the stated series. These cases were not added to its counts. Two appear in the [broader illustrations](2026-12-18-stage-examples.md).
- The initial scratch checker hit two setup errors before producing any counts. A local exploratory filename shadowed the standard Python select module, and some older XML records used a legacy number element. The review moved the scratch file and used the ZIP member identity plus raw XML digest. The final replay completed successfully.

## Separate arithmetic check

The reviewer also recomputed control by Congress and January 20, 2021 transition, and all 339,756 stage dispositions from the 56,626 projected cases in the [sponsorship extension](../../research/STAGE_CORRELATES_20261218.md). No differences were observed. The end-of-day, 90-calendar-day rule yielded 1,436/53,182 from introduction, 1,614/7,451 from committee, 522/565 from floor, 523/3,545 from first passage, 734/771 from second passage and 110/122 from resolving differences. These are different endpoints and different at-risk populations. For example, 3,662 same-day floor results were excluded. The 522/565 figure does not describe all bills that reached the floor.

Rebuilding the published comparison by Congress, chamber, party, session year and policy yielded 359 matched strata. There were 221 hits on 1,581 comparable chair cases and 707 hits on 23,550 distinct peer cases, with seven chair cases unmatched. Applying each peer rate to its chair count produced 43.8155843341 expected peer hits over 1,581 cases. This arithmetic check used the projected sponsor roles. It did not independently establish exact daily chair assignments or causality.

## Reproduction

From the repository root, with the original archives and the corrected projection in `data/stage-study/projection3/` and results in `data/stage-study/final/`, the XML audit can be independently rerun with the following commands.

```sh
python3 -m scripts.stage_examples_review > /tmp/momentum-stage-review-replay.json
cmp /tmp/momentum-stage-review-replay.json docs/operations/runs/2026-12-18-stage-examples-review.json
```

The study script reviewed had SHA-256 `d01a08241e3e5a713126746000839529a987a770cf3f2a3efcd012073a8dd439`. The separate review script has SHA-256 `489e3ee9eef8e25a485ad6a2bff95ab1c36557bb451b69eae57678198c06459f` and the structured review `a40117e41c0ff5b8ac0bc9bf70f4d06b8b281271f42943706582feb4b6e33f8f`. The reviewed extension script had SHA-256 `3ddab8e58039b37c64f4194b7eb9996ec10fad845fbefc0646a616289fd31e9b`. The extension arithmetic check was a separate ad hoc recount, outside the reusable XML script. There was no independent human adjudication, blind evaluation, runtime or cost estimate.
