# Dated committee work across twelve Congresses

The [GovInfo BILLSTATUS archive](https://www.govinfo.gov/bulkdata/BILLSTATUS) supplied **144,388 H.R. and S. records** from the 108th through 119th Congresses. The [event ledger](actions/events.tsv) contains 118,002 distinct labels on 88,795 bill, parent panel and day combinations. Of the 62,458 bills with a retained event, 19,822 had a substantive hearing, markup, consideration or order to report, representing 28,348 bill-panel days. The rest had only subcommittee referrals. There are 40 identified parent panels and four events without an assignable code. Dates stop at the earlier of December 18, 2026 and January 2 before the next Congress. The 119th Congress is incomplete. No archived 106th or 107th GovInfo H.R. or S. ZIP was available in the pinned series. These two Congresses have no observations here.

## What is counted

Each event key is a bill ID, local calendar day, canonical parent panel and kind. A single hearing involving many bills can generate many rows. A combined consideration and markup generates two kinds. Multiple subcommittees within the same parent on the same bill and date count once per kind. Distinct types and distinct bills on the same day do not establish an equivalent number of meetings. The [source column](actions/evidence.tsv) distinguishes committee action text, structured committee activities, corroboration by both and the two same-day matching rules below.

The [expanded parser](../../../../scripts/expanded_actions.py) reads all 24 pinned ZIPs and checks both historical XML schemas. The older form places committee records under `committees/billCommittees/item` and uses billType and billNumber. H.R. 4200 in the 113th is the single such identity in the newly added span. Modern records use `committees/item` and type and number. Source IDs and XML member names must agree. The [previous parser](../../../../scripts/agenda_actions.py) is pinned. Running it on Congresses 114–119 produced exact byte equality for the original [inventory, events and evidence](../2026-12-19-stage-agenda/actions.md). The expansion adds 60,060 bills and 56,565 event rows.

- Use each dated action's own committee code, including an explicitly listed subcommittee, or the structured activity's parent. Retain official nonstanding codes, including the joint commission code jcse00. The first four characters identify the parent and the final two digits become 00. Do not use an undated current committee association or a future report.
- Match explicit language about work held, consideration begun or successful orders, and referrals or re-referrals to a subcommittee. Do not count ordinary full panel referral, a generic report, failed motion or scheduling language. Also use dated Hearings By, Markup By and subcommittee Referred To activities, including records without corroborating action text. A markup can therefore be recorded even when the action text only describes an order. The order itself cannot generate a markup.
- Read actionDate literally. Convert zoned structured activity timestamps to America/New_York before comparing days. This shifted 70 hearing, 129 markup and 183 referral entries to the preceding day compared with UTC. Before deduplication, exclude 1,597 hearing entries, 105 markups, 15 considerations and 79 orders before introduction, plus four referrals and one markup beyond the record window. Never infer missing dates or use later activity to resolve a prior day's identity.
- When an order lacks a code, use only one corroborated markup on the same bill and day with no competing panel. Fifteen orders met that test, including ten in the new period. Where an unattributed non-order appears alongside a unique structured same-kind entry on that bill and date, retain a single record. H.R. 1327 in the 111th has an untagged referral and a dated hsba20 activity. S. 61 in the 110th had one fully documented referral and a second truncated record. A source-only preflight initially retained that extra unknown row. The final parser consolidated the duplicate before any modeling. Two orders with competing panels and two joint hearings without codes remain unknown. These are valid bill events but cannot be assigned to a panel's workload.
- Senate subcommittee referrals in older files sometimes begin with a committee name. The parser recognized 384 alternate referral expressions, one joint hearing with reversed word order, one beginning of consideration, and one explicit joint hearing categorized as IntroReferral. It rejected 11 orders on other measures. All four of the additional sentence patterns and the exclusions apply only in 108–113.
- The [initial-panel file](actions/inventory.tsv) reproduces the earlier convention for origin-chamber full committees referred to or reporting an original measure on the introduction date prefix. Codes are joined by a vertical bar. The 3,018 missing sets are marked unknown. Every ID, introduction date and set of initial panels matched the previous projection. This separate field never assigns a committee to an undated event.

The 60,701 subcommittee referral labels include 60,319 House and 382 Senate observations. All of the Senate observations come from the older span. In the full set, 6,238 markups and 13 hearings come from structured activity only. The feed can reflect differences in coding, historical procedure, retroactive assignment and data availability. Dates alone cannot prove a record was publicly visible on its action day. No unrecorded action, missed meeting, reason for delay or legislative outcome is inferred here. This is source work with no fitting or scoring.

## Per-Congress coverage

| Congress | XML bills | Hearings | Markups | Considerations | Orders | Subreferrals | Rows | Bill-panel days | Unknown panel |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 108 | 8,464 | 695 | 1,448 | 884 | 1,199 | 5,061 | 9,287 | 7,154 | 1 |
| 109 | 10,554 | 617 | 1,221 | 741 | 1,025 | 5,468 | 9,072 | 7,292 | 1 |
| 110 | 11,077 | 924 | 1,862 | 1,155 | 1,511 | 5,731 | 11,183 | 8,477 | 0 |
| 111 | 10,621 | 783 | 1,250 | 760 | 1,054 | 4,504 | 8,351 | 6,510 | 0 |
| 112 | 10,439 | 829 | 1,058 | 739 | 878 | 6,509 | 10,013 | 8,385 | 1 |
| 113 | 8,905 | 829 | 1,206 | 823 | 1,042 | 4,759 | 8,659 | 6,785 | 1 |
| 114 | 10,074 | 780 | 1,798 | 1,302 | 1,345 | 5,374 | 10,599 | 7,958 | 0 |
| 115 | 11,199 | 686 | 1,912 | 1,338 | 1,701 | 5,037 | 10,674 | 7,631 | 0 |
| 116 | 14,148 | 676 | 1,561 | 1,073 | 1,312 | 4,937 | 9,559 | 7,168 | 0 |
| 117 | 15,066 | 831 | 1,579 | 1,065 | 1,421 | 6,349 | 11,245 | 8,757 | 0 |
| 118 | 16,213 | 681 | 2,169 | 1,587 | 1,761 | 4,938 | 11,136 | 7,771 | 0 |
| 119 | 17,628 | 783 | 2,109 | 1,494 | 1,804 | 2,034 | 8,224 | 4,907 | 0 |

## Direct evidence check

For each Congress from 108 through 113 and each of five kinds, select the smallest SHA-256 over the UTF-8 fields `expanded-actions-check-v1`, ID, day, panel and kind separated by tabs with no trailing newline. Reopen those 30 XML members and inspect the reported actions, coded units and dates. Add every newly inferred order, matched-activity case, unknown parent, jcse00 event and the S. 61 duplicate, totaling 18 additional rows. The 48 selected rows all had the expected dated evidence. The four unknown panels remain unresolved. All ten newly inferred order panels are same-day inferences. The original [35 checks](../2026-12-19-stage-agenda/actions.md#outcome-blind-source-check) still apply to the byte-matched later series. No replacements or sample shortfalls occurred. The implementer inspected the source independently of the parser's output logic. This checks records at selected locations, without estimating recall or proving archival completeness.

| Bill | Date | Panel | Kind | Source | Finding |
|---|---|---|---|---|---|
| [hr2685-108](https://www.congress.gov/bill/108th-congress/house-bill/2685/all-actions) | 2003-09-24 | hsju00 | consideration | action | Combined consideration and markup held. |
| [hr3056-108](https://www.congress.gov/bill/108th-congress/house-bill/3056/all-actions) | 2003-09-25 | hsii00 | hearing | both | hsii15 hearing in both sources. |
| [hr5009-108](https://www.congress.gov/bill/108th-congress/house-bill/5009/all-actions) | 2004-09-15 | hsii00 | markup | both | Held markup in action text and dated activity. |
| [hr4056-108](https://www.congress.gov/bill/108th-congress/house-bill/4056/all-actions) | 2004-05-12 | hspw00 | order | action | Dated order to report on this measure. |
| [hr3444-108](https://www.congress.gov/bill/108th-congress/house-bill/3444/all-actions) | 2003-11-14 | hsif00 | referral | both | hsif14 referral in both sources. |
| [hr2475-109](https://www.congress.gov/bill/109th-congress/house-bill/2475/all-actions) | 2005-05-24 | hlig00 | consideration | action | Combined consideration and markup held. |
| [s1701-109](https://www.congress.gov/bill/109th-congress/senate-bill/1701/all-actions) | 2005-09-27 | sseg00 | hearing | both | sseg00 hearing in both sources. |
| [hr5318-109](https://www.congress.gov/bill/109th-congress/house-bill/5318/all-actions) | 2006-05-25 | hsju00 | markup | both | Held markup in action text and dated activity. |
| [s37-109](https://www.congress.gov/bill/109th-congress/senate-bill/37/all-actions) | 2005-10-20 | hsgo00 | order | action | Dated order to report on this measure. |
| [hr1856-109](https://www.congress.gov/bill/109th-congress/house-bill/1856/all-actions) | 2005-05-09 | hswm00 | referral | both | hswm04 referral in both sources. |
| [hr1722-110](https://www.congress.gov/bill/110th-congress/house-bill/1722/all-actions) | 2007-05-01 | hsgo00 | consideration | action | Combined consideration and markup held. |
| [s327-110](https://www.congress.gov/bill/110th-congress/senate-bill/327/all-actions) | 2007-09-11 | sseg00 | hearing | both | sseg04 hearing in both sources. |
| [hr236-110](https://www.congress.gov/bill/110th-congress/house-bill/236/all-actions) | 2008-09-11 | sseg00 | markup | activity | Structured markup with a same-day order. |
| [s2110-110](https://www.congress.gov/bill/110th-congress/senate-bill/2110/all-actions) | 2007-11-14 | ssga00 | order | action | Dated order to report on this measure. |
| [hr6682-110](https://www.congress.gov/bill/110th-congress/house-bill/6682/all-actions) | 2008-08-04 | hsii00 | referral | both | hsii10 referral in both sources. |
| [hr885-111](https://www.congress.gov/bill/111th-congress/house-bill/885/all-actions) | 2009-05-06 | hsgo00 | consideration | action | Combined consideration and markup held. |
| [s3325-111](https://www.congress.gov/bill/111th-congress/senate-bill/3325/all-actions) | 2010-05-19 | ssva00 | hearing | both | ssva00 hearing in both sources. |
| [hr1320-111](https://www.congress.gov/bill/111th-congress/house-bill/1320/all-actions) | 2009-03-10 | hsgo00 | markup | both | Held markup in action text and dated activity. |
| [hr5019-111](https://www.congress.gov/bill/111th-congress/house-bill/5019/all-actions) | 2010-04-15 | hsif00 | order | action | Dated order to report on this measure. |
| [hr3894-111](https://www.congress.gov/bill/111th-congress/house-bill/3894/all-actions) | 2009-10-22 | hsif00 | referral | both | hsif14 referral in both sources. |
| [hr2830-112](https://www.congress.gov/bill/112th-congress/house-bill/2830/all-actions) | 2011-10-05 | hsfa00 | consideration | action | Combined consideration and markup held. |
| [hr120-112](https://www.congress.gov/bill/112th-congress/house-bill/120/all-actions) | 2011-07-07 | hsvr00 | hearing | both | hsvr10 hearing in both sources. |
| [hr1484-112](https://www.congress.gov/bill/112th-congress/house-bill/1484/all-actions) | 2011-05-12 | hsvr00 | markup | both | Held markup in action text and dated activity. |
| [hr2621-112](https://www.congress.gov/bill/112th-congress/house-bill/2621/all-actions) | 2012-04-25 | hsii00 | order | action | Dated order to report on this measure. |
| [hr909-112](https://www.congress.gov/bill/112th-congress/house-bill/909/all-actions) | 2011-03-11 | hsif00 | referral | both | hsif03 referral in both sources. |
| [hr910-113](https://www.congress.gov/bill/113th-congress/house-bill/910/all-actions) | 2013-05-15 | hsii00 | consideration | action | Combined consideration and markup held. |
| [hr712-113](https://www.congress.gov/bill/113th-congress/house-bill/712/all-actions) | 2014-02-26 | hsii00 | hearing | both | hsii10 hearing in both sources. |
| [hr2094-113](https://www.congress.gov/bill/113th-congress/house-bill/2094/all-actions) | 2013-07-16 | hsif00 | markup | action | Held markup in action text only. |
| [hr4438-113](https://www.congress.gov/bill/113th-congress/house-bill/4438/all-actions) | 2014-04-29 | hswm00 | order | action | Dated order to report on this measure. |
| [hr4023-113](https://www.congress.gov/bill/113th-congress/house-bill/4023/all-actions) | 2014-02-14 | hsif00 | referral | both | hsif17 referral in both sources. |
| [hr10-108](https://www.congress.gov/bill/108th-congress/house-bill/10/all-actions) | 2004-09-29 | unknown | order | action | Untagged order alongside multiple same-day markups. |
| [hr1327-111](https://www.congress.gov/bill/111th-congress/house-bill/1327/all-actions) | 2009-03-05 | hsba00 | referral | matched activity | Untagged referral with a unique same-day hsba20 activity. |
| [hr1892-112](https://www.congress.gov/bill/112th-congress/house-bill/1892/all-actions) | 2011-05-26 | hlig00 | order | same day order | Untagged order. Only hlig00 had a corroborated markup. |
| [hr2082-110](https://www.congress.gov/bill/110th-congress/house-bill/2082/all-actions) | 2007-05-02 | hlig00 | order | same day order | Untagged order. Only hlig00 had a corroborated markup. |
| [hr2475-109](https://www.congress.gov/bill/109th-congress/house-bill/2475/all-actions) | 2005-05-24 | hlig00 | order | same day order | Untagged order. Only hlig00 had a corroborated markup. |
| [hr2701-111](https://www.congress.gov/bill/111th-congress/house-bill/2701/all-actions) | 2009-06-18 | hlig00 | order | same day order | Untagged order. Only hlig00 had a corroborated markup. |
| [hr2830-112](https://www.congress.gov/bill/112th-congress/house-bill/2830/all-actions) | 2011-11-02 | jcse00 | hearing | both | jcse00 hearing in both sources. |
| [hr3199-109](https://www.congress.gov/bill/109th-congress/house-bill/3199/all-actions) | 2005-07-13 | unknown | order | action | Untagged order with both hlig00 and hsju00 marking up. |
| [hr3523-112](https://www.congress.gov/bill/112th-congress/house-bill/3523/all-actions) | 2011-12-01 | hlig00 | order | same day order | Untagged order. Only hlig00 had a corroborated markup. |
| [hr3605-112](https://www.congress.gov/bill/112th-congress/house-bill/3605/all-actions) | 2012-10-19 | unknown | hearing | action | Joint hearing recorded without a system code. |
| [hr4152-113](https://www.congress.gov/bill/113th-congress/house-bill/4152/all-actions) | 2014-04-09 | jcse00 | hearing | both | jcse00 hearing in both sources. |
| [hr4548-108](https://www.congress.gov/bill/108th-congress/house-bill/4548/all-actions) | 2004-06-16 | hlig00 | order | same day order | Untagged order. Only hlig00 had a corroborated markup. |
| [hr4681-113](https://www.congress.gov/bill/113th-congress/house-bill/4681/all-actions) | 2014-05-22 | hlig00 | order | same day order | Untagged order. Only hlig00 had a corroborated markup. |
| [hr5020-109](https://www.congress.gov/bill/109th-congress/house-bill/5020/all-actions) | 2006-03-30 | hlig00 | order | same day order | Untagged order. Only hlig00 had a corroborated markup. |
| [hr5743-112](https://www.congress.gov/bill/112th-congress/house-bill/5743/all-actions) | 2012-05-17 | hlig00 | order | same day order | Untagged order. Only hlig00 had a corroborated markup. |
| [hr754-112](https://www.congress.gov/bill/112th-congress/house-bill/754/all-actions) | 2011-03-10 | hlig00 | order | same day order | Untagged order. Only hlig00 had a corroborated markup. |
| [s1454-113](https://www.congress.gov/bill/113th-congress/senate-bill/1454/all-actions) | 2014-02-12 | unknown | hearing | action | Joint hearing under IntroReferral without panel IDs. |
| [s61-110](https://www.congress.gov/bill/110th-congress/senate-bill/61/all-actions) | 2007-03-30 | ssga00 | referral | both | ssga03 referral in both sources. Truncated duplicate collapsed. |

### Orders on other vehicles

This separate negative check covers all 11 historical action descriptions in which a provision of the focal bill was incorporated into another measure ordered to be reported. The linked vehicle had a recorded order on the given date in all 11 cases. None of those descriptions generated an order for the focal bill. Incorporation of provisions does not establish an outcome for the originating measure.

| Focal bill | Date | Report order applies to |
|---|---|---|
| [s832-109](https://www.congress.gov/bill/109th-congress/senate-bill/832/all-actions) | 2006-06-28 | [s1321-109](https://www.congress.gov/bill/109th-congress/senate-bill/1321/all-actions) |
| [s423-109](https://www.congress.gov/bill/109th-congress/senate-bill/423/all-actions) | 2005-07-28 | [s1235-109](https://www.congress.gov/bill/109th-congress/senate-bill/1235/all-actions) |
| [s552-109](https://www.congress.gov/bill/109th-congress/senate-bill/552/all-actions) | 2005-07-28 | [s1235-109](https://www.congress.gov/bill/109th-congress/senate-bill/1235/all-actions) |
| [s1271-109](https://www.congress.gov/bill/109th-congress/senate-bill/1271/all-actions) | 2005-07-28 | [s1235-109](https://www.congress.gov/bill/109th-congress/senate-bill/1235/all-actions) |
| [s917-109](https://www.congress.gov/bill/109th-congress/senate-bill/917/all-actions) | 2005-07-28 | [s1235-109](https://www.congress.gov/bill/109th-congress/senate-bill/1235/all-actions) |
| [s1259-109](https://www.congress.gov/bill/109th-congress/senate-bill/1259/all-actions) | 2005-07-28 | [s1235-109](https://www.congress.gov/bill/109th-congress/senate-bill/1235/all-actions) |
| [s1189-109](https://www.congress.gov/bill/109th-congress/senate-bill/1189/all-actions) | 2005-09-15 | [s1182-109](https://www.congress.gov/bill/109th-congress/senate-bill/1182/all-actions) |
| [s151-109](https://www.congress.gov/bill/109th-congress/senate-bill/151/all-actions) | 2005-07-28 | [s1235-109](https://www.congress.gov/bill/109th-congress/senate-bill/1235/all-actions) |
| [s1190-109](https://www.congress.gov/bill/109th-congress/senate-bill/1190/all-actions) | 2005-09-15 | [s1182-109](https://www.congress.gov/bill/109th-congress/senate-bill/1182/all-actions) |
| [s1177-109](https://www.congress.gov/bill/109th-congress/senate-bill/1177/all-actions) | 2005-09-15 | [s1182-109](https://www.congress.gov/bill/109th-congress/senate-bill/1182/all-actions) |
| [s1663-110](https://www.congress.gov/bill/110th-congress/senate-bill/1663/all-actions) | 2007-06-26 | [s1662-110](https://www.congress.gov/bill/110th-congress/senate-bill/1662/all-actions) |

## Validation and reproduction

From the repository root, `python3 -B scripts/expanded_actions.py` checks the original archive manifest, each ZIP and the previous parser. It runs in a read-only, network-disabled, pinned container and refuses replacement of nonidentical existing outputs. Two final runs returned identical bytes. The [manifest](actions/manifest.json) records each source hash, count, diagnostic and image digest. The event keys are unique and match the evidence rows. Run `python3 -B -m unittest tests.test_expanded_actions -v` for the [six synthetic tests](../../../../tests/test_expanded_actions.py). All passed on the host and in the pinned container under optimized Python.

| Artifact | SHA-256 |
|---|---|
| [manifest.json](actions/manifest.json) | `0706d3bcfa7736a55b13e720fd22b8edda46a0625998954f33823a115de41c9f` |
| [events.tsv](actions/events.tsv) | `76a5c1a84df59fd7e0733036bae7d1b49a12c189f78b1584c8a8ecf95e520283` |
| [evidence.tsv](actions/evidence.tsv) | `d48bf643a046334f17136ef375fd1b95f08c5b35653e9950ce22394adaa79f54` |
| [inventory.tsv](actions/inventory.tsv) | `3f2f9e385be0d0518cc6930072b8352b31494a3cfde972533b16d831064a39d5` |
| [expanded_actions.py](../../../../scripts/expanded_actions.py) | `3500be49c21abb3e81424a995bb2b2e9a511e2b7a090623bafd60283ea805368` |
| [test_expanded_actions.py](../../../../tests/test_expanded_actions.py) | `ff9e705f4a60fe14b36ad51e9a98a9550426d4917801df37cd1dfc1ac0114e3f` |
