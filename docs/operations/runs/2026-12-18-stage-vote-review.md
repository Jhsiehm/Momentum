# Independent vote-history and sponsor comparison checks, December 18, 2026

**All 8,484,910 retained Voteview positions, all 53,182 bill-level prior assignments and all 40 rates reconciled.** A separate SQL reconstruction confirmed all 120 numeric cells in the 10 matched comparisons. These checks establish reproducibility from the supplied sources. They do not measure prediction accuracy, establish that every vote was captured or show that party agreement caused a bill to pass.

## Scope and independence

The [member history plan](../../research/STAGE_MEMBER_HISTORY_20261218.md) asks how prior sponsor experience and peer voting relate to passage in the next Congress. The [supplemental match plan](../../research/STAGE_MEMBER_MATCH_20261218.md) was written after the raw associations were known. This is an exploratory audit of the second extraction, `voting2`. The first extraction was interrupted during processing to handle presidential positions and decimal-form identifiers. Its partial archive was excluded. The review used no forecasts, sealed outcomes, model training or tuning.

The [vote reviewer](../../../scripts/stage_vote_review.py) imports no project code. It reads the same 56 source files as the [producer](../../../scripts/stage_voting_history.py), using [Voteview’s member identifiers](https://voteview.com/articles/data_help_members) and [cast codes](https://voteview.com/articles/data_help_votes). It joins members directly on Congress, chamber and ICPSR ID. The [service audit](2026-12-18-stage-members.md) describes source gaps, alternate IDs and the distinction between party and caucus. The review compares each exported data row to a newly constructed line, including the bill ID, date, member ID, choice, sample flag, passage flag and peer agreement. It also checks the member and period counts, every reported vote total, every official key and each prior classification. The audit unpacks the same published source revisions, so it cannot detect every shared upstream error. No independent human review of every vote was attempted.

- **Positions.** The 106th through 119th files contained 8,502,985 rows, of which 18,075 were presidential positions. There were 622,405 raw rows with a decimal-zero suffix on the identifier. No remaining rows were unmatched or repeated for a member on the same roll. The 8,484,910 retained records comprise 5,228,215 yeas, 2,912,562 nays, 4,776 present and 339,357 not voting. Codes for paired or announced positions were absent. The 7,690 member–Congress–chamber summaries cover 1,570 members with positions. All 1,573 service-roster members are retained in the person totals.
- **Questions.** The snapshot contains 17,395 House and 9,557 Senate rolls. In both chambers the last dated Voteview row was December 17, 2026. This check excludes any separately collected official supplement. Among H.R. and S. questions the reviewer inspected all wording variants containing “pass”. The 27 direct variants identified 5,132 passage or suspend-and-pass questions. Seven veto-override variants accounting for 20 rolls were excluded. An earlier parsing check had identified 62 suspension variants omitted by the initial pattern, including 58 in the 106th House and four in the 107th. The second extraction includes them. The review rule relies on this snapshot's wording and should be reinspected before reuse.
- **Peer agreement.** Of 2,056,158 direct-question positions, 1,960,417 were actual yeas or nays. For Democratic and Republican members the reviewer subtracted the member's own choice and compared counts on that side with the other side among party peers. Ties and absent majorities yield no comparison. The archive contains 1,847,473 agreements in 1,957,106 usable comparisons. This measures a recorded choice relative to same-party peers present for the question. It cannot measure preferences on unrecorded questions.
- **Bill links.** Of 7,284 selected bill IDs, 1,575 have a linked Voteview roll and 1,465 have a direct roll. There were 7,403 selected rolls covering 2,270,423 individual records. Of these, 1,704 were direct rolls covering 645,289 records. Joining on Congress, chamber, session, clerk number and bill yielded 3,264 aligned dates and four differing dates. The remaining 3,267 selected rolls appear only in Voteview against this action index and 868 predate the 108th. No selected official bill–roll key was absent from the Voteview match. All 1,704 selected direct rolls were either exact date matches (1,549) or pre-108th (155). An absent roll is not evidence of an individual vote, objection or abstention.
- **Exceptions.** The [public exception file](2026-12-18-stage-cases/vote-exceptions.json) lists all 785 differences between individual tallies and source roll headers, 464 in the 110th House and 321 in the 111th. Zero were direct-passage questions. A separate source check attributed the excesses to delegate and resident commissioner positions. This reviewer reproduced all 785 mismatches without changing the source. It relied on the extracted official index, without re-reading every source XML file.

The five differing dates across the full index are below. Each pair refers to a matching bill and clerk key. The 108th Senate example is outside the selected bill sample. No inferred explanation was used to change a date.

| Bill | Chamber, session, clerk roll | Voteview | Action index |
| --- | --- | --- | --- |
| S. 1, 108th | Senate 1, 262 | 2003-06-26 | 2003-06-27 |
| H.R. 4853, 111th | House 2, 647 | 2010-12-17 | 2010-12-16 |
| H.R. 195, 115th | Senate 2, 14 | 2018-01-19 | 2018-01-20 |
| H.R. 2882, 118th | Senate 2, 105 | 2024-03-22 | 2024-03-23 |
| H.R. 82, 118th | Senate 2, 337 | 2024-12-20 | 2024-12-21 |

## Previous Congress and subsequent passage

The reviewer independently counted previous-Congress introductions and originating-chamber passages from eight bill projections in the 114th–117th, excluding reserved numbers and rows lacking a sponsor. It combined voting comparisons across chambers by Bioguide ID. The resulting groups use exact fractions and the immediately preceding Congress. Historical first-passage labels came from the existing [opportunity cohort](2026-12-18-stage-cases/opportunities.tsv). First passage here means the same bill passed its originating chamber on days 1–90 after introduction. The replay did not reassess the semantics or completeness of these labels. Of 56,626 source bills there were 53,182 eligible cases and 1,436 events (2.70%). The groups below partition the same cases twice. Percentages are events divided by bill opportunities, without weighting by sponsor.

| Prior measure and band | 115th | 116th | 117th | 118th | Pooled | Pooled 95% Wilson |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Passage, no prior bills | 75/983 (7.63%) | 69/1,786 (3.86%) | 30/1,346 (2.23%) | 28/1,623 (1.73%) | 202/5,738 (3.52%) | 3.07%–4.03% |
| Passage, none passed | 36/2,339 (1.54%) | 64/2,772 (2.31%) | 17/1,966 (0.86%) | 57/3,728 (1.53%) | 174/10,805 (1.61%) | 1.39%–1.87% |
| Passage, positive below 10% | 85/3,697 (2.30%) | 86/4,707 (1.83%) | 110/7,269 (1.51%) | 57/7,391 (0.77%) | 338/23,064 (1.47%) | 1.32%–1.63% |
| Passage, at least 10% | 330/3,530 (9.35%) | 143/4,012 (3.56%) | 169/3,574 (4.73%) | 80/2,459 (3.25%) | 722/13,575 (5.32%) | 4.95%–5.71% |
| Agreement, fewer than 10 votes | 75/1,119 (6.70%) | 70/2,108 (3.32%) | 31/1,583 (1.96%) | 28/1,839 (1.52%) | 204/6,649 (3.07%) | 2.68%–3.51% |
| Agreement, below 90% | 27/1,292 (2.09%) | 26/1,696 (1.53%) | 26/2,662 (0.98%) | 45/3,682 (1.22%) | 124/9,332 (1.33%) | 1.12%–1.58% |
| Agreement, 90% to below 95% | 61/2,434 (2.51%) | 54/2,740 (1.97%) | 29/1,822 (1.59%) | 62/2,769 (2.24%) | 206/9,765 (2.11%) | 1.84%–2.41% |
| Agreement, at least 95% | 363/5,704 (6.36%) | 212/6,733 (3.15%) | 240/8,088 (2.97%) | 87/6,911 (1.26%) | 902/27,436 (3.29%) | 3.08%–3.51% |

Every [case assignment](2026-12-18-stage-cases/prior-history.tsv) was checked against source-derived counts in the extraction. For all [40 rates](2026-12-18-stage-cases/prior-rates.tsv) the reviewer verified event counts, denominators and percentages, then checked both interval endpoints by inverting the binomial score equation. Those descriptive intervals ignore clustering by sponsor, bill family and Congress. The distribution of bills across sponsors and periods changes substantially. The raw results do not support a uniform effect across Congresses.

## Independent check of the supplemental match

The [SQL reviewer](../../../scripts/stage_match_review.py) used only the public opportunity and prior-history tables to reconstruct the [reported comparisons](2026-12-18-stage-cases/member-match.tsv). All 53,182 records matched on bill, sponsor, outcome and immediately preceding Congress. For each contrast we preserved all categories of Congress, chamber, party, chamber control, session, quarter, policy, initial chair status and the other measure's band. The lower group's rate was averaged over supported strata using upper-group bill counts as weights. All 120 reported numeric cells reconciled at an absolute and relative tolerance of 1e-12. Normal and optimized Python runs returned identical counts.

| Prior contrast | Other bands omitted | Supported / total strata | Supported upper | Supported lower | Unmatched upper / lower | Upper vs weighted lower | Gap in percentage points, 115th / 116th / 117th / 118th | Pooled gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| At least 10% passage vs none | 28,802 | 1,816 / 6,569 | 392/8,194 | 87/5,641 | 5,381 / 5,164 | 4.78% vs 1.94% | +5.20 / +2.08 / +2.78 / +0.90 | +2.84 |
| At least 95% agreement vs below 90% | 16,414 | 1,709 / 8,592 | 165/7,011 | 78/5,735 | 20,425 / 3,597 | 2.35% vs 1.97% | −0.27 / +1.14 / +0.28 / −0.03 | +0.39 |

The sponsor passage gap was positive in all four comparisons. Party agreement changed direction across periods. Only 7,011 of 27,436 high-agreement observations contributed to the latter comparison. Missing overlap, changes in chair or party status, salience, procedure, historical availability and dependence among bills limit comparisons. The unweighted lower event fraction and the standardized lower rate answer different questions. No matched uncertainty intervals or causal effects were estimated.

## Reproduction and evidence

From the repository root, the SQL audit requires only the checked-in TSVs. The full replay requires the original local inputs, source versions and the retained [second extraction](../../../data/stage-study/voting2/summary.json). It checks all 65 recorded input hashes, all seven extraction outputs, and the eight previous-Congress projections against their index. The [public manifest](2026-12-18-stage-cases/vote-summary.json) contains all 72 primary digests, including the original runner and plan. Local files and the [full replay result](../../../data/stage-study/vote-review-v2.json) remain under ignored runtime storage. No cost or runtime measurement was collected.

```sh
python3 -m scripts.stage_match_review
python3 -O -m scripts.stage_match_review
python3 -m scripts.stage_vote_review data/stage-study/voting2
python3 -O -m scripts.stage_vote_review data/stage-study/voting2
```

| Evidence | SHA-256 |
| --- | --- |
| Voteview extraction manifest | `5dbea9f99ca713583cf474104d7b1892c110e69f00f1811ff19c87a792abe60a` |
| Vote reviewer | `c7bf6161d00880b92b67bab1daf7cd7614c421cf901692a0cb46317ed7818f4f` |
| Full replay result | `34c4acb25ef3e2d3bf2f20d07791674d665b90e860872f89f557a305c00f8993` |
| SQL reviewer | `d4179b88965fec1160fd8a8e1cb2e7234063e7cd1c125c3806fc810aa4379cbe` |
| Match plan | `c3eaaf1a44fec5e43e2392be99d4982fad582a09c4d7458f402a6f04c42a2cec` |
| Opportunities | `939930e72fd6ed8ae23d94ae99a848e3d975c324eb5437bb9092d7f74dfcd9e6` |
| Prior history | `4f3757807686f7e372ce546cb9a1ec2a40e2a7ac6ab28297ebb93575fda1200e` |
| Prior rates | `08ac6d4860dd07bdfca1941048de8ee48978eedfb3d7b3ab3b37edd857668905` |
| Matched results | `1f2996318a727c8ecc8134da7e87014acf692843603b35eee796a36982aee0be` |
