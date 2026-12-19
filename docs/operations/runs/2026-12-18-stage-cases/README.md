# Bill-level case records · December 18, 2026

The [execution receipt](../2026-12-18-stage-trends.md) explains the findings, exclusions and checks. The [checksum manifest](../2026-12-18-stage-sha256.txt) covers the study inputs, results, source code and local workbooks.

## Additional joins and counts

- [Prior history](prior-history.tsv) adds a sponsor's introductions, originating passages, peer votes, party agreements, both group labels and the day 1–90 outcome to each of the 53,182 eligible IDs. Match on bill ID and check sponsor ID. Previous Congress is always the bill Congress minus one. Zero earlier introductions and no passage among earlier introductions are different. A party comparison requires a direct passage vote and a majority among the other party peers voting yea or nay.
- [Prior rates](prior-rates.tsv) lists all eight groups for each period and pooled. [Matched estimates](member-match.tsv) report raw counts, unmatched counts and the lower group's event rate weighted by the upper group's cases within shared strata. The [independent review](../2026-12-18-stage-vote-review.md) defines all columns and compares the results across Congresses.
- [Rates](rates.tsv) covers the 90-day stage risk sets and introduction factors. [Categories](groups.tsv) covers the overlapping 1,000-bill lists. Do not combine their denominators. [Chair strata](strata.json) uses the tuple Congress, chamber, sponsor party, session year and policy. Absent count keys mean zero. [Peer comparisons](analogs.json) covers the 30 examples at first entry. [Reviewed inventory](findings-reviewed.json) includes cutoff ties, all stage totals, flags, the law correction and the day-30 groups.
- [Vote manifest](vote-summary.json) binds every primary input and extraction result. [Header differences](vote-exceptions.json) gives roll identifiers, bill if linked, the computed yea and nay counts and then the source header counts. The [vote-source audit](../2026-12-18-stage-votes.md) explains these differences and the separate December 18 supplement.

[Stage memberships](stages.tsv) covers 7,278 distinct bills in the latest and completed-Congress lists. [Advancement opportunities](opportunities.tsv) covers all 56,626 H.R. and S. records in Congresses 115–118, including exclusions. A bill may occur in both files. Join on `id`, which combines bill type and number with Congress, for example `hr1-115`. Each file is tab-separated UTF-8 with one header row. Retain IDs, committee codes and months as text on import. Dates use YYYY-MM-DD.

These are derived public research summaries. They contain no raw action histories, bill text, private records or issued predictions. The [stage plan](../../../research/STAGE_TRENDS_20261218.md), [advancement extension](../../../research/STAGE_CORRELATES_20261218.md), [source review](../2026-12-18-stage-sources.md) and [party evidence](../2026-12-18-stage-parties.md) describe the underlying records and limits. These tables support historical counts. They do not provide historically certified negative labels, estimates of causation or a predictive test.

## Stage memberships

Use the rank column for the requested stage and panel, omit empty ranks and sort from 1 to 1,000. Each rank is based on the first recorded qualifying date in descending order and then ascending bill ID. A bill can hold multiple ranks. All 16 panels contain 1,000 distinct IDs each, or 16,000 memberships across 7,278 distinct IDs. Of the latter, 7,055 are GovInfo records and 223 are older BICAM records used only for resolving differences.

| Fields | Interpretation |
|---|---|
| `source`, `chamber`, `url` | Source archive, originating chamber and Congress.gov action-history link |
| `policy`, `focus` | Broad policy and the least frequent assigned subject among selected bills, with alphabetical tie-breaking. This term aids sorting and need not be the main topic. |
| `committees`, `subcommittees`, `flags` | Recorded panel names and review conditions. Multiple items use a vertical bar. A referral does not establish committee work. |
| `intro`, `committee`, `floor`, `first`, `second`, `resolve`, `house`, `senate` | First qualifying dates for introduction, substantive committee work, floor consideration, passage in one chamber, passage in both, resolving differences, House passage and Senate passage. Resolving differences is optional. |
| `last_stage`, `disposition` | Furthest stage in the six-stage sequence and snapshot status. A stage without further recorded movement does not explain why the bill stopped. Open bills are still under observation. |
| `failed_house`, `failed_senate`, `veto`, `law` | Earliest recorded date for each event. A failed vote can precede success. A law number may establish enactment without an event date. |
| `latest_*_rank`, `completed_*_rank` | Eight columns per panel, using the stage codes above. Latest includes the ongoing 119th Congress and completed excludes it. A blank rank means outside that list. A blank date means no qualifying date was recorded. |

The local [subject index](../../../../data/stage-study/topic-index.tsv) contains 116,578 rows. There are 114,668 distinct bill and subject pairs plus one blank-subject row for each of 1,910 bills without assigned subjects. Every one of the 5,368 bills with subjects has one row flagged `focus=1`. The expanded index remains in ignored storage.

## Advancement opportunities

Congress totals are 11,199 in the 115th, 14,148 in the 116th, 15,066 in the 117th and 16,213 in the 118th. For each `*_90` field, divide the number of ones by the number of ones plus zeros. Text entries give the exclusion reason. Never include them in that denominator. The outcome clock begins after the milestone day and runs through day 90, requiring the full window before the next Congress. A zero means no qualifying recorded event in that window.

| Field | Next event | Ones | Zeros | Eligible | Excluded |
|---|---|---:|---:|---:|---:|
| `intro_90` | Originating-chamber passage | 1,436 | 51,746 | 53,182 | 3,444 |
| `committee_90` | Originating-chamber passage | 1,614 | 5,837 | 7,451 | 49,175 |
| `floor_90` | Originating-chamber passage | 522 | 43 | 565 | 56,061 |
| `first_90` | Second-chamber passage | 523 | 3,022 | 3,545 | 53,081 |
| `second_90` | Own-bill enactment | 734 | 37 | 771 | 55,855 |
| `resolve_90` | Own-bill enactment | 110 | 12 | 122 | 56,504 |

| Fields | Interpretation |
|---|---|
| `congress`, `introduction`, `session`, `month`, `quarter` | Congress, introduction date, year within Congress and calendar month and quarter |
| `chamber`, `sponsor`, `party`, `alignment`, `other_alignment`, `control` | Origin, Bioguide sponsor ID, sponsor party, alignment in the originating and other chambers, and House and Senate control at introduction |
| `chair`, `referrals`, `policy` | Whether the sponsor chaired a listed introduction-day origin panel, those panels' codes and the assigned policy. Unknown chair status is separate from no. Committee codes may overlap. |
| `*_90` exclusions | Reserved number, stage absent, advanced already, same day or short window. A short window is excluded even if an event occurred. |
| `day30_status` | A separate 117th and 118th Congress comparison. No record for the 115th or 116th. A full day-120 window is required. Passage exactly on day 30 or 120 is a boundary exclusion. |
| `committee_30`, `calendar_30`, `bipartisan_30` | Substantive committee work, calendar placement, or at least one active opposite-party D/R cosponsor by day 30. Blanks mean ineligible or unavailable. These are observable proxies for attention. |
| `passage_window` | First originating-chamber passage strictly after day 30 and before day 120 for eligible bills. The 117th has 285 events among 13,401 at risk and the 118th has 150 among 14,330. |

The separate day-30 join covered all 31,279 records in Congresses 117 and 118, with 27,731 at risk. The other 3,548 comprised 3,286 incomplete windows, 225 early passages, 20 reserved numbers and 17 date-boundary cases. Values outside these two Congresses remain blank. No opportunity outcome was inferred from a stage-list rank.

**Session display correction.** The original computation used odd/even calendar years. It assigned Year 1 to nine records dated in the last January of their recorded Congress. The exported table displays Year 2 for H.R. 7400 and 7401 of the 115th (January 2, 2019), S. 5086 of the 116th (January 1, 2021), H.R. 9705–9709 of the 117th (January 3, 2023), and H.R. 10564 of the 118th (January 3, 2025). For January 3 the date alone cannot resolve the time of the congressional transition. The display follows the ending Congress in each bill's ID. None of the nine qualified for any 90-day comparison. A full field comparison found exactly nine session edits and no other differences. The saved calculation inputs, outcomes and group counts are unchanged.

## Reproduction and validation

After the trend and advancement analyses have created their local result files, run `python3 scripts/stage_case_log.py` from the repository root. The [export script](../../../../scripts/stage_case_log.py) checks the study input hashes and the 24 Congress-by-stage disposition totals. It rejects inconsistent or incomplete joins, duplicate ranks, wrong date order, unsafe cells and changes to existing output bytes. A repeat run against the same inputs should yield the same files.

The saved files were also read back separately. Bill IDs were unique in both tables. All 16,000 dated ranks, 339,756 stage outcomes and exclusions, and 31,279 attention statuses and corresponding flags agreed with the study inputs. The subject index covered every selected ID without duplicate bill and subject pairs. These are export and reconciliation checks, without separate semantic adjudication.

| Artifact | SHA-256 |
|---|---|
| [Stages](stages.tsv) | `ea435143634e478de8d42a34f4e2a8b0b6a2e7d27b43d30465f719950397edb0` |
| [Opportunities](opportunities.tsv) | `939930e72fd6ed8ae23d94ae99a848e3d975c324eb5437bb9092d7f74dfcd9e6` |
| [Local subject index](../../../../data/stage-study/topic-index.tsv) | `5d31011c3f5251e64096cd6b469e36759b85b8d550d0855d58132c4fe35601b6` |
| [Export script](../../../../scripts/stage_case_log.py) | `b210152cf9f5fc3091b30f01c3448e6ddd1e645c88d80a1b212caba968151583` |
| [Memberships](../../../../data/stage-study/final/memberships.json) | `5b2f446821083c757002adfc215e7c798135d621937b84f7989f87fe8e2d1c4d` |
| [Selected bills](../../../../data/stage-study/final/bills.json) | `9627b65105b6c7844439e212e70008fa87b56650a9328d61004cd78f94d0e29f` |
| [117th attention](../../../../data/stage-study/final/attention-117.json) | `d454c9147e633f4ecc2dd7c5e7e82bd48d5e05f1aa5e0b20b77e96110c44ab8f` |
| [118th attention](../../../../data/stage-study/final/attention-118.json) | `0da41c425ba9ceae08234399e3dec5a151ad8243baf8984b5117d9986b811e54` |
| [Cases](../../../../data/stage-study/assoc/cases.json) | `34fd59c8288087990a4845924a75f272b75f4b8a213984dc20239b6ac6e24969` |
| [Disposition summary](../../../../data/stage-study/assoc/summary.json) | `016c380857eea37f1fa3a4fd812dcf5beaa0614c4535554c3ed087ba5acba752` |
