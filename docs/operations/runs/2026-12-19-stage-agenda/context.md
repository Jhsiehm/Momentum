# Seat margins and the election calendar

On December 19, 2026, the [context builder](../../../../scripts/agenda_context.py) produced 18 numeric fields at **151,673 unique bill, stage and checkpoint combinations** for 43,867 bills in the 115th–119th Congresses. These counts include every prior priority query, before the agenda study's family exclusions. This step did no model fitting, outcome inspection or predictive test. The script reads only bill ID, sponsor Bioguide ID and introduction from the pinned GovInfo projections. It reconciles each introduction with the checkpoint and recorded bill age. All 43,867 original sponsors' bills had an unambiguous service term and state at introduction.

| Congress | Checkpoints | Primary covered | 0–30 days since primary | 31–90 days | General election in horizon | Midterm in horizon | Tied Senate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 115 | 25,670 | 25,088 | 1,152 | 1,394 | 1,128 | 1,128 | 0 |
| 116 | 21,874 | 21,288 | 1,183 | 1,636 | 1,486 | 0 | 0 |
| 117 | 37,920 | 37,153 | 1,382 | 2,348 | 2,327 | 2,327 | 37,375 |
| 118 | 41,615 | 40,670 | 1,596 | 2,817 | 3,171 | 0 | 0 |
| 119 | 24,594 | 24,003 | 1,519 | 1,987 | 1,477 | 1,477 | 0 |
| Total | 151,673 | 148,202 | 6,832 | 10,182 | 9,589 | 4,932 | 37,375 |

## What a seat margin means

We reconstructed 3,615 end-of-day snapshots, January 3, 2017 through November 26, 2026, from the [pinned service roster](../2026-12-18-stage-members.md). The office belongs to the member for start ≤ day < end. A change on a checkpoint date counts by that evening, with no intraday ordering. Oath dates govern replacements. A late oath can leave a temporary unoccupied seat here even when an election summary includes the member-elect. No vacancy is allocated to the previous party. The checks reject duplicate people, duplicate voting House districts, a third senator for one state, more than 435 or 100 seats or an unassigned Senate caucus. The six delegate and commissioner offices contribute no voting seat. Their sponsored bills remain in the data. The daily file retains party, caucus, unassigned seats, vacancies and control separately.

The two chamber gaps are absolute Democratic versus Republican **organizational** seat differences. Two signed edges measure that difference from the original sponsor's caucus at introduction, held fixed even after departure. Unattached sponsors have edge zero and a separate indicator (nine checkpoints). The other six fields are House and Senate vacancies, House unattached members, tied Senate, unattached sponsor and whether the sponsor's side controls both chambers. The vice president decides Senate tie control without adding a seat. On January 20, 2021, the Senate moves from Republican control to 50–50 with Democratic control, consistent with the [Senate history](https://www.senate.gov/about/parties-leadership/party-division.shtml) and [leadership record](https://www.senate.gov/about/parties-leadership/majority-minority-leaders.htm). The tie indicator is constant in both training Congresses, so it cannot identify a tie effect. Seat counts cannot measure attendance, cross-party voting, the filibuster or a whip count.

- We used [House vacancy and successor records for the 115th](https://history.house.gov/DropdownTemplate?htmlContentID=36507224026&id=36507224009), [116th](https://history.house.gov/DropdownTemplate?htmlContentID=36507224027&id=36507224009), [117th](https://history.house.gov/DropdownTemplate?htmlContentID=36507224028&id=36507224009), [118th](https://history.house.gov/DropdownTemplate?htmlContentID=36507224029&id=36507224009) and [119th](https://history.house.gov/Institution/Vacancies-Successors/Vacancies-Successors/) and the [119th Clerk list](https://clerk.house.gov/Members/ViewVacancies). The nine start overrides are Balderson, Conway, Amo, Maloy, Suozzi, Rulli, McIver, Lee Carter and Wied. Six House end overrides cover Collins, Nunes, Bass, Turner, Green and Scott. Exact original and corrected dates are in the script's STARTS and ENDS. On the disputed LaMalfa day, the roster and Historian both give January 5, 2026 while the Clerk gives January 6. We used January 5. Our December 16, 2024 snapshot agrees with the [Clerk's list](https://clerk.house.gov/member_info/olm-118.pdf) at 219 Republicans, 211 Democrats and five vacancies.
- We checked [Senate oath dates through 2026](https://www.senate.gov/senators/NewSenators.htm), the [appointed senators list](https://www.senate.gov/senators/AppointedSenators.htm) and [Ohio's resignation date](https://www.senate.gov/states/OH/timeline.htm). Vance's end moves to January 10, 2025. Four specific one-day split-term boundaries for Tina Smith, Cindy Hyde-Smith, Alex Padilla and Ashley Moody retain the same incumbent through the transition to elected service. There is no general gap filling. For example July 13, 2026 has 52 Republicans, 47 Democratic-caucus members and a vacancy until Darline Graham's oath on July 14.
- The six party histories with changes use dated segments. May 31, 2024 uses Manchin's new independent label at the shared boundary. The [Senate](https://www.senate.gov/about/parties-leadership/party-division.shtml) and [Senate press gallery](https://www.dailypress.senate.gov/on-the-floor/senate-facts/) support retaining Democratic organizational alignment for King, Sanders, Sinema and Manchin during their independent Senate service. House members Amash and Mitchell are unattached once outside the GOP. The [formal Van Drew action](https://www.govinfo.gov/content/pkg/CREC-2020-01-07/pdf/CREC-2020-01-07-dailydigest.pdf) places the switch on January 7, 2020 rather than the December 19 announcement.
- Kiley's independent party label begins March 9, 2026 under the [Clerk's record](https://clerk.house.gov/member_info/Terms_of_Service.pdf). The House Historian gives March 19. We separately mark him unattached from the [March 18 conference departure](https://www.govinfo.gov/content/pkg/CREC-2026-03-18/html/CREC-2026-03-18-pt1-PgD293.htm) through April 14. [Republican reassignments on April 15](https://www.govinfo.gov/content/pkg/CREC-2026-04-15/html/CREC-2026-04-15-pt1-PgH2891-6.htm) and [his later account](https://kiley.house.gov/posts/rep-kiley-proposes-change-to-house-rules-to-assure-committee-seats-for-independent-members) support a return to organizational affiliation. These are observable proxy dates. Private conference decisions may have differed.

## Elections and gaps

General elections are the Tuesday after November's first Monday in even years. Midterms are 2018, 2022 and 2026. Separate flags identify a midterm year, general or midterm election in the next 14 or 90 days excluding the checkpoint, 0–90 days before a midterm including election day, and after that midterm within its calendar year. The other three indicators show whether the geography is covered and whether its most recent regular U.S. House primary was 0–30 or 31–90 days ago. These are state-level calendar exposures for both chambers. They establish neither that the sponsor faced a primary nor that the primary was contested. There is no use of future primary dates, election results, individual candidacy, runoffs, Senate-only dates, special elections or presidential primaries.

The [FEC calendar archive](https://www.fec.gov/introduction-campaign-finance/how-to-research-public-records/election-dates/) supplies the five congressional charts. The state table in the script includes 251 dates for 49 states plus DC over five cycles. We also checked congressional reporting calendars for [2020](https://www.fec.gov/help-candidates-and-committees/dates-and-deadlines/2020-reporting-dates/congressional-pre-election-reporting-dates-2020/), [2022](https://www.fec.gov/help-candidates-and-committees/dates-and-deadlines/2022-reporting-dates/congressional-pre-election-reporting-dates-2022/), [2024](https://www.fec.gov/help-candidates-and-committees/dates-and-deadlines/2024-reporting-dates/congressional-pre-election-reporting-dates-2024/) and [2026](https://www.fec.gov/help-candidates-and-committees/dates-and-deadlines/2026-reporting-dates/congressional-pre-election-reporting-dates-2026/). New York uses August 23 for the 2022 House primary. The two 2026 Alabama district sets use May 19 and August 11 as distinct state events. The most recent elapsed date wins. Rhode Island uses the revised September 9, 2026 date. The 3,471 uncovered rows come from Louisiana (2,298) and AS (83), GU (250), MP (249), PR (401) and VI (190). Their noncomparable or incomplete calendars receive coverage zero and both recency flags zero. Louisiana's reporting deadlines are not treated as primary elections.

The sources are retrospective public records subject to correction. Timing rules prevent feeding later events into earlier observations, but archived data vintages were not available for every checkpoint. Margins and midterms are strongly tied to Congress, and only one midterm and one presidential cycle are in training. These fields cannot establish causal effects or isolate the calendar from changing political conditions.

## Validation and reproduction

Four [synthetic tests](../../../../tests/test_agenda_context.py) passed in standard and optimized Python inside the pinned network-disabled image. They cover horizon boundaries, elapsed primary dates, split primaries, gaps, the 50–50 organization, service conflicts and party changes. Host standard and container optimized full builds produced byte-identical files. These are construction checks, with no independent validation of every source date. The initial generic URL for 2018 pre-election reporting returned 404. We used the FEC's published 2018 congressional chart. Source captures remain in ignored local storage. The date table and roster exceptions are embedded for offline replay.

From the repository root with the pinned inputs in place, use a fresh destination.

```sh
python3 -B -m unittest tests.test_agenda_context -q
python3 -B scripts/agenda_context.py --output data/agenda-20261219/context-replay
diff -qr data/agenda-20261219/context data/agenda-20261219/context-replay
```

| Record | SHA-256 |
| --- | --- |
| Code | `3fe52071f5121df57862ba93e80d8537179fc4a6ff0d0bd363a22fc6ba1c8d32` |
| Tests | `e5612893a7811eefcc69999e01cd210d8afde82c04af300862ed10999f5f6f45` |
| Query list | `9c18b5bf9d73b8d27aa9491381f9d079516d9fa51b78dbfa4c68021ccb96afaf` |
| Service roster | `98e46745929f8337897172ea228657bbe02272d456d517c89903ea4ccbab1f7d` |
| Projection index | `62e18e31972292dc53491e7993103a7c25db873eae0696e4fb610a2c65066dda` |
| Context rows | `c4736bd93d0e779b739c826978580219b44c392d11a8396a299e6b35fdcf7308` |
| Daily seat counts | `4a101d89533c6599f024d5358a637e2a005b78b6af2054204181df09b5c46dc0` |
| Context manifest | `7e86b679f563bff363fc25fbffb31f415eeafbfa50cec3899e1e4c859da53892` |
| [2018 FEC chart](https://www.fec.gov/resources/cms-content/documents/2018pdates.pdf) | `d0e28ee13be6f4730fdf54a291c38eff7b4555a41194b15ca5e8a581cd4e97fa` |
| [2020 FEC chart](https://www.fec.gov/resources/cms-content/documents/2020pdates.pdf) | `bc48acc63feb35392c081bd55f2f997a762afbaba045b183603907f3ee7e1def` |
| [2022 FEC chart](https://www.fec.gov/resources/cms-content/documents/2022pdates.pdf) | `c5698b3ec92d753126d3e58895312d44b2971159948b61dbf9289747b555347a` |
| [2024 FEC chart](https://www.fec.gov/resources/cms-content/documents/2024pdates.pdf) | `cc8bff9d78ea96cb24c37e7f42c899842221696791794c7d0e2100fce00c84ae` |
| [2026 FEC chart](https://www.fec.gov/resources/cms-content/documents/2026pdates.pdf) | `9a5d4ec0ba2b69daf2f510ef79bca0ca381ab699255ac5adb971b9672d517251` |

The run used image `sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515`. The local manifest contains hashes for all ten projection files and the full primary-date lookup.
