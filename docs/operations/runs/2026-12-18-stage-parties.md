# Congressional party divisions used in the stage study

Reviewed December 18, 2026. The [join table](2026-12-18-stage-parties.json) uses the House Historian’s initial election figures and the Senate Historical Office’s organizational divisions. The Senate entry for the 117th uses the post-runoff majority with the date exception below. The counts describe the political setting of each Congress. Daily voting strength varied.

| Congress | Term begins | House D | House R | House other | Unfilled | Control | Senate D | Senate R | Senate I | Unfilled | Control |
|---|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| 115 | Jan 3, 2017 | 194 | 241 | 0 | 0 | R | 46 | 52 | 2 | 0 | R |
| 116 | Jan 3, 2019 | 235 | 199 | 0 | 1 | D | 45 | 53 | 2 | 0 | R |
| 117 | Jan 3, 2021 | 222 | 212 | 0 | 1 | D | 48 | 50 | 2 | 0 | D from Jan 20 |
| 118 | Jan 3, 2023 | 213 | 222 | 0 | 0 | R | 48 | 49 | 3 | 0 | D |
| 119 | Jan 3, 2025 | 215 | 220 | 0 | 0 | R | 45 | 53 | 2 | 0 | R |

All rows reconcile to 435 voting House seats and 100 Senate seats including unfilled positions. Delegates and the Resident Commissioner are excluded. D and R are party labels. Independent senators are counted once under other and caucused with Democrats for organizing purposes. Control follows the organizing majority. Later switches, appointments and vacancies do not silently revise the baseline.

## Evidence and dates

- The [House Historian’s party division series](https://history.house.gov/Institution/Party-Divisions/Party-Divisions/) reports election returns. The missing certificates for NC-09 in the 116th and NY-22 in the 117th explain the two initial gaps. The JSON field `vacant` includes such unfilled seats in that series. An initial election result need not equal the number actually sworn in.
- The [Senate Historical Office](https://www.senate.gov/about/parties-leadership/party-division.shtml) provides opening and session-level counts. Its [historical notes](https://www.senate.gov/pagelayout/history/one_item_and_teasers/partydiv.htm) describe independent caucus affiliations. The [House Historian’s control table](https://history.house.gov/Institution/Presidents-Coinciding/Party-Government/) independently lists the same majority parties.
- **117th Senate exception.** From January 3 through January 19, 2021, use 46 D, 51 R, 2 I, 1 vacant and Republican control. On January 20, Georgia’s Jon Ossoff and Raphael Warnock took office. The two independents produced a 50–50 caucus division, with Vice President Kamala Harris able to break ties for the Democratic majority. A day-level join assigns January 20 to the incoming organization and cannot distinguish actions earlier that day.
- In the 115th, Doug Jones’s January 3, 2018 seating brought the balance to 47 D, 51 R, 2 I. Mark Kelly’s December 2, 2020 seating in the 116th produced 46 D, 52 R, 2 I. On May 31, 2024, Joe Manchin’s move to independent brought the 118th to 47 D, 49 R, 4 I without changing the organizing majority. None of these headcount changes moved control.
- For the 119th, the 53 Republican Senate places include Jim Justice’s seat even though he took the oath on January 14, 2025. The [Senate Daily Press Gallery](https://www.dailypress.senate.gov/on-the-floor/senate-facts/) reported 46 D, 52 R and 2 I on December 15, 2026. The [House Clerk’s dated snapshot](https://clerk.house.gov/Home/) showed 213 D, 218 R, 1 I and 3 vacancies on December 16, 2026. Both snapshots retain Republican control. These live pages can change.

The table supports descriptive comparisons. Majority affiliation does not establish a bill’s priority, a committee’s preferences or an individual member’s vote. It cannot reconstruct a daily roster. No model fitting, calibration, predictive testing or independent human adjudication occurred here.

## Reproduction and provenance

The [five-row JSON](2026-12-18-stage-parties.json) is a manual transcription of the official series above with chamber keys `House` and `Senate`, plus the indicated vacancy arithmetic. It can be copied unchanged to the ignored runtime directory. SHA-256 is `943ef1bdc3578ef3bbcc7a3c9e53f784248ac6aa7642f7bacf1a4e1dfadf2d30`.

```sh
mkdir -p data/stage-study
cp -n docs/operations/runs/2026-12-18-stage-parties.json data/stage-study/parties.json
cmp docs/operations/runs/2026-12-18-stage-parties.json data/stage-study/parties.json
shasum -a 256 docs/operations/runs/2026-12-18-stage-parties.json
```

Retained source snapshots are local observations, without external attestation, under `data/stage-study/party-sources/`. The House historian series has SHA-256 `68f685aec1399c29d73ab372dbcc5042d8e1faa6d876ac748e15f09ac98a9aeb`, the Senate historical division page `dcc4dd461e1fb5e11972b8479a113c3db94aee73131bd8d5caefa37b79f2b4f5`, the House control page `ebd4e89bfd54ced2bcc4d2c95d8743a32895e22eeae219dd02ac95dc822c6c23` and the Senate press page `7724fe241df0eb4029be6519851571a54e8deb27bf2453cebeb54d2509b3e5fe`. The House Clerk comparison and older Senate notes use dated web search extracts. Their locally retrieved shells did not independently reproduce those rendered details.
