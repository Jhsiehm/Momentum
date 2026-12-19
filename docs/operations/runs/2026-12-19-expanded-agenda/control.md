# Daily seats, vacancies and organizing control, 106th–119th Congresses

The [daily panel](control/days.tsv) covers **10,204 consecutive dates** from January 3, 1999 through December 10, 2026. The source is 6,802 voting-member service intervals from the [pinned historical roster](../2026-12-18-stage-members.md), corrected at named boundaries in the [builder](../../../../scripts/expanded_control.py) and [earlier context module](../../../../scripts/agenda_context.py). No bill outcomes, forecasts or fitted models entered this construction. The [audit manifest](control/manifest.json) gives every reference count, every discrepancy, day counts by Congress and input digests.

There were 876 calendar days of tied Senate organizational seats, including 867 days at 50–50. The **108th–116th** include four 49–49 days before the 2003 opening session and **zero 50–50 days**. The 107th has 154 days at 50–50, outside the bill archive used for modeling. The 117th has 713, the 118th has one 49–49 day on December 8, 2024 and the 119th has no ties through the cutoff. A calendar date provides no guarantee of a training observation. House seats never tied. No margin in this series directly measures attendance, whipping, vote requirements or passage probability.

| Congress | Calendar days | House absolute gap range | Senate absolute gap range | Senate ties | Senate 50–50 | House days with a vacancy | Senate days with a vacancy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 106 | 731 | 9–14 | 8–10 | 0 | 0 | 392 | 20 |
| 107 | 730 | 9–14 | 0–2 | 158 | 154 | 525 | 47 |
| 108 | 731 | 21–24 | 0–2 | 4 | 0 | 352 | 4 |
| 109 | 730 | 27–30 | 10–11 | 0 | 0 | 680 | 1 |
| 110 | 731 | 29–38 | 1–3 | 0 | 0 | 612 | 104 |
| 111 | 730 | 75–81 | 15–20 | 0 | 0 | 661 | 238 |
| 112 | 731 | 47–52 | 5–7 | 0 | 0 | 694 | 18 |
| 113 | 730 | 31–35 | 8–10 | 0 | 0 | 638 | 18 |
| 114 | 731 | 56–61 | 8–8 | 0 | 0 | 653 | 0 |
| 115 | 730 | 39–48 | 1–5 | 0 | 0 | 717 | 24 |
| 116 | 731 | 34–38 | 4–6 | 0 | 0 | 725 | 11 |
| 117 | 730 | 3–13 | 0–4 | 713 | 713 | 730 | 17 |
| 118 | 731 | 4–10 | 0–3 | 1 | 0 | 643 | 41 |
| 119 | 707 | 3–8 | 4–6 | 0 | 0 | 707 | 22 |

## Counts and control

Each chamber has separate D and R **organizational counts** (`_d`, `_r`), party labels (`_party_d`, `_party_r`, `_independent`, `_libertarian`), unaligned or unverified organizational status (`_unattached`), unfilled voting seats (`_vacant`), and organizing party (`_control`). The two counts plus unattached plus vacant exhaust 435 House seats or 100 Senate seats. Party counts plus vacant exhaust the same total. `_tie` tests D = R and `_full_tie` additionally requires all seats to be aligned and filled. The vice president adds no seat. These measures exclude delegates and the resident commissioner. Service runs from start inclusive to end exclusive as of the evening of each date. Deaths, resignations and oaths on the same day cannot be ordered more finely.

The [Senate party history](https://www.senate.gov/about/parties-leadership/party-division.shtml), [majority leader record](https://www.senate.gov/about/parties-leadership/majority-minority-leaders.htm) and [House party history](https://history.house.gov/Institution/Party-Divisions/Party-Divisions/) govern control. House control means the organizing party through temporary Speaker vacancies. The 107th Senate was Democratic on January 3, 2001, Republican from January 20, Democratic from June 6 when Jeffords changed affiliation. Barkley did not caucus with either party. Following adjournment, Talent's oath yielded five days of Republican numerical advantage here, November 25–29, 2002. The [Senate's history](https://www.senate.gov/pagelayout/history/one_item_and_teasers/partydiv.htm) records no reorganization. The series transitions to Republican organization January 3, 2003. In 2021 it transitions to Democratic control January 20.

Regular terms entered at seven mass first-session start dates before 2017 move to constitutional January 3 boundaries. We separately retain specific delayed oaths. This avoids interpreting the entire new House as vacant in an opening recess. Special replacements enter on their recorded oath day. Unfilled seats thus include appointments awaiting oaths, including [Cornyn](https://www.senate.gov/states/TX/senators.shtml) and [Lisa Murkowski](https://www.senate.gov/states/AK/senators.shtml), appointed on December 2 and 20, 2002, respectively, sworn January 7, 2003. Cornyn's unexpired 107th term adds no seated day. [Barkley's first oath](https://www.senate.gov/artandhistory/history/resources/pdf/chronlist.pdf#page=70) in Minnesota on November 5, 2002 precedes his Senate chamber oath on November 12. We used the earlier date. Appointment and regular-term conventions can differ from a formal legal vacancy count.

[Smith's independent period](https://www.senate.gov/senators/SenatorsWhoChangedPartiesDuringSenateService.htm) runs July 13 through October 31, 1999. His caucus was unverified, so 111 days are marked unattached. [Goode](https://history.house.gov/People/Detail/13917) was an independent January 27, 2000 through July 31, 2002 and [organized with Republicans](https://www.ctinsider.com/news/article/Independent-Va-Rep-to-Join-GOP-7049873.php). Sanders, Jeffords, Lieberman, King, Sinema and Manchin receive Democratic alignment during independent service in scope. Organizational alignment can include committee assignments without attendance at caucus meetings. The [prior receipt](../2026-12-19-stage-agenda/context.md) documents other party and oath decisions, including Van Drew, Kiley, Amash and Mitchell. We extended the 119th for [Hern's November 27 House departure and Gomez's December 3 resignation](https://history.house.gov/Institution/Vacancies-Successors/Vacancies-Successors/). December 10 has 213 House Democrats, 218 Republicans, one Republican-aligned independent and three vacancies. The Senate has 45 Democrats, 53 Republicans and two Democratic-aligned independents.

## Independent reference checks and disagreements

These comparisons check construction against separately published chamber records. Some sources also informed corrections. They are reconciliation checks, with no claim of independent ground truth for every date or assignment.

- Of 41 [Senate session and change snapshots](https://www.senate.gov/about/parties-leadership/party-division.shtml) transcribed separately from the roster, 36 match the complete D/R/other party vector. All five differences are one fewer seated member under the oath rule. The affected dates and later oaths are January 3, 2008 (Wicker, January 22), January 6, 2009 (Burris, January 15), January 3, 2019 (Rick Scott, January 8), January 3, 2020 (Loeffler, January 6), and January 3, 2025 (Justice, January 14).
- Of 48 off-cycle Senate entries checked by surname near a date against the [new senators](https://www.senate.gov/senators/NewSenators.htm) and [appointments](https://www.senate.gov/senators/AppointedSenators.htm) lists, all 48 matched. Of 47 exits checked against state service lists at senate.gov/states/XX/senators.shtml, 46 matched. The [California list](https://www.senate.gov/states/CA/senators.shtml) has Feinstein's death on September 29, 2023. The [Senate chronological list](https://www.senate.gov/artandhistory/history/resources/pdf/chronlist.pdf#page=68) and roster place it on September 28, which we retained. Same-person continuations and January 3 changes were excluded from these locator checks. The check looks for the surname within 85 characters before the date. It does not parse the date's legal meaning.
- [House election totals](https://history.house.gov/Institution/Party-Divisions/Party-Divisions/) agree exactly with seated party counts on 2 of 14 opening dates. On 11 dates the seated count is one lower and on one it is two lower. The differences in order by Congress are Gingrich (106), Dixon (107), Mink/Case (108), Matsui (109), Emanuel (111), Jackson and Scott (113), Grimm (114), Schrader (115), Jones (116), Letlow (117), McEachin (118), and Gaetz (119). The 116th and 117th election totals already omit an uncertified district. We retained those vacancies as well. These are different denominators.
- Among in-term changes, all 136 dated [House Historian](https://history.house.gov/Institution/Vacancies-Successors/Vacancies-Successors/) voting-seat replacement oaths match a start date. Two additional starts cover the delayed [Schrader oath](https://www.govinfo.gov/content/pkg/CREC-2017-01-10/pdf/CREC-2017-01-10.pdf#page=7) and [Jones authorization](https://www.govinfo.gov/content/pkg/BILLS-116hres22eh/html/BILLS-116hres22eh.htm). We use January 4, 2019 for Jones based on the roster and authorization. The authorization alone cannot prove the time of administration. Of 165 dated exits, 164 match. For Millender-McDonald the [110th vacancy list](https://history.house.gov/DropdownTemplate?htmlContentID=36507224021&id=36507224009) has April 21, 2007. We retained April 22 based on the [House committee print](https://www.govinfo.gov/content/pkg/CPRT-112HPRT72170/pdf/CPRT-112HPRT72170.pdf#page=26) and roster. The check matches date multiplicities, without assigning names to matched entries. It omits Grimm, who never took the seat, and a nonvoting Puerto Rico departure. Earlier House histories use the linked template with content ID 36507223911 plus the Congress number.
- All 3,615 overlapping dates and all nine previously recorded fields per chamber reproduce the earlier agenda context exactly. That panel shares inputs and is a consistency check. Daily archives are retrospective and can incorporate later corrections. Sparse cross-sections and date locators leave the possibility of other errors.

## Reproduction

Use the repository root with the pinned, ignored captures listed in the [manifest](control/manifest.json). The builder refuses to replace a directory. During development one synthetic test omitted optional party history and the initial builder required it. After allowing missing histories to default to no changes, all four [tests](../../../../tests/test_expanded_control.py) passed under host Python and under standard and optimized Python in network-disabled Docker image `sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515`. The host and optimized Docker builds matched byte for byte across both files. These checks involved no fitting or predictive evaluation.

```sh
python3 -B -m unittest tests.test_expanded_control -q
python3 -B scripts/expanded_control.py --output data/expanded-20261219/control-replay
diff -qr docs/operations/runs/2026-12-19-expanded-agenda/control data/expanded-20261219/control-replay
```

| File | SHA-256 |
| --- | --- |
| Builder | `dc36bd50114ad823f539723a566a9d6350f36e94588a53df472077dc95003170` |
| Tests | `6402ac442919e4d910f8cc51640e055922ec7a0f011d085940304de24ea18cec` |
| Daily seats | `a30346cff579d807ff7bb58e6a11b7451a534837cca20f45ad632e020ec00800` |
| Manifest | `d7696ba2813a3684dbf5cee295a9287e4ec1ba32e51e09055de8384df6f779dd` |
