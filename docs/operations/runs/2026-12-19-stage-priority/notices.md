# House floor notices · 19 December 2026

The House archive supplied **4,737 distinct bill-week postings for 4,495 bills** across 289 weeks. Of these postings, 4,002 were known from the surviving item record before the listed Monday and 735 were published or revised during that week. The House listed 4,197 H.R. and 540 S. bill-weeks. A Senate bill listed here was a candidate for House consideration. This inventory measures documented postings, without testing outcomes or private intent.

## Coverage and evidence

The [House document repository](https://docs.house.gov/committee/Help.aspx) provides a weekly XML file of texts for potential floor consideration. A single stream requested each of the 520 Monday paths from January 2, 2017 through December 14, 2026, spacing requests by at least 0.55 seconds. It cached responses, with no retries. There were 304 HTTP 200 schedules, 216 HTTP 404 responses and no parse failures. No inference about whether the House sat, a vote was planned or a posting once existed is possible from a missing file. The [manifest](notice-manifest.json) lists every missing Monday under `gaps`. The [weekly source index](notice-sources.json) provides all URLs, response codes, hashes and counts.

| Congress | Mondays checked | Schedules | HTTP 404 | Bill-week postings | Distinct bills |
| --- | ---: | ---: | ---: | ---: | ---: |
| 115 | 105 | 67 | 38 | 1,106 | 1,060 |
| 116 | 104 | 61 | 43 | 857 | 820 |
| 117 | 104 | 55 | 49 | 893 | 878 |
| 118 | 105 | 64 | 41 | 894 | 804 |
| 119 through Dec 14 | 102 | 57 | 45 | 987 | 933 |
| Total | 520 | 304 | 216 | 4,737 | 4,495 |

Monday counts group by the two calendar years, including weeks that cross a Congress boundary. Bill counts use the valid Congress on the source. This calendar spans more weeks than the evaluation windows. The forecast join rejects dates outside each case’s eligibility.

The [item ledger](notice-items.tsv) records all 5,631 primary rows. A qualifying `legis-num` must contain a single, direct H.R. or S. number and the week must be wholly within the source Congress. This excludes 841 indirect or nonbill rows, including amendment descriptions, placeholders and resolutions, plus 21 rows from boundary weeks. The [January 2, 2017 XML](https://docs.house.gov/billsthisweek/20170102/20170102.xml) still names Congress 114. Inferring 115 from that week’s year would silently change identities.

## Timing rule

- A row needs its own addition and publication timestamps. Each revision needs its own change and publication times. A publication must appear in that week’s list of releases and cannot predate the corresponding edit. Use the **last confirmed item publication**, including edits that might change a bill number. Never apply the first publication of the whole week to every item.
- The ledger preserves the internal and public timestamps as provided without a UTC offset. Its `updates` and `files` fields contain pairs of change or addition time and publication time. File attachments, reports, subitems and unrelated amendments do not date a bill listing. For instance, in the [January 9, 2017 XML](https://docs.house.gov/billsthisweek/20170109/20170109.xml), item 402124 for H.R. 306 was added January 5 at 16:39:47.777 and first published at 17:00:11.727. An edit on January 6 at 10:29:55.807 appeared at 10:45:47.460. Availability is January 6 and the first permissible checkpoint is January 7.
- Nine rows lack a usable timestamp. Eleven more were revised after the scheduled Sunday and cannot substantiate an earlier posting of the surviving text. For example, [item 402303](https://docs.house.gov/billsthisweek/20170424/20170424.xml) was first published April 26 but its last revision was published May 3. Among 4,749 eligible item rows, 758 were dated later than their original publication day. The [join table](notice-house.tsv) uses the earliest independently qualifying item per bill-week, collapsing 12 duplicate rows.
- The [feature join](../../../../scripts/stage_priority_inputs.py) requires `introduction ≤ available < checkpoint`. It marks any prior posting, one within 14 days, and postings for the current or following week. The source does not record intraday timezone offsets. The conservative day rule excludes same-day postings.
- No primary item had a nonempty removal date. The code retains qualifying past publications even if later removed. A zero count of supplied removal timestamps does **not** imply zero cancellations. Later additions, revisions and missing or deleted items preclude a certified as-of history. Later changes may hide a bill that was visible at the time. No planned floor action, legislative priority, future hearing or vote can be established solely by these fields.

## Scope of other scheduling sources

The [House committee repository](https://docs.house.gov/Committee/Calendar/ByEvent.aspx?EventID=106576) can retain postponements, subsequent scheduling and dated documents. The [Library of Congress committee meeting API](https://github.com/LibraryOfCongress/api.congress.gov/blob/main/Documentation/CommitteeMeetingEndpoint.md) describes a meeting date, status and record update timestamp. A meeting’s original announcement cannot date a bill added later to its agenda. Senate notices in the [2017](https://www.govinfo.gov/content/pkg/CREC-2017-07-10/html/CREC-2017-07-10-pt1-PgE950.htm) and [2026](https://www.govinfo.gov/content/pkg/CREC-2026-07-15/html/CREC-2026-07-15-pt1-PgE697-3.htm) Congressional Record describe periodic schedule summaries, sometimes topic-only. The [Senate tentative schedule](https://www.senate.gov/legislative/2017_schedule.htm) identifies expected nonsitting periods. No complete two-chamber, bill-specific revision history was verified. Those sources were excluded. Recorded hearings and other procedural actions belong to the separate activity measures.

## Validation and reproduction

Six [synthetic tests](../../../../tests/test_stage_floor_notices.py) passed in standard and optimized Python. A read-only, network-disabled replay regenerated every derived file byte-for-byte. A separate check by the same implementer rehashed each raw response and compared XML item keys and timestamps, direct bill numbers, eligible release dates and earliest-by-week deduplication. All 4,495 retained IDs occurred among the 74,254 H.R. and S. official BILLSTATUS filenames. This verifies identity and transformation, without measuring historic schedule completeness or predicting passage.

[Extractor](../../../../scripts/stage_floor_notices.py) SHA-256 `c71af676060fe87f12cb06689528ec9f383c9fd66cf555af362404d2febd6c6c`. Manifest SHA-256 `7577dbf2c33c51889a3a1f9e425bdc47706a83ce510aea6531dc77fc5291c715`. The manifest records the three data file hashes before the public copies received a `notice-` prefix. The [join register](notice-house.tsv) SHA-256 is `cae9d488545b0950ea41a9aba316d0aa53540688f4e2ae06aa88a45bcb2c90eb`.

From the repository root, the first command acquires uncached responses. Fresh public content or HTTP headers may differ. Raw headers and response bodies stay in ignored storage.

```sh
python3 -m scripts.stage_floor_notices --download
python3 -m scripts.stage_floor_notices
python3 -m unittest -v tests.test_stage_floor_notices
python3 -O -m unittest tests.test_stage_floor_notices
docker run --rm --network none --read-only --cpus 1 --cap-drop ALL \
  -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/tests:/study/tests:ro" \
  -v "$PWD/data/priority-20261219/notices:/study/data/priority-20261219/notices:ro" \
  momentum-stage:v1 -O -m scripts.stage_floor_notices
```
