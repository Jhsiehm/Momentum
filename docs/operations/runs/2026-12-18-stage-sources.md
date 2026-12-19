# Legislative stage source audit · December 18, 2026

The latest resolving-differences sample contains 808 bills from GovInfo and 192 from BICAM. The completed-Congress sample contains 777 and 223 respectively. A separate source replay reproduced **all 1,000 bill IDs in rank order in each sample**. The two lists overlap. These data cannot establish that every action was captured or that today's records were available to a forecaster on the day of an event.

This source audit supports the [exploratory study plan](../../research/STAGE_TRENDS_20261218.md) and its [source corrections](../../research/STAGE_CORRELATES_20261218.md). It covers source acquisition, historical supplementation and a case review. It did not fit or score a model, issue forecasts, adjudicate prediction targets or inspect a protected evaluation set. The initial source screen and later procedural corrections were visible during development.

## Official records

[GovInfo's Bill Status directory](https://www.govinfo.gov/bulkdata/BILLSTATUS) and [developer guide](https://www.govinfo.gov/developers) list bulk status records beginning with Congress 108. On December 18 Eastern time, the study downloaded 24 H.R. and S. ZIP files covering Congresses 108 through 119. The [GPO Bill Status XML specification](https://github.com/usgpo/bill-status/blob/main/BILLSTATUS-XML_User_User-Guide.md) describes the official records supplied by the Library of Congress and the chambers. The archives reflect current renditions, including retroactive edits.

The [archive verifier](../../../scripts/stage_bulk.py) checked HTTP 200, response type and length, unique member names within each expected Congress and bill type, and CRCs for all 144,388 XML members in 489,139,735 compressed bytes. It found 66 gaps between one and each file's highest bill number. A gap may be an unassigned number. The unit is an archived XML member, subject to the main parser's separate identity and title checks. Resolutions and other vehicles are outside the sample. Raw archive bytes remain in ignored local storage.

| Source archive | Members | Numbering gaps | SHA-256 |
|---|---:|---:|---|
| [BILLSTATUS-119-hr.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/119/hr/BILLSTATUS-119-hr.zip) | 11,572 | 6 | `0a50474bc48847dde98470016542a5e8d609aba7a0da7e310ad28c45872bdd92` |
| [BILLSTATUS-119-s.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/119/s/BILLSTATUS-119-s.zip) | 6,056 | 6 | `85e85e659bc55a8d5ab286400c1056b3bff907727971a340d6c437fadc60c352` |
| [BILLSTATUS-118-hr.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/118/hr/BILLSTATUS-118-hr.zip) | 10,564 | 0 | `8e7ca7dab50a7b9b977f021ec1b3231f8fedf82c33494553857b892fadfdba98` |
| [BILLSTATUS-118-s.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/118/s/BILLSTATUS-118-s.zip) | 5,649 | 0 | `b883c7e54eb48cebacfb9e847293bd9e3a840e81bbff0575ac178840fd4d95d8` |
| [BILLSTATUS-117-hr.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/117/hr/BILLSTATUS-117-hr.zip) | 9,709 | 0 | `658b2d280e4e7972c86bfd810ebff0c9bb61c115b242de8c8774034dea08de03` |
| [BILLSTATUS-117-s.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/117/s/BILLSTATUS-117-s.zip) | 5,357 | 0 | `69561f19333de31afd2e288700757f3794ecffa35287b9fb86bb2d5d313a1294` |
| [BILLSTATUS-116-hr.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/116/hr/BILLSTATUS-116-hr.zip) | 9,062 | 5 | `b3775e79914a9db29b3a8d55ae13638020c44822dcecb9e4517371e093d01dde` |
| [BILLSTATUS-116-s.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/116/s/BILLSTATUS-116-s.zip) | 5,086 | 0 | `e876253f4e3c8b58b28278c8e6e3b901eff0c336b74dfc6e90834d9d3af98132` |
| [BILLSTATUS-115-hr.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/115/hr/BILLSTATUS-115-hr.zip) | 7,394 | 7 | `493b4a6974af962abde28ce49ce0a2f084e4cce8d63fac7acb241fe91c6a45f3` |
| [BILLSTATUS-115-s.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/115/s/BILLSTATUS-115-s.zip) | 3,805 | 0 | `e7fc54a07ddf6d796ffba8f83a98e6c33fa0dfeea3c521c6721d5ed98dd27e9a` |
| [BILLSTATUS-114-hr.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/114/hr/BILLSTATUS-114-hr.zip) | 6,526 | 10 | `a0e6f66a4b1f13ff4df026fd9c95692caa173b2f1c4510b9d7e0d6db5b784950` |
| [BILLSTATUS-114-s.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/114/s/BILLSTATUS-114-s.zip) | 3,548 | 0 | `0ab8114fa49d48d056db920f6841b3d5b8c6a223ee432c7b42b869c078c40331` |
| [BILLSTATUS-113-hr.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/113/hr/BILLSTATUS-113-hr.zip) | 5,885 | 8 | `0182b94de536510f06828eb33cdfda80d2cf4efb5d8345bc2799c1d63592bbc5` |
| [BILLSTATUS-113-s.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/113/s/BILLSTATUS-113-s.zip) | 3,020 | 0 | `674dd3747ff67662cb7ec2310a09b79d128b2f48ae51a47e6a248b2896b4770a` |
| [BILLSTATUS-112-hr.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/112/hr/BILLSTATUS-112-hr.zip) | 6,723 | 6 | `c1c88f2bbea589b5147d487b134e2c3a0612f517715f441572fdd159a2e89f4b` |
| [BILLSTATUS-112-s.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/112/s/BILLSTATUS-112-s.zip) | 3,716 | 0 | `9debaafe8c12586274432daf678ccd93bc5eb6fa83777a7c23bcd8257d64a218` |
| [BILLSTATUS-111-hr.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/111/hr/BILLSTATUS-111-hr.zip) | 6,562 | 8 | `296ddd0d99ab420f56a3579e3895d8bab6f118c35ea31646bb466f746cab23b2` |
| [BILLSTATUS-111-s.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/111/s/BILLSTATUS-111-s.zip) | 4,059 | 0 | `abe085e923d194befa5b7ef7a10ddeeabc0f183c58fed1eb4f973b0b756fcf5d` |
| [BILLSTATUS-110-hr.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/110/hr/BILLSTATUS-110-hr.zip) | 7,336 | 4 | `f1f1bd5e418c6fa64761226356e789fd5fbc893e9b417729af4f7aed8fa7696e` |
| [BILLSTATUS-110-s.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/110/s/BILLSTATUS-110-s.zip) | 3,741 | 0 | `6bc552c1081764245feeecfea165e49012857c36b0613a76e3729ca6a63f705c` |
| [BILLSTATUS-109-hr.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/109/hr/BILLSTATUS-109-hr.zip) | 6,432 | 4 | `a65885dfb6b495d6384b85274c2c6c41b7480c9f77a30f1915e555575744230b` |
| [BILLSTATUS-109-s.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/109/s/BILLSTATUS-109-s.zip) | 4,122 | 0 | `30b5c5145dd7f9e5e428aa1c02d13d421e7b7169b4841dac85f3fd572bbb3a8a` |
| [BILLSTATUS-108-hr.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/108/hr/BILLSTATUS-108-hr.zip) | 5,429 | 2 | `c0d5d3a5cb2b080d9f1c6621bd303b7b6aa27c687c20ad9abd562cf284f9d326` |
| [BILLSTATUS-108-s.zip](https://www.govinfo.gov/bulkdata/BILLSTATUS/108/s/BILLSTATUS-108-s.zip) | 3,035 | 0 | `52f1fea91a1ec4efb33a468562e627531db426a9ed2a1337b464350dfa2bdd43` |

## Historical supplement

The [BICAM repository](https://www.bicam.net/) supplies the [bill archive](https://downloads.bicam.net/bills/bicam_bills.zip) and [committee archive](https://downloads.bicam.net/committees/bicam_committees.zip). See the [dataset paper](https://www.nature.com/articles/s41597-025-05737-8) and [earlier repository assessment](../../research/reviews/20261108-historical-dataset-options.md). The downloadable ZIPs report April 15, 2025 as their modification date. They are a secondary compilation. The [supplement builder](../../../scripts/stage_bulk_early.py) used the following six members and two pinned central-directory suffixes. Those eight saved range responses total 183,970,135 bytes. HTTP 206, byte positions and length, ETag, consistent object version within each archive, local filename and compression, deflate completion, decoded length and CRC were checked. No bill-text, lobbying, voting or sponsorship tables were imported. These checks cover the selected members, without an archive-wide checksum or independent completeness certification. No BICAM source files are redistributed.

| Member | Decoded bytes | Decoded SHA-256 |
|---|---:|---|
| bills_actions.csv | 334,165,496 | `4b3fc46b770fb77a2d9ebda8227e008fec830892b8e27546b9f4affe8fd2b6c6` |
| bills.csv | 129,706,006 | `b1c21c729eedcc9868424d9f8813bf8d40c074d120445428ea90bbca99025832` |
| bills_subjects.csv | 210,049,352 | `abb56f989e5b086371e4ed862204f6010caeeb04276b3e85bcf68c12af75e4a3` |
| committees.csv | 82,950 | `2d94c6ff3e4f33ebeb1da34f542f3d9e967af09a4b69a47394729acc2c2fdb50` |
| committees_history.csv | 266,122 | `62f7ffe775bc24b7944a327d7e6c3ddd2d001ced329a99385552e08bf19d1990` |
| committees_bills.csv | 81,822,653 | `b8c74ecfaa7110511e9dd07faac3b76699334e490a96323d3d3a731c8f0e83f9` |

Only H.R. and S. IDs in Congresses 106 and 107 can enter this supplement. They are used solely for resolving differences. There were 17,954 metadata keys, 17,916 distinct IDs with actions and 118,099 action rows. Numeric codes stored as decimal strings are normalized, so 9.0 becomes 9. Bare carriage returns inside some unquoted fields caused an initial CSV reader to split 21 action records across the entire archive. The builder treats LF as the physical record boundary and normalizes CR to space during parsing. It checks column counts and retains the original byte ranges.

The initial action-type or LOC-code screen found 171 candidates in Congress 106 and 100 in 107. Of these, 170 and 99 respectively had dated Library of Congress passage actions in both chambers and a qualifying resolution entry on or after both dates. The resulting 269 records span March 11, 1999 through November 22, 2002 by first qualifying resolution date. They include 14,190 actions. All have a policy, at least one subject, a title and an introduction date. Of 269, 232 have an affirmative law record. The separate law flag and coded evidence agree on Boolean status in all 269 cases.

| Panel | BICAM bills | Recorded laws | Fewer actions than metadata | No parent committee | Any recorded subcommittee |
|---|---:|---:|---:|---:|---:|
| Latest | 192 | 171 | 56 | 2 | 104 |
| Completed | 223 | 199 | 61 | 2 | 125 |
| All eligible supplement | 269 | 232 | 87 | 3 | 138 |

Both lists use descending first qualifying date then ascending canonical bill ID. Congress 105 and earlier were unnecessary for the cutoff. The selected files cannot establish the true latest 1,000 if records are absent.

### What the source left unresolved

- The 38 keys below had no action rows or declared action count. An initial attempt to cast the blank count failed. The builder now records the gap explicitly. None could supply the required events. Across the other 17,916 IDs, 2,423 have fewer action rows than the source's declared count. The discrepancy ranges from one to 26 rows. It may reflect deduplication, omitted events or metadata differences. The audit did not impute missing actions. The complete list is in the local audit file.
- Of 716 unique bill and committee code assignments, 199 were subcommittees. The builder uses the earliest recorded relationship for each pair to choose a dated Library of Congress panel name. When a unique historical name is unavailable, it uses the committee lookup label, which happened 154 times. These fallback labels may reflect later renamings. Missing chamber names use the committee code's chamber prefix. Three bills lacked any recorded parent committee, namely [107 S. 1438](https://www.congress.gov/bill/107th-congress/senate-bill/1438/all-actions), [106 S. 1467](https://www.congress.gov/bill/106th-congress/senate-bill/1467/all-actions), [106 S. 1692](https://www.congress.gov/bill/106th-congress/senate-bill/1692/all-actions). A committee listing may reflect a referral or a later action. It does not prove substantive committee work.
- Three law-date pairs differ. [106 H.R. 2559](https://www.congress.gov/bill/106th-congress/house-bill/2559/all-actions) and [106 H.R. 3642](https://www.congress.gov/bill/106th-congress/house-bill/3642/all-actions) show June 20, 2000 signatures and June 22 public law entries. [106 S. 777](https://www.congress.gov/bill/106th-congress/senate-bill/777/all-actions) shows June 20 and June 21. The earliest affirmative event is used. All three are laws either way. Only H.R. 3642 appears in the latest panel and all three appear in the completed panel.
- The [Library of Congress documentation](https://github.com/LibraryOfCongress/api.congress.gov/blob/main/Documentation/BillEndpoint.md) describes vocabulary changes. A more specific term in an older record may reflect indexing practice. Missing activity, action dates, counts or panel names cannot identify legislative motives.

**Unusable keys with no action count or action rows**

`hr10039-107`, `hr10710-107`, `hr10874-106`, `hr11495-106`, `hr12535-106`, `hr12938-106`, `hr13049-106`, `hr13382-106`, `hr13500-106`, `hr13650-106`, `hr45445-106`, `hr55272-107`, `hr5963-107`, `hr6191-106`, `hr6218-107`, `hr6581-106`, `hr6658-106`, `hr7180-107`, `hr7260-107`, `hr7378-107`, `hr7755-106`, `hr8588-106`, `hr9077-107`, `s13055-106`, `s3205-107`, `s3242-107`, `s3443-107`, `s3449-106`, `s3556-107`, `s4078-107`, `s4917-106`, `s5896-106`, `s5990-107`, `s6233-107`, `s6475-107`, `s7334-106`, `s8076-106`, `s8198-106`

**Eligible keys with fewer action rows than declared**

`hr10-107`, `hr1000-106`, `hr1070-107`, `hr1180-106`, `hr1291-107`, `hr1444-106`, `hr1480-106`, `hr1501-106`, `hr1554-106`, `hr1568-106`, `hr1654-106`, `hr1664-106`, `hr169-107`, `hr1696-107`, `hr1753-106`, `hr1832-106`, `hr1836-107`, `hr1883-106`, `hr1905-106`, `hr1906-106`, `hr209-106`, `hr2130-106`, `hr2216-107`, `hr2217-107`, `hr2299-107`, `hr2311-107`, `hr2330-107`, `hr2389-106`, `hr2392-106`, `hr2415-106`, `hr2466-106`, `hr2488-106`, `hr2490-106`, `hr2500-107`, `hr2506-107`, `hr2561-106`, `hr2587-106`, `hr2590-107`, `hr2606-106`, `hr2620-107`, `hr2646-107`, `hr2670-106`, `hr2684-106`, `hr2909-106`, `hr2944-107`, `hr2990-106`, `hr3061-107`, `hr3210-107`, `hr3244-106`, `hr327-107`, `hr3295-107`, `hr333-107`, `hr3394-107`, `hr3525-107`, `hr3609-107`, `hr4-106`, `hr4-107`, `hr4040-106`, `hr4205-106`, `hr434-106`, `hr4392-106`, `hr4461-106`, `hr4516-106`, `hr4546-107`, `hr4576-106`, `hr4577-106`, `hr4578-106`, `hr4635-106`, `hr4640-106`, `hr4733-106`, `hr4775-107`, `hr4811-106`, `hr4846-106`, `hr4942-106`, `hr5005-107`, `hr5010-107`, `hr659-106`, `hr775-106`, `hr833-106`, `hr974-106`, `s1059-106`, `s1402-106`, `s1508-106`, `s1692-106`, `s494-107`, `s768-106`, `s900-106`

## Resolving-differences review

The [standalone replay](../../../scripts/stage_bulk_review.py) scanned the official XML records separately from the main parser and rescreened the normalized BICAM actions. Both implementations use the same underlying data and specification. This is a computational cross-check, with no external human review or blind semantic accuracy study. The raw event search is confined to matching action types, LOC codes and explicit text. It cannot detect every uncoded exchange. The source review examined all records affected by the exclusions or date change, without sampling. No review target was set for an independent sample of retained records.

- GovInfo had 857 candidate bills matching the broad action type, explicit LOC language or codes 19500, 20500, 21000 or 23000. Of these, 41 lacked source 9 Senate passage code 17000, including four that also lacked House code 8000. The 41 triggered only on source 2 House procedural records. Searching their full histories for Senate passage, Senate amendment or conference-request language found no positive evidence of a genuine exchange on those bills. The one Senate-amendment reference in H.R. 3273 of Congress 113 concerned a different measure, H.J.Res. 59. This review did not uncover systematic suppression of real exchanges among those 41.
- Another five had both codes but a trigger only before the later passage date. The original date-based rule therefore retained 811. Three of those had only a point of order, tabling or reconsideration motion even on or after the second date. The corrected analysis excludes H81000, H82000 and H82141 as evidence of resolving differences. That adjustment was made after inspecting records. It leaves 808 GovInfo bills, of which 807 have unchanged dates and one has a later date.
- In the BICAM supplement, H.R. 4680 of Congress 106 and H.R. 3 of Congress 107 had the same type of House procedural motion without Senate passage evidence. No accepted BICAM date or eligibility changed under the correction.
- The corrected pool has 1,077 bills including 31 from the ongoing 119th Congress, or 1,046 in completed Congresses. In the latest list two of the three bills dated May 22, 2000 at the cutoff were retained by canonical ID. The completed cutoff was November 4, 1999, with no other bill tied at the boundary.

### Every excluded or redated candidate

For each bill, the first trigger is the earliest broad candidate event. Codes are distinct within a bill. A dash means no qualifying recorded date. A case excluded from this cohort may still qualify for other stages.

| Bill and action history | Source | First trigger | House passage | Senate passage | Trigger codes | Resolution review |
|---|---|---|---|---|---|---|
| [106 H.R. 4680](https://www.congress.gov/bill/106th-congress/house-bill/4680/all-actions) | BICAM | 2000-06-28 | 2000-06-28 | — | H81000, H82000, H82141 | No dual passage |
| [107 H.R. 3](https://www.congress.gov/bill/107th-congress/house-bill/3/all-actions) | BICAM | 2001-03-08 | 2001-03-08 | — | H82000 | No dual passage |
| [108 H.R. 2738](https://www.congress.gov/bill/108th-congress/house-bill/2738/all-actions) | GovInfo | 2003-07-24 | 2003-07-24 | 2003-07-31 | H82000 | Only before second |
| [108 H.R. 2739](https://www.congress.gov/bill/108th-congress/house-bill/2739/all-actions) | GovInfo | 2003-07-24 | 2003-07-24 | 2003-07-31 | H82000 | Only before second |
| [108 S. 23](https://www.congress.gov/bill/108th-congress/senate-bill/23/all-actions) | GovInfo | 2003-01-08 | 2003-01-08 | 2003-01-07 | H81000 | Procedure only |
| [109 H.R. 4890](https://www.congress.gov/bill/109th-congress/house-bill/4890/all-actions) | GovInfo | 2006-06-22 | 2006-06-22 | — | H81000 | No dual passage |
| [109 H.R. 5638](https://www.congress.gov/bill/109th-congress/house-bill/5638/all-actions) | GovInfo | 2006-06-22 | 2006-06-22 | — | H81000, H82000 | No dual passage |
| [109 H.R. 6094](https://www.congress.gov/bill/109th-congress/house-bill/6094/all-actions) | GovInfo | 2006-09-21 | 2006-09-21 | — | H81000, H82000 | No dual passage |
| [109 H.R. 6095](https://www.congress.gov/bill/109th-congress/house-bill/6095/all-actions) | GovInfo | 2006-09-21 | 2006-09-21 | — | H81000 | No dual passage |
| [110 H.R. 1286](https://www.congress.gov/bill/110th-congress/house-bill/1286/all-actions) | GovInfo | 2008-07-10 | 2008-07-10 | — | H81000 | No dual passage |
| [110 H.R. 2](https://www.congress.gov/bill/110th-congress/house-bill/2/all-actions) | GovInfo | 2007-01-10 | 2007-01-10 | 2007-02-01 | H81000, H82000 | Only before second |
| [110 H.R. 2176](https://www.congress.gov/bill/110th-congress/house-bill/2176/all-actions) | GovInfo | 2008-06-25 | — | — | H81000, H82000 | No dual passage |
| [110 H.R. 2857](https://www.congress.gov/bill/110th-congress/house-bill/2857/all-actions) | GovInfo | 2008-03-06 | — | — | H81000, H82000 | No dual passage |
| [110 H.R. 2956](https://www.congress.gov/bill/110th-congress/house-bill/2956/all-actions) | GovInfo | 2007-07-12 | 2007-07-12 | — | H81000, H82000 | No dual passage |
| [110 H.R. 3521](https://www.congress.gov/bill/110th-congress/house-bill/3521/all-actions) | GovInfo | 2008-02-26 | — | — | H81000 | No dual passage |
| [110 H.R. 3658](https://www.congress.gov/bill/110th-congress/house-bill/3658/all-actions) | GovInfo | 2008-05-06 | 2008-05-06 | — | H82000 | No dual passage |
| [110 H.R. 3667](https://www.congress.gov/bill/110th-congress/house-bill/3667/all-actions) | GovInfo | 2008-09-10 | 2008-09-10 | — | H81000 | No dual passage |
| [110 H.R. 4351](https://www.congress.gov/bill/110th-congress/house-bill/4351/all-actions) | GovInfo | 2007-12-12 | 2007-12-12 | — | H81000, H82000 | No dual passage |
| [110 H.R. 476](https://www.congress.gov/bill/110th-congress/house-bill/476/all-actions) | GovInfo | 2007-01-22 | 2007-01-23 | — | H82000 | No dual passage |
| [110 H.R. 5349](https://www.congress.gov/bill/110th-congress/house-bill/5349/all-actions) | GovInfo | 2008-02-13 | — | — | H81000 | No dual passage |
| [110 H.R. 5351](https://www.congress.gov/bill/110th-congress/house-bill/5351/all-actions) | GovInfo | 2008-02-27 | 2008-02-27 | — | H81000, H82000, H82141 | No dual passage |
| [110 H.R. 5749](https://www.congress.gov/bill/110th-congress/house-bill/5749/all-actions) | GovInfo | 2008-06-12 | 2008-06-12 | — | H82000 | No dual passage |
| [110 H.R. 5937](https://www.congress.gov/bill/110th-congress/house-bill/5937/all-actions) | GovInfo | 2008-05-07 | 2008-05-07 | — | H82000 | No dual passage |
| [110 H.R. 6545](https://www.congress.gov/bill/110th-congress/house-bill/6545/all-actions) | GovInfo | 2008-07-23 | 2008-07-23 | — | H82000, H82141 | No dual passage |
| [110 H.R. 6599](https://www.congress.gov/bill/110th-congress/house-bill/6599/all-actions) | GovInfo | 2008-08-01 | 2008-08-01 | — | H81000, H82000 | No dual passage |
| [110 H.R. 7060](https://www.congress.gov/bill/110th-congress/house-bill/7060/all-actions) | GovInfo | 2008-09-26 | 2008-09-26 | — | H81000, H82000, H82141 | No dual passage |
| [110 S. 2929](https://www.congress.gov/bill/110th-congress/senate-bill/2929/all-actions) | GovInfo | 2008-05-06 | 2008-05-06 | 2008-04-29 | 20500, H82000, uncoded | Retained from 2008-05-07 |
| [110 S. 3641](https://www.congress.gov/bill/110th-congress/senate-bill/3641/all-actions) | GovInfo | 2008-10-02 | 2008-10-02 | 2008-09-27 | H82000, H82141 | Procedure only |
| [111 H.R. 2442](https://www.congress.gov/bill/111th-congress/house-bill/2442/all-actions) | GovInfo | 2009-10-15 | 2009-10-15 | — | H81000, H82000, H82141 | No dual passage |
| [111 H.R. 2749](https://www.congress.gov/bill/111th-congress/house-bill/2749/all-actions) | GovInfo | 2009-07-30 | 2009-07-30 | — | H81000 | No dual passage |
| [111 H.R. 3170](https://www.congress.gov/bill/111th-congress/house-bill/3170/all-actions) | GovInfo | 2009-07-16 | 2009-07-16 | — | H81000, H82000 | No dual passage |
| [111 H.R. 3293](https://www.congress.gov/bill/111th-congress/house-bill/3293/all-actions) | GovInfo | 2009-07-24 | 2009-07-24 | — | H81000 | No dual passage |
| [111 H.R. 384](https://www.congress.gov/bill/111th-congress/house-bill/384/all-actions) | GovInfo | 2009-01-21 | 2009-01-21 | — | H81000 | No dual passage |
| [111 H.R. 4154](https://www.congress.gov/bill/111th-congress/house-bill/4154/all-actions) | GovInfo | 2009-12-03 | 2009-12-03 | — | H81000, H82000 | No dual passage |
| [111 H.R. 5136](https://www.congress.gov/bill/111th-congress/house-bill/5136/all-actions) | GovInfo | 2010-05-28 | 2010-05-28 | — | H81000, H82000 | No dual passage |
| [111 H.R. 5618](https://www.congress.gov/bill/111th-congress/house-bill/5618/all-actions) | GovInfo | 2010-07-01 | 2010-07-01 | — | H81000, H82000 | No dual passage |
| [112 H.R. 4](https://www.congress.gov/bill/112th-congress/house-bill/4/all-actions) | GovInfo | 2011-03-03 | 2011-03-03 | 2011-04-05 | H81000, H82000 | Only before second |
| [113 H.R. 3273](https://www.congress.gov/bill/113th-congress/house-bill/3273/all-actions) | GovInfo | 2013-10-08 | 2013-10-08 | — | H81000 | No dual passage |
| [113 H.R. 3350](https://www.congress.gov/bill/113th-congress/house-bill/3350/all-actions) | GovInfo | 2013-11-15 | 2013-11-15 | — | H81000, H82000 | No dual passage |
| [114 H.R. 2130](https://www.congress.gov/bill/114th-congress/house-bill/2130/all-actions) | GovInfo | 2015-12-09 | 2015-12-09 | — | H81000, H82000 | No dual passage |
| [114 H.R. 2666](https://www.congress.gov/bill/114th-congress/house-bill/2666/all-actions) | GovInfo | 2016-04-15 | 2016-04-15 | — | H81000 | No dual passage |
| [114 H.R. 3340](https://www.congress.gov/bill/114th-congress/house-bill/3340/all-actions) | GovInfo | 2016-04-14 | 2016-04-14 | — | H81000, H82000 | No dual passage |
| [114 H.R. 3791](https://www.congress.gov/bill/114th-congress/house-bill/3791/all-actions) | GovInfo | 2016-04-14 | 2016-04-14 | — | H81000, H82000 | No dual passage |
| [114 H.R. 4361](https://www.congress.gov/bill/114th-congress/house-bill/4361/all-actions) | GovInfo | 2016-07-06 | 2016-07-07 | — | H81000 | No dual passage |
| [114 H.R. 5243](https://www.congress.gov/bill/114th-congress/house-bill/5243/all-actions) | GovInfo | 2016-05-18 | 2016-05-18 | — | H81000, H82000 | No dual passage |
| [116 H.R. 1309](https://www.congress.gov/bill/116th-congress/house-bill/1309/all-actions) | GovInfo | 2019-11-21 | 2019-11-21 | — | H81000, H82000 | No dual passage |
| [116 H.R. 5038](https://www.congress.gov/bill/116th-congress/house-bill/5038/all-actions) | GovInfo | 2019-12-11 | 2019-12-11 | — | H82000 | No dual passage |
| [116 H.R. 729](https://www.congress.gov/bill/116th-congress/house-bill/729/all-actions) | GovInfo | 2019-12-10 | 2019-12-10 | — | H82000 | No dual passage |
| [117 H.R. 4502](https://www.congress.gov/bill/117th-congress/house-bill/4502/all-actions) | GovInfo | 2021-07-29 | 2021-07-29 | — | H82000 | No dual passage |
| [117 H.R. 5](https://www.congress.gov/bill/117th-congress/house-bill/5/all-actions) | GovInfo | 2021-02-25 | 2021-02-25 | — | H82000 | No dual passage |
| [117 H.R. 6119](https://www.congress.gov/bill/117th-congress/house-bill/6119/all-actions) | GovInfo | 2021-12-02 | 2021-12-02 | 2021-12-02 | H82000 | Procedure only |
| [118 H.R. 7888](https://www.congress.gov/bill/118th-congress/house-bill/7888/all-actions) | GovInfo | 2024-04-12 | 2024-04-12 | 2024-04-19 | H82000 | Only before second |

The retained date change is S. 2929 of Congress 110. A House reconsideration motion on May 6, 2008 preceded Senate agreement to the House amendment on May 7. The three procedure-only exclusions are S. 23 of Congress 108, S. 3641 of Congress 110 and H.R. 6119 of Congress 117. Their procedural actions fell on the same calendar day as the second recorded passage.

## Reproduction and retained evidence

Run these commands from the repository root against the preserved local data. The first two commands accept `--download --root <fresh-directory>` for a new acquisition. Pass the same `--root` to the review when using a different directory. Live GovInfo ZIPs and response timestamps may change. A fresh capture is a separate snapshot. BICAM archive changes fail the pinned identity checks. None of these commands overwrites different evidence.

```sh
python3 scripts/stage_bulk.py
python3 scripts/stage_bulk_early.py
python3 scripts/stage_bulk_review.py
python3 - <<'PY'
import json
from pathlib import Path
review = json.loads(Path('data/stage-bulk/source-review.json').read_text())
members = json.loads(Path('data/stage-study/final/memberships.json').read_text())
for group in review['comparisons']:
    panel = 'Completed' if group['completed'] else 'Latest'
    ids = [r['id'] for r in members if r['panel'] == panel and r['stage'] == 'resolve']
    assert len(ids) == 1000 and ids == group['selected']
PY
```

The primary trend analysis creates the [case lists](2026-12-18-stage-cases/README.md) and the memberships file used in the final comparison. The data paths below refer to ignored local evidence. The manifests include the exact download URLs, archive or byte-range hashes and retained response dates. No time or cost benchmark was measured.

| Path | SHA-256 |
|---|---|
| [data/stage-bulk/manifest.json](../../../data/stage-bulk/manifest.json) | `8fb76412bbbd68f3f10f3d97a92d291a0b239ec98f3b4d86b5fa1f00895e00ce` |
| [data/stage-bulk/bicam/manifest.json](../../../data/stage-bulk/bicam/manifest.json) | `87540b20a2b3d8fad949bcbd05db91bf344d258871d9fd74e3ce026a4298de85` |
| [data/stage-bulk/early.jsonl](../../../data/stage-bulk/early.jsonl) | `e969b06c19b7596e885f66a430bd565cf4f9c8a1c3c48be79e356aa5fc0aa265` |
| [data/stage-bulk/early-audit.json](../../../data/stage-bulk/early-audit.json) | `c6d27080579a2b4f3880ced0adf4b29ba91594604f8d9f267e917a4fadadc325` |
| [data/stage-bulk/source-review.json](../../../data/stage-bulk/source-review.json) | `296bf56d155a4101b3c2981b17a301ce3087f6da73ef81414db408ec086dc15d` |
| [data/stage-study/final/memberships.json](../../../data/stage-study/final/memberships.json) | `5b2f446821083c757002adfc215e7c798135d621937b84f7989f87fe8e2d1c4d` |
| [scripts/stage_bulk.py](../../../scripts/stage_bulk.py) | `2f549c19836fa639247ebcad2720f434a721918f3ff38dd326ae3f0b1ddf1568` |
| [scripts/stage_bulk_early.py](../../../scripts/stage_bulk_early.py) | `1fccd7b7f0b11bb9d8217c7d50d634f7a50d547c956e36067496973e921d7fae` |
| [scripts/stage_bulk_review.py](../../../scripts/stage_bulk_review.py) | `5deb24d2e8171d1e6d2962297c1b669b687f42c98b3cbbfa162835841b09b10c` |
