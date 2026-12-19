# Senate notice audit for the expanded agenda study

The independent reader matched the dates, panels, agenda categories and bill references in **all 7,576 retained schedule entries and 4,110 bill links**. The source imposes two important limits. The availability screen removed all 108th–110th notices. A hearing flag can describe the overall entry even when a particular bill appears only in a separate business session. There was no model fitting or scoring in this review.

## Archive and coverage

The [independent reader](../../../../scripts/review_expanded_senate.py) reopened the 3,922 stored GovInfo responses, verified recorded lengths, digests, URLs and metadata, traversed the MODS XML constituents and located schedule headings in the HTML. It did not import the producer. It matched entries by full normalized text hash, parent and date, then checked types, lists and the ordering of newly assigned IDs. It also verified that all earlier event records and both earlier crosswalks survived exactly. The accepted [entries](senate/entries.tsv), [panel rows](senate/panels.tsv) and [bill citations](senate/notices.tsv) reconciled, with zero retained-entry differences, zero additional eligible raw entries under the reader's rules and zero differences in the selected source counts. The [review file](senate-review.json) gives raw links and hashes, line ranges, all sampled IDs, near misses, mixed-event details, counts and shortages.

From January 3, 2003 through December 9, 2026 the check covered every Monday and Wednesday, 2,498 dates in all. The 802 redirects all pointed to GovInfo's error page. Among 1,696 successful issue packages, 274 had no matching Senate Committee Meetings article. Some packages contained multiple articles. Of 1,424 articles, 56 had no unique schedule header. Package creation lagged the issue by more than seven days in 924 articles and by more than 30 days in 880. The table counts lag across all located articles, including those without a schedule header. The producer reports that lag only after its header screen.

| Congress | Dates | HTTP 200 | Redirects | Articles | Lag >30 days | No header | No lead | Retained | Named | Bill links | 1-day links | Hearing / markup / other pools |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 108 | 208 | 129 | 79 | 105 | 105 | 0 | 2,734 | 0 | 0 | 0 | 0 | 0 / 0 / 0 |
| 109 | 209 | 124 | 85 | 109 | 109 | 0 | 2,882 | 0 | 0 | 0 | 0 | 0 / 0 / 0 |
| 110 | 209 | 146 | 63 | 94 | 94 | 3 | 2,184 | 0 | 0 | 0 | 0 | 0 / 0 / 0 |
| 111 | 208 | 144 | 64 | 128 | 86 | 5 | 1,766 | 955 | 91 | 378 | 100 | 55 / 2 / 34 |
| 112 | 210 | 137 | 73 | 112 | 46 | 3 | 980 | 1,399 | 108 | 461 | 119 | 54 / 0 / 54 |
| 113 | 208 | 136 | 72 | 129 | 79 | 4 | 1,566 | 878 | 69 | 304 | 80 | 33 / 0 / 36 |
| 114 | 209 | 141 | 68 | 122 | 74 | 5 | 1,357 | 764 | 82 | 377 | 145 | 42 / 1 / 39 |
| 115 | 209 | 154 | 55 | 143 | 74 | 7 | 1,146 | 917 | 83 | 493 | 245 | 45 / 0 / 38 |
| 116 | 208 | 151 | 57 | 130 | 66 | 10 | 998 | 585 | 67 | 350 | 175 | 35 / 1 / 31 |
| 117 | 209 | 146 | 63 | 121 | 63 | 5 | 959 | 787 | 83 | 537 | 326 | 35 / 0 / 48 |
| 118 | 209 | 132 | 77 | 98 | 57 | 6 | 814 | 346 | 38 | 554 | 191 | 10 / 0 / 28 |
| 119 | 202 | 156 | 46 | 133 | 27 | 8 | 656 | 945 | 86 | 656 | 404 | 26 / 3 / 57 |
| Total | 2,498 | 1,696 | 802 | 1,424 | 880 | 56 | 18,042 | 7,576 | 707 | 4,110 | 1,785 | 335 / 7 / 365 |

The availability proxy is the later of package creation and the day after the issue. It does not establish the first public posting time. Exclude meetings at or before that proxy. This discarded 18,042 candidate entries containing 7,725 bill citations before inventory screening. The first three Congresses alone lost 7,800 entries and 2,242 citations. Late re-indexing of old packages can therefore look like missing announcements. The supplementary reader also encountered 189 panel headings without a usable preceding date, 195 beyond the time or Congress window, 39 empty or withdrawn entries and 39 other body boundaries. Those diagnostic categories do not measure the number of actual meetings.

The retained 707 named entries include 1,840 hearing-category citations, 19 markup citations and 2,251 other citations. There are 2,869 distinct bill IDs and 3,476 distinct bill and meeting-day combinations. A schedule can recur across issues. In 1,785 of the 4,110 bill links there was only one day of lead, leaving no day strictly between availability and meeting. The remaining 2,325 links still have to satisfy bill-specific eligibility and the applicable prediction window.

Compared with the [prior audit](../2026-12-19-stage-agenda/senate-review.md), v2 adds 4,129 entries, 351 named entries and 1,540 links. Of those links, 1,520 are from the 111th–114th. The only later addition is a [December 7, 2026 notice](https://www.govinfo.gov/content/pkg/CREC-2026-12-07/html/CREC-2026-12-07-pt1-PgE1333-2.htm) with 20 bills, a December 8 availability proxy and December 9 meeting. It falls beyond the last complete weekly forecast ending December 6. Thus added direct bill citations in the fixed 115th–119th weekly comparison come solely from House coverage. Additional panel-level entries may still matter to other tests.

## Sample, semantic checks and gaps

The two lowest SHA-256 ranks per Congress and kind were selected from named entries. The input is UTF-8 text consisting of `expanded-senate-check-v1`, a tab and the published event ID, with no trailing newline. **42 of 72 slots** were available. The 18 hearing, six markup and 18 other entries contained 225 links to 222 distinct bills. Every selected item matched the dated source block and the assigned entry-level keyword category. The full 30-slot shortfall was six each in the 108th–110th, two markup slots each in the 112th, 113th, 115th, 117th and 118th, and one markup slot each in the 114th and 116th. No substitutions were made.

The review inspected the agenda wording for these 42 entries. Three combined business and hearing entries are especially instructive. On [December 4, 2017](https://www.govinfo.gov/content/pkg/CREC-2017-12-04/html/CREC-2017-12-04-pt1-PgE1649-2.htm), S. 1870 was business only. The hearing concerned S. 664 and S. 1770. On [January 13, 2020](https://www.govinfo.gov/content/pkg/CREC-2020-01-13/html/CREC-2020-01-13-pt1-PgE30-4.htm), H.R. 5430 was business only. On [April 17, 2024](https://www.govinfo.gov/content/pkg/CREC-2024-04-17/html/CREC-2024-04-17-pt1-PgE365-4.htm), S. 616, S. 2868, S. 3022 and H.R. 1240 were business only. The hearing concerned S. 465 and S. 2695. Across the archive, 51 named hearing entries explicitly began with business and transitioned to a hearing after “followed by”. They contained 129 business-only bill links and 42 hearing-only links. This is a narrow check that can miss differently worded transitions.

A more permissive search allowing omitted punctuation found 25 additional apparent bill references in retained entries. Inspection found six Senate room numbers and 19 possessive endings followed by numbers. None was a missing bill citation. The first pass through the independent reader mistook the room label SDG 50 for a date in the [April 18, 2012 article](https://www.govinfo.gov/content/pkg/CREC-2012-04-18/html/CREC-2012-04-18-pt1-PgE581.htm), causing five unmatched entries. Restricting month names to calendar months resolved all five against unchanged producer files. No sample item was replaced.

| Congress | Article, entry and source lines | Available | Meeting | Panel | Type | Links | Business-only in hearing |
|---|---|---|---|---|---|---:|---:|
| 111 | [2009-12-02 E2874-2#v2-5](https://www.govinfo.gov/content/pkg/CREC-2009-12-02/html/CREC-2009-12-02-pt1-PgE2874-2.htm) L91–122 | 2009-12-03 | 2009-12-08 | sseg00 | hearing | 9 | 0 |
| 111 | [2009-12-09 E2919-2#v2-13](https://www.govinfo.gov/content/pkg/CREC-2009-12-09/html/CREC-2009-12-09-pt1-PgE2919-2.htm) L133–153 | 2009-12-10 | 2009-12-17 | sseg00 | hearing | 5 | 0 |
| 111 | [2009-06-15 E1431#v2-14](https://www.govinfo.gov/content/pkg/CREC-2009-06-15/html/CREC-2009-06-15-pt1-PgE1431.htm) L150–157 | 2009-06-16 | 2009-06-18 | sssb00 | markup | 2 | 0 |
| 111 | [2009-07-13 E1745#v2-2](https://www.govinfo.gov/content/pkg/CREC-2009-07-13/html/CREC-2009-07-13-pt1-PgE1745.htm) L41–49 | 2009-07-14 | 2009-07-15 | ssra00 | markup | 1 | 0 |
| 111 | [2010-06-21 E1151#v2-14](https://www.govinfo.gov/content/pkg/CREC-2010-06-21/html/CREC-2010-06-21-pt1-PgE1151.htm) L126–140 | 2010-06-22 | 2010-06-24 | ssju00 | other | 3 | 0 |
| 111 | [2010-11-29 E2002#v2-11](https://www.govinfo.gov/content/pkg/CREC-2010-11-29/html/CREC-2010-11-29-pt1-PgE2002.htm) L165–206 | 2010-11-30 | 2010-12-02 | ssfr00 | other | 4 | 0 |
| 112 | [2012-01-30 E87-2#v2-11](https://www.govinfo.gov/content/pkg/CREC-2012-01-30/html/CREC-2012-01-30-pt1-PgE87-2.htm) L94–104 | 2012-01-31 | 2012-02-02 | slia00 | hearing | 3 | 0 |
| 112 | [2011-05-11 E871#v2-19](https://www.govinfo.gov/content/pkg/CREC-2011-05-11/html/CREC-2011-05-11-pt1-PgE871.htm) L168–242 | 2011-05-12 | 2011-05-18 | sseg00 | hearing | 20 | 0 |
| 112 | [2011-07-06 E1249#v2-9](https://www.govinfo.gov/content/pkg/CREC-2011-07-06/html/CREC-2011-07-06-pt1-PgE1249.htm) L86–94 | 2011-07-07 | 2011-07-13 | sshr00 | other | 2 | 0 |
| 112 | [2011-04-11 E692#v2-20](https://www.govinfo.gov/content/pkg/CREC-2011-04-11/html/CREC-2011-04-11-pt1-PgE692.htm) L176–190 | 2011-04-12 | 2011-04-14 | ssju00 | other | 2 | 0 |
| 113 | [2013-07-10 E1043-6#v2-6](https://www.govinfo.gov/content/pkg/CREC-2013-07-10/html/CREC-2013-07-10-pt1-PgE1043-6.htm) L69–72 | 2013-07-11 | 2013-07-16 | ssfr00 | hearing | 1 | 0 |
| 113 | [2013-07-15 E1059#v2-24](https://www.govinfo.gov/content/pkg/CREC-2013-07-15/html/CREC-2013-07-15-pt1-PgE1059.htm) L183–189 | 2013-07-16 | 2013-07-23 | sseg00 | hearing | 1 | 0 |
| 113 | [2014-03-24 E427-2#v2-24](https://www.govinfo.gov/content/pkg/CREC-2014-03-24/html/CREC-2014-03-24-pt1-PgE427-2.htm) L178–202 | 2014-03-25 | 2014-03-27 | ssju00 | other | 1 | 0 |
| 113 | [2013-07-29 E1151-2#v2-5](https://www.govinfo.gov/content/pkg/CREC-2013-07-29/html/CREC-2013-07-29-pt1-PgE1151-2.htm) L56–70 | 2013-07-30 | 2013-07-31 | sshr00 | other | 1 | 0 |
| 114 | [2015-07-15 E1076-2#v2-16](https://www.govinfo.gov/content/pkg/CREC-2015-07-15/html/CREC-2015-07-15-pt1-PgE1076-2.htm) L130–139 | 2015-07-16 | 2015-08-04 | sseg00 | hearing | 1 | 0 |
| 114 | [2016-06-13 E900#v2-21](https://www.govinfo.gov/content/pkg/CREC-2016-06-13/html/CREC-2016-06-13-pt1-PgE900.htm) L219–234 | 2016-06-14 | 2016-06-22 | ssev00 | hearing | 2 | 0 |
| 114 | [2015-12-07 E1721-5#v2-11](https://www.govinfo.gov/content/pkg/CREC-2015-12-07/html/CREC-2015-12-07-pt1-PgE1721-5.htm) L146–154 | 2015-12-08 | 2015-12-09 | ssva00 | markup | 2 | 0 |
| 114 | [2016-04-25 E578-5#v2-1](https://www.govinfo.gov/content/pkg/CREC-2016-04-25/html/CREC-2016-04-25-pt1-PgE578-5.htm) L35–61 | 2016-04-26 | 2016-04-27 | sscm00 | other | 7 | 0 |
| 114 | [2015-03-23 E386-4#v2-16](https://www.govinfo.gov/content/pkg/CREC-2015-03-23/html/CREC-2015-03-23-pt1-PgE386-4.htm) L136–149 | 2015-03-24 | 2015-03-26 | ssju00 | other | 2 | 0 |
| 115 | [2017-12-04 E1649-2#7](https://www.govinfo.gov/content/pkg/CREC-2017-12-04/html/CREC-2017-12-04-pt1-PgE1649-2.htm) L72–85 | 2017-12-05 | 2017-12-06 | slia00 | hearing | 3 | 1 |
| 115 | [2017-07-10 E950#10](https://www.govinfo.gov/content/pkg/CREC-2017-07-10/html/CREC-2017-07-10-pt1-PgE950.htm) L121–134 | 2017-07-11 | 2017-07-12 | slia00 | hearing | 3 | 0 |
| 115 | [2018-06-25 E912-2#12](https://www.govinfo.gov/content/pkg/CREC-2018-06-25/html/CREC-2018-06-25-pt1-PgE912-2.htm) L132–163 | 2018-06-26 | 2018-06-28 | ssju00 | other | 3 | 0 |
| 115 | [2018-03-05 E260-5#3](https://www.govinfo.gov/content/pkg/CREC-2018-03-05/html/CREC-2018-03-05-pt1-PgE260-5.htm) L56–61 | 2018-03-06 | 2018-03-07 | ssga00 | other | 1 | 0 |
| 116 | [2020-06-10 E525-2#12](https://www.govinfo.gov/content/pkg/CREC-2020-06-10/html/CREC-2020-06-10-pt1-PgE525-2.htm) L107–124 | 2020-06-11 | 2020-06-24 | slia00 | hearing | 7 | 0 |
| 116 | [2020-01-13 E30-4#1](https://www.govinfo.gov/content/pkg/CREC-2020-01-13/html/CREC-2020-01-13-pt1-PgE30-4.htm) L36–43 | 2020-01-14 | 2020-01-15 | sscm00 | hearing | 1 | 1 |
| 116 | [2020-01-08 E16#1](https://www.govinfo.gov/content/pkg/CREC-2020-01-08/html/CREC-2020-01-08-pt1-PgE16.htm) L35–42 | 2020-01-09 | 2020-01-14 | ssbu00 | markup | 1 | 0 |
| 116 | [2019-11-06 E1401-2#2](https://www.govinfo.gov/content/pkg/CREC-2019-11-06/html/CREC-2019-11-06-pt1-PgE1401-2.htm) L43–121 | 2019-11-07 | 2019-11-13 | sscm00 | other | 21 | 0 |
| 116 | [2019-05-06 E543-2#12](https://www.govinfo.gov/content/pkg/CREC-2019-05-06/html/CREC-2019-05-06-pt1-PgE543-2.htm) L102–132 | 2019-05-07 | 2019-05-09 | ssju00 | other | 5 | 0 |
| 117 | [2022-05-09 E465-2#4](https://www.govinfo.gov/content/pkg/CREC-2022-05-09/html/CREC-2022-05-09-pt1-PgE465-2.htm) L84–146 | 2022-05-10 | 2022-05-11 | sseg00 | hearing | 21 | 0 |
| 117 | [2022-03-21 E285-6#8](https://www.govinfo.gov/content/pkg/CREC-2022-03-21/html/CREC-2022-03-21-pt1-PgE285-6.htm) L133–152 | 2022-03-22 | 2022-03-23 | slia00 | hearing | 6 | 0 |
| 117 | [2021-11-29 E1275-2#8](https://www.govinfo.gov/content/pkg/CREC-2021-11-29/html/CREC-2021-11-29-pt1-PgE1275-2.htm) L121–156 | 2021-11-30 | 2021-12-02 | ssju00 | other | 2 | 0 |
| 117 | [2021-07-19 E778#11](https://www.govinfo.gov/content/pkg/CREC-2021-07-19/html/CREC-2021-07-19-pt1-PgE778.htm) L111–139 | 2021-07-20 | 2021-07-22 | ssju00 | other | 4 | 0 |
| 118 | [2024-04-17 E365-4#1](https://www.govinfo.gov/content/pkg/CREC-2024-04-17/html/CREC-2024-04-17-pt1-PgE365-4.htm) L35–57 | 2024-04-18 | 2024-05-01 | slia00 | hearing | 6 | 4 |
| 118 | [2024-04-10 E328#21](https://www.govinfo.gov/content/pkg/CREC-2024-04-10/html/CREC-2024-04-10-pt1-PgE328.htm) L240–247 | 2024-04-11 | 2024-04-17 | slia00 | hearing | 2 | 0 |
| 118 | [2023-03-06 E177-2#16](https://www.govinfo.gov/content/pkg/CREC-2023-03-06/html/CREC-2023-03-06-pt1-PgE177-2.htm) L152–163 | 2023-03-07 | 2023-03-08 | ssga00 | other | 1 | 0 |
| 118 | [2023-09-18 E858-2#11](https://www.govinfo.gov/content/pkg/CREC-2023-09-18/html/CREC-2023-09-18-pt1-PgE858-2.htm) L113–188 | 2023-09-19 | 2023-09-21 | sseg00 | other | 26 | 0 |
| 119 | [2026-06-01 E505-2#5](https://www.govinfo.gov/content/pkg/CREC-2026-06-01/html/CREC-2026-06-01-pt1-PgE505-2.htm) L56–74 | 2026-06-02 | 2026-06-03 | slia00 | hearing | 9 | 0 |
| 119 | [2025-05-14 E428-4#24](https://www.govinfo.gov/content/pkg/CREC-2025-05-14/html/CREC-2025-05-14-pt1-PgE428-4.htm) L197–268 | 2025-05-15 | 2025-05-21 | ssva00 | hearing | 20 | 0 |
| 119 | [2026-07-29 E751-2#6](https://www.govinfo.gov/content/pkg/CREC-2026-07-29/html/CREC-2026-07-29-pt1-PgE751-2.htm) L65–81 | 2026-07-30 | 2026-08-05 | sscm00 | markup | 5 | 0 |
| 119 | [2026-07-15 E697-3#6](https://www.govinfo.gov/content/pkg/CREC-2026-07-15/html/CREC-2026-07-15-pt1-PgE697-3.htm) L108–151 | 2026-07-16 | 2026-07-22 | sscm00 | markup | 7 | 0 |
| 119 | [2026-09-28 E994#10](https://www.govinfo.gov/content/pkg/CREC-2026-09-28/html/CREC-2026-09-28-pt1-PgE994.htm) L280–295 | 2026-09-29 | 2026-10-01 | ssju00 | other | 1 | 0 |
| 119 | [2026-01-12 E28-4#6](https://www.govinfo.gov/content/pkg/CREC-2026-01-12/html/CREC-2026-01-12-pt1-PgE28-4.htm) L63–97 | 2026-01-14 | 2026-01-15 | ssju00 | other | 1 | 0 |

### Checks of suppressed entries

For each Congress the same rank function uses the article ID, an @ symbol and the one-based heading line in place of an event ID. The lowest-ranked suppressed entry with an inventory-matched bill was examined. All 12 slots were available, covering 109 bill citations. In each case the availability proxy was on or after the meeting date. Each row contains its actual package creation date, even when the metadata was created years later.

| Congress | Issue and lines | MODS creation | Availability | Meeting | Panel | Links |
|---|---|---|---|---|---|---:|
| 108 | [2004-03-08](https://www.govinfo.gov/content/pkg/CREC-2004-03-08/html/CREC-2004-03-08-pt1-PgE318.htm) L134–151 | 2010-09-02 | 2010-09-02 | 2004-03-10 | sseg00 | 7 |
| 109 | [2006-09-18](https://www.govinfo.gov/content/pkg/CREC-2006-09-18/html/CREC-2006-09-18-pt1-PgE1745-2.htm) L155–173 | 2014-03-14 | 2014-03-14 | 2006-09-21 | ssev00 | 1 |
| 110 | [2008-09-15](https://www.govinfo.gov/content/pkg/CREC-2008-09-15/html/CREC-2008-09-15-pt1-PgE1792.htm) L172–201 | 2010-09-22 | 2010-09-22 | 2008-09-18 | ssju00 | 2 |
| 111 | [2010-06-09](https://www.govinfo.gov/content/pkg/CREC-2010-06-09/html/CREC-2010-06-09-pt1-PgE1062.htm) L163–168 | 2010-11-06 | 2010-11-06 | 2010-06-24 | sseg00 | 1 |
| 112 | [2011-05-09](https://www.govinfo.gov/content/pkg/CREC-2011-05-09/html/CREC-2011-05-09-pt1-PgE835.htm) L361–437 | 2012-04-24 | 2012-04-24 | 2011-05-18 | sseg00 | 20 |
| 113 | [2014-07-23](https://www.govinfo.gov/content/pkg/CREC-2014-07-23/html/CREC-2014-07-23-pt1-PgE1218.htm) L151–217 | 2015-12-15 | 2015-12-15 | 2014-07-30 | ssga00 | 14 |
| 114 | [2015-02-09](https://www.govinfo.gov/content/pkg/CREC-2015-02-09/html/CREC-2015-02-09-pt1-PgE178-3.htm) L184–189 | 2016-01-29 | 2016-01-29 | 2015-02-12 | ssas00 | 1 |
| 115 | [2018-06-11](https://www.govinfo.gov/content/pkg/CREC-2018-06-11/html/CREC-2018-06-11-pt1-PgE819-2.htm) L67–163 | 2018-10-16 | 2018-10-16 | 2018-06-13 | ssga00 | 27 |
| 116 | [2019-12-09](https://www.govinfo.gov/content/pkg/CREC-2019-12-09/html/CREC-2019-12-09-pt1-PgE1565.htm) L35–82 | 2019-12-11 | 2019-12-11 | 2019-12-11 | sscm00 | 14 |
| 117 | [2021-07-28](https://www.govinfo.gov/content/pkg/CREC-2021-07-28/html/CREC-2021-07-28-pt1-PgE838-2.htm) L119–152 | 2021-10-20 | 2021-10-20 | 2021-08-04 | sscm00 | 6 |
| 118 | [2024-07-24](https://www.govinfo.gov/content/pkg/CREC-2024-07-24/html/CREC-2024-07-24-pt1-PgE770-2.htm) L91–95 | 2025-06-13 | 2025-06-13 | 2024-07-31 | sseg00 | 1 |
| 119 | [2025-12-15](https://www.govinfo.gov/content/pkg/CREC-2025-12-15/html/CREC-2025-12-15-pt1-PgE1201-2.htm) L35–91 | 2025-12-17 | 2025-12-17 | 2025-12-17 | sseg00 | 15 |

Line numbers are one-based in the text produced by the independent HTML reader. This method uses the same captured archives and vocabulary as the original evidence check. Agreement confirms extraction under those definitions. It cannot establish recall across all publications, that every bill was directly on the agenda, that a meeting occurred as scheduled, or that the estimates are accurate.

## Reproduction

With the retained archives at their registered locations, run the following from the repository root. The review refuses to overwrite an existing result. A host run and a read-only, network-disabled container replay under optimized Python produced identical bytes. The replay used image `sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515`.

```sh
python3 -B scripts/review_expanded_senate.py --output data/expanded-20261219/senate-review-replay.json
cmp data/expanded-20261219/senate-review-replay.json docs/operations/runs/2026-12-19-expanded-agenda/senate-review.json
```

| Artifact | SHA-256 |
|---|---|
| [Source receipt](senate/manifest.json) | `eb9b7d4e0180f194dc90e1bc0b710faa0ab5a43e4d0f49b6b5b8d27060581f76` |
| [Independent reader](../../../../scripts/review_expanded_senate.py) | `2ee175c8b5ff5ca771f3b74109bbff72bd0df1edb9c2a2e98093a7411615dada` |
| [Prior audit helpers](../../../../scripts/review_agenda_senate.py) | `196595e7fbaaacec8428c9cfb863869bd6e5bb5a4653086e93c65dc8a82b2c4a` |
| [Review file](senate-review.json) | `f13186a7fdd08f47f98699e86be178df3a4eec64cdefaac42573c49a2f3ef351` |
