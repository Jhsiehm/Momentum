# Member service and Voteview identity audit, December 18, 2026

**The service roster contains 1,573 people across the 106th through 119th Congresses.** This includes 1,365 people with House service, 271 with Senate service and 63 in both chambers. Seventeen people represented DC or a territory as a delegate or resident commissioner. At the December 18 cutoff 539 records had a term covering that date, with 439 House members including six delegates or commissioners and 100 senators. Active status is derived from the dated source, without a same-day vacancy audit. The 119th Congress remains incomplete.

Of 7,737 distinct person–Congress–chamber combinations, 7,690 (99.39%) have an exact Voteview member match. The other 47 remain in the service roster. A missing match is neither an abstention nor a vote against any bill. A matched member row also does not guarantee an individual recorded vote.

## Question and selection

This is the identity and service component of the [member history extension](../../research/STAGE_MEMBER_HISTORY_20261218.md). It asks whether we can follow the same person across terms, chambers and voting identifiers while retaining legislators who appear in no roll-call sample. This is a descriptive data audit. No model was fitted or scored, no individual ideology or vote probability was used, and no prospective evidence was created. The [separate voting analysis](../../../scripts/stage_voting_history.py) owns roll-call processing. The roster is not a measure of passage accuracy or an exhaustive independent census.

The [builder](../../../scripts/stage_members.py) reads a pinned snapshot of [congress-legislators](https://github.com/unitedstates/congress-legislators) dated December 17, 2026. It examines 539 current and 12,232 historical records, retaining service terms whose end is after January 3, 1999 and whose start is on or before December 18, 2026. This retains 6,880 reported terms, 6,289 House and 591 Senate, including terms that began before the window and continued into it. Each entry retains original dates, chamber, party, caucus when supplied, state, district, appointment and end annotations, and dated affiliations. It excludes contact and office details. Before the cutoff there are 43 term boundaries longer than seven days for 41 people. This flag allows ordinary opening-week lags without turning them into long interruptions. It fills no gaps and makes no claim of legal continuity on ambiguous dates. All 63 chamber changes are stored even with no gap. Dates beyond the cutoff are scheduled source term ends and do not demonstrate future service.

A service term counts in every Congress where it overlaps the January 3 to January 3 window, with the end boundary excluded. Multiple terms or party codes in the same chamber and Congress yield one service row. The 7,737 resulting rows include 6,292 House and 1,445 Senate appearances. They count everyone serving during the period, including replacements. These are not simultaneous seat totals. Party is the source's term-level label. Sixteen terms for 15 people also have dated affiliation segments. Source segment boundaries can meet on the same date or differ by one day. We preserve them without assuming a time of day. Party, caucus, party on a particular vote and a party's control of a chamber are distinct. The display names Robert Menendez and Mike Rogers each occur twice, so name matching would be ambiguous.

The second source was Lewis, Poole, Rosenthal, Boche, Rudkin and Sonnet (2026), [Voteview Congressional Roll-Call Votes Database](https://voteview.com/data), [member file and field definitions](https://voteview.com/articles/data_help_members). Of 51,067 member-file rows, 7,721 fell in Congresses 106–119. Excluding 15 presidential rows yielded 7,706 House or Senate records and 7,691 distinct person–Congress–chamber keys. Multiple identifiers in the same chamber and Congress account for 15 extra rows. The data include 1,589 distinct ICPSR IDs for 1,570 people, with zero absent Bioguide values, zero conflicting ICPSR-to-person mappings and zero duplicate Congress/chamber/ICPSR keys. The only key without overlapping service was Julian C. Dixon in the 107th House. [The House's vacancy account](https://history.house.gov/DropdownTemplate?htmlContentID=36507224018&id=36507224009) confirms he died December 8, 2000 before taking office for that term. We retain him in the 106th and record the 107th discrepancy without creating extra service.

## Every missing match and multi-ID case

The table reports service appearances, exact chamber–Congress–Bioguide joins and all 47 unresolved appearances. “Multiple” counts joined appearances with more than one Voteview ID. Forty-four unresolved rows are delegates or resident commissioners. The three Senate gaps were John Cornyn (C001056) and James Talent (T000024) near the end of the 107th and Ben Sasse (S001197) at the start of the 118th. Those service windows do not by themselves imply a missed vote.

| Congress | House | Senate | Total | Matched | Multiple | No Voteview member row |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 106 | 442 | 102 | 544 | 539 | 3 | C000380, F000010, N000147, R000417, U000014 |
| 107 | 447 | 103 | 550 | 543 | 2 | A000359, C000380, F000010, N000147, U000014, C001056, T000024 |
| 108 | 444 | 100 | 544 | 539 | 1 | A000359, B001245, C000380, F000010, N000147 |
| 109 | 445 | 101 | 546 | 541 | 0 | B001245, C000380, F000010, F000452, N000147 |
| 110 | 453 | 102 | 555 | 555 | 0 | — |
| 111 | 451 | 110 | 561 | 561 | 4 | — |
| 112 | 451 | 102 | 553 | 547 | 0 | B001245, C000380, F000010, N000147, P000596, S001177 |
| 113 | 450 | 105 | 555 | 549 | 0 | B001245, C000380, F000010, N000147, P000596, S001177 |
| 114 | 447 | 100 | 547 | 541 | 0 | B001245, N000147, P000596, P000610, R000600, S001177 |
| 115 | 456 | 105 | 561 | 555 | 0 | B001245, G000582, N000147, P000610, R000600, S001177 |
| 116 | 448 | 102 | 550 | 550 | 3 | — |
| 117 | 455 | 102 | 557 | 557 | 0 | — |
| 118 | 451 | 105 | 556 | 555 | 1 | S001197 |
| 119 | 452 | 106 | 558 | 558 | 1 | — |

Aníbal Acevedo-Vilá (A000359), Carlos Romero-Barceló (R000417) and Robert A. Underwood (U000014) had no Voteview identifier anywhere in this interval. The other people with an unmatched appearance had at least one match elsewhere. To prevent double-counting transitions we keep every Voteview ID under the same Bioguide ID, with a distinct per-Congress and chamber lookup for vote rows. These 18 members had multiple Voteview IDs across the period.

| Bioguide | Roster name | ICPSR identifiers |
| --- | --- | --- |
| A000361 | Rodney Alexander | 20327, 90327 |
| A000367 | Justin Amash | 21143, 91143 |
| D000613 | Robert J. Dold | 21127, 21518 |
| F000257 | Michael P. Forbes | 29542, 99542 |
| G000280 | Virgil H. Goode Jr. | 29767, 89767, 99767 |
| G000557 | Parker Griffith | 20901, 90901 |
| G000570 | Frank C. Guinta | 21152, 21535 |
| H000067 | Ralph M. Hall | 14828, 94828 |
| J000072 | James M. Jeffords | 14240, 94240 |
| K000401 | Kevin Kiley | 22336, 92336 |
| M000206 | Matthew G. Martínez | 14879, 94879 |
| M001183 | Joe Manchin, III | 40915, 90915 |
| M001201 | Paul Mitchell | 21737, 91737 |
| P000596 | Pedro R. Pierluisi | 20964, 90964 |
| S000709 | Arlen Specter | 14910, 94910 |
| S001177 | Gregorio Kilili Camacho Sablan | 21996, 91996 |
| S001191 | Kyrsten Sinema | 21300, 91300 |
| V000133 | Jefferson Van Drew | 21980, 91980 |

Three roster IDs differed from every corresponding Voteview ID in the period. For William Tauzin (T000058) the roster has 14679 and Voteview has 94679. For Wes Watkins (W000194) those IDs are 14462 and 29749. For Ben Nighthorse Campbell (C000077) they are 15407 and 95407. Both source assertions remain available. The `source_icpsr` field preserves the roster ID. The convenience `icpsr` value accepts that ID only if it is present in Voteview, otherwise it uses a sole Voteview match or remains null. Five people with multiple possible matches and no preferred source match have a null convenience field (F000257, G000557, K000401, P000596, S001177), in addition to the three with no match. Joining votes requires the full `icpsr_ids` list and the specific Congress and chamber.

### Checks, shortfalls and reproducibility

- The full normal and optimized runs produced identical output bytes. All three [focused tests](../../../tests/test_stage_members.py) passed in each interpreter mode. They cover date boundaries, party changes, nonvoting offices, chamber switches, gaps, overlapping dates, multiple aliases, unmatched rows, duplicate keys and inconsistent identities.
- A separate in-memory SQL reconstruction over the same input data confirmed all 1,573 people, all 7,737 service keys and each key's complete alias set. All 7,705 Voteview rows with a service match agreed on state. The only numeric House district differences were 110 rows with Voteview district 1 and roster district 0. We retain the roster convention and do not use district to override Bioguide. We checked all 56,626 historical bill cases in the introduction comparison. Eleven missing sponsor IDs were reserved numbers, and all 53,182 eligible introduction cases had a roster match.
- An inspection of party fields found that 1,665 Voteview member rows encode numeric categories with a trailing decimal zero (555 in the 115th, 553 in the 116th and 557 in the 117th). This does not affect member identity. Party comparisons need to normalize the representation. The audit flagged this to the separate vote runner before interpreting its comparisons.
- The SQL check is a second implementation by the same reviewer. There was no independent human validation of every term or party date. We checked the lone Voteview-only service conflict against House history. No sample of individual roll-call choices was verified in this roster audit. Timing, cost and future attendance were not measured. The public sources can be revised and their present bytes do not certify historical availability.
- The [case-level audit](../../../data/stage-study/member-audit.json) retains all 63 people in both chambers, 41 people with longer breaks, 16 split-affiliation terms and the unmatched and conflicting identifiers. The [roster](../../../data/stage-study/members.json) and [service panel](../../../data/stage-study/member-panel.json) retain dates and all assignments in ignored local storage. These runtime data links require the retained local study directory.

| Record | SHA-256 |
| --- | --- |
| [Current member source](https://github.com/unitedstates/congress-legislators/blob/869220c8d07fd1edbe61c100219e636d08aa97a8/legislators-current.yaml) | `8663fa3c8d80e72ea75ab9d1deb281c0cbdacb2e1ed97586bd6bf45daf5a7aee` |
| [Historical member source](https://github.com/unitedstates/congress-legislators/blob/869220c8d07fd1edbe61c100219e636d08aa97a8/legislators-historical.yaml) | `b6ef36e1dae80227010a6844c53493fa4f66422c22a183fec9eadc2082ffb0f8` |
| [Voteview member export](https://voteview.com/static/data/out/members/HSall_members.csv) | `5feec3d07233bc0bee8f93795bbdddfbc7f9d7875a110d0fd009741953883dd1` |
| [Script](../../../scripts/stage_members.py) | `842ee1d6192400140a591b5a470b1156a6915bc2aa86eb1adea238a4499e08e1` |
| [Tests](../../../tests/test_stage_members.py) | `1c7a1dd6c952cd5eaa5bd71b0c8cfed52e9864924229daf2790bab0dd758fe2d` |
| [Roster](../../../data/stage-study/members.json) | `98e46745929f8337897172ea228657bbe02272d456d517c89903ea4ccbab1f7d` |
| [Service panel](../../../data/stage-study/member-panel.json) | `ff5dd7dc64f737cb1ce01c236804212a269c15918c3af1a3b5c66c45b8bd3ab8` |
| [Audit](../../../data/stage-study/member-audit.json) | `1de37a0880f4b0958c2110542d091fe4e5a6f42246ffee3c75dcf1244ec859be` |

From the repository root, use the bare clone also used for the [chair lookup](2026-12-18-stage-chairs.md). The script requires Python, Git and Ruby with the standard YAML and JSON libraries. This run used Python 3.9.6 and Ruby 2.6.10. The optional download fetches only the missing Voteview source and rejects changed bytes, so a later version requires the original retained export or a new study manifest. Existing output files are compared rather than replaced.

```sh
test -d data/stage-study/chair-history.git || git clone --bare --single-branch https://github.com/unitedstates/congress-legislators.git data/stage-study/chair-history.git
python3 -m scripts.stage_members --download
python3 -O -m scripts.stage_members
python3 -m unittest tests.test_stage_members -q
python3 -O -m unittest tests.test_stage_members -q
```
