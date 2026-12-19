# House Energy and Commerce advance notices · December 19, 2026

The archive yielded **1,242 dated bill–meeting pairs for 861 different bills**. They cover 770 markup entries, 437 hearing entries and 35 other entries across 164 meetings. Another 111 meetings had a dated panel listing without a qualifying bill entry. These are source counts before the forecasting sample and timing restrictions. For 152 bill entries the posting was just one day before the meeting, leaving no intervening day for a forecast.

| Congress | Clerk meetings checked | Panel entries | Bill–meeting pairs | Distinct bills |
| --- | ---: | ---: | ---: | ---: |
| 115 | 77 | 72 | 212 | 122 |
| 116 | 62 | 38 | 98 | 95 |
| 117 | 36 | 35 | 288 | 207 |
| 118 | 96 | 70 | 257 | 178 |
| 119 | 72 | 64 | 387 | 259 |
| Total | 343 | 279 | 1,242 | 861 |

## Sources and selection

The [Energy and Commerce calendar](https://energycommerce.house.gov/calendar/) supplied 806 entries for January 3, 2017 through December 19, 2026. The [capture](../../../../scripts/agenda_house_capture.py) scanned 82 calendar pages and selected 230 distinct dates with a title referring to markup, legislation, a bill, an H.R. or S. number, or a business meeting. On each selected date it checked every Energy and Commerce entry in the [Clerk’s daily calendar](https://docs.house.gov/Committee/Calendar/ByDay.aspx?DayID=07142026), including other business on that day. There were 345 links to 343 distinct meetings. Repeated calendar links for a continuation share one meeting ID. June 27, 2024, July 2, 2025 and July 21, 2026 had no matching Clerk entry in the captured daily view. The [source index](house/sources.json) gives URLs, retrieval times and response digests. The event page’s **Download Meeting XML** form provides the source used for dates. The [House repository help](https://docs.house.gov/committee/Help.aspx) explains meeting status and publication responsibility.

This is a selected series for one House committee and its subcommittees. The calendar index has changed over time. Selected dates can miss earlier or deleted items, including cancelled or rescheduled business. Observing several committees on the same date does not establish that they met together. Committee press releases and other indexes were cross-checks only. Neither labels nor predictive scores were used to choose announcements.

## Publication and identity rules

- The [parser](../../../../scripts/agenda_house.py) checks the calendar date, legislative term, XML event number and type, and the explicit committee or subcommittee ID. The [panel ledger](house/panels.tsv) lists the actual bodies named in the XML. A multi-panel meeting can have multiple rows. A markup requires an HMKP code or explicit markup wording in the dated title. A hearing requires an HHRG code or hearing wording. Other meetings retain the “other” label.
- The panel date is the later of original publication and all published meeting-detail revisions. Each edit needs a corresponding release at or after the edit in that XML’s publication register. A rescheduled meeting without a separately traceable date revision uses the latest release or update. Unrelated attachment and witness changes do not date the panel. When there are no recorded meeting-detail edits, the method assumes the original release covers those details. A later title or date change omitted by the source cannot be ruled out.
- Only bill and resolution document entries (`BR`) can contribute to [named notices](house/notices.tsv). Require a direct H.R. or S. number, or a bare numeric field corroborated by the same number and chamber at the start of the description, optionally after a list number. Reject conflicting citations, uncertain edits and unnumbered drafts. Titles or references in amendment text alone do not qualify. The public date for each bill is at least as late as the panel date, the document publication and every documented revision of that entry. A later removal does not erase an earlier verified posting. The earliest qualifying entry for a given bill and event is retained.
- Calendar-day precision is intentional. Both ledgers require availability strictly before the meeting. The forecasting join separately requires the record to predate the checkpoint and the checkpoint to precede the meeting. A one-day lead has no such intervening checkpoint. A posting says only that this business appeared on a dated public agenda. Later corrections, cancellations, document replacement and unrecorded withdrawals can obscure what was actually known.

## Referral dates in 2026

The press announcements for [Energy](https://energycommerce.house.gov/news/documentsingle.aspx?DocumentID=10047) and [Environment](https://energycommerce.house.gov/news/documentsingle.aspx?DocumentID=10048) both date to July 10. The [Energy meeting](https://docs.house.gov/Committee/Calendar/ByEvent.aspx?EventID=119447) and [Environment meeting](https://docs.house.gov/Committee/Calendar/ByEvent.aspx?EventID=119448) XMLs list subsequent meeting-detail revisions on July 13. Their six and seven dated bills therefore have a July 13 availability date for July 14 meetings. None provides advance evidence for July 9 or the Sunday July 12 checkpoint under these rules.

The [Commerce announcement](https://energycommerce.house.gov/news/documentsingle.aspx?DocumentID=10010) and [meeting XML](https://docs.house.gov/Committee/Calendar/ByEvent.aspx?EventID=119535) were first published on August 28 for September 1. Eleven of twelve bill entries have complete publication histories. H.R. 5967 has a revision with no attached publication time and is excluded. The [Communications markup](https://docs.house.gov/Committee/Calendar/ByEvent.aspx?EventID=119534) the same day had six qualifying bills. These records postdate the August 27 referral checkpoint. They can precede the August 30 Sunday checkpoint, subject to the bill-life and sample restrictions.

## Coverage losses and checks

The [meeting register](house/events.tsv) retains all 343 distinct IDs. Of these, 275 had advance publication, providing 279 panel records. Another 64 fell outside the advance window. Meetings 108049, 115336 and 118632 had conflicting indexed and XML dates. Meeting 110949 had conflicting type codes. All four were excluded. The surviving XML contained 329 scheduled and 14 rescheduled records. None showed a cancelled or postponed status, and no bill-document entry had a removal timestamp. The absence of those fields cannot establish zero cancellations.

The [document register](house/documents.tsv) accounts for 2,332 BR entries. Of the 1,242 retained, 627 had an explicit chamber and number field and 615 had a number corroborated by the opening citation. In 142 cases availability was later than the initial document release day. The mutually exclusive exclusion reasons were 472 without an advance meeting, 438 without a qualifying direct bill number, 100 outside the advance period, 78 with undated edits and two conflicts with the description (119031/2, 119367/6).

All 998 cached responses returned HTTP 200, including two successful retries. The initial calendar parse test exposed a synthetic span without attributes. The parser now accepts that legal form. Checks of the historical records before fitting also exposed numbered list prefixes, two calendar continuations and one conflicting event type. The parser accepts numbered citations, requires an XML date matching one of the indexed dates and excludes type conflicts. No predictive scores were used for these corrections.

Eight [tests](../../../../tests/test_agenda_house.py) passed in both standard and optimized Python. A read-only Docker replay with networking disabled reproduced every derived file exactly. An initial replay command misexpanded a shell mount variable and could not see the data. Explicit path delimiters fixed the mount without changing the parser. A separate check by the same implementer rehashed the responses, checked each panel and bill row against XML dates and IDs, verified the absence of duplicate keys and matched all 861 bill IDs to the 74,254 official BILLSTATUS filenames. This verification used ZIP member names only.

### Document spot check

I inspected the direct number, opening description and timestamp fields for 15 retained and ten excluded items. Within each Congress and eligibility group, I sorted ascending by SHA-256 of `house-20261219:{event}:{ordinal}` and selected the first three retained or two excluded entries with distinct meetings. Ordinals start at one among BR documents in XML order. The register preserves dates and reasons for every sampled entry.

| Congress | Retained event/ordinal | Excluded event/ordinal |
| --- | --- | --- |
| 115 | 106145/1, 106810/22, 106347/7 | 108059/4, 108241/3 |
| 116 | 110991/22, 109991/2, 110024/2 | 109829/20, 110371/9 |
| 117 | 114919/7, 113954/11, 114958/2 | 112766/1, 111378/10 |
| 118 | 117207/13, 116902/10, 117014/19 | 115801/8, 116156/26 |
| 119 | 119118/1, 119549/14, 118100/4 | 119423/4, 119490/24 |

All 15 retained citations agreed with the displayed bill number. The excluded sample illustrated a real coverage loss. Entry 109829/20 mentions amended H.R. 1058 in the description but uses a nonstandard `H1058_CPT` number field. It remains excluded. Four other exclusions were drafts or resolutions and five failed timing rules. This small check is neither independent adjudication nor an estimate of notice completeness. This collection step did not fit or test a predictive model.

## Reproduction

From the repository root, use the first command only for online capture. A fresh capture can differ from the local archive. Protected request state, HTML and XML stay in ignored storage. The [manifest](house/manifest.json) lists the public file digests and coverage counts. Its own SHA-256 is `6f45514b014220cfb48b6a1a820becfe8526d1a22ac0639b93504f084e2e2499`.

```sh
python3 -m scripts.agenda_house_capture --download
python3 -m scripts.agenda_house
python3 -m unittest tests.test_agenda_house
python3 -O -m unittest tests.test_agenda_house
D=data/agenda-20261219/house
docker run --rm --network none --read-only --cpus 1 --cap-drop ALL \
  -v "${PWD}/scripts:/study/scripts:ro" \
  -v "${PWD}/${D}:/study/${D}:ro" \
  momentum-stage:v1 -O -m scripts.agenda_house
```
