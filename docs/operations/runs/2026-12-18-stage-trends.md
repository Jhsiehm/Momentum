# Bill advancement, sponsor history and observed vote behavior

**December 18, 2026 · Momentum at c52f312e750258799c4a048be3a51e5cf637161f.** Momentum had zero eligible paired forecasts for originating-chamber passage. In a separate retrospective study, 1,436 of 53,182 eligible introductions recorded passage in that chamber within the next 90 days. Early committee work, a sponsor who chaired a receiving committee and a sponsor's previous passage history warrant prospective testing. Voting with one's party gave a much smaller and less stable difference after matching. The project issued no forecasts, trained no real model, opened no sealed evaluation, certified no negative label and made no model or protocol change.

## Question and interpretation

How well can Momentum predict passage today, how often have bills advanced from each stage, where did movement stop, and what information about sponsors or Congress might help a future forecast? We separated a read-only score replay, a snapshot of current legislation, retrospective comparisons with fixed calendar windows and a member-history follow-up. The [stage plan](../../research/STAGE_TRENDS_20261218.md), [covariate and correction plan](../../research/STAGE_CORRELATES_20261218.md), [member-history plan](../../research/STAGE_MEMBER_HISTORY_20261218.md) and [subsequent matching plan](../../research/STAGE_MEMBER_MATCH_20261218.md) record the sequence and prior exposure. These are local analysis notes with no external registration timestamp. All of these cases and measurements are now development-exposed. They must stay out of future claims of untouched testing.

The [passage and enactment audit](2026-12-18-passage-performance-audit.md) links the protocols, prior labels, every historical probability, selected and missed laws, limitations and reproduction commands. The [Passage90 v1](../../research/PASSAGE90_PROTOCOL_V1.md) checkpoint is day 30, with an at-risk bill and a full next 90 days. Its 20-bill 118th Congress [source pilot](20261112-passage90-foundation.md#every-selected-case) had one in-window candidate, two later passages and 17 with no recognized passage. Zero labels were certified, and there was no matched forecast pair. Prediction accuracy, calibration and relative Brier gain are undefined.

For comparison, the published [v2 day-180 enactment study](20261111-action-context-resolution.md#every-evaluation-case) supplied 2,053 exposed cases, 25 laws in 944 bills in Congress 117 and 21 in 1,109 in Congress 118. The [arithmetic replay](../../../scripts/replay_enactment_receipt.py) changed no trained coefficients. Equal-Congress Brier error (mean squared probability error) was 0.02029832 for context vs 0.02046725 for the milestone reference and 0.02093470 for the simpler milestone/chamber fit. Reductions were 0.825% and 3.040%. The recorded paired family bootstrap interval for the first difference was −0.000691 to +0.000382, spanning zero. Equal-period log losses were 0.08733305 vs 0.09270487 and 0.09499942. A post hoc top 20 per Congress included seven and six laws respectively, 13/40 precision and 13/46 recall. A 50% threshold missed all 46. No result here substitutes enactment for a passage forecast.

## Evidence and case logs

- [Thirty current examples](2026-12-18-stage-examples.md) and [case evidence](2026-12-18-stage-examples.json) give the five selected bills per stage, URLs, dates, observed action, policy, specific subjects, committees and source hashes. They are purposive examples with available detail. The [Congress.gov API](https://api.congress.gov/) matched 28. Two separately retrieved XML records matched exactly after the demonstration API quota ran out. Congress.gov HTML requests were blocked, so the [official Library of Congress data distributed by GPO](https://www.govinfo.gov/features/featured-content/congressional-bill-status-bulk-xml) supplied all 30 histories. The two floor-coded motions to concur on S. 1353 and S. 4668 illustrate active resolution outside the narrower coded counts.
- The [archive and resolving-differences audit](2026-12-18-stage-sources.md) covers 24 ZIPs with 144,388 H.R. and S. XML records for Congresses 108–119. Twenty-five reserved numbers were removed. No resolutions, amendments as bills or automatic companion-bill substitutions. Earlier BICAM coverage of 17,954 bill metadata records in Congresses 106–107 supplied 269 qualifying cases for resolution sampling. The latest list needs 192 earlier bills and the completed list 223. Respectively 56 and 61 of those have fewer actions than the metadata indicate. Limiting to the official archive gives only 808 and 777 cases.
- The [bill-level tables and field guide](2026-12-18-stage-cases/README.md) include [stage dates, dispositions and all ranks](2026-12-18-stage-cases/stages.tsv), [every opportunity and exclusion](2026-12-18-stage-cases/opportunities.tsv), [the entire reviewed summary and flagged IDs](2026-12-18-stage-cases/findings-reviewed.json), [20,484 overlapping category counts](2026-12-18-stage-cases/groups.tsv), [7,716 rate rows](2026-12-18-stage-cases/rates.tsv), [chair strata](2026-12-18-stage-cases/strata.json) and [all 30 peer comparisons](2026-12-18-stage-cases/analogs.json). The peer comparisons condition on first entry, origin and recorded policy. They omit waiting time, failed motions and intervening events. S. 4668 had zero policy-matched eligible peers.
- [Party divisions](2026-12-18-stage-parties.md), [chair reconstruction](2026-12-18-stage-chairs.md), [sponsor and cosponsor episodes](2026-12-18-stage-sponsors.md), [member service](2026-12-18-stage-members.md), [vote sources](2026-12-18-stage-votes.md) and [independent vote and matching replay](2026-12-18-stage-vote-review.md) document inclusion, sources and every reviewed exception. See [individual sponsor-history assignments](2026-12-18-stage-cases/prior-history.tsv), [unadjusted rates](2026-12-18-stage-cases/prior-rates.tsv), [matched contrasts](2026-12-18-stage-cases/member-match.tsv), [vote checksums and counts](2026-12-18-stage-cases/vote-summary.json) and [all 785 header differences](2026-12-18-stage-cases/vote-exceptions.json).

## Most recent entries

The [v2 stage extractor](../../../scripts/stage_trends.py) takes each bill's first qualifying date, sorts it descending with ascending canonical ID for ties, and takes 1,000 distinct IDs separately per stage. Repeat excluding the open 119th Congress. These 16,000 memberships cover 7,278 unique bills. A bill can occur in multiple lists. First passage is the first recorded House or Senate passage. Both passages can precede an exchange of amendments, conference or other resolving action. Some bills skip milestones. The two chamber-specific lists admit bills of either origin.

Each cell under outcomes lists counts reaching one or more chambers, both chambers and own-bill law, in that order. Each trio has a denominator of 1,000. Ties show numbers included and omitted at the cutoff. Open means a 119th Congress bill with no law in the snapshot. The completed lists exclude every 119th bill.

| First entry | Latest dates | Ties in / out | Latest outcomes | Open | Completed dates | Ties in / out | Completed outcomes |
|---|---|---:|---:|---:|---|---:|---:|
| Introduced | 2026-11-09 to 12-17 | 15 / 0 | 10 / 5 / 0 | 1,000 | 2024-10-04 to 2025-01-03 | 16 / 12 | 12 / 4 / 4 |
| Committee work | 2026-02-10 to 12-10 | 14 / 5 | 298 / 76 / 17 | 983 | 2024-01-25 to 12-18 | 4 / 2 | 322 / 110 / 109 |
| Floor consideration | 2025-05-13 to 2026-12-17 | 2 / 13 | 980 / 256 / 107 | 893 | 2022-12-15 to 2024-12-21 | 4 / 2 | 977 / 295 / 291 |
| One chamber | 2025-05-05 to 2026-12-17 | 3 / 7 | 1,000 / 265 / 114 | 886 | 2022-12-12 to 2024-12-21 | 4 / 14 | 1,000 / 304 / 300 |
| Both chambers | 2020-12-10 to 2026-12-17 | 4 / 7 | 1,000 / 1,000 / 835 | 155 | 2018-12-21 to 2024-12-21 | 12 / 1 | 1,000 / 1,000 / 979 |
| Resolving differences | 2000-05-22 to 2026-12-16 | 2 / 1 | 1,000 / 1,000 / 919 | 16 | 1999-11-04 to 2024-12-21 | 1 / 0 | 1,000 / 1,000 / 932 |
| Passed House | 2024-12-05 to 2026-12-16 | 5 / 0 | 1,000 / 338 / 182 | 777 | 2022-07-26 to 2024-12-20 | 1 / 14 | 1,000 / 404 / 400 |
| Passed Senate | 2022-12-19 to 2026-12-17 | 11 / 43 | 1,000 / 603 / 444 | 360 | 2020-12-15 to 2024-12-21 | 1 / 6 | 1,000 / 683 / 674 |

The window differs sharply by milestone. The last 1,000 completed introductions captured the final months of Congress 118. Only 12 passed a chamber and four became law. Over the full 118th, 935/16,204 passed a chamber and 269/16,204 became law. Treating the latest 1,000 unfinished bills as failures would further depress that rate. The completed floor sample is selected partly on passage itself because a passage vote qualifies as floor work.

**Where movement stopped.** In the completed introduction list 970 remained at introduction, 17 at committee, one at floor and eight after first passage. In the committee list 674 stayed at committee, four at floor, 212 after first passage and one after both. In the floor list 23 stopped there, 682 after one chamber, three after two and one in differences. The completed two-chamber list had 21 nonlaws, 14 without coded differences and seven with them. The resolving list had 68 nonlaws, 12 with a veto. These are separate cohorts.

The [696-case receiving-chamber review](2026-12-18-stage-stalls.md) and [evidence for each bill](2026-12-18-stage-stalls.tsv) cover every completed first-passage case without a second passage. The strongest or last recognized step was 353 Senate referrals, 202 House desk holds, 69 Senate calendar entries, 48 receipts alone, 14 with no receiving step, five transfers, two hearings and three adverse votes. The latter were [H.R. 662](https://www.congress.gov/bill/118th-congress/house-bill/662/all-actions) on passage, [H.R. 7024](https://www.congress.gov/bill/118th-congress/house-bill/7024/all-actions) on cloture and [H.R. 6126](https://www.congress.gov/bill/118th-congress/house-bill/6126/all-actions) on tabling a motion to proceed. Six bills link to enacted measures marked identical and 54 to enacted related measures. Text and policy survival require separate review. Inaction alone does not tell us who blocked a bill.

**Topics.** Committee associations overlap, including individual subcommittees where available. A referral does not establish a hearing. Each record retains the CRS policy area and all available legislative subjects. For one sorting term use the rarest assigned subject within the selected union, breaking ties alphabetically. The 116,578-row local subject table contains 114,668 pairs plus 1,910 unassigned bills. Among the latest introductions 491 lacked policy and 990 lacked subjects. Specific subject rates on recent bills would largely reflect which records were already indexed.

## Historical opportunities for advancement

The [v1 correlates calculation](../../../scripts/stage_correlates.py) used all 56,626 H.R. and S. records in Congresses 115–118. Each of the six clocks begins at the end of the first qualifying day. Count a recorded event on days 1–90 inclusive for the same bill. Exclude reserved numbers, missing stages, earlier and same-day advances, and incomplete windows before the next Congress even when an event is observed. A zero means no qualifying recorded event. It is not a certified negative. Rates divide events by eligible bills. Wilson intervals are illustrative and ignore repeated sponsors, bill families, shared Congresses, selection, measurement errors and multiple comparisons.

| Start → outcome | Events / eligible | Rate | 95% Wilson | Reserved | Absent | Already past | Same day | Short window |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Introduction → origin passage | 1,436 / 53,182 | 2.70% | 2.57–2.84% | 20 | 0 | 0 | 131 | 3,293 |
| Committee → origin passage | 1,614 / 7,451 | 21.66% | 20.74–22.61% | 20 | 48,876 | 72 | 4 | 203 |
| Floor → origin passage | 522 / 565 | 92.39% | 89.91–94.30% | 20 | 52,334 | 0 | 3,662 | 45 |
| First → second passage | 523 / 3,545 | 14.75% | 13.62–15.96% | 20 | 52,382 | 0 | 15 | 664 |
| Second passage → law | 734 / 771 | 95.20% | 93.46–96.50% | 20 | 55,202 | 0 | 10 | 623 |
| Resolving differences → law | 110 / 122 | 90.16% | 83.59–94.28% | 20 | 56,387 | 0 | 6 | 91 |

The floor calculation leaves only 565 cases after excluding 3,662 same-day passages, among other exclusions. The six rates have different risk sets and targets. They cannot be multiplied into a forecast. Historical opportunity rates changed materially by period. Origin passage after introduction was 526/10,549 (4.99%), 362/13,277 (2.73%), 326/14,155 (2.30%) and 222/15,201 (1.46%) respectively.

### Sponsor, calendar, control and issue

- The sponsor chaired at least one introduction-day origin panel for 1,588 eligible bills. Passage was 221/1,588 (13.92%) vs 1,113/48,857 (2.28%) for known nonchairs and 102/2,737 (3.73%) for unknowns. Exact matching on Congress, chamber, sponsor party, session year and policy retained 1,581 chair bills with 221 events in 359 groups. The peer group had 707/23,550 unweighted. Reweighting by chair counts gave 2.77% vs 13.98%, a gap of 11.21 percentage points. Seven chair bills had no comparable peer. Gaps across Congresses 115–118 were +15.98, +12.58, +8.77 and +9.20 points. Chair role, leadership, committee selection and bill content remain entangled.
- House origin recorded 1,220/34,575 (3.53%) vs Senate 216/18,607 (1.16%). For an origin majority the record was 1,087/29,908 (3.63%) vs minority 349/22,989 (1.52%), other 0/285. Democrats recorded 486/17,025 in the majority and 160/12,258 in the minority. Republicans recorded 601/12,883 and 189/10,731. By chamber the majority and minority figures were 962/20,472 vs 258/14,100 in the House, 125/9,436 vs 91/8,889 in the Senate.
- Organizing control House/Senate was R/R for 526/10,549 events, D/R for 371/13,633, D/D for 317/13,799 and R/D for 222/15,201. See the party receipt for initial seat counts, independents, vacancies and the January 20, 2021 transfer of Senate control. These configurations largely identify the Congress. Four periods cannot isolate the effect of one additional seat or a party in power.
- January recorded 245/5,130 (4.78%) vs August 22/1,834 (1.20%). Quarters one through four recorded 579/17,850, 447/17,016, 273/12,423 and 137/5,893. First years had 954/35,830 vs second years 482/17,352. Late starts in the final year disproportionately lack complete windows. Session schedules and the policy mix differ by month.
- Emergency management recorded 86/706 (12.18%), health 100/6,668 (1.50%) and taxation 31/3,973 (0.78%). Among day-of-introduction referrals, House Appropriations had 52/430, Agriculture 22/1,767, Energy and Commerce 189/7,442, Judiciary 174/5,657 and Ways and Means 122/6,050. Senate Judiciary had 54/2,010 and Finance 4/3,008. These are illustrative unadjusted overlapping groups. Later assignment of topics can leak future information.

### What was observable by day 30?

The 117th and 118th comparisons excluded 20 reserved records, 3,286 incomplete windows, 225 earlier passages and 17 dates exactly on day 30 or 120. The 27,731 at-risk records had 435 events on days 31–119. These date-only limits differ from the other analysis and cannot certify Passage90 outcomes. Referral alone did not count as committee work. Opposite-party support required an active D/R cosponsor of the other party. No recorded signal can reflect missing items. The signals can overlap.

| Signal by day 30 | 117 recorded | 117 absent | 118 recorded | 118 absent |
|---|---:|---:|---:|---:|
| Committee work | 127/593 (21.42%) | 158/12,808 (1.23%) | 94/809 (11.62%) | 56/13,521 (0.41%) |
| House committee work | 106/377 | 129/8,284 | 74/576 | 37/8,790 |
| Senate committee work | 21/216 | 29/4,524 | 20/233 | 19/4,731 |
| Calendar placement | 14/62 | 271/13,339 | 21/114 | 129/14,216 |
| Opposite-party cosponsor | 201/5,042 | 84/8,304 | 98/5,489 | 52/8,734 |

For the last signal, 55 and 107 additional bills respectively had unknown status and zero observed events. Committee action and a place on a calendar indicate procedural attention. They cannot identify legislative intent. The same committee indicator had a much smaller subsequent event share in 118 than in 117.

## Members, sponsors and voting

The 106th–119th service roster includes 1,573 distinct people across 6,880 terms intersecting the study. It includes delegates, 63 people in both chambers, 41 with service gaps longer than seven days and three without a Voteview row. There are 7,737 service observations by member, Congress and chamber. Keep all IDs and party changes rather than joining names. All 7,284 bills in the union of examples and panels have a sponsor. The 88,845 cosponsor episodes represent 88,841 bill–member pairs with four rejoins, 32 withdrawals and 5,187 undated earlier links. No missing date was filled from a later action. Of 1,573 members, 1,549 had a sponsor or cosponsor role in this selected union.

The [official roll index](../../../scripts/stage_vote_links.py) and [vote history](../../../scripts/stage_voting_history.py) separate direct passage from other questions. The 26,952 Voteview questions through December 17 give 8,484,910 member positions across 1,570 people. Among the selected bills 1,575 had any linked roll, 1,465 a direct vote, and 5,709 no linked roll. There were 2,270,423 positions on 7,403 selected questions, including 645,289 on 1,704 direct passage questions. For the 30 illustrations, 10 bills had 41 linked questions with 9,404 positions. No choice was attributed on an unrecorded voice vote or unanimous consent. No estimated ideology, modeled vote probability, future cosponsorship or current bill's ultimate vote entered either prior measure.

For each eligible introduction we used the preceding Congress only. Previous origin passage of at least 10% of the sponsor's own bills gave 722/13,575 subsequent events (5.32%) vs 174/10,805 (1.61%) for sponsors who introduced bills but passed none. The positive lower band had 338/23,064 and no previous bill 202/5,738. On direct votes only, measure agreement with the majority of other D or R members of one's party who cast a yea or nay. Exclude tied peers and the member's own vote. Agreement at least 95% gave 902/27,436 (3.29%) vs 124/9,332 (1.33%) below 90%. The intermediate band had 206/9,765 and under ten usable comparisons 204/6,649. Rates weight bills, so frequent sponsors contribute repeatedly.

The [supplemental comparison](../../../scripts/stage_member_match.py) matched on Congress, chamber, party, control, session year, quarter, policy, chair status and the other member-history band. Weight the lower group's rates by the higher group's bill counts in strata containing both. Previous passage retained 392/8,194 (4.78%) vs 1.94% weighted peers (87/5,641 before weighting), +2.84 points. There were 5,381 unmatched high and 5,164 unmatched low bills. The gap by Congress was +5.20, +2.08, +2.78 and +0.90 points. Party agreement retained 165/7,011 (2.35%) vs 1.97% weighted peers (78/5,735 unweighted), +0.39 points. The gaps were −0.27, +1.14, +0.28 and −0.03 points. The match excluded 20,425 high and 3,597 low bills without peers. Limited overlap and shifting party patterns make the latter a weak basis for a forecast. No confidence interval for the matched gap was estimated.

## Discrepancies, revisions and verification

1. The initial XML parse stopped on an older identity schema. The next version handled both layouts, but generic House H8D000 actions could record floor work and earlier committee activity could mask later work. Retained preliminary script SHA-256 was 31c4c8b45765cf3e587bedee2d25e6b9fb9ae8d2a8fb00f52015a2920a48d923 and preliminary summary was 6d1a65f410a0e9364a661249316d7ee967d8174f6a67c0e0b045112f9da4a54a. The [independent case review](2026-12-18-stage-examples-review.md) and [error cases](2026-12-18-stage-examples-review.json) document 78 generic-only floor flags, three premature floor dates and 15 restored committee flags in Congresses 117–119. Preliminary 117th committee rates were 127/590 vs 158/12,811 and 118th 92/797 vs 58/13,533. The corrected values appear above. Three procedural-only resolution tags were excluded, reducing 811 to 808 official cases, and the date for S. 2929 in Congress 110 moved one day. Corrections used observed source problems after seeing preliminary counts.
2. The review index has 449 IDs, including 374 pre-introduction actions, 49 procedural resolution tags, 25 reserved numbers and one bill with two law flags. H.R. 766 in the 119th carried a law marker without passage. [Public Law 119-120](https://www.govinfo.gov/content/pkg/PLAW-119publ120/html/PLAW-119publ120.htm) identifies S. 766. The [reviewed summary](2026-12-18-stage-cases/findings-reviewed.json) removes the duplicate assertion only from the 119th full inventory, moving from 142 to 141 law markers. H.R. 766 was absent from all stage samples and historical risk sets. The original summary is preserved. Nine closing January session labels were corrected at case export. None was eligible. The case guide lists all nine.
3. The first partial vote extraction was stopped when decimal ID suffixes and presidential positions were found. Its ignored script hash was 998013924db621fa3ec5ed51678ca8072c7c8c9f7c7aad31701c558703f65abf. The second run excluded 18,075 presidential entries. Header discrepancies on 785 procedural rolls all reconciled to delegate or resident commissioner votes. Of 3,268 selected official roll references, 3,264 matched both bill and date and four matched the key with different dates. All four are documented in the vote review. All 1,549 selected direct rolls from 108 onward matched the bill and date.
4. The bulk data lag live activity. [Senate roll 317](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00317.htm) passed H.R. 11270 on December 18 by 88–9, with three not voting. It still appears at one chamber in the archived lists. A separate official supplement adds 1,100 positions on rolls 317–327. The menu reported 51–44 for roll 328 but individual detail was unavailable at review. No December 18 House roll was found. None of the 30 example bills was affected. No late evidence was backfilled into frozen lists.
5. Separate agents reconstructed 48,907 XML passage and floor records, 31,279 attention dispositions and 27,731 sets of at-risk flags, checked both full 1,000-row resolving lists in order, and replayed all 56,626 XML sponsor and chair assignments. The exports reconcile 339,756 stage dispositions. The vote reviewer independently reconstructed 8,484,910 positions, 53,182 previous-history assignments and 40 rates. A separate SQL check reproduced all 120 numeric cells in ten matched rows. These are automated checks on shared source families. They do not provide independent legislative, statistical or human certification.

## What to test next

Keep the [forecasting-first plan](../../research/FORECASTING_FIRST_PLAN_V1.md) intact. Use time-stamped evidence available at a fixed checkpoint, verify negatives and family boundaries, retain an explicit missing-data category and lock the reference and challenger before a future cohort. Evaluate sponsor track record and chair status first, then incremental policy, calendar, cross-party and prior voting measures separately. Shrink small member and committee samples toward broader rates. Separate floor access from member choice conditional on a vote. Validate on a later untouched Congress, using paired Brier change against the stage/chamber/time-remaining reference, log loss, calibration, top-20 precision and recall and uncertainty grouped by legislative family. The registered practical target is a 2% relative Brier reduction. No prospective launch, schedule or promotion occurred. No timing or financial-cost benchmark was collected.

## Files and reproduction

The [checksum manifest](2026-12-18-stage-sha256.txt) identifies the reviewed files. Paths starting with data refer to retained local artifacts, excluded from version control. The public tables, code and receipts are available without the workbooks. Spreadsheet ZIP metadata and relationship IDs can vary across exports, so the hashes identify this delivery. The [analysis workbook](../../../data/outputs/momentum-20261218/Advancement.xlsx) has 16 sheets, the [bill ledger](../../../data/outputs/momentum-20261218/Bill-ledger.xlsx) four, and the [member workbook](../../../data/outputs/momentum-20261218/Members-and-votes.xlsx) nine. Start with Advancement, then use Examples and Historical peers. Filter the ledger by panel and stage and carry the bill ID into Bill sponsors, Example votes and Roll calls. Use Bioguide to find the same person after a move between chambers.

The [individual vote archive](../../../data/outputs/momentum-20261218/Individual-votes.zip) splits the history into 28 TSV files by Congress and chamber. The [index archive](../../../data/outputs/momentum-20261218/Vote-and-bill-indexes.zip) includes the roll key, service panel, sponsor and cosponsor roles, subjects, public case tables, exceptions and official links. Join the internal roll number with Congress and chamber. The clerk key requires the session. The [lookup script](../../../scripts/stage_history_lookup.py) streams both archives without extracting them and can filter by either bill or Bioguide ID, or both. Roles cover the selected sample only. A member-only query includes all their recorded questions through the Voteview snapshot. A blank H.R./S. identifier can represent a nomination, resolution or other question. December 18 appears separately in the analysis workbook.

The lookup was exercised on H.R. 7008 and sponsor Bryan Steil (S001213). It returned his January 12 introduction, a nay on the House motion to recommit and a yea on passage. The bill query found 93 cosponsor episodes plus the sponsor, two House rolls and a Senate procedure vote. The [House Clerk](https://clerk.house.gov/Votes/2026280) confirms 232–198 with one not voting, including 218 Republican, 13 Democratic and one independent yea. The [Senate roll](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00253.htm) confirms 53–47 on cloture to proceed, below the three-fifths requirement. Treating both as final passage would misstate the Senate result.

From the repository root, these checks use only the committed case tables or the two local ZIPs where indicated.

```sh
python3 scripts/stage_match_review.py
python3 scripts/stage_member_match.py
python3 scripts/replay_enactment_receipt.py
python3 scripts/stage_history_lookup.py --bill hr7008-119
python3 scripts/stage_history_lookup.py --member S001213 --bill hr7008-119
```

For a full reconstruction, use a separate clean checkout with the original raw sources, Git, Ruby/Psych, curl and Python. The per-source receipts give the exact hashes, range requests and versions. The bulk, member and vote scripts accept --download for missing files. The sponsor builder uses --acquire. A current download can differ from the studied bytes or fail a pinned identity check. The registration files, chair JSON, party JSON and example JSON are committed. The bare repository for the member history and chairs is described in the chair receipt. Preserve the law HTML named below at the reviewed hash. Use empty output directories for new calculations. Existing projections, votes, audit evidence or published results must never be silently replaced. Some private calculation manifests contain the absolute script location, so moving a checkout changes those manifest hashes.

```sh
work=data/stage-study
python3 scripts/stage_bulk.py
python3 scripts/stage_bulk_early.py
python3 scripts/stage_bulk_review.py
python3 scripts/stage_examples.py --check
python3 scripts/stage_trends.py parse "$work/projection3"
python3 scripts/stage_trends.py analyze "$work/projection3" --supplement data/stage-bulk/early.jsonl --out "$work/final"
python3 scripts/stage_examples_review.py
python3 scripts/stage_chairs.py
python3 scripts/stage_correlates.py "$work/projection3" "$work/assoc" --chairs "$work/chairs-by-year.json" --changes "$work/chair-transitions.json"
python3 scripts/stage_chairs_review.py "$work/assoc"
python3 scripts/stage_case_log.py
python3 scripts/stage_stalls.py
python3 scripts/stage_members.py
python3 scripts/stage_sponsors.py
python3 scripts/stage_votes.py
python3 scripts/stage_votes.py --dec18
python3 scripts/stage_vote_links.py
python3 scripts/stage_voting_history.py "$work/voting2"
test -f "$work/PLAW-119publ120.htm" || curl --fail --location https://www.govinfo.gov/content/pkg/PLAW-119publ120/html/PLAW-119publ120.htm --output "$work/PLAW-119publ120.htm"
python3 scripts/stage_history_export.py "$work/voting2"
python3 scripts/stage_member_match.py
python3 scripts/stage_match_review.py
python3 scripts/stage_vote_review.py "$work/voting2"
python3 scripts/verify_passage90_pilot_v1.py
```

The retained pilot verifier requires its separately preserved ledger. The [exporter](../../../scripts/stage_history_export.py) writes the two ZIPs and the additional public tables. The [workbook builder](../../../scripts/stage_workbooks.mjs) used Node 24.22.3 with @oai/artifact-tool 2.8.195. The [finalizer](../../../scripts/stage_xlsx_finish.py) used Python 3.12.16, lxml and the Spreadsheets skill version 26.1130.11929. For the workbook step set NODE_MODULES to the full runtime dependency directory containing @oai, and SPREADSHEET_TOOLS to the skill's container_tools directory. Run on a fresh output tree.

```sh
mkdir -p data/stage-study/display
python3 scripts/replay_enactment_receipt.py > data/stage-study/performance.json
ln -s "$NODE_MODULES" data/stage-study/display/node_modules
cp scripts/stage_workbooks.mjs data/stage-study/display/
for book in analysis ledger members
do
  node --max-old-space-size=8500 data/stage-study/display/stage_workbooks.mjs "$book"
  python3 scripts/stage_xlsx_finish.py "$book" "$SPREADSHEET_TOOLS"
done
.venv/bin/python -m unittest discover -s tests -q
.venv/bin/python -O -m unittest tests.test_stage_members tests.test_stage_role_audit tests.test_stage_trends tests.test_stage_voting_history tests.test_replay_enactment_receipt -q
```

All 29 worksheet previews were inspected. Checks covered formula caches and errors, representative cells, filters, frozen panes, link targets, style, worksheet order, print settings and archive CRCs. The initial expanded analysis export failed the print-layout check because the repeated title definition moved after print areas were added. Normalizing the defined-name order with a second formatter pass resolved it. The final 16, four and nine sheet exports all passed. No native Excel rendering was tested. The lookup checks and spreadsheet checks establish data handling, without a new predictive test.

The full project suite ran 1,006 tests with no errors or failures and one existing missing retained bill-context pilot skip. All 28 focused tests passed both normally and under optimized Python. The project suite uses synthetic fitting fixtures. These are separate from the study, which fitted no model.
