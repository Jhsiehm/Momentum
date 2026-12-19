# House committee advance notices · expanded agenda study

The expanded archive contains **6,086 bill–meeting pairs for 4,835 distinct bills**, compared with 1,242 pairs for 861 bills in the earlier Energy and Commerce series. It preserves all 1,242 original pairs and 279 original panel rows with the same availability, meeting day, type and ID. There are 2,908 eligible meetings across 27 parent committees, including 1,391 meetings with at least one eligible bill. The 6,086 pairs include 3,835 markup notices, 1,799 hearings and 452 other meetings. Of the pairs, 6,008 refer to H.R. bills and 78 to S. bills. These are source counts before bill-life and forecast-sample restrictions.

| Congress | Meeting XMLs | Eligible panel rows | Parent committees | Bill–meeting pairs | Distinct bills |
|---|---:|---:|---:|---:|---:|
| 108 | 0 | 0 | 0 | 0 | 0 |
| 109 | 0 | 0 | 0 | 0 | 0 |
| 110 | 0 | 0 | 0 | 0 | 0 |
| 111 | 0 | 0 | 0 | 0 | 0 |
| 112 | 28 | 0 | 0 | 0 | 0 |
| 113 | 560 | 429 | 19 | 545 | 454 |
| 114 | 629 | 418 | 18 | 682 | 556 |
| 115 | 718 | 533 | 20 | 977 | 744 |
| 116 | 538 | 422 | 21 | 587 | 536 |
| 117 | 488 | 376 | 25 | 807 | 660 |
| 118 | 546 | 394 | 22 | 1,144 | 881 |
| 119 | 452 | 349 | 18 | 1,344 | 1,004 |

Of 3,984 selected IDs, 25 lacked usable XML and could not be assigned to a Congress from that source. One meeting can have several panel rows. There are 115 distinct committee and subcommittee codes across the 27 parents. None of the 28 selected meetings in the 112th had verified pre-meeting releases. The first usable term is the 113th. A zero before that term signals unavailable evidence.

## Source inventory

I used every committee in the [House Clerk calendar](https://docs.house.gov/Committee/Calendar/ByMonth.aspx). I read the 216 available months from January 2009 through December 2026 and checked all 2,006 dates with visible meeting links through December 19. The monthly view omits titles and shows at most two entries per date. The [daily view](https://docs.house.gov/Committee/Calendar/ByDay.aspx?DayID=07142026) yielded 15,813 listings for 15,058 IDs. Of those, 719 appeared on more than one date. The earliest listing was February 25, 2009, and the latest was December 16, 2026. There were only two dates in 2009, none in 2010 and 72 and 62 in 2011 and 2012. A nominal calendar year does not establish contemporaneous publication.

The [BICAM committee meetings archive](https://bicam.net/category/committeeMeetings/) provided supplementary locators for 7,453 House meetings in parts of the 114th–118th Congresses. Of these, 259 did not appear in the captured daily calendars. All IDs common to both indexes shared at least one date. BICAM was used to discover candidate events and locate the Clerk’s XML. The official meeting XML supplies all publication dates, committee IDs and bill numbers.

The [catalog](house/catalog.tsv) retains all 15,317 IDs and their selection reasons. I selected the union of the following groups, with no committee sampling or per-committee limit.

- 3,641 Clerk titles and 1,764 BICAM titles using the [same title rules](../../../../scripts/expanded_house_events.py). These include markups, committee business, bill and legislative wording, H.R. and S. citations, committee prints, consideration, various or pending measures, resolution citations, discussion drafts and executive sessions. “Various Measures” and related terms were added after inspecting the index, before fitting.
- 941 BICAM markup entries or markup document locators, 711 entries with an H.R. or S. association and 354 with apparent bill-document locators.
- All 343 earlier Energy and Commerce event IDs. All appeared in the full Clerk index. I reused the [prior study’s](../2026-12-19-stage-agenda/house.md) exact XML, indexed dates and extraction rules for these IDs, including the excluded cases.

The union was 3,984 events, including 52 found only through the supplemental index. These numbers overlap. The remaining 11,333 indexed IDs were outside the stated search. General hearings can mention bills without a legislative title. Neither this search nor the surviving calendar can guarantee complete coverage. Appearance in a later catalog can depend on subsequent edits.

## Publication and identity checks

The [Clerk’s repository guide](https://docs.house.gov/committee/Help.aspx) describes the XML and scheduled, rescheduled, cancelled and postponed statuses. The [capture](../../../../scripts/expanded_house_capture.py) preserves each response’s URL, retrieval date, status and SHA-256 in the [source index](house/sources.json). Meeting files came from public Clerk XML paths identified by document references or the calendar’s **Download Meeting XML** form. BICAM locators never determine whether a bill was actually posted.

The [offline build](../../../../scripts/expanded_house.py) checks each meeting ID and type, indexed day, Congress and panel code. Committee prefixes follow the [current](https://github.com/unitedstates/congress-legislators/blob/97261713f5dcd1b846050130cea77eded642268b/committees-current.yaml) and [historical](https://github.com/unitedstates/congress-legislators/blob/97261713f5dcd1b846050130cea77eded642268b/committees-historical.yaml) House-to-THOMAS mappings at the same pin as the chair research. For example, Intelligence uses `hlig`, and the select panels VC, FD, CN, EF, IJ, MH and ZS use `hs` prefixes regardless of BICAM naming. The retained subcommittee suffix is the two-digit Clerk code. The forecast join rolls it up to the parent. A parent with no initial bill link and no relevant work history may never be matched by the forecast.

The [meeting register](house/events.tsv) records each indexed candidate, including failures. Availability is the latest confirmed public release of the original meeting details and all their edits. Each publication must occur at or after its edit and appear in the XML publication list. For a rescheduling without a separately dated later detail publication, use the latest release or root update. A later witness document alone does not reset the meeting clock. The final cancelled and postponed snapshots do not establish when a usable prior schedule existed. They are separately flagged and withheld. This conservative choice can lose genuine earlier postings and condition historical availability on what survives. No such status appeared in the retained v1 XML.

The [document register](house/documents.tsv) includes every bill or resolution document, designated `BR`. A posted H.R. or S. number must be explicit in the legislative number field or be a numeric field corroborated by the same number and a chamber citation at the start of the description, allowing a numbered list prefix. Reject conflicts in descriptions, filename metadata or canonical bill-file links. No title or BICAM association alone creates a notice. The [named ledger](house/notices.tsv) uses the later of the [panel date](house/panels.tsv) and every confirmed release of that bill entry. A later removal does not erase a documented earlier posting. The earliest verified entry per bill and meeting survives.

Both ledgers require a calendar day strictly before the meeting. For the stage analysis the named notice must be dated on or after introduction, strictly before the checkpoint, and refer to a meeting after that checkpoint within the next 14 days. The weekly test uses a separate weekly window. A single day's lead provides no intervening calendar-day checkpoint. The date is the printed House date. Missing revision history can still conceal changes. Mixed agendas do not establish the purpose of a bill mention or what ultimately happened to it.

## What the search missed

I checked 80 of the 11,333 excluded event IDs without changing the candidate set. The [diagnostic script](../../../../scripts/expanded_house_omissions.py) sorted the excluded IDs by ascending SHA-256 of `expanded-house-omissions-20261219:{event}` and inspected the first 80. The [sample](house/omissions.tsv), [summary](house/omission-summary.json) and [source hashes](house/omission-sources.json) are separate from the inputs. All 121 HTTP requests succeeded. All 80 meetings had XML. There were 76 hearings and four other meetings in the 113th–119th Congresses.

Of the 80, 69 had qualifying advance panel dates and 11 failed the timing check. One hearing contained numbered BR documents. Its four bills all met the advance timing rules. The [Financial Services subcommittee hearing on exclusionary zoning](https://docs.house.gov/Committee/Calendar/ByEvent.aspx?EventID=114126) was published October 8, 2021 for October 15. The [meeting XML](https://docs.house.gov/meetings/BA/BA04/20211015/114126/HHRG-117-BA04-20211015.xml) lists H.R. 2126, H.R. 2768, H.R. 3198 and H.R. 4497 with an October 12 release. Its title lacked a selection cue and its ID was absent from the supplemental index. October 13 and 14 were intervening calendar days, with no intervening Sunday. The diagnostic made no changes to either ledger.

The observed share with missed advance bill postings was 1/80, or 1.25%. A pointwise 95% Wilson interval is 0.22% to 6.75% under an event-sampling approximation. It ignores committee clustering. The diagnostic concerns excluded IDs only. It cannot estimate overall recall or forecasting performance. In particular, the high share with advance panel dates confirms that this archive cannot represent every general hearing.

## Integrity and exclusions

The [HTTP index](house/sources.json) records 8,441 responses. There were 8,419 HTTP 200 responses and 22 HTTP 404 responses. One response required a second attempt. When a static path returned 404, the capture also tried the public detail page. A detail page with HTTP 200 sometimes reported a missing file. The event register preserves those IDs.

Of 3,984 candidates, 2,908 qualified, 1,012 failed timing, 29 were postponed, 25 lacked XML, six had a type conflict, three had no matching indexed date and one lacked a usable timestamp. No captured XML showed a cancelled status. None of the BR rows recorded a removal. This does not demonstrate that cancellations or removals never occurred.

Of 15,651 BR entries, 6,203 qualified. The mutually exclusive exclusions were 3,911 without a direct bill number, 3,087 without an eligible meeting, 1,484 outside the advance window, 915 without complete dates, 24 with conflicting descriptions, 23 with conflicting file links and four without a confirmed release. Duplicate qualifying entries for the same bill and event were collapsed to their earliest verified posting. The new linked-file check would have flagged one earlier entry, meeting 115556 item 19. That item was already excluded because the meeting failed the timing check.

A [separate check by the same implementer](../../../../scripts/expanded_house_audit.py) rehashed the archived responses, checked event, panel and bill keys against the XML, compared publication dates with revision histories and confirmed all retained IDs against 144,388 official BILLSTATUS member names without opening status records. The ledgers had no duplicate keys or lost v1 entries. A total of 1,552 bill–meeting pairs had only one day of lead time. Another 4,446 had two to seven days, 77 had eight to fourteen days and 11 had at least fifteen days. Nine [focused tests](../../../../tests/test_expanded_house.py) passed in ordinary and optimized Python. Offline, read-only Docker replay reproduced the main build and the omission check byte for byte.

### Document spot check

Within each Congress with BR entries, I ordered the documents by ascending SHA-256 of `expanded-house-20261219:{event}:{ordinal}` separately for qualifying and excluded documents. I took the first two different meetings per group when available. Ordinals start at one among BR documents. The following keys identify the [document rows](house/documents.tsv).

| Congress | Qualifying event/item | Excluded event/item |
|---|---|---|
| 112 | None available | 100064/3, 100076/1 |
| 113 | 102703/23, 100616/1 | 101391/2, 102096/1 |
| 114 | 105295/1, 105081/5 | 103402/1, 105142/2 |
| 115 | 108589/2, 105749/1 | 105852/2, 106354/5 |
| 116 | 109646/6, 111009/2 | 111077/32, 110210/8 |
| 117 | 114539/5, 112807/11 | 115007/3, 114256/1 |
| 118 | 117718/2, 116343/13 | 115661/4, 117112/4 |
| 119 | 119191/14, 117985/6 | 118290/20, 119416/9 |

I manually compared the source number, opening description where needed, filename and dates for 14 qualifying and 16 excluded entries. All 14 qualifying numbers agreed with the citation or corroborating number fields. In the excluded sample, eight lacked an advance meeting, four were resolutions or unnumbered drafts, two had undated edits and two became available on or after the meeting. Both sampled 112th Congress documents were posted in January 2013 for meetings in 2012. Entry 118290/20 first appeared before the meeting, but its final revision was published May 21, 2025, a day after the meeting. The number was retained in the register and the item was correctly withheld from the advance ledger. These checks used the posted XML. There was no independent PDF adjudication, and the sample cannot establish complete coverage.

## Reproduction

The full build needs the local [earlier archive](../2026-12-19-stage-agenda/house.md) for the frozen overlaps and the pinned [BICAM ZIP](https://downloads.bicam.net/committee-meetings/bicam_committeemeetings.zip) at `data/agenda-20261219/house/bicam.zip`. The latter has SHA-256 `27e52cbc40c5a0281af5c89cecb62f0296d8c2b1585a0cece32d5f4b52ae196d`. The verification step also requires the 24 archived H.R. and S. BILLSTATUS ZIPs for the 108th–119th Congresses. The public evidence files do not contain raw HTML, form state or full agenda text.

The initial three commands are for online acquisition only. They can produce different bytes after the sites change. The full capture automatically reuses prior downloads and does not overwrite a different cached response. To overlap work the original acquisition ran the calendar concurrently with `python3 -m scripts.expanded_house_events --download --seed-only` and then collected the remaining candidates with `--clerk-only`. Each queue had at most four workers and a shared request clock within the queue. The separate omission check used one worker with at least two seconds between requests. Archives and verification logs remain in ignored storage.

```sh
python3 -m scripts.expanded_house_capture --download
python3 -m scripts.expanded_house_events --download
python3 -m scripts.expanded_house_omissions --download
D=data/expanded-20261219/house
V=docs/operations/runs/2026-12-19-stage-agenda/house
H=docs/operations/runs/2026-12-19-expanded-agenda/house
A=data/agenda-20261219/house
python3 -m scripts.expanded_house --publish "$H"
python3 -m scripts.expanded_house_omissions --publish "$H"
python3 -m scripts.expanded_house_audit
python3 -m unittest tests.test_expanded_house
python3 -O -m unittest tests.test_expanded_house
docker run --rm --network none --read-only --cpus 1 --cap-drop ALL \
  -v "${PWD}/scripts:/study/scripts:ro" \
  -v "${PWD}/${D}:/study/${D}:ro" \
  -v "${PWD}/${A}/bicam.zip:/study/${A}/bicam.zip:ro" \
  -v "${PWD}/${V}:/study/${V}:ro" \
  momentum-stage:v1 -O -m scripts.expanded_house
```

The Docker command can also run `scripts.expanded_house_omissions` in place of `scripts.expanded_house` to verify the separate diagnostic. Both compare every output byte to the archived version. The [main manifest](house/manifest.json) and the [diagnostic manifest](house/omission-summary.json) record their respective output hashes. No model was fitted or tested in this source collection.

The main manifest SHA-256 is `819e57b974f6014226126f84a0b37b5b75ea34b24f2aabab636e5a0432a29338`. The diagnostic manifest SHA-256 is `dc6ced902817aecb91b79f2c58e703b17b000a580bfd79d073ac3a77686c4a31`.
