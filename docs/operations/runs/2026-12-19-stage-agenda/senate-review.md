# Independent trace of Senate meeting notices

The retained notices reconcile to the captured Congressional Record. **An agenda that includes a hearing can name bills that were listed only for a separate business session.** In 36 such named entries, 84 bill mentions were confined to the business portion and 33 to the hearing portion. This makes a bill-specific hearing claim unreliable even when a hearing flag matches the source wording. No model was fitted or scored for this review.

## Coverage from January 3, 2017 through November 25, 2026

An independent [reader](../../../../scripts/review_agenda_senate.py) reopened every stored response, verified its size and digest, parsed package MODS XML, matched Senate Committee Meetings constituents and checked their HTML against issue dates. It used committee headings, normalized text digests, schedule days and bill references to trace all 3,447 retained event entries. The complete [panel export](senate/panels.tsv) and all 2,570 [bill-to-notice links](senate/notices.tsv) reconcile to the [event index](senate/entries.tsv). There were 356 named event IDs concerning 1,800 distinct bills. These IDs represent published entries and can repeat the same scheduled business across issues. The 2,570 pairs represent 2,237 distinct bill and meeting-day combinations.

| Congress | Monday or Wednesday dates | Package HTTP 200 | Redirects | Matching articles | MODS creation lag >30 days | No schedule header | Retained panel entries | Named events | Hearing / markup / other named pools |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 115 | 209 | 154 | 55 | 143 | 74 | 7 | 889 | 83 | 45 / 0 / 38 |
| 116 | 208 | 151 | 57 | 130 | 66 | 10 | 568 | 67 | 35 / 1 / 31 |
| 117 | 209 | 146 | 63 | 121 | 63 | 5 | 767 | 83 | 35 / 0 / 48 |
| 118 | 209 | 132 | 77 | 98 | 57 | 6 | 330 | 38 | 10 / 0 / 28 |
| 119 | 198 | 152 | 46 | 129 | 27 | 8 | 893 | 85 | 25 / 3 / 57 |
| Total | 1,033 | 735 | 298 | 621 | 287 | 36 | 3,447 | 356 | 150 / 4 / 202 |

All 298 redirects pointed to GovInfo's error page. The other 114 successful packages lacked a matching article. There were 324 articles with package creation more than seven days after the issue, including the 287 over 30 days. For example, the [January 4, 2017 package](https://www.govinfo.gov/metadata/pkg/CREC-2017-01-04/mods.xml) has a December 14, 2018 creation day in the captured metadata. Re-indexing can hide real notices from this conservative filter. Its availability proxy is the later of creation and issue plus one day. There is no proof of first publication at that time. Of the 356 named events, 152 had only one day from that proxy to the scheduled meeting. Consequently 1,321 of the 2,570 bill links have no day satisfying availability < checkpoint < meeting. The remaining 1,249 still require a qualifying bill life, dated checkpoint and 14-day lead window.

## Sample and shortfalls

For each Congress and kind we selected two different named event IDs in ascending SHA-256 order of the UTF-8 ID, with no newline. **23 of 30 slots were available**, totaling 215 bill mentions. Seven markup slots were unavailable, two each in the 115th, 117th and 118th and one in the 116th. We took every available event up to two without replacements. All 23 matched the issue, derived availability, meeting date, parent panel, published agenda keyword category and complete inventory-matched bill list. The [review metadata](senate-review.json) retains full bill IDs, raw article and package links and hashes, line locators, selection hashes, normalized text hashes and the full list of mixed events. The first audit pass missed 33 entry boundaries including one sampled item because its alternative reader omitted joint bodies. Adding Joint Economic and Joint Select committee separators resolved those traces against unchanged files.

Two sampled hearing entries had **five bills in business consideration only**. [July 22, 2019, item 9](https://www.govinfo.gov/content/pkg/CREC-2019-07-22/html/CREC-2019-07-22-pt1-PgE954-3.htm) listed S. 2159 before a nomination hearing. [September 15, 2021, item 9](https://www.govinfo.gov/content/pkg/CREC-2021-09-15/html/CREC-2021-09-15-pt1-PgE979-2.htm) listed S. 233, S. 1226, S. 2126 and S. 2205 before a separate hearing. The full-table mixed count uses explicit business-meeting entries followed by hearing wording after “followed by”. Of 906 hearing-category bill links, 84 were business-only under this narrow rule. Other mixed wording, incidental mentions and schedule changes may exist. This review cannot measure recall or demonstrate that a meeting took place.

| Congress | Captured article and item | Eligible from source proxy | Meeting | Parent | Agenda kind | Bill IDs counted | Business-only |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| 115 | [2017-11-15 E1577-4#3](https://www.govinfo.gov/content/pkg/CREC-2017-11-15/html/CREC-2017-11-15-pt1-PgE1577-4.htm) | 2017-11-16 | 2017-12-06 | slia00 | hearing | 2 | 0 |
| 115 | [2018-02-05 E137-2#3](https://www.govinfo.gov/content/pkg/CREC-2018-02-05/html/CREC-2018-02-05-pt1-PgE137-2.htm) | 2018-02-06 | 2018-02-07 | sseg00 | hearing | 19 | 0 |
| 115 | [2018-06-20 E879-2#8](https://www.govinfo.gov/content/pkg/CREC-2018-06-20/html/CREC-2018-06-20-pt1-PgE879-2.htm) | 2018-06-21 | 2018-06-26 | sshr00 | other | 4 | 0 |
| 115 | [2017-06-19 E843-2#21](https://www.govinfo.gov/content/pkg/CREC-2017-06-19/html/CREC-2017-06-19-pt1-PgE843-2.htm) | 2017-06-20 | 2017-06-22 | ssju00 | other | 2 | 0 |
| 116 | [2020-02-24 E199-2#9](https://www.govinfo.gov/content/pkg/CREC-2020-02-24/html/CREC-2020-02-24-pt1-PgE199-2.htm) | 2020-02-25 | 2020-03-04 | slia00 | hearing | 2 | 0 |
| 116 | [2019-07-22 E954-3#9](https://www.govinfo.gov/content/pkg/CREC-2019-07-22/html/CREC-2019-07-22-pt1-PgE954-3.htm) | 2019-07-23 | 2019-07-24 | slia00 | hearing | 1 | 1 |
| 116 | [2020-01-08 E16#1](https://www.govinfo.gov/content/pkg/CREC-2020-01-08/html/CREC-2020-01-08-pt1-PgE16.htm) | 2020-01-09 | 2020-01-14 | ssbu00 | markup | 1 | 0 |
| 116 | [2020-05-18 E461-2#7](https://www.govinfo.gov/content/pkg/CREC-2020-05-18/html/CREC-2020-05-18-pt1-PgE461-2.htm) | 2020-05-19 | 2020-05-21 | ssju00 | other | 1 | 0 |
| 116 | [2019-05-13 E581-2#3](https://www.govinfo.gov/content/pkg/CREC-2019-05-13/html/CREC-2019-05-13-pt1-PgE581-2.htm) | 2019-05-14 | 2019-05-15 | ssga00 | other | 13 | 0 |
| 117 | [2021-04-26 E456#18](https://www.govinfo.gov/content/pkg/CREC-2021-04-26/html/CREC-2021-04-26-pt1-PgE456.htm) | 2021-04-27 | 2021-04-28 | ssva00 | hearing | 22 | 0 |
| 117 | [2021-09-15 E979-2#9](https://www.govinfo.gov/content/pkg/CREC-2021-09-15/html/CREC-2021-09-15-pt1-PgE979-2.htm) | 2021-09-16 | 2021-09-22 | ssev00 | hearing | 4 | 4 |
| 117 | [2021-07-12 E751-2#1](https://www.govinfo.gov/content/pkg/CREC-2021-07-12/html/CREC-2021-07-12-pt1-PgE751-2.htm) | 2021-07-13 | 2021-07-14 | ssga00 | other | 15 | 0 |
| 117 | [2021-05-24 E569-2#22](https://www.govinfo.gov/content/pkg/CREC-2021-05-24/html/CREC-2021-05-24-pt1-PgE569-2.htm) | 2021-05-25 | 2021-05-27 | ssju00 | other | 3 | 0 |
| 118 | [2024-06-05 E594-7#17](https://www.govinfo.gov/content/pkg/CREC-2024-06-05/html/CREC-2024-06-05-pt1-PgE594-7.htm) | 2024-06-06 | 2024-06-12 | slia00 | hearing | 4 | 0 |
| 118 | [2023-10-16 E978#16](https://www.govinfo.gov/content/pkg/CREC-2023-10-16/html/CREC-2023-10-16-pt1-PgE978.htm) | 2023-10-17 | 2023-10-25 | sseg00 | hearing | 15 | 0 |
| 118 | [2023-10-18 E992-6#10](https://www.govinfo.gov/content/pkg/CREC-2023-10-18/html/CREC-2023-10-18-pt1-PgE992-6.htm) | 2023-10-19 | 2023-10-25 | ssga00 | other | 6 | 0 |
| 118 | [2024-09-16 E901#13](https://www.govinfo.gov/content/pkg/CREC-2024-09-16/html/CREC-2024-09-16-pt1-PgE901.htm) | 2024-09-17 | 2024-09-19 | ssju00 | other | 5 | 0 |
| 119 | [2026-03-04 E189-4#5](https://www.govinfo.gov/content/pkg/CREC-2026-03-04/html/CREC-2026-03-04-pt1-PgE189-4.htm) | 2026-03-05 | 2026-03-11 | slia00 | hearing | 1 | 0 |
| 119 | [2026-04-27 E377-2#9](https://www.govinfo.gov/content/pkg/CREC-2026-04-27/html/CREC-2026-04-27-pt1-PgE377-2.htm) | 2026-04-28 | 2026-04-29 | ssva00 | hearing | 22 | 0 |
| 119 | [2025-07-14 E668#11](https://www.govinfo.gov/content/pkg/CREC-2025-07-14/html/CREC-2025-07-14-pt1-PgE668.htm) | 2025-07-15 | 2025-07-17 | ssap00 | markup | 1 | 0 |
| 119 | [2026-07-29 E751-2#6](https://www.govinfo.gov/content/pkg/CREC-2026-07-29/html/CREC-2026-07-29-pt1-PgE751-2.htm) | 2026-07-30 | 2026-08-05 | sscm00 | markup | 5 | 0 |
| 119 | [2026-09-28 E994#2](https://www.govinfo.gov/content/pkg/CREC-2026-09-28/html/CREC-2026-09-28-pt1-PgE994.htm) | 2026-09-29 | 2026-09-30 | sseg00 | other | 60 | 0 |
| 119 | [2026-02-02 E91-2#13](https://www.govinfo.gov/content/pkg/CREC-2026-02-02/html/CREC-2026-02-02-pt1-PgE91-2.htm) | 2026-02-03 | 2026-02-05 | ssju00 | other | 7 | 0 |

## Corrections and replay

Before fitting, we reported that adjacent commissions, caucuses and conferees could be merged into a preceding panel. The corrected entries classify the Homeland Security business on [October 27, 2021](https://www.govinfo.gov/content/pkg/CREC-2021-10-27/html/CREC-2021-10-27-pt1-PgE1155-3.htm) separately from the following commission hearing. We also found four five-space committee headings. The retained intermediate extraction before the indentation fix had 3,445 panel entries and 2,569 bill links. [January 8, 2020](https://www.govinfo.gov/content/pkg/CREC-2020-01-08/html/CREC-2020-01-08-pt1-PgE16.htm) illustrates the Commerce heading above H.R. 5430. No draft extraction was used to tune predictions.

Run from the repository root against retained captures. The checker creates a new file. The lead-window counts above can be reproduced by subtracting the available day from the meeting day on each named row of both the entries and notices files.

```sh
python3 -B scripts/review_agenda_senate.py --output data/agenda-20261219/senate-review-replay.json
cmp data/agenda-20261219/senate-review-replay.json docs/operations/runs/2026-12-19-stage-agenda/senate-review.json
```

| File | SHA-256 |
| --- | --- |
| [Checker](../../../../scripts/review_agenda_senate.py) | `196595e7fbaaacec8428c9cfb863869bd6e5bb5a4653086e93c65dc8a82b2c4a` |
| [Capture manifest](senate/manifest.json) | `c285d5bf6a2a35cda79ed85ccf512fdc5124a901e82a342650691c7675a2c8f7` |
| [Review results](senate-review.json) | `435b7cd4e70150961edab699359df2970d6e2a1d03277fe8300b9ae7922481c2` |
