# Member roll-call source audit · December 18, 2026

The [Voteview](https://voteview.com/data) snapshot contains **26,952 roll calls and 8,484,910 matched congressional member records** in Congresses 106 through 119, through December 17, 2026. The separate December 18 check found 12 additional Senate rolls. Eleven had available member records covering 1,100 choices. The last roll had an aggregate result only. No December 18 House roll appeared in the Clerk's list. None of the 30 [example bills](2026-12-18-stage-examples.md) were the subject of these additional rolls.

This audit implements the [member history extension](../../research/STAGE_MEMBER_HISTORY_20261218.md). It asks whether recorded individual positions can be joined to roll metadata, whether counts reconcile and where the snapshot ends. It does not score or fit a model, estimate members' preferences or attribute votes to unrecorded voice votes or unanimous consent. A vote may concern a procedural motion, amendment, confirmation or other question. Only a subset concerns passage of a bill. The [voting history analysis](../../../scripts/stage_voting_history.py) handles those distinctions.

## Source and unit

Lewis, Jeffrey B., Keith Poole, Howard Rosenthal, Adam Boche, Aaron Rudkin and Luke Sonnet (2026). [Voteview Congressional Roll-Call Votes Database](https://voteview.com/). The [roll-call fields](https://voteview.com/articles/data_help_rollcalls) and [member vote codes](https://voteview.com/articles/data_help_votes) define the two tables. Voteview updates its data over time. The [roster audit](2026-12-18-stage-members.md) covers membership, aliases, service dates and missing matches separately.

The [source script](../../../scripts/stage_votes.py) reads 56 files, 233,815,954 bytes in total. Each retained response was HTTP 200, with length checked against the captured response header. The vote table has Congress, chamber, internal roll number, ICPSR identity, cast code and a model probability. The audit ignores that probability and all ideological variables. The internal roll number runs across a Congress and omits certain questions. The official clerk number restarts each session. The vote-to-roll key is Congress, chamber and internal roll number. For comparison with chamber records, use Congress, chamber, session and clerk number, then check date and measure. For example, the [House vote on H.R. 8730](https://clerk.house.gov/evs/2026/roll380) on December 17 was internal House roll 740, official session 2 roll 380. The [Senate veto override on H.R. 185](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00316.htm) was Senate roll 975, official session 2 roll 316.

| Chamber | Rolls | Member rows | Yea | Nay | Present | Not voting | Presidential rows excluded |
|---|---:|---:|---:|---:|---:|---:|---:|
| House | 17,395 | 7,529,630 | 4,641,291 | 2,579,011 | 4,598 | 304,730 | 11,483 |
| Senate | 9,557 | 955,280 | 586,924 | 333,551 | 178 | 34,627 | 6,592 |
| Total | 26,952 | 8,484,910 | 5,228,215 | 2,912,562 | 4,776 | 339,357 | 18,075 |

The raw tables have 8,502,985 rows. Congressional chamber labels can include presidential positions. The first unfiltered identity check failed on a repeated presidential position in House roll 64 of Congress 115. The corrected audit identifies all presidential rows by the corresponding Congress's President roster before checking member uniqueness. Both 114th tables store the ICPSR ID as a decimal string, affecting 622,405 source rows. Removing a terminal .0 before exact membership matching resolved the formatting discrepancy. The source files themselves are unchanged.

For each chamber and Congress, roll IDs and official session–clerk keys were unique and all rolls had member data. After those exclusions and normalizations there were zero unlinked cast rows, zero duplicate roll–ICPSR member keys and zero cast rows without a roll. Of 7,706 Voteview congressional roster keys, 7,705 had at least one corresponding row. Julian Dixon, 107th House, ICPSR 14620, is the sole unused key and had died before the term. Multiple ICPSR identifiers may correspond to one person. A separate [full replay](../../../scripts/stage_vote_review.py) confirmed all 8,484,910 matched records, 7,690 person–Congress–chamber combinations and the 785 aggregate count differences. No blind accuracy review took place.

The only retained cast codes were 1 for yea, 6 for nay, 7 for present and 9 for not voting. No paired or announced choices occurred in this snapshot. No absent record was turned into a nay or a nonvote. No party inference filled missing positions.

### Coverage and input hashes

The dates are the first and last recorded rolls in each file. Each chamber label links to its roll metadata. The member count links to its vote file. File hashes refer to the observed downloads. The source URLs are mutable.

| Congress and chamber | From | Through | Rolls | Member rows | Roll CSV SHA-256 | Member CSV SHA-256 |
|---|---|---|---:|---:|---|---|
| [106 House](https://voteview.com/static/data/out/rollcalls/H106_rollcalls.csv) | 1999-01-06 | 2000-12-15 | 1,209 | [525,157](https://voteview.com/static/data/out/votes/H106_votes.csv) | `1fcca962b2fd862d5be2048289a04e4b9b35bade29a5fc579060afc104f5f03e` | `c9d7762550a5be738578458e2d5609e84204e7555a70a366d9a19508d4de42e8` |
| [106 Senate](https://voteview.com/static/data/out/rollcalls/S106_rollcalls.csv) | 1999-01-08 | 2000-12-07 | 672 | [67,138](https://voteview.com/static/data/out/votes/S106_votes.csv) | `f646ac2594793bb6b5b89a17d5cfc42b4dff6bb24119b85a5de909d4ae736fdb` | `12aba8fbd37131bd6b78624de8badcf2a56531a9761f735c77890aa01bb97b6a` |
| [107 House](https://voteview.com/static/data/out/rollcalls/H107_rollcalls.csv) | 2001-01-03 | 2002-11-15 | 990 | [429,335](https://voteview.com/static/data/out/votes/H107_votes.csv) | `f829c6bc8c2e13258ad5db51f8527a3404b6d16436d412566b4757cae8d6f22c` | `144ba35f30119a72fcb1a0620ae44e9cc0c06afee0bfed8d7cb2d0a978ae1aea` |
| [107 Senate](https://voteview.com/static/data/out/rollcalls/S107_rollcalls.csv) | 2001-01-23 | 2002-11-19 | 633 | [63,300](https://voteview.com/static/data/out/votes/S107_votes.csv) | `1afab6b819d76cb09b14a467ac548c7e8b36ec3ad9cf93c9f9b775be7db8ac03` | `aded9fda14f22611ac463f997547c8b30148042dcbde19eb0b015bddae92edec` |
| [108 House](https://voteview.com/static/data/out/rollcalls/H108_rollcalls.csv) | 2003-01-07 | 2004-12-07 | 1,218 | [529,061](https://voteview.com/static/data/out/votes/H108_votes.csv) | `7b64665608b7c9492122a4130c75a1adc9d13fe86e9e37c44c8aafc8e0f1aee6` | `177ebf9bf84c6f88d2768e57b16647adbb82a5910d1ee70916c74d4612b83824` |
| [108 Senate](https://voteview.com/static/data/out/rollcalls/S108_rollcalls.csv) | 2003-01-07 | 2004-12-08 | 675 | [67,500](https://voteview.com/static/data/out/votes/S108_votes.csv) | `59fb496e5c6f079b148f71472d36bdadaea6786a42f6f6fed3bc0aeab5da90f2` | `67d5f8556401e7b7d45bb774c81dea0cf5b752cd7557bdee2b717f7a1e0df351` |
| [109 House](https://voteview.com/static/data/out/rollcalls/H109_rollcalls.csv) | 2005-01-04 | 2006-12-09 | 1,210 | [523,551](https://voteview.com/static/data/out/votes/H109_votes.csv) | `6b3f5c8dcc2a557a9252fa6875fb03ecc1975b16b35b59d5614355d7baf8232e` | `497ea9d9d2f280479c179842c123c8042c7765772c54da54f04ceeb76da84ad7` |
| [109 Senate](https://voteview.com/static/data/out/rollcalls/S109_rollcalls.csv) | 2005-01-06 | 2006-12-09 | 645 | [64,500](https://voteview.com/static/data/out/votes/S109_votes.csv) | `60a13a7a331589cc186cfb7bf6b90d5b81d7ea87327691e2bae641d0239d8572` | `b880a0a09fe70edd0de6a5df711530b5ca10d273280de7dec40e99aff115afb5` |
| [110 House](https://voteview.com/static/data/out/rollcalls/H110_rollcalls.csv) | 2007-01-04 | 2008-12-10 | 1,865 | [808,324](https://voteview.com/static/data/out/votes/H110_votes.csv) | `a25d350fd2add1d6b61dc9b8434875a48c137e7ba3bd3068c08dde54ceaf397d` | `b4666d522d62f7bca2aa30c530bb2e64003ac9039336387a227f3304e5d471d9` |
| [110 Senate](https://voteview.com/static/data/out/rollcalls/S110_rollcalls.csv) | 2007-01-08 | 2008-12-11 | 657 | [65,653](https://voteview.com/static/data/out/votes/S110_votes.csv) | `9c0d17ac46cf41c3c57761e4ea58344f987ce0986d2d3f523297ade6173e8756` | `9bc8eaabb9dbf18a7a6ebb803f3d7be16dd73b7570ea560993c5f88c3a2a8cd9` |
| [111 House](https://voteview.com/static/data/out/rollcalls/H111_rollcalls.csv) | 2009-01-06 | 2010-12-22 | 1,647 | [713,738](https://voteview.com/static/data/out/votes/H111_votes.csv) | `bf6712c4bc084d7a97deb539f49d4598806f87493101436d83e9ab79c42047c1` | `4e39d650c33bb093f595baf1216d4d4aeee04afb0bd3d469057ed169f8a6464d` |
| [111 Senate](https://voteview.com/static/data/out/rollcalls/S111_rollcalls.csv) | 2009-01-11 | 2010-12-22 | 696 | [69,328](https://voteview.com/static/data/out/votes/S111_votes.csv) | `18f3fe65fdaf10ec0ad24e470cd431ed2c8955242b7ea4119bfe292006266030` | `963cf921b1281904223421c73b80b94967d93a52e904ca2d905af6fb34cddaf5` |
| [112 House](https://voteview.com/static/data/out/rollcalls/H112_rollcalls.csv) | 2011-01-05 | 2013-01-01 | 1,602 | [691,727](https://voteview.com/static/data/out/votes/H112_votes.csv) | `768b2cf3df1fb9fe53a7bfbea0aecd00ef316730235fdc8fc0c0cac403f1cdc4` | `167744bf1b689f5ebed2108637eb2972716320bcfd5d8f92ec4cdeed0c841b8e` |
| [112 Senate](https://voteview.com/static/data/out/rollcalls/S112_rollcalls.csv) | 2011-01-26 | 2013-01-01 | 486 | [48,594](https://voteview.com/static/data/out/votes/S112_votes.csv) | `01e119926359887ccd0113893c20e98cae3adabec91dd468b9a6c05f3fdcbfc9` | `bbc910d5604f5186e844dea7fc11f37dd2d73db9338ace9d30e35e523e50639e` |
| [113 House](https://voteview.com/static/data/out/rollcalls/H113_rollcalls.csv) | 2013-01-03 | 2014-12-11 | 1,202 | [519,112](https://voteview.com/static/data/out/votes/H113_votes.csv) | `121ae93193e3e58445b4f15a6dedb851993c89e9a3c6de5ac3b1a8ecfd9e74b5` | `07a64bfab32a09aa980eefe1c9d4d78ae861163c8486df0117d9ae2fe8394c22` |
| [113 Senate](https://voteview.com/static/data/out/rollcalls/S113_rollcalls.csv) | 2013-01-24 | 2014-12-16 | 657 | [65,694](https://voteview.com/static/data/out/votes/S113_votes.csv) | `5e63f899b508105f235f045f9344ee0ea267317e0201fe1fd3b31f69163224df` | `2e1a98b09253eb950b0bcc507fff424b0ba6fa4e0cd80421cc07c4f150aeec4f` |
| [114 House](https://voteview.com/static/data/out/rollcalls/H114_rollcalls.csv) | 2015-01-06 | 2016-12-08 | 1,322 | [571,968](https://voteview.com/static/data/out/votes/H114_votes.csv) | `c8456c80d0a73f2553f231700096b434a40133ba587b720393ac1b80ace8d856` | `c2827f27b37c228f993fd5d65979609b4bd5df6973972a6b21cf7529f7f0edad` |
| [114 Senate](https://voteview.com/static/data/out/rollcalls/S114_rollcalls.csv) | 2015-01-08 | 2016-12-10 | 502 | [50,200](https://voteview.com/static/data/out/votes/S114_votes.csv) | `5b915e6c03b95130dea9b654d4ef56fad5ab4b2d586a72859ceaabf4b34e3071` | `a0efcb04967d7daff48d0719f168736042e80033e0d4f96e03f5ad0da29d7c9e` |
| [115 House](https://voteview.com/static/data/out/rollcalls/H115_rollcalls.csv) | 2017-01-03 | 2018-12-21 | 1,207 | [519,693](https://voteview.com/static/data/out/votes/H115_votes.csv) | `9e990a38b28b0313ad9f46aa16e9ff90c06be4a1c54ace85465aee363257a582` | `f859219305bbc84c6129f5470e5f665f87fa272fc9ecdece6dfa85195e5b098e` |
| [115 Senate](https://voteview.com/static/data/out/rollcalls/S115_rollcalls.csv) | 2017-01-04 | 2018-12-21 | 599 | [59,891](https://voteview.com/static/data/out/votes/S115_votes.csv) | `b5f4eff8c24320b598b4c0e5c87ba15fac0def527c8e513cb5d75621315355b1` | `847ff9c7f2bf7ce911844120cfa30d89262b08dc7170a81941c42a7a059f1fc4` |
| [116 House](https://voteview.com/static/data/out/rollcalls/H116_rollcalls.csv) | 2019-01-03 | 2020-12-28 | 952 | [412,029](https://voteview.com/static/data/out/votes/H116_votes.csv) | `d821dc0f135e78a63b62eb2b12f9c232d8c7edf8f8a403f1d2326473761f232a` | `b9aa8b29eaf689b864a3a169bf6c1d1edd7fc239e7b0205ac72b2f28d3c8292a` |
| [116 Senate](https://voteview.com/static/data/out/rollcalls/S116_rollcalls.csv) | 2019-01-08 | 2021-01-01 | 720 | [72,000](https://voteview.com/static/data/out/votes/S116_votes.csv) | `90aa16b3bb3d41aa636ca6abe4abab228f788cd4d1db4ab0e892a59ad50df96e` | `136970cce5e10414bcae8c117ccb028b45d7aef555d4687b4fb6d200cdb9a672` |
| [117 House](https://voteview.com/static/data/out/rollcalls/H117_rollcalls.csv) | 2021-01-03 | 2022-12-23 | 996 | [428,883](https://voteview.com/static/data/out/votes/H117_votes.csv) | `0dc1662aa4a2d6b19f2ff9d83ef58467c2563354d34fd20504e1ef351c339a49` | `df299ab124ed4e44ab12edbd70fe427aef7c3d5a5feeb44186da99516eb43fb3` |
| [117 Senate](https://voteview.com/static/data/out/rollcalls/S117_rollcalls.csv) | 2021-01-06 | 2022-12-22 | 949 | [94,898](https://voteview.com/static/data/out/votes/S117_votes.csv) | `71763f9c9ac485bf7543a3d67394429edcca764d86171dd23498c44c6b36e36c` | `cfc6aaefe0866c3097e04615b55e5c11196a7d4803b5a55a824c27c0adda09f1` |
| [118 House](https://voteview.com/static/data/out/rollcalls/H118_rollcalls.csv) | 2023-01-03 | 2024-12-20 | 1,235 | [537,143](https://voteview.com/static/data/out/votes/H118_votes.csv) | `f9605fc158c0b2f4a643a6e10d4a14d03cd9d6aafabec5abb0ed702eeda3a9c4` | `faebd5c545e18448a235242a6e2968793944cc5e5de076c18f5bb9e3cb1a9a84` |
| [118 Senate](https://voteview.com/static/data/out/rollcalls/S118_rollcalls.csv) | 2023-01-23 | 2024-12-21 | 691 | [69,096](https://voteview.com/static/data/out/votes/S118_votes.csv) | `be6c1d0d32207dd0e62b383c699809263e556a179f9ef362fbfc2437f09f1bc2` | `6b70323b9b53d3c3f65f457ff9ffd16ad5d84f4447d3b72e92ece04741068cf7` |
| [119 House](https://voteview.com/static/data/out/rollcalls/H119_rollcalls.csv) | 2025-01-03 | 2026-12-17 | 740 | [319,909](https://voteview.com/static/data/out/votes/H119_votes.csv) | `1185065e4867b7580269166403cc6bd8b913c41686a0e22aa670cae25b9e35b4` | `22fec4aa676edca8a030a33edc528b60669f3ae574d74c506263b025a4c64e45` |
| [119 Senate](https://voteview.com/static/data/out/rollcalls/S119_rollcalls.csv) | 2025-01-09 | 2026-12-17 | 975 | [97,488](https://voteview.com/static/data/out/votes/S119_votes.csv) | `a9ea5413153b8339acb786e5a6e1fed5591374b2f7dbe62c205609ea836b370e` | `ce1e3e82e0abae3de848bfe62d0645951c81bea22a1a94cf3d3a7c73db30a620` |

## Why some reported counts differ

Ordinary member yea and nay totals exactly matched Voteview's two aggregate fields for 26,167 of 26,952 rolls. The 785 exceptions were all in the House, 464 in Congress 110 and 321 in Congress 111. There were 764 amendment questions, 18 motions for the committee to rise and three rulings of the chair. None was a final passage question. For each discrepancy, the difference in each direction was **exactly equal to the votes from DC and the territories**. The check identified the District of Columbia, American Samoa, Guam, the Northern Mariana Islands, Puerto Rico and the U.S. Virgin Islands using the member file. These representatives accounted for 1,350 additional yeas and 2,005 additional nays across the affected votes. Subtracting those counts for the diagnostic left no discrepancies. The audit retains all of the actual members' choices.

Two purposively selected Clerk records, the first discrepancy in each Congress, confirmed the inclusive counts. [House roll 81 on February 8, 2007](https://clerk.house.gov/evs/2007/roll081) was 242–185, versus Voteview's aggregate 239–184. [House roll 19 on January 15, 2009](https://clerk.house.gov/evs/2009/roll019) was 275–152, versus 273–152. There was no official member-by-member comparison of every other roll. Full arithmetic reconciliation establishes the difference in counting basis for this data, without establishing source completeness or a general rule for how delegates may vote.

## Separate December 18 snapshot

The [House Clerk's index](https://clerk.house.gov/evslegacy/2026/index.asp) ended at December 17 roll 380. The [Senate XML list](https://www.senate.gov/legislative/LIS/roll_call_lists/vote_menu_119_2.xml) showed December 18 rolls 317–328. The initial browser result ended at 327, which is why a live list check mattered. Roll 317 passed H.R. 11270 by 88–9. The remaining 11 were nomination or cloture questions. Only the first 11 roll details were available. The final en bloc cloture roll 328 had a 51–44 result in the list, while the individual XML and HTML endpoints redirected to the Senate's unavailable page. Rechecking the XML twice gave the same response. No member choices were inferred from that tally.

The [separate local supplement](../../../data/stage-votes/supplement/dec18.tsv) contains 593 yeas, 449 nays and 58 nonvotes. Each of the 11 available rolls had exactly 100 distinct LIS identities linked to Bioguide IDs with matching active Senate service and state. Each vote's four cast categories reconcile to the detail XML. Yea and nay counts also agree with the list. The saved TSV was read back to verify all 1,100 roll and member pairs were unique and that none of the 30 casebook IDs matched. The file contains date, chamber, session, clerk roll, Bioguide and LIS IDs, member name, party, state, recorded choice, full official question, title, applicable bill ID and XML link. It does not change the original study snapshot, associations or forecasts.

| Official roll | Question | Yea | Nay | Not voting | Detail SHA-256 |
|---|---|---:|---:|---:|---|
| [317](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00317.xml) | On Passage of the Bill H.R. 11270 | 88 | 9 | 3 | `031efa11c89beab3f70b9c9c3d4d9d029cbeb365ada82ad3a79e2f27dd82be42` |
| [318](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00318.xml) | On the Cloture Motion PN1429-5 | 52 | 46 | 2 | `0d0810ae7666403a79d2ebbcdea1c0579845c69bc5655b5de13bd096eaff98fd` |
| [319](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00319.xml) | On the Nomination PN1429-5 | 49 | 41 | 10 | `8e525a5e237b883cfccb6fc6664f9dfc5c86bf333bb9585e4f3f6f62d5e3f7e0` |
| [320](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00320.xml) | On the Cloture Motion PN1429-7 | 52 | 47 | 1 | `10c85977157ea37a09633348b4a82f04b50ebf8696148e81303a732a9989cdf0` |
| [321](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00321.xml) | On the Nomination PN1429-7 | 49 | 45 | 6 | `7740807411cccae528d8a41f4610d56fe3f88d6f12c817a3f051709071787825` |
| [322](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00322.xml) | On the Cloture Motion PN1429-1 | 51 | 46 | 3 | `f3c11ff0bbd85ede1fc6f49d8b8453fafa0ffdc593f12f36a73ade0b12444772` |
| [323](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00323.xml) | On the Nomination PN1429-1 | 50 | 39 | 11 | `d923769a091fc1f9af8d8fc316d488b8a479e08d71df4dbb769af43634537f66` |
| [324](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00324.xml) | On the Cloture Motion PN1272-6 | 51 | 44 | 5 | `a4d30d16dc3f3218e63fba249d0ed9262cd6fe458bba56fb4391d1640392ddc8` |
| [325](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00325.xml) | On the Nomination PN1272-6 | 49 | 44 | 7 | `d1c6ebb619ba1bbda9c8dfcf004c75db762239fae7fa2b6be4957af75bd35329` |
| [326](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00326.xml) | On the Cloture Motion PN1505-3 | 51 | 44 | 5 | `f6c20f7d72931e06d3a0cd3359f2582658669a50e3523b6b08ee98bc60961047` |
| [327](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00327.xml) | On the Cloture Motion PN1429-8 | 51 | 44 | 5 | `ba27d641dfa19e2007385f96d84704bb30d49ca84df05f1b276fd8969f2b7c90` |
| [328](https://www.senate.gov/legislative/LIS/roll_call_lists/vote_menu_119_2.xml) | En bloc nominations, cloture | 51 | 44 | Unverified | Detail unavailable |

## Reproduction

Use the saved [member source and term records](2026-12-18-stage-members.md) and the ignored vote directory. The first command checks the full historical snapshot and writes the source manifest and count comparison. The second checks the separate December 18 supplement. The source manifests and raw bytes remain local. Use `--download --root <fresh-directory>` on each command for a separate acquisition. New responses may differ, particularly the Senate detail pages. The December 18 code checks the expected dated roll range and rejects a changed index. The same input bytes are needed for exact hash reproduction.

```sh
python3 scripts/stage_votes.py
python3 scripts/stage_votes.py --dec18
```

| Evidence | SHA-256 |
|---|---|
| [scripts/stage_votes.py](../../../scripts/stage_votes.py) | `6501616faf40203dd4ac9c7d1a5515a0e17bf31d97435ac2032821f6e09f416c` |
| [data/stage-votes/manifest.json](../../../data/stage-votes/manifest.json) | `6e2c8acbfa4c94d3f2602642f8c40d99765018791ccce741acbd13fc80c38ddf` |
| [data/stage-votes/count-comparison.json](../../../data/stage-votes/count-comparison.json) | `936fce9394b16f8ca59da89b05c01c3bb0f145c032582f1213813788c7843e48` |
| [data/stage-study/member-sources/HSall_members.csv](../../../data/stage-study/member-sources/HSall_members.csv) | `5feec3d07233bc0bee8f93795bbdddfbc7f9d7875a110d0fd009741953883dd1` |
| [data/stage-study/members.json](../../../data/stage-study/members.json) | `98e46745929f8337897172ea228657bbe02272d456d517c89903ea4ccbab1f7d` |
| [data/stage-study/vote-review-v2.json](../../../data/stage-study/vote-review-v2.json) | `34c4acb25ef3e2d3bf2f20d07791674d665b90e860872f89f557a305c00f8993` |
| [data/stage-votes/supplement/index.asp](../../../data/stage-votes/supplement/index.asp) | `8bd75cd3e3af499e32568355249a4cfff017e9f1483f4a05b95a9f9880a893e6` |
| [data/stage-votes/supplement/vote_menu_119_2.xml](../../../data/stage-votes/supplement/vote_menu_119_2.xml) | `06457ce16e1544692908f833bff87f77017d00bf9f1cd6e10c9bd9b48caad031` |
| [data/stage-votes/supplement/dec18.tsv](../../../data/stage-votes/supplement/dec18.tsv) | `4a51178f405926ba7339c0ccfca2c1b1cd5a803baf6ce6e9cfa85b064b31755a` |
| [data/stage-votes/supplement/dec18.json](../../../data/stage-votes/supplement/dec18.json) | `4704cf2813235ef9f4d5c184d3c54f8b6a4d4f1f0868675f9792d01b7cd21558` |

## Review register

All 785 aggregate discrepancies are included below. Each record identifies the House Congress and session, internal roll number, Clerk record, measure label, compared yea/nay values and the DC and territorial component. The [local comparison](../../../data/stage-votes/count-comparison.json) also contains the question and residual. Clerk links identify source records for inspection. Only the two spot checks above were compared directly to the Clerk.

<details>
<summary>Show all affected House roll calls</summary>

| Congress and session | Date | Voteview roll | Clerk roll | Measure | Member Y/N | Published Y/N | DC and territories Y/N |
|---|---|---:|---:|---|---:|---:|---:|
| 110 / 1 | 2007-02-08 | 80 | [81](https://clerk.house.gov/evs/2007/roll081) | HR547 | 242/185 | 239/184 | 3/1 |
| 110 / 1 | 2007-02-08 | 81 | [82](https://clerk.house.gov/evs/2007/roll082) | HR547 | 424/0 | 420/0 | 4/0 |
| 110 / 1 | 2007-02-08 | 82 | [83](https://clerk.house.gov/evs/2007/roll083) | HR547 | 424/0 | 420/0 | 4/0 |
| 110 / 1 | 2007-02-08 | 83 | [84](https://clerk.house.gov/evs/2007/roll084) | HR547 | 226/201 | 225/198 | 1/3 |
| 110 / 1 | 2007-02-08 | 84 | [85](https://clerk.house.gov/evs/2007/roll085) | HR547 | 419/6 | 415/6 | 4/0 |
| 110 / 1 | 2007-02-08 | 85 | [86](https://clerk.house.gov/evs/2007/roll086) | HR547 | 422/3 | 418/3 | 4/0 |
| 110 / 1 | 2007-02-28 | 105 | [106](https://clerk.house.gov/evs/2007/roll106) | HR556 | 198/228 | 197/224 | 1/4 |
| 110 / 1 | 2007-02-28 | 106 | [107](https://clerk.house.gov/evs/2007/roll107) | HR556 | 197/231 | 196/227 | 1/4 |
| 110 / 1 | 2007-02-28 | 107 | [108](https://clerk.house.gov/evs/2007/roll108) | HR556 | 197/231 | 196/227 | 1/4 |
| 110 / 1 | 2007-03-01 | 113 | [114](https://clerk.house.gov/evs/2007/roll114) | HR800 | 164/264 | 164/259 | 0/5 |
| 110 / 1 | 2007-03-01 | 114 | [115](https://clerk.house.gov/evs/2007/roll115) | HR800 | 173/256 | 172/252 | 1/4 |
| 110 / 1 | 2007-03-01 | 115 | [116](https://clerk.house.gov/evs/2007/roll116) | HR800 | 173/256 | 172/252 | 1/4 |
| 110 / 1 | 2007-03-07 | 122 | [123](https://clerk.house.gov/evs/2007/roll123) | HR569 | 166/260 | 165/258 | 1/2 |
| 110 / 1 | 2007-03-08 | 127 | [128](https://clerk.house.gov/evs/2007/roll128) | HR700 | 176/256 | 175/252 | 1/4 |
| 110 / 1 | 2007-03-09 | 132 | [133](https://clerk.house.gov/evs/2007/roll133) | HR720 | 140/280 | 140/276 | 0/4 |
| 110 / 1 | 2007-03-14 | 148 | [149](https://clerk.house.gov/evs/2007/roll149) | HR985 | 250/178 | 246/177 | 4/1 |
| 110 / 1 | 2007-03-14 | 149 | [150](https://clerk.house.gov/evs/2007/roll150) | HR985 | 159/271 | 158/267 | 1/4 |
| 110 / 1 | 2007-03-20 | 163 | [164](https://clerk.house.gov/evs/2007/roll164) | HR1227 | 162/266 | 161/263 | 1/3 |
| 110 / 1 | 2007-03-20 | 164 | [165](https://clerk.house.gov/evs/2007/roll165) | HR1227 | 198/232 | 197/229 | 1/3 |
| 110 / 1 | 2007-03-20 | 165 | [166](https://clerk.house.gov/evs/2007/roll166) | HR1227 | 246/184 | 243/183 | 3/1 |
| 110 / 1 | 2007-03-21 | 167 | [168](https://clerk.house.gov/evs/2007/roll168) | HR1227 | 185/247 | 185/242 | 0/5 |
| 110 / 1 | 2007-03-21 | 168 | [169](https://clerk.house.gov/evs/2007/roll169) | HR1227 | 98/333 | 98/328 | 0/5 |
| 110 / 1 | 2007-03-27 | 193 | [194](https://clerk.house.gov/evs/2007/roll194) | HR1401 | 224/199 | 220/198 | 4/1 |
| 110 / 1 | 2007-03-27 | 194 | [195](https://clerk.house.gov/evs/2007/roll195) | HR1401 | 237/188 | 233/187 | 4/1 |
| 110 / 1 | 2007-03-27 | 195 | [196](https://clerk.house.gov/evs/2007/roll196) | HR1401 | 130/299 | 130/294 | 0/5 |
| 110 / 1 | 2007-03-27 | 196 | [197](https://clerk.house.gov/evs/2007/roll197) | HR1401 | 98/332 | 98/327 | 0/5 |
| 110 / 1 | 2007-03-28 | 205 | [206](https://clerk.house.gov/evs/2007/roll206) | HR1538 | 434/0 | 429/0 | 5/0 |
| 110 / 1 | 2007-03-29 | 208 | [209](https://clerk.house.gov/evs/2007/roll209) | HCONRES99 | 115/312 | 113/310 | 2/2 |
| 110 / 1 | 2007-03-29 | 209 | [210](https://clerk.house.gov/evs/2007/roll210) | HCONRES99 | 81/340 | 79/338 | 2/2 |
| 110 / 1 | 2007-03-29 | 210 | [211](https://clerk.house.gov/evs/2007/roll211) | HCONRES99 | 160/268 | 159/265 | 1/3 |
| 110 / 1 | 2007-04-18 | 221 | [222](https://clerk.house.gov/evs/2007/roll222) | HR1361 | 178/246 | 177/243 | 1/3 |
| 110 / 1 | 2007-04-18 | 222 | [223](https://clerk.house.gov/evs/2007/roll223) | HR1361 | 174/252 | 173/249 | 1/3 |
| 110 / 1 | 2007-04-20 | 235 | [236](https://clerk.house.gov/evs/2007/roll236) | HR1257 | 177/222 | 177/221 | 0/1 |
| 110 / 1 | 2007-04-20 | 236 | [237](https://clerk.house.gov/evs/2007/roll237) | HR1257 | 155/244 | 155/242 | 0/2 |
| 110 / 1 | 2007-04-20 | 237 | [238](https://clerk.house.gov/evs/2007/roll238) | HR1257 | 161/241 | 161/239 | 0/2 |
| 110 / 1 | 2007-04-20 | 238 | [239](https://clerk.house.gov/evs/2007/roll239) | HR1257 | 164/236 | 164/235 | 0/1 |
| 110 / 1 | 2007-04-20 | 239 | [240](https://clerk.house.gov/evs/2007/roll240) | HR1257 | 148/257 | 148/256 | 0/1 |
| 110 / 1 | 2007-04-20 | 240 | [241](https://clerk.house.gov/evs/2007/roll241) | HR1257 | 160/240 | 160/239 | 0/1 |
| 110 / 1 | 2007-04-20 | 241 | [242](https://clerk.house.gov/evs/2007/roll242) | HR1257 | 162/242 | 162/241 | 0/1 |
| 110 / 1 | 2007-04-24 | 254 | [255](https://clerk.house.gov/evs/2007/roll255) | HR363 | 254/165 | 251/164 | 3/1 |
| 110 / 1 | 2007-04-26 | 266 | [267](https://clerk.house.gov/evs/2007/roll267) | HR249 | 186/238 | 185/234 | 1/4 |
| 110 / 1 | 2007-05-02 | 276 | [277](https://clerk.house.gov/evs/2007/roll277) | HR1429 | 165/254 | 164/251 | 1/3 |
| 110 / 1 | 2007-05-02 | 277 | [278](https://clerk.house.gov/evs/2007/roll278) | HR1429 | 312/107 | 308/107 | 4/0 |
| 110 / 1 | 2007-05-02 | 278 | [279](https://clerk.house.gov/evs/2007/roll279) | HR1429 | 372/50 | 368/50 | 4/0 |
| 110 / 1 | 2007-05-02 | 279 | [280](https://clerk.house.gov/evs/2007/roll280) | HR1429 | 137/286 | 136/283 | 1/3 |
| 110 / 1 | 2007-05-02 | 280 | [281](https://clerk.house.gov/evs/2007/roll281) | HR1429 | 161/262 | 160/258 | 1/4 |
| 110 / 1 | 2007-05-02 | 281 | [282](https://clerk.house.gov/evs/2007/roll282) | HR1429 | 253/171 | 249/170 | 4/1 |
| 110 / 1 | 2007-05-02 | 282 | [283](https://clerk.house.gov/evs/2007/roll283) | HR1429 | 229/195 | 225/194 | 4/1 |
| 110 / 1 | 2007-05-02 | 286 | [287](https://clerk.house.gov/evs/2007/roll287) | HR1867 | 166/250 | 166/248 | 0/2 |
| 110 / 1 | 2007-05-02 | 287 | [288](https://clerk.house.gov/evs/2007/roll288) | HR1867 | 252/165 | 250/165 | 2/0 |
| 110 / 1 | 2007-05-02 | 288 | [289](https://clerk.house.gov/evs/2007/roll289) | HR1867 | 195/222 | 195/220 | 0/2 |
| 110 / 1 | 2007-05-02 | 289 | [290](https://clerk.house.gov/evs/2007/roll290) | HR1867 | 115/301 | 115/299 | 0/2 |
| 110 / 1 | 2007-05-02 | 290 | [291](https://clerk.house.gov/evs/2007/roll291) | HR1867 | 126/292 | 126/290 | 0/2 |
| 110 / 1 | 2007-05-02 | 291 | [292](https://clerk.house.gov/evs/2007/roll292) | HR1867 | 128/290 | 128/288 | 0/2 |
| 110 / 1 | 2007-05-02 | 292 | [293](https://clerk.house.gov/evs/2007/roll293) | HR1867 | 232/186 | 230/186 | 2/0 |
| 110 / 1 | 2007-05-02 | 293 | [294](https://clerk.house.gov/evs/2007/roll294) | HR1867 | 183/235 | 183/233 | 0/2 |
| 110 / 1 | 2007-05-09 | 313 | [314](https://clerk.house.gov/evs/2007/roll314) | HR1684 | 216/209 | 213/208 | 3/1 |
| 110 / 1 | 2007-05-09 | 314 | [315](https://clerk.house.gov/evs/2007/roll315) | HR1684 | 36/390 | 36/385 | 0/5 |
| 110 / 1 | 2007-05-10 | 318 | [319](https://clerk.house.gov/evs/2007/roll319) | HR1873 | 423/0 | 418/0 | 5/0 |
| 110 / 1 | 2007-05-10 | 319 | [320](https://clerk.house.gov/evs/2007/roll320) | HR1873 | 398/29 | 393/29 | 5/0 |
| 110 / 1 | 2007-05-10 | 320 | [321](https://clerk.house.gov/evs/2007/roll321) | HR1873 | 371/55 | 366/55 | 5/0 |
| 110 / 1 | 2007-05-11 | 336 | [337](https://clerk.house.gov/evs/2007/roll337) | HR2082 | 185/230 | 185/229 | 0/1 |
| 110 / 1 | 2007-05-11 | 337 | [338](https://clerk.house.gov/evs/2007/roll338) | HR2082 | 297/122 | 296/122 | 1/0 |
| 110 / 1 | 2007-05-11 | 338 | [339](https://clerk.house.gov/evs/2007/roll339) | HR2082 | 245/178 | 244/178 | 1/0 |
| 110 / 1 | 2007-05-16 | 353 | [355](https://clerk.house.gov/evs/2007/roll355) | HR1585 | 177/219 | 176/218 | 1/1 |
| 110 / 1 | 2007-05-16 | 354 | [357](https://clerk.house.gov/evs/2007/roll357) | HR1585 | 184/222 | 183/222 | 1/0 |
| 110 / 1 | 2007-05-16 | 355 | [359](https://clerk.house.gov/evs/2007/roll359) | HR1585 | 186/213 | 185/212 | 1/1 |
| 110 / 1 | 2007-05-16 | 356 | [361](https://clerk.house.gov/evs/2007/roll361) | HR1585 | 178/217 | 177/217 | 1/0 |
| 110 / 1 | 2007-05-16 | 357 | [363](https://clerk.house.gov/evs/2007/roll363) | HR1585 | 188/221 | 187/221 | 1/0 |
| 110 / 1 | 2007-05-16 | 358 | [364](https://clerk.house.gov/evs/2007/roll364) | HR1585 | 202/216 | 200/215 | 2/1 |
| 110 / 1 | 2007-05-16 | 359 | [365](https://clerk.house.gov/evs/2007/roll365) | HR1585 | 136/288 | 134/286 | 2/2 |
| 110 / 1 | 2007-05-16 | 360 | [366](https://clerk.house.gov/evs/2007/roll366) | HR1585 | 119/303 | 117/301 | 2/2 |
| 110 / 1 | 2007-05-17 | 361 | [367](https://clerk.house.gov/evs/2007/roll367) | HR1585 | 127/299 | 125/297 | 2/2 |
| 110 / 1 | 2007-05-17 | 362 | [368](https://clerk.house.gov/evs/2007/roll368) | HR1585 | 199/226 | 198/223 | 1/3 |
| 110 / 1 | 2007-05-17 | 363 | [369](https://clerk.house.gov/evs/2007/roll369) | HR1585 | 201/219 | 200/216 | 1/3 |
| 110 / 1 | 2007-05-17 | 364 | [370](https://clerk.house.gov/evs/2007/roll370) | HR1585 | 220/208 | 217/207 | 3/1 |
| 110 / 1 | 2007-05-17 | 365 | [371](https://clerk.house.gov/evs/2007/roll371) | HR1585 | 199/229 | 196/228 | 3/1 |
| 110 / 1 | 2007-05-17 | 372 | [378](https://clerk.house.gov/evs/2007/roll378) | HR1427 | 148/269 | 148/267 | 0/2 |
| 110 / 1 | 2007-05-17 | 373 | [379](https://clerk.house.gov/evs/2007/roll379) | HR1427 | 164/253 | 164/251 | 0/2 |
| 110 / 1 | 2007-05-17 | 374 | [380](https://clerk.house.gov/evs/2007/roll380) | HR1427 | 176/240 | 176/238 | 0/2 |
| 110 / 1 | 2007-05-17 | 375 | [381](https://clerk.house.gov/evs/2007/roll381) | HR1427 | 154/263 | 154/261 | 0/2 |
| 110 / 1 | 2007-05-17 | 376 | [382](https://clerk.house.gov/evs/2007/roll382) | HR1427 | 173/245 | 173/243 | 0/2 |
| 110 / 1 | 2007-05-17 | 377 | [383](https://clerk.house.gov/evs/2007/roll383) | HR1427 | 92/322 | 92/320 | 0/2 |
| 110 / 1 | 2007-05-22 | 380 | [386](https://clerk.house.gov/evs/2007/roll386) | HR1427 | 174/246 | 173/244 | 1/2 |
| 110 / 1 | 2007-05-22 | 381 | [387](https://clerk.house.gov/evs/2007/roll387) | HR1427 | 235/188 | 235/185 | 0/3 |
| 110 / 1 | 2007-05-22 | 382 | [388](https://clerk.house.gov/evs/2007/roll388) | HR1427 | 183/240 | 182/238 | 1/2 |
| 110 / 1 | 2007-05-22 | 383 | [389](https://clerk.house.gov/evs/2007/roll389) | HR1427 | 163/260 | 162/258 | 1/2 |
| 110 / 1 | 2007-05-22 | 384 | [390](https://clerk.house.gov/evs/2007/roll390) | HR1427 | 180/243 | 179/241 | 1/2 |
| 110 / 1 | 2007-05-22 | 385 | [391](https://clerk.house.gov/evs/2007/roll391) | HR1427 | 217/205 | 217/202 | 0/3 |
| 110 / 1 | 2007-05-22 | 386 | [392](https://clerk.house.gov/evs/2007/roll392) | HR1427 | 155/263 | 155/260 | 0/3 |
| 110 / 1 | 2007-05-22 | 387 | [393](https://clerk.house.gov/evs/2007/roll393) | HR1427 | 164/256 | 164/253 | 0/3 |
| 110 / 1 | 2007-05-23 | 400 | [406](https://clerk.house.gov/evs/2007/roll406) | HR1100 | 185/243 | 184/240 | 1/3 |
| 110 / 1 | 2007-05-23 | 401 | [407](https://clerk.house.gov/evs/2007/roll407) | HR1100 | 183/243 | 182/240 | 1/3 |
| 110 / 1 | 2007-05-24 | 415 | [421](https://clerk.house.gov/evs/2007/roll421) | HR2316 | 152/271 | 149/270 | 3/1 |
| 110 / 1 | 2007-06-06 | 429 | [435](https://clerk.house.gov/evs/2007/roll435) | HR2446 | 419/1 | 416/1 | 3/0 |
| 110 / 1 | 2007-06-06 | 430 | [436](https://clerk.house.gov/evs/2007/roll436) | HR2446 | 159/260 | 157/259 | 2/1 |
| 110 / 1 | 2007-06-12 | 447 | [453](https://clerk.house.gov/evs/2007/roll453) | HR2638 | 244/174 | 243/172 | 1/2 |
| 110 / 1 | 2007-06-12 | 448 | [454](https://clerk.house.gov/evs/2007/roll454) | HR2638 | 201/221 | 200/218 | 1/3 |
| 110 / 1 | 2007-06-12 | 449 | [455](https://clerk.house.gov/evs/2007/roll455) | HR2638 | 218/205 | 217/202 | 1/3 |
| 110 / 1 | 2007-06-12 | 450 | [456](https://clerk.house.gov/evs/2007/roll456) | HR2638 | 379/45 | 377/44 | 2/1 |
| 110 / 1 | 2007-06-12 | 451 | [457](https://clerk.house.gov/evs/2007/roll457) | HR2638 | 381/41 | 378/41 | 3/0 |
| 110 / 1 | 2007-06-12 | 452 | [458](https://clerk.house.gov/evs/2007/roll458) | HR2638 | 190/221 | 190/220 | 0/1 |
| 110 / 1 | 2007-06-12 | 454 | [460](https://clerk.house.gov/evs/2007/roll460) | HR2638 | 187/220 | 187/219 | 0/1 |
| 110 / 1 | 2007-06-12 | 455 | [461](https://clerk.house.gov/evs/2007/roll461) | HR2638 | 188/216 | 188/215 | 0/1 |
| 110 / 1 | 2007-06-13 | 456 | [462](https://clerk.house.gov/evs/2007/roll462) | HR2638 | 188/216 | 188/215 | 0/1 |
| 110 / 1 | 2007-06-13 | 457 | [463](https://clerk.house.gov/evs/2007/roll463) | HR2638 | 187/213 | 187/212 | 0/1 |
| 110 / 1 | 2007-06-13 | 458 | [464](https://clerk.house.gov/evs/2007/roll464) | HR2638 | 189/214 | 189/213 | 0/1 |
| 110 / 1 | 2007-06-13 | 459 | [465](https://clerk.house.gov/evs/2007/roll465) | HR2638 | 312/82 | 311/82 | 1/0 |
| 110 / 1 | 2007-06-15 | 460 | [466](https://clerk.house.gov/evs/2007/roll466) | HR2638 | 108/300 | 108/296 | 0/4 |
| 110 / 1 | 2007-06-15 | 461 | [467](https://clerk.house.gov/evs/2007/roll467) | HR2638 | 216/198 | 215/195 | 1/3 |
| 110 / 1 | 2007-06-15 | 462 | [468](https://clerk.house.gov/evs/2007/roll468) | HR2638 | 248/168 | 247/165 | 1/3 |
| 110 / 1 | 2007-06-15 | 463 | [469](https://clerk.house.gov/evs/2007/roll469) | HR2638 | 286/127 | 285/124 | 1/3 |
| 110 / 1 | 2007-06-15 | 464 | [470](https://clerk.house.gov/evs/2007/roll470) | HR2638 | 282/137 | 280/135 | 2/2 |
| 110 / 1 | 2007-06-15 | 465 | [471](https://clerk.house.gov/evs/2007/roll471) | HR2638 | 241/179 | 241/175 | 0/4 |
| 110 / 1 | 2007-06-15 | 466 | [472](https://clerk.house.gov/evs/2007/roll472) | HR2638 | 251/171 | 249/169 | 2/2 |
| 110 / 1 | 2007-06-15 | 467 | [473](https://clerk.house.gov/evs/2007/roll473) | HR2638 | 239/183 | 237/182 | 2/1 |
| 110 / 1 | 2007-06-15 | 468 | [474](https://clerk.house.gov/evs/2007/roll474) | HR2638 | 207/214 | 206/211 | 1/3 |
| 110 / 1 | 2007-06-15 | 469 | [475](https://clerk.house.gov/evs/2007/roll475) | HR2638 | 96/327 | 96/323 | 0/4 |
| 110 / 1 | 2007-06-15 | 470 | [476](https://clerk.house.gov/evs/2007/roll476) | HR2638 | 190/233 | 190/229 | 0/4 |
| 110 / 1 | 2007-06-15 | 471 | [477](https://clerk.house.gov/evs/2007/roll477) | HR2638 | 192/232 | 192/228 | 0/4 |
| 110 / 1 | 2007-06-15 | 472 | [478](https://clerk.house.gov/evs/2007/roll478) | HR2638 | 228/195 | 228/191 | 0/4 |
| 110 / 1 | 2007-06-15 | 473 | [479](https://clerk.house.gov/evs/2007/roll479) | HR2638 | 155/268 | 155/264 | 0/4 |
| 110 / 1 | 2007-06-15 | 474 | [480](https://clerk.house.gov/evs/2007/roll480) | HR2638 | 184/238 | 183/235 | 1/3 |
| 110 / 1 | 2007-06-15 | 475 | [481](https://clerk.house.gov/evs/2007/roll481) | HR2638 | 168/255 | 167/252 | 1/3 |
| 110 / 1 | 2007-06-15 | 476 | [482](https://clerk.house.gov/evs/2007/roll482) | HR2638 | 89/331 | 87/329 | 2/2 |
| 110 / 1 | 2007-06-15 | 477 | [483](https://clerk.house.gov/evs/2007/roll483) | HR2638 | 379/45 | 375/45 | 4/0 |
| 110 / 1 | 2007-06-15 | 478 | [484](https://clerk.house.gov/evs/2007/roll484) | HR2638 | 76/347 | 76/343 | 0/4 |
| 110 / 1 | 2007-06-15 | 479 | [485](https://clerk.house.gov/evs/2007/roll485) | HR2638 | 234/189 | 233/186 | 1/3 |
| 110 / 1 | 2007-06-15 | 480 | [486](https://clerk.house.gov/evs/2007/roll486) | HR2638 | 149/272 | 149/268 | 0/4 |
| 110 / 1 | 2007-06-15 | 481 | [487](https://clerk.house.gov/evs/2007/roll487) | HR2638 | 123/298 | 123/294 | 0/4 |
| 110 / 1 | 2007-06-15 | 482 | [488](https://clerk.house.gov/evs/2007/roll488) | HR2638 | 145/277 | 145/273 | 0/4 |
| 110 / 1 | 2007-06-15 | 483 | [489](https://clerk.house.gov/evs/2007/roll489) | HR2638 | 178/243 | 177/240 | 1/3 |
| 110 / 1 | 2007-06-15 | 486 | [492](https://clerk.house.gov/evs/2007/roll492) | HR2642 | 110/304 | 108/302 | 2/2 |
| 110 / 1 | 2007-06-15 | 487 | [493](https://clerk.house.gov/evs/2007/roll493) | HR2642 | 68/347 | 68/343 | 0/4 |
| 110 / 1 | 2007-06-15 | 488 | [494](https://clerk.house.gov/evs/2007/roll494) | HR2642 | 154/260 | 153/257 | 1/3 |
| 110 / 1 | 2007-06-15 | 489 | [495](https://clerk.house.gov/evs/2007/roll495) | HR2642 | 264/152 | 262/150 | 2/2 |
| 110 / 1 | 2007-06-15 | 490 | [496](https://clerk.house.gov/evs/2007/roll496) | HR2642 | 206/211 | 205/208 | 1/3 |
| 110 / 1 | 2007-06-15 | 491 | [497](https://clerk.house.gov/evs/2007/roll497) | HR2642 | 383/34 | 379/34 | 4/0 |
| 110 / 1 | 2007-06-19 | 496 | [502](https://clerk.house.gov/evs/2007/roll502) | HR2641 | 84/341 | 84/337 | 0/4 |
| 110 / 1 | 2007-06-19 | 497 | [503](https://clerk.house.gov/evs/2007/roll503) | HR2641 | 76/351 | 76/347 | 0/4 |
| 110 / 1 | 2007-06-19 | 498 | [504](https://clerk.house.gov/evs/2007/roll504) | HR2641 | 111/315 | 110/312 | 1/3 |
| 110 / 1 | 2007-06-19 | 499 | [505](https://clerk.house.gov/evs/2007/roll505) | HR2641 | 77/350 | 77/346 | 0/4 |
| 110 / 1 | 2007-06-19 | 500 | [506](https://clerk.house.gov/evs/2007/roll506) | HR2641 | 164/259 | 163/256 | 1/3 |
| 110 / 1 | 2007-06-19 | 501 | [507](https://clerk.house.gov/evs/2007/roll507) | HR2641 | 121/305 | 120/302 | 1/3 |
| 110 / 1 | 2007-06-19 | 502 | [508](https://clerk.house.gov/evs/2007/roll508) | HR2641 | 151/274 | 150/271 | 1/3 |
| 110 / 1 | 2007-06-19 | 503 | [509](https://clerk.house.gov/evs/2007/roll509) | HR2641 | 107/320 | 106/317 | 1/3 |
| 110 / 1 | 2007-06-19 | 504 | [510](https://clerk.house.gov/evs/2007/roll510) | HR2641 | 158/269 | 157/266 | 1/3 |
| 110 / 1 | 2007-06-19 | 505 | [511](https://clerk.house.gov/evs/2007/roll511) | HR2641 | 123/303 | 122/300 | 1/3 |
| 110 / 1 | 2007-06-20 | 510 | [516](https://clerk.house.gov/evs/2007/roll516) | HR2641 | 80/351 | 79/347 | 1/4 |
| 110 / 1 | 2007-06-20 | 511 | [517](https://clerk.house.gov/evs/2007/roll517) | HR2641 | 134/293 | 133/289 | 1/4 |
| 110 / 1 | 2007-06-20 | 512 | [518](https://clerk.house.gov/evs/2007/roll518) | HR2641 | 121/312 | 120/308 | 1/4 |
| 110 / 1 | 2007-06-20 | 513 | [519](https://clerk.house.gov/evs/2007/roll519) | HR2641 | 133/298 | 132/294 | 1/4 |
| 110 / 1 | 2007-06-20 | 514 | [520](https://clerk.house.gov/evs/2007/roll520) | HR2641 | 166/267 | 165/263 | 1/4 |
| 110 / 1 | 2007-06-20 | 515 | [521](https://clerk.house.gov/evs/2007/roll521) | HR2641 | 146/285 | 144/282 | 2/3 |
| 110 / 1 | 2007-06-20 | 516 | [522](https://clerk.house.gov/evs/2007/roll522) | HR2641 | 129/301 | 128/297 | 1/4 |
| 110 / 1 | 2007-06-20 | 517 | [523](https://clerk.house.gov/evs/2007/roll523) | HR2641 | 157/274 | 156/270 | 1/4 |
| 110 / 1 | 2007-06-20 | 518 | [524](https://clerk.house.gov/evs/2007/roll524) | HR2641 | 158/275 | 157/271 | 1/4 |
| 110 / 1 | 2007-06-20 | 519 | [525](https://clerk.house.gov/evs/2007/roll525) | HR2641 | 138/295 | 137/291 | 1/4 |
| 110 / 1 | 2007-06-20 | 520 | [526](https://clerk.house.gov/evs/2007/roll526) | HR2641 | 174/257 | 172/254 | 2/3 |
| 110 / 1 | 2007-06-21 | 521 | [527](https://clerk.house.gov/evs/2007/roll527) | HR2764 | 254/170 | 252/168 | 2/2 |
| 110 / 1 | 2007-06-21 | 522 | [528](https://clerk.house.gov/evs/2007/roll528) | HR2764 | 205/219 | 205/215 | 0/4 |
| 110 / 1 | 2007-06-21 | 523 | [529](https://clerk.house.gov/evs/2007/roll529) | HR2764 | 355/69 | 351/69 | 4/0 |
| 110 / 1 | 2007-06-21 | 524 | [530](https://clerk.house.gov/evs/2007/roll530) | HR2764 | 192/232 | 192/228 | 0/4 |
| 110 / 1 | 2007-06-21 | 525 | [531](https://clerk.house.gov/evs/2007/roll531) | HR2764 | 137/287 | 137/283 | 0/4 |
| 110 / 1 | 2007-06-21 | 526 | [532](https://clerk.house.gov/evs/2007/roll532) | HR2764 | 200/226 | 200/222 | 0/4 |
| 110 / 1 | 2007-06-21 | 527 | [533](https://clerk.house.gov/evs/2007/roll533) | HR2764 | 223/201 | 220/200 | 3/1 |
| 110 / 1 | 2007-06-21 | 528 | [534](https://clerk.house.gov/evs/2007/roll534) | HR2764 | 205/218 | 204/215 | 1/3 |
| 110 / 1 | 2007-06-21 | 529 | [535](https://clerk.house.gov/evs/2007/roll535) | HR2764 | 74/343 | 74/340 | 0/3 |
| 110 / 1 | 2007-06-21 | 530 | [536](https://clerk.house.gov/evs/2007/roll536) | HR2764 | 203/214 | 201/214 | 2/0 |
| 110 / 1 | 2007-06-21 | 531 | [537](https://clerk.house.gov/evs/2007/roll537) | HR2764 | 152/268 | 152/265 | 0/3 |
| 110 / 1 | 2007-06-22 | 532 | [538](https://clerk.house.gov/evs/2007/roll538) | HR2764 | 168/252 | 168/249 | 0/3 |
| 110 / 1 | 2007-06-22 | 533 | [539](https://clerk.house.gov/evs/2007/roll539) | HR2764 | 179/241 | 179/238 | 0/3 |
| 110 / 1 | 2007-06-22 | 534 | [540](https://clerk.house.gov/evs/2007/roll540) | HR2764 | 390/30 | 388/29 | 2/1 |
| 110 / 1 | 2007-06-22 | 535 | [541](https://clerk.house.gov/evs/2007/roll541) | HR2764 | 84/337 | 84/334 | 0/3 |
| 110 / 1 | 2007-06-22 | 539 | [545](https://clerk.house.gov/evs/2007/roll545) | HR2771 | 218/191 | 218/188 | 0/3 |
| 110 / 1 | 2007-06-22 | 540 | [546](https://clerk.house.gov/evs/2007/roll546) | HR2771 | 177/231 | 177/228 | 0/3 |
| 110 / 1 | 2007-06-26 | 545 | [551](https://clerk.house.gov/evs/2007/roll551) | HR2643 | 156/274 | 156/269 | 0/5 |
| 110 / 1 | 2007-06-26 | 546 | [552](https://clerk.house.gov/evs/2007/roll552) | HR2643 | 196/233 | 194/230 | 2/3 |
| 110 / 1 | 2007-06-26 | 547 | [553](https://clerk.house.gov/evs/2007/roll553) | HR2643 | 167/264 | 166/260 | 1/4 |
| 110 / 1 | 2007-06-26 | 548 | [554](https://clerk.house.gov/evs/2007/roll554) | HR2643 | 156/270 | 156/266 | 0/4 |
| 110 / 1 | 2007-06-26 | 549 | [555](https://clerk.house.gov/evs/2007/roll555) | HR2643 | 153/274 | 153/269 | 0/5 |
| 110 / 1 | 2007-06-26 | 550 | [556](https://clerk.house.gov/evs/2007/roll556) | HR2643 | 252/178 | 248/177 | 4/1 |
| 110 / 1 | 2007-06-26 | 551 | [557](https://clerk.house.gov/evs/2007/roll557) | HR2643 | 194/236 | 193/232 | 1/4 |
| 110 / 1 | 2007-06-26 | 552 | [558](https://clerk.house.gov/evs/2007/roll558) | HR2643 | 172/258 | 171/254 | 1/4 |
| 110 / 1 | 2007-06-26 | 553 | [559](https://clerk.house.gov/evs/2007/roll559) | HR2643 | 98/331 | 98/327 | 0/4 |
| 110 / 1 | 2007-06-26 | 554 | [560](https://clerk.house.gov/evs/2007/roll560) | HR2643 | 97/328 | 97/325 | 0/3 |
| 110 / 1 | 2007-06-26 | 555 | [561](https://clerk.house.gov/evs/2007/roll561) | HR2643 | 114/316 | 114/311 | 0/5 |
| 110 / 1 | 2007-06-26 | 556 | [562](https://clerk.house.gov/evs/2007/roll562) | HR2643 | 98/333 | 98/328 | 0/5 |
| 110 / 1 | 2007-06-26 | 557 | [563](https://clerk.house.gov/evs/2007/roll563) | HR2643 | 283/145 | 279/144 | 4/1 |
| 110 / 1 | 2007-06-27 | 558 | [564](https://clerk.house.gov/evs/2007/roll564) | HR2643 | 137/285 | 136/281 | 1/4 |
| 110 / 1 | 2007-06-27 | 559 | [565](https://clerk.house.gov/evs/2007/roll565) | HR2643 | 104/323 | 104/318 | 0/5 |
| 110 / 1 | 2007-06-27 | 560 | [566](https://clerk.house.gov/evs/2007/roll566) | HR2643 | 97/330 | 97/325 | 0/5 |
| 110 / 1 | 2007-06-27 | 561 | [567](https://clerk.house.gov/evs/2007/roll567) | HR2643 | 104/328 | 104/323 | 0/5 |
| 110 / 1 | 2007-06-27 | 562 | [568](https://clerk.house.gov/evs/2007/roll568) | HR2643 | 66/364 | 66/359 | 0/5 |
| 110 / 1 | 2007-06-27 | 563 | [569](https://clerk.house.gov/evs/2007/roll569) | HR2643 | 86/343 | 86/338 | 0/5 |
| 110 / 1 | 2007-06-27 | 564 | [570](https://clerk.house.gov/evs/2007/roll570) | HR2643 | 150/281 | 149/277 | 1/4 |
| 110 / 1 | 2007-06-27 | 565 | [571](https://clerk.house.gov/evs/2007/roll571) | HR2643 | 178/254 | 177/250 | 1/4 |
| 110 / 1 | 2007-06-27 | 566 | [572](https://clerk.house.gov/evs/2007/roll572) | HR2643 | 193/238 | 192/234 | 1/4 |
| 110 / 1 | 2007-06-27 | 567 | [573](https://clerk.house.gov/evs/2007/roll573) | HR2643 | 188/242 | 186/240 | 2/2 |
| 110 / 1 | 2007-06-27 | 568 | [574](https://clerk.house.gov/evs/2007/roll574) | HR2643 | 219/215 | 215/214 | 4/1 |
| 110 / 1 | 2007-06-27 | 569 | [575](https://clerk.house.gov/evs/2007/roll575) | HR2643 | 97/335 | 97/330 | 0/5 |
| 110 / 1 | 2007-06-27 | 570 | [576](https://clerk.house.gov/evs/2007/roll576) | HR2643 | 204/223 | 203/219 | 1/4 |
| 110 / 1 | 2007-06-28 | 578 | [584](https://clerk.house.gov/evs/2007/roll584) | HR2829 | 281/144 | 277/144 | 4/0 |
| 110 / 1 | 2007-06-28 | 579 | [585](https://clerk.house.gov/evs/2007/roll585) | HR2829 | 95/320 | 92/319 | 3/1 |
| 110 / 1 | 2007-06-28 | 580 | [586](https://clerk.house.gov/evs/2007/roll586) | HR2829 | 158/268 | 158/264 | 0/4 |
| 110 / 1 | 2007-06-28 | 581 | [587](https://clerk.house.gov/evs/2007/roll587) | HR2829 | 146/279 | 146/276 | 0/3 |
| 110 / 1 | 2007-06-28 | 582 | [588](https://clerk.house.gov/evs/2007/roll588) | HR2829 | 267/154 | 267/151 | 0/3 |
| 110 / 1 | 2007-06-28 | 583 | [589](https://clerk.house.gov/evs/2007/roll589) | HR2829 | 208/216 | 208/212 | 0/4 |
| 110 / 1 | 2007-06-28 | 584 | [590](https://clerk.house.gov/evs/2007/roll590) | HR2829 | 87/335 | 87/331 | 0/4 |
| 110 / 1 | 2007-06-28 | 585 | [591](https://clerk.house.gov/evs/2007/roll591) | HR2829 | 60/361 | 60/358 | 0/3 |
| 110 / 1 | 2007-06-28 | 586 | [592](https://clerk.house.gov/evs/2007/roll592) | HR2829 | 102/317 | 102/313 | 0/4 |
| 110 / 1 | 2007-06-28 | 587 | [593](https://clerk.house.gov/evs/2007/roll593) | HR2829 | 249/174 | 249/171 | 0/3 |
| 110 / 1 | 2007-06-28 | 588 | [594](https://clerk.house.gov/evs/2007/roll594) | HR2829 | 101/325 | 101/321 | 0/4 |
| 110 / 1 | 2007-06-28 | 589 | [595](https://clerk.house.gov/evs/2007/roll595) | HR2829 | 107/318 | 107/314 | 0/4 |
| 110 / 1 | 2007-06-28 | 590 | [596](https://clerk.house.gov/evs/2007/roll596) | HR2829 | 209/217 | 205/217 | 4/0 |
| 110 / 1 | 2007-06-28 | 591 | [597](https://clerk.house.gov/evs/2007/roll597) | HR2829 | 48/372 | 48/368 | 0/4 |
| 110 / 1 | 2007-06-28 | 592 | [598](https://clerk.house.gov/evs/2007/roll598) | HR2829 | 295/127 | 294/125 | 1/2 |
| 110 / 1 | 2007-06-28 | 593 | [599](https://clerk.house.gov/evs/2007/roll599) | HR2829 | 309/115 | 305/115 | 4/0 |
| 110 / 1 | 2007-06-28 | 594 | [600](https://clerk.house.gov/evs/2007/roll600) | HR2829 | 149/276 | 149/272 | 0/4 |
| 110 / 1 | 2007-06-28 | 595 | [601](https://clerk.house.gov/evs/2007/roll601) | HR2829 | 191/233 | 191/229 | 0/4 |
| 110 / 1 | 2007-06-28 | 596 | [602](https://clerk.house.gov/evs/2007/roll602) | HR2829 | 205/220 | 205/216 | 0/4 |
| 110 / 1 | 2007-06-28 | 597 | [603](https://clerk.house.gov/evs/2007/roll603) | HR2829 | 224/200 | 221/199 | 3/1 |
| 110 / 1 | 2007-06-28 | 598 | [604](https://clerk.house.gov/evs/2007/roll604) | HR2829 | 165/257 | 165/253 | 0/4 |
| 110 / 1 | 2007-07-12 | 619 | [625](https://clerk.house.gov/evs/2007/roll625) | HR1851 | 151/267 | 151/263 | 0/4 |
| 110 / 1 | 2007-07-12 | 620 | [626](https://clerk.house.gov/evs/2007/roll626) | HR1851 | 144/277 | 144/273 | 0/4 |
| 110 / 1 | 2007-07-12 | 621 | [627](https://clerk.house.gov/evs/2007/roll627) | HR1851 | 197/222 | 196/219 | 1/3 |
| 110 / 1 | 2007-07-17 | 630 | [636](https://clerk.house.gov/evs/2007/roll636) | HR2641 | 98/326 | 98/323 | 0/3 |
| 110 / 1 | 2007-07-17 | 631 | [637](https://clerk.house.gov/evs/2007/roll637) | HR2641 | 70/357 | 70/354 | 0/3 |
| 110 / 1 | 2007-07-17 | 632 | [638](https://clerk.house.gov/evs/2007/roll638) | HR2641 | 79/337 | 79/335 | 0/2 |
| 110 / 1 | 2007-07-17 | 633 | [639](https://clerk.house.gov/evs/2007/roll639) | HR2641 | 81/348 | 81/345 | 0/3 |
| 110 / 1 | 2007-07-17 | 634 | [640](https://clerk.house.gov/evs/2007/roll640) | HR2641 | 39/388 | 39/385 | 0/3 |
| 110 / 1 | 2007-07-17 | 636 | [642](https://clerk.house.gov/evs/2007/roll642) | HR3043 | 186/237 | 185/234 | 1/3 |
| 110 / 1 | 2007-07-17 | 637 | [643](https://clerk.house.gov/evs/2007/roll643) | HR3043 | 174/250 | 173/247 | 1/3 |
| 110 / 1 | 2007-07-17 | 638 | [644](https://clerk.house.gov/evs/2007/roll644) | HR3043 | 149/277 | 148/274 | 1/3 |
| 110 / 1 | 2007-07-17 | 639 | [645](https://clerk.house.gov/evs/2007/roll645) | HR3043 | 183/243 | 182/240 | 1/3 |
| 110 / 1 | 2007-07-17 | 640 | [646](https://clerk.house.gov/evs/2007/roll646) | HR3043 | 173/251 | 172/248 | 1/3 |
| 110 / 1 | 2007-07-18 | 641 | [647](https://clerk.house.gov/evs/2007/roll647) | HR3043 | 182/242 | 181/240 | 1/2 |
| 110 / 1 | 2007-07-18 | 642 | [648](https://clerk.house.gov/evs/2007/roll648) | HR3043 | 207/217 | 206/215 | 1/2 |
| 110 / 1 | 2007-07-18 | 643 | [649](https://clerk.house.gov/evs/2007/roll649) | HR3043 | 196/230 | 196/227 | 0/3 |
| 110 / 1 | 2007-07-18 | 644 | [650](https://clerk.house.gov/evs/2007/roll650) | HR3043 | 203/224 | 202/222 | 1/2 |
| 110 / 1 | 2007-07-18 | 645 | [651](https://clerk.house.gov/evs/2007/roll651) | HR3043 | 58/370 | 58/367 | 0/3 |
| 110 / 1 | 2007-07-18 | 646 | [652](https://clerk.house.gov/evs/2007/roll652) | HR3043 | 80/347 | 80/344 | 0/3 |
| 110 / 1 | 2007-07-18 | 647 | [653](https://clerk.house.gov/evs/2007/roll653) | HR3043 | 149/274 | 149/271 | 0/3 |
| 110 / 1 | 2007-07-18 | 648 | [654](https://clerk.house.gov/evs/2007/roll654) | HR3043 | 74/352 | 74/349 | 0/3 |
| 110 / 1 | 2007-07-18 | 649 | [655](https://clerk.house.gov/evs/2007/roll655) | HR3043 | 186/241 | 185/239 | 1/2 |
| 110 / 1 | 2007-07-18 | 650 | [656](https://clerk.house.gov/evs/2007/roll656) | HR3043 | 116/309 | 116/306 | 0/3 |
| 110 / 1 | 2007-07-18 | 651 | [657](https://clerk.house.gov/evs/2007/roll657) | HR3043 | 97/331 | 97/328 | 0/3 |
| 110 / 1 | 2007-07-18 | 652 | [658](https://clerk.house.gov/evs/2007/roll658) | HR3043 | 419/11 | 416/11 | 3/0 |
| 110 / 1 | 2007-07-18 | 653 | [659](https://clerk.house.gov/evs/2007/roll659) | HR3043 | 95/335 | 95/332 | 0/3 |
| 110 / 1 | 2007-07-18 | 654 | [660](https://clerk.house.gov/evs/2007/roll660) | HR3043 | 79/349 | 79/346 | 0/3 |
| 110 / 1 | 2007-07-18 | 655 | [661](https://clerk.house.gov/evs/2007/roll661) | HR3043 | 96/334 | 96/331 | 0/3 |
| 110 / 1 | 2007-07-18 | 656 | [662](https://clerk.house.gov/evs/2007/roll662) | HR3043 | 72/357 | 72/354 | 0/3 |
| 110 / 1 | 2007-07-18 | 657 | [663](https://clerk.house.gov/evs/2007/roll663) | HR3043 | 53/369 | 53/366 | 0/3 |
| 110 / 1 | 2007-07-18 | 658 | [664](https://clerk.house.gov/evs/2007/roll664) | HR3043 | 89/341 | 89/338 | 0/3 |
| 110 / 1 | 2007-07-18 | 659 | [665](https://clerk.house.gov/evs/2007/roll665) | HR3043 | 231/199 | 229/198 | 2/1 |
| 110 / 1 | 2007-07-18 | 660 | [666](https://clerk.house.gov/evs/2007/roll666) | HR3043 | 181/249 | 180/247 | 1/2 |
| 110 / 1 | 2007-07-18 | 661 | [667](https://clerk.house.gov/evs/2007/roll667) | HR3043 | 114/316 | 114/313 | 0/3 |
| 110 / 1 | 2007-07-18 | 662 | [668](https://clerk.house.gov/evs/2007/roll668) | HR3043 | 118/312 | 118/309 | 0/3 |
| 110 / 1 | 2007-07-18 | 663 | [669](https://clerk.house.gov/evs/2007/roll669) | HR3043 | 70/360 | 70/357 | 0/3 |
| 110 / 1 | 2007-07-18 | 664 | [670](https://clerk.house.gov/evs/2007/roll670) | HR3043 | 112/317 | 112/314 | 0/3 |
| 110 / 1 | 2007-07-18 | 665 | [671](https://clerk.house.gov/evs/2007/roll671) | HR3043 | 68/360 | 68/357 | 0/3 |
| 110 / 1 | 2007-07-19 | 666 | [672](https://clerk.house.gov/evs/2007/roll672) | HR3043 | 185/238 | 184/236 | 1/2 |
| 110 / 1 | 2007-07-19 | 667 | [673](https://clerk.house.gov/evs/2007/roll673) | HR3043 | 254/168 | 254/165 | 0/3 |
| 110 / 1 | 2007-07-19 | 668 | [674](https://clerk.house.gov/evs/2007/roll674) | HR3043 | 167/255 | 166/253 | 1/2 |
| 110 / 1 | 2007-07-19 | 669 | [675](https://clerk.house.gov/evs/2007/roll675) | HR3043 | 192/228 | 191/226 | 1/2 |
| 110 / 1 | 2007-07-19 | 670 | [676](https://clerk.house.gov/evs/2007/roll676) | HR3043 | 191/233 | 191/230 | 0/3 |
| 110 / 1 | 2007-07-19 | 671 | [677](https://clerk.house.gov/evs/2007/roll677) | HR3043 | 412/12 | 409/12 | 3/0 |
| 110 / 1 | 2007-07-19 | 672 | [678](https://clerk.house.gov/evs/2007/roll678) | HR3043 | 108/316 | 108/313 | 0/3 |
| 110 / 1 | 2007-07-19 | 673 | [679](https://clerk.house.gov/evs/2007/roll679) | HR3043 | 96/327 | 96/324 | 0/3 |
| 110 / 1 | 2007-07-19 | 674 | [680](https://clerk.house.gov/evs/2007/roll680) | HR3043 | 136/288 | 135/286 | 1/2 |
| 110 / 1 | 2007-07-19 | 675 | [681](https://clerk.house.gov/evs/2007/roll681) | HR3043 | 165/256 | 164/254 | 1/2 |
| 110 / 1 | 2007-07-19 | 676 | [682](https://clerk.house.gov/evs/2007/roll682) | HR3043 | 177/245 | 176/243 | 1/2 |
| 110 / 1 | 2007-07-19 | 677 | [683](https://clerk.house.gov/evs/2007/roll683) | HR3043 | 177/245 | 176/243 | 1/2 |
| 110 / 1 | 2007-07-19 | 678 | [684](https://clerk.house.gov/evs/2007/roll684) | HR3043 | 189/231 | 188/229 | 1/2 |
| 110 / 1 | 2007-07-24 | 685 | [691](https://clerk.house.gov/evs/2007/roll691) | HR3074 | 201/217 | 200/213 | 1/4 |
| 110 / 1 | 2007-07-24 | 686 | [692](https://clerk.house.gov/evs/2007/roll692) | HR3074 | 110/308 | 109/304 | 1/4 |
| 110 / 1 | 2007-07-24 | 687 | [693](https://clerk.house.gov/evs/2007/roll693) | HR3074 | 94/328 | 94/323 | 0/5 |
| 110 / 1 | 2007-07-24 | 688 | [694](https://clerk.house.gov/evs/2007/roll694) | HR3074 | 104/312 | 104/307 | 0/5 |
| 110 / 1 | 2007-07-24 | 689 | [695](https://clerk.house.gov/evs/2007/roll695) | HR3074 | 121/300 | 121/295 | 0/5 |
| 110 / 1 | 2007-07-24 | 690 | [696](https://clerk.house.gov/evs/2007/roll696) | HR3074 | 116/307 | 116/303 | 0/4 |
| 110 / 1 | 2007-07-24 | 691 | [697](https://clerk.house.gov/evs/2007/roll697) | HR3074 | 139/283 | 138/279 | 1/4 |
| 110 / 1 | 2007-07-24 | 692 | [698](https://clerk.house.gov/evs/2007/roll698) | HR3074 | 87/335 | 87/330 | 0/5 |
| 110 / 1 | 2007-07-24 | 693 | [699](https://clerk.house.gov/evs/2007/roll699) | HR3074 | 68/356 | 68/351 | 0/5 |
| 110 / 1 | 2007-07-24 | 694 | [700](https://clerk.house.gov/evs/2007/roll700) | HR3074 | 69/352 | 69/347 | 0/5 |
| 110 / 1 | 2007-07-24 | 695 | [701](https://clerk.house.gov/evs/2007/roll701) | HR3074 | 81/342 | 81/338 | 0/4 |
| 110 / 1 | 2007-07-24 | 696 | [702](https://clerk.house.gov/evs/2007/roll702) | HR3074 | 77/347 | 77/342 | 0/5 |
| 110 / 1 | 2007-07-24 | 697 | [703](https://clerk.house.gov/evs/2007/roll703) | HR3074 | 268/158 | 263/158 | 5/0 |
| 110 / 1 | 2007-07-24 | 698 | [704](https://clerk.house.gov/evs/2007/roll704) | HR3074 | 65/360 | 64/356 | 1/4 |
| 110 / 1 | 2007-07-24 | 699 | [705](https://clerk.house.gov/evs/2007/roll705) | HR3074 | 97/327 | 97/322 | 0/5 |
| 110 / 1 | 2007-07-24 | 700 | [706](https://clerk.house.gov/evs/2007/roll706) | HR3074 | 86/338 | 86/333 | 0/5 |
| 110 / 1 | 2007-07-24 | 701 | [707](https://clerk.house.gov/evs/2007/roll707) | HR3074 | 362/63 | 358/62 | 4/1 |
| 110 / 1 | 2007-07-24 | 702 | [708](https://clerk.house.gov/evs/2007/roll708) | HR3074 | 133/292 | 132/288 | 1/4 |
| 110 / 1 | 2007-07-24 | 703 | [709](https://clerk.house.gov/evs/2007/roll709) | HR3074 | 177/250 | 176/246 | 1/4 |
| 110 / 1 | 2007-07-24 | 704 | [710](https://clerk.house.gov/evs/2007/roll710) | HR3074 | 198/229 | 197/225 | 1/4 |
| 110 / 1 | 2007-07-24 | 705 | [711](https://clerk.house.gov/evs/2007/roll711) | HR3074 | 142/283 | 141/279 | 1/4 |
| 110 / 1 | 2007-07-24 | 706 | [712](https://clerk.house.gov/evs/2007/roll712) | HR3074 | 148/278 | 147/274 | 1/4 |
| 110 / 1 | 2007-07-24 | 707 | [713](https://clerk.house.gov/evs/2007/roll713) | HR3074 | 207/220 | 203/219 | 4/1 |
| 110 / 1 | 2007-07-25 | 714 | [720](https://clerk.house.gov/evs/2007/roll720) | HR3093 | 200/228 | 199/224 | 1/4 |
| 110 / 1 | 2007-07-25 | 715 | [721](https://clerk.house.gov/evs/2007/roll721) | HR3093 | 125/294 | 124/290 | 1/4 |
| 110 / 1 | 2007-07-25 | 716 | [722](https://clerk.house.gov/evs/2007/roll722) | HR3093 | 229/196 | 228/192 | 1/4 |
| 110 / 1 | 2007-07-25 | 717 | [723](https://clerk.house.gov/evs/2007/roll723) | HR3093 | 340/87 | 335/87 | 5/0 |
| 110 / 1 | 2007-07-25 | 718 | [724](https://clerk.house.gov/evs/2007/roll724) | HR3093 | 83/342 | 83/337 | 0/5 |
| 110 / 1 | 2007-07-25 | 719 | [725](https://clerk.house.gov/evs/2007/roll725) | HR3093 | 388/39 | 383/39 | 5/0 |
| 110 / 1 | 2007-07-25 | 720 | [726](https://clerk.house.gov/evs/2007/roll726) | HR3093 | 19/389 | 19/385 | 0/4 |
| 110 / 1 | 2007-07-25 | 721 | [727](https://clerk.house.gov/evs/2007/roll727) | HR3093 | 243/186 | 241/183 | 2/3 |
| 110 / 1 | 2007-07-25 | 722 | [728](https://clerk.house.gov/evs/2007/roll728) | HR3093 | 421/2 | 416/2 | 5/0 |
| 110 / 1 | 2007-07-25 | 723 | [729](https://clerk.house.gov/evs/2007/roll729) | HR3093 | 162/267 | 161/263 | 1/4 |
| 110 / 1 | 2007-07-25 | 724 | [730](https://clerk.house.gov/evs/2007/roll730) | HR3093 | 412/18 | 407/18 | 5/0 |
| 110 / 1 | 2007-07-25 | 725 | [731](https://clerk.house.gov/evs/2007/roll731) | HR3093 | 395/34 | 390/34 | 5/0 |
| 110 / 1 | 2007-07-25 | 726 | [732](https://clerk.house.gov/evs/2007/roll732) | HR3093 | 405/25 | 400/25 | 5/0 |
| 110 / 1 | 2007-07-25 | 727 | [733](https://clerk.house.gov/evs/2007/roll733) | HR3093 | 165/262 | 163/259 | 2/3 |
| 110 / 1 | 2007-07-26 | 728 | [734](https://clerk.house.gov/evs/2007/roll734) | HR3093 | 202/212 | 202/208 | 0/4 |
| 110 / 1 | 2007-07-26 | 729 | [735](https://clerk.house.gov/evs/2007/roll735) | HR3093 | 87/328 | 87/324 | 0/4 |
| 110 / 1 | 2007-07-26 | 730 | [736](https://clerk.house.gov/evs/2007/roll736) | HR3093 | 77/337 | 77/334 | 0/3 |
| 110 / 1 | 2007-07-26 | 731 | [737](https://clerk.house.gov/evs/2007/roll737) | HR3093 | 215/205 | 214/202 | 1/3 |
| 110 / 1 | 2007-07-26 | 732 | [738](https://clerk.house.gov/evs/2007/roll738) | HR3093 | 404/16 | 400/16 | 4/0 |
| 110 / 1 | 2007-07-26 | 733 | [739](https://clerk.house.gov/evs/2007/roll739) | HR3093 | 138/282 | 138/278 | 0/4 |
| 110 / 1 | 2007-07-26 | 734 | [740](https://clerk.house.gov/evs/2007/roll740) | HR3093 | 159/261 | 159/257 | 0/4 |
| 110 / 1 | 2007-07-26 | 735 | [741](https://clerk.house.gov/evs/2007/roll741) | HR3093 | 186/235 | 186/231 | 0/4 |
| 110 / 1 | 2007-07-26 | 736 | [742](https://clerk.house.gov/evs/2007/roll742) | HR3093 | 192/228 | 192/224 | 0/4 |
| 110 / 1 | 2007-07-26 | 741 | [747](https://clerk.house.gov/evs/2007/roll747) | HR2419 | 117/309 | 116/306 | 1/3 |
| 110 / 1 | 2007-07-27 | 742 | [748](https://clerk.house.gov/evs/2007/roll748) | HR2419 | 422/3 | 418/3 | 4/0 |
| 110 / 1 | 2007-07-27 | 743 | [749](https://clerk.house.gov/evs/2007/roll749) | HR2419 | 182/245 | 179/244 | 3/1 |
| 110 / 1 | 2007-07-27 | 744 | [750](https://clerk.house.gov/evs/2007/roll750) | HR2419 | 153/271 | 153/267 | 0/4 |
| 110 / 1 | 2007-07-27 | 745 | [751](https://clerk.house.gov/evs/2007/roll751) | HR2419 | 144/282 | 143/279 | 1/3 |
| 110 / 1 | 2007-07-27 | 746 | [752](https://clerk.house.gov/evs/2007/roll752) | HR2419 | 175/251 | 175/247 | 0/4 |
| 110 / 1 | 2007-07-27 | 747 | [753](https://clerk.house.gov/evs/2007/roll753) | HR2419 | 175/252 | 175/248 | 0/4 |
| 110 / 1 | 2007-07-27 | 748 | [754](https://clerk.house.gov/evs/2007/roll754) | HR2419 | 175/250 | 173/248 | 2/2 |
| 110 / 1 | 2007-07-31 | 769 | [776](https://clerk.house.gov/evs/2007/roll776) | HR3161 | 172/231 | 172/228 | 0/3 |
| 110 / 1 | 2007-07-31 | 770 | [777](https://clerk.house.gov/evs/2007/roll777) | HR3161 | 220/178 | 216/178 | 4/0 |
| 110 / 1 | 2007-07-31 | 771 | [778](https://clerk.house.gov/evs/2007/roll778) | HR3161 | 235/153 | 231/153 | 4/0 |
| 110 / 1 | 2007-08-02 | 796 | [803](https://clerk.house.gov/evs/2007/roll803) | HR3161 | 168/254 | 167/251 | 1/3 |
| 110 / 1 | 2007-08-02 | 797 | [804](https://clerk.house.gov/evs/2007/roll804) | HR3161 | 90/337 | 89/334 | 1/3 |
| 110 / 1 | 2007-08-02 | 798 | [805](https://clerk.house.gov/evs/2007/roll805) | HR3161 | 66/360 | 66/356 | 0/4 |
| 110 / 1 | 2007-08-02 | 799 | [806](https://clerk.house.gov/evs/2007/roll806) | HR3161 | 146/283 | 145/280 | 1/3 |
| 110 / 1 | 2007-08-02 | 800 | [807](https://clerk.house.gov/evs/2007/roll807) | HR3161 | 152/278 | 152/274 | 0/4 |
| 110 / 1 | 2007-08-02 | 801 | [808](https://clerk.house.gov/evs/2007/roll808) | HR3161 | 146/284 | 145/281 | 1/3 |
| 110 / 1 | 2007-08-02 | 802 | [809](https://clerk.house.gov/evs/2007/roll809) | HR3161 | 74/357 | 74/353 | 0/4 |
| 110 / 1 | 2007-08-02 | 803 | [810](https://clerk.house.gov/evs/2007/roll810) | HR3161 | 76/353 | 76/349 | 0/4 |
| 110 / 1 | 2007-08-02 | 804 | [811](https://clerk.house.gov/evs/2007/roll811) | HR3161 | 94/337 | 94/333 | 0/4 |
| 110 / 1 | 2007-08-02 | 805 | [812](https://clerk.house.gov/evs/2007/roll812) | HR3161 | 74/355 | 74/351 | 0/4 |
| 110 / 1 | 2007-08-02 | 806 | [813](https://clerk.house.gov/evs/2007/roll813) | HR3161 | 68/363 | 68/359 | 0/4 |
| 110 / 1 | 2007-08-04 | 820 | [827](https://clerk.house.gov/evs/2007/roll827) | HR3221 | 220/190 | 217/190 | 3/0 |
| 110 / 1 | 2007-08-04 | 821 | [828](https://clerk.house.gov/evs/2007/roll828) | HR3221 | 169/245 | 168/243 | 1/2 |
| 110 / 1 | 2007-08-04 | 822 | [829](https://clerk.house.gov/evs/2007/roll829) | HR3221 | 402/9 | 399/9 | 3/0 |
| 110 / 1 | 2007-08-04 | 823 | [830](https://clerk.house.gov/evs/2007/roll830) | HR3221 | 218/196 | 215/196 | 3/0 |
| 110 / 1 | 2007-08-05 | 831 | [838](https://clerk.house.gov/evs/2007/roll838) | HR3222 | 148/259 | 148/257 | 0/2 |
| 110 / 1 | 2007-08-05 | 832 | [839](https://clerk.house.gov/evs/2007/roll839) | HR3222 | 94/311 | 94/309 | 0/2 |
| 110 / 1 | 2007-08-05 | 833 | [840](https://clerk.house.gov/evs/2007/roll840) | HR3222 | 161/249 | 161/247 | 0/2 |
| 110 / 1 | 2007-08-05 | 834 | [841](https://clerk.house.gov/evs/2007/roll841) | HR3222 | 126/284 | 126/282 | 0/2 |
| 110 / 1 | 2007-08-05 | 835 | [842](https://clerk.house.gov/evs/2007/roll842) | HR3222 | 91/317 | 91/315 | 0/2 |
| 110 / 1 | 2007-08-05 | 836 | [843](https://clerk.house.gov/evs/2007/roll843) | HR3222 | 98/312 | 98/310 | 0/2 |
| 110 / 1 | 2007-08-05 | 837 | [844](https://clerk.house.gov/evs/2007/roll844) | HR3222 | 57/353 | 57/351 | 0/2 |
| 110 / 1 | 2007-08-05 | 838 | [845](https://clerk.house.gov/evs/2007/roll845) | HR3222 | 109/301 | 109/299 | 0/2 |
| 110 / 1 | 2007-09-06 | 849 | [856](https://clerk.house.gov/evs/2007/roll856) | HR2786 | 112/298 | 112/294 | 0/4 |
| 110 / 1 | 2007-09-06 | 850 | [857](https://clerk.house.gov/evs/2007/roll857) | HR2786 | 263/146 | 263/142 | 0/4 |
| 110 / 1 | 2007-09-06 | 851 | [858](https://clerk.house.gov/evs/2007/roll858) | HR2786 | 184/228 | 183/225 | 1/3 |
| 110 / 1 | 2007-09-07 | 855 | [862](https://clerk.house.gov/evs/2007/roll862) | HR1908 | 263/136 | 260/136 | 3/0 |
| 110 / 1 | 2007-09-18 | 866 | [873](https://clerk.house.gov/evs/2007/roll873) | HR1852 | 148/280 | 147/276 | 1/4 |
| 110 / 1 | 2007-09-18 | 867 | [874](https://clerk.house.gov/evs/2007/roll874) | HR1852 | 175/252 | 174/249 | 1/3 |
| 110 / 1 | 2007-09-19 | 874 | [881](https://clerk.house.gov/evs/2007/roll881) | HR2761 | 426/1 | 421/1 | 5/0 |
| 110 / 1 | 2007-09-19 | 875 | [882](https://clerk.house.gov/evs/2007/roll882) | HR2761 | 194/230 | 193/226 | 1/4 |
| 110 / 1 | 2007-09-20 | 882 | [889](https://clerk.house.gov/evs/2007/roll889) | HR2881 | 418/0 | 414/0 | 4/0 |
| 110 / 1 | 2007-09-26 | 905 | [912](https://clerk.house.gov/evs/2007/roll912) | HR2693 | 189/233 | 188/229 | 1/4 |
| 110 / 1 | 2007-09-27 | 912 | [919](https://clerk.house.gov/evs/2007/roll919) | HR3121 | 268/143 | 267/143 | 1/0 |
| 110 / 1 | 2007-10-03 | 928 | [935](https://clerk.house.gov/evs/2007/roll935) | HR928 | 217/192 | 214/191 | 3/1 |
| 110 / 1 | 2007-10-10 | 948 | [955](https://clerk.house.gov/evs/2007/roll955) | HR2895 | 418/2 | 415/2 | 3/0 |
| 110 / 1 | 2007-10-10 | 949 | [956](https://clerk.house.gov/evs/2007/roll956) | HR2895 | 163/257 | 163/253 | 0/4 |
| 110 / 1 | 2007-11-01 | 1023 | [1030](https://clerk.house.gov/evs/2007/roll1030) | HR2262 | 173/244 | 172/241 | 1/3 |
| 110 / 1 | 2007-11-01 | 1024 | [1031](https://clerk.house.gov/evs/2007/roll1031) | HR2262 | 175/240 | 175/236 | 0/4 |
| 110 / 1 | 2007-11-07 | 1047 | [1054](https://clerk.house.gov/evs/2007/roll1054) | HR3685 | 402/25 | 398/25 | 4/0 |
| 110 / 1 | 2007-11-07 | 1048 | [1055](https://clerk.house.gov/evs/2007/roll1055) | HR3685 | 325/101 | 321/101 | 4/0 |
| 110 / 1 | 2007-11-08 | 1061 | [1068](https://clerk.house.gov/evs/2007/roll1068) | HR3355 | 253/159 | 250/158 | 3/1 |
| 110 / 1 | 2007-11-08 | 1062 | [1069](https://clerk.house.gov/evs/2007/roll1069) | HR3355 | 168/249 | 168/245 | 0/4 |
| 110 / 1 | 2007-11-08 | 1063 | [1070](https://clerk.house.gov/evs/2007/roll1070) | HR3355 | 172/245 | 172/241 | 0/4 |
| 110 / 1 | 2007-11-08 | 1064 | [1071](https://clerk.house.gov/evs/2007/roll1071) | HR3355 | 176/242 | 176/238 | 0/4 |
| 110 / 1 | 2007-11-08 | 1065 | [1072](https://clerk.house.gov/evs/2007/roll1072) | HR3355 | 166/246 | 166/242 | 0/4 |
| 110 / 1 | 2007-11-15 | 1104 | [1112](https://clerk.house.gov/evs/2007/roll1112) | HR3915 | 169/250 | 165/250 | 4/0 |
| 110 / 1 | 2007-11-15 | 1106 | [1114](https://clerk.house.gov/evs/2007/roll1114) | HR3915 | 172/249 | 172/245 | 0/4 |
| 110 / 1 | 2007-11-15 | 1107 | [1115](https://clerk.house.gov/evs/2007/roll1115) | HR3915 | 188/229 | 188/226 | 0/3 |
| 110 / 1 | 2007-11-15 | 1108 | [1116](https://clerk.house.gov/evs/2007/roll1116) | HR3915 | 168/245 | 168/242 | 0/3 |
| 110 / 2 | 2008-01-16 | 1181 | [5](https://clerk.house.gov/evs/2008/roll005) | HR2768 | 234/183 | 232/183 | 2/0 |
| 110 / 2 | 2008-01-16 | 1182 | [6](https://clerk.house.gov/evs/2008/roll006) | HR2768 | 364/53 | 362/53 | 2/0 |
| 110 / 2 | 2008-01-16 | 1183 | [7](https://clerk.house.gov/evs/2008/roll007) | HR2768 | 416/0 | 413/0 | 3/0 |
| 110 / 2 | 2008-01-16 | 1184 | [8](https://clerk.house.gov/evs/2008/roll008) | HR2768 | 188/229 | 188/226 | 0/3 |
| 110 / 2 | 2008-01-17 | 1188 | [12](https://clerk.house.gov/evs/2008/roll012) | HR3524 | 388/20 | 384/20 | 4/0 |
| 110 / 2 | 2008-01-17 | 1189 | [13](https://clerk.house.gov/evs/2008/roll013) | HR3524 | 181/227 | 180/224 | 1/3 |
| 110 / 2 | 2008-01-17 | 1190 | [14](https://clerk.house.gov/evs/2008/roll014) | HR3524 | 186/221 | 185/218 | 1/3 |
| 110 / 2 | 2008-01-17 | 1191 | [15](https://clerk.house.gov/evs/2008/roll015) | HR3524 | 136/268 | 136/264 | 0/4 |
| 110 / 2 | 2008-01-17 | 1192 | [16](https://clerk.house.gov/evs/2008/roll016) | HR3524 | 169/240 | 169/236 | 0/4 |
| 110 / 2 | 2008-02-07 | 1212 | [36](https://clerk.house.gov/evs/2008/roll036) | HR4137 | 260/153 | 256/152 | 4/1 |
| 110 / 2 | 2008-02-07 | 1213 | [37](https://clerk.house.gov/evs/2008/roll037) | HR4137 | 222/191 | 218/190 | 4/1 |
| 110 / 2 | 2008-02-07 | 1214 | [38](https://clerk.house.gov/evs/2008/roll038) | HR4137 | 179/236 | 175/235 | 4/1 |
| 110 / 2 | 2008-02-26 | 1251 | [75](https://clerk.house.gov/evs/2008/roll075) | HR3521 | 415/0 | 412/0 | 3/0 |
| 110 / 2 | 2008-02-26 | 1252 | [76](https://clerk.house.gov/evs/2008/roll076) | HR3521 | 337/77 | 334/77 | 3/0 |
| 110 / 2 | 2008-03-06 | 1281 | [105](https://clerk.house.gov/evs/2008/roll105) | HR2857 | 153/260 | 153/256 | 0/4 |
| 110 / 2 | 2008-03-06 | 1282 | [106](https://clerk.house.gov/evs/2008/roll106) | HR2857 | 252/161 | 248/161 | 4/0 |
| 110 / 2 | 2008-03-13 | 1313 | [137](https://clerk.house.gov/evs/2008/roll137) | HCONRES312 | 126/292 | 123/291 | 3/1 |
| 110 / 2 | 2008-03-13 | 1314 | [138](https://clerk.house.gov/evs/2008/roll138) | HCONRES312 | 98/322 | 95/321 | 3/1 |
| 110 / 2 | 2008-03-13 | 1315 | [140](https://clerk.house.gov/evs/2008/roll140) | HCONRES312 | 157/263 | 157/260 | 0/3 |
| 110 / 2 | 2008-04-02 | 1331 | [156](https://clerk.house.gov/evs/2008/roll156) | HR5501 | 415/10 | 411/10 | 4/0 |
| 110 / 2 | 2008-04-09 | 1342 | [167](https://clerk.house.gov/evs/2008/roll167) | HR2016 | 414/0 | 410/0 | 4/0 |
| 110 / 2 | 2008-04-09 | 1343 | [168](https://clerk.house.gov/evs/2008/roll168) | HR2016 | 175/246 | 174/243 | 1/3 |
| 110 / 2 | 2008-04-09 | 1344 | [169](https://clerk.house.gov/evs/2008/roll169) | HR2016 | 172/245 | 171/242 | 1/3 |
| 110 / 2 | 2008-04-09 | 1345 | [170](https://clerk.house.gov/evs/2008/roll170) | HR2016 | 333/89 | 329/88 | 4/1 |
| 110 / 2 | 2008-04-09 | 1346 | [171](https://clerk.house.gov/evs/2008/roll171) | HR2016 | 416/5 | 411/5 | 5/0 |
| 110 / 2 | 2008-04-09 | 1347 | [172](https://clerk.house.gov/evs/2008/roll172) | HR2016 | 214/207 | 212/204 | 2/3 |
| 110 / 2 | 2008-04-10 | 1357 | [182](https://clerk.house.gov/evs/2008/roll182) | HR2537 | 263/117 | 262/114 | 1/3 |
| 110 / 2 | 2008-04-16 | 1371 | [196](https://clerk.house.gov/evs/2008/roll196) | HR2634 | 424/0 | 420/0 | 4/0 |
| 110 / 2 | 2008-04-16 | 1372 | [197](https://clerk.house.gov/evs/2008/roll197) | HR2634 | 382/41 | 378/41 | 4/0 |
| 110 / 2 | 2008-04-16 | 1375 | [200](https://clerk.house.gov/evs/2008/roll200) | HR5715 | 395/1 | 393/1 | 2/0 |
| 110 / 2 | 2008-04-16 | 1376 | [201](https://clerk.house.gov/evs/2008/roll201) | HR2537 | 216/193 | 215/193 | 1/0 |
| 110 / 2 | 2008-04-17 | 1378 | [203](https://clerk.house.gov/evs/2008/roll203) | HR5715 | 413/0 | 410/0 | 3/0 |
| 110 / 2 | 2008-04-23 | 1388 | [213](https://clerk.house.gov/evs/2008/roll213) | HR5819 | 355/48 | 351/48 | 4/0 |
| 110 / 2 | 2008-04-23 | 1389 | [214](https://clerk.house.gov/evs/2008/roll214) | HR5819 | 405/0 | 401/0 | 4/0 |
| 110 / 2 | 2008-04-23 | 1390 | [215](https://clerk.house.gov/evs/2008/roll215) | HR5819 | 406/0 | 402/0 | 4/0 |
| 110 / 2 | 2008-04-24 | 1395 | [220](https://clerk.house.gov/evs/2008/roll220) | HR2830 | 408/1 | 404/1 | 4/0 |
| 110 / 2 | 2008-04-24 | 1396 | [221](https://clerk.house.gov/evs/2008/roll221) | HR2830 | 408/0 | 404/0 | 4/0 |
| 110 / 2 | 2008-04-30 | 1405 | [230](https://clerk.house.gov/evs/2008/roll230) | HR5522 | 412/0 | 408/0 | 4/0 |
| 110 / 2 | 2008-04-30 | 1406 | [231](https://clerk.house.gov/evs/2008/roll231) | HR5522 | 178/237 | 178/233 | 0/4 |
| 110 / 2 | 2008-05-07 | 1467 | [292](https://clerk.house.gov/evs/2008/roll292) | HR5818 | 184/231 | 184/228 | 0/3 |
| 110 / 2 | 2008-05-07 | 1468 | [293](https://clerk.house.gov/evs/2008/roll293) | HR5818 | 256/157 | 252/157 | 4/0 |
| 110 / 2 | 2008-05-07 | 1469 | [294](https://clerk.house.gov/evs/2008/roll294) | HR5818 | 425/0 | 421/0 | 4/0 |
| 110 / 2 | 2008-05-08 | 1470 | [295](https://clerk.house.gov/evs/2008/roll295) | HR5818 | 190/219 | 190/214 | 0/5 |
| 110 / 2 | 2008-05-08 | 1471 | [296](https://clerk.house.gov/evs/2008/roll296) | — | 235/182 | 232/181 | 3/1 |
| 110 / 2 | 2008-05-08 | 1472 | [297](https://clerk.house.gov/evs/2008/roll297) | HR5818 | 391/33 | 387/33 | 4/0 |
| 110 / 2 | 2008-05-22 | 1530 | [355](https://clerk.house.gov/evs/2008/roll355) | HR5658 | 128/287 | 128/284 | 0/3 |
| 110 / 2 | 2008-05-22 | 1531 | [356](https://clerk.house.gov/evs/2008/roll356) | HR5658 | 186/229 | 186/226 | 0/3 |
| 110 / 2 | 2008-05-22 | 1532 | [357](https://clerk.house.gov/evs/2008/roll357) | HR5658 | 122/292 | 122/289 | 0/3 |
| 110 / 2 | 2008-05-22 | 1533 | [358](https://clerk.house.gov/evs/2008/roll358) | HR5658 | 145/271 | 145/268 | 0/3 |
| 110 / 2 | 2008-05-22 | 1534 | [359](https://clerk.house.gov/evs/2008/roll359) | HR5658 | 234/183 | 231/183 | 3/0 |
| 110 / 2 | 2008-05-22 | 1535 | [360](https://clerk.house.gov/evs/2008/roll360) | HR5658 | 245/168 | 242/168 | 3/0 |
| 110 / 2 | 2008-05-22 | 1536 | [361](https://clerk.house.gov/evs/2008/roll361) | HR5658 | 240/168 | 237/168 | 3/0 |
| 110 / 2 | 2008-05-22 | 1537 | [362](https://clerk.house.gov/evs/2008/roll362) | HR5658 | 218/192 | 215/192 | 3/0 |
| 110 / 2 | 2008-05-22 | 1538 | [363](https://clerk.house.gov/evs/2008/roll363) | HR5658 | 220/189 | 217/189 | 3/0 |
| 110 / 2 | 2008-06-04 | 1549 | [374](https://clerk.house.gov/evs/2008/roll374) | HR3021 | 260/151 | 257/151 | 3/0 |
| 110 / 2 | 2008-06-04 | 1550 | [375](https://clerk.house.gov/evs/2008/roll375) | HR3021 | 397/17 | 394/17 | 3/0 |
| 110 / 2 | 2008-06-04 | 1551 | [376](https://clerk.house.gov/evs/2008/roll376) | HR3021 | 409/5 | 406/5 | 3/0 |
| 110 / 2 | 2008-06-04 | 1552 | [377](https://clerk.house.gov/evs/2008/roll377) | HR3021 | 266/153 | 263/153 | 3/0 |
| 110 / 2 | 2008-06-11 | 1572 | [397](https://clerk.house.gov/evs/2008/roll397) | HR6003 | 150/275 | 150/272 | 0/3 |
| 110 / 2 | 2008-06-18 | 1593 | [418](https://clerk.house.gov/evs/2008/roll418) | HR6063 | 429/1 | 425/1 | 4/0 |
| 110 / 2 | 2008-06-18 | 1594 | [419](https://clerk.house.gov/evs/2008/roll419) | HR6063 | 423/3 | 419/3 | 4/0 |
| 110 / 2 | 2008-06-24 | 1619 | [444](https://clerk.house.gov/evs/2008/roll444) | HR5876 | 422/0 | 419/0 | 3/0 |
| 110 / 2 | 2008-06-26 | 1640 | [465](https://clerk.house.gov/evs/2008/roll465) | HR6052 | 421/0 | 419/0 | 2/0 |
| 110 / 2 | 2008-07-10 | 1657 | [482](https://clerk.house.gov/evs/2008/roll482) | HR1286 | 424/0 | 421/0 | 3/0 |
| 110 / 2 | 2008-07-16 | 1674 | [499](https://clerk.house.gov/evs/2008/roll499) | HR5959 | 414/10 | 411/10 | 3/0 |
| 110 / 2 | 2008-07-16 | 1675 | [500](https://clerk.house.gov/evs/2008/roll500) | HR5959 | 249/180 | 249/177 | 0/3 |
| 110 / 2 | 2008-07-16 | 1676 | [501](https://clerk.house.gov/evs/2008/roll501) | HR5959 | 426/2 | 423/2 | 3/0 |
| 110 / 2 | 2008-07-16 | 1678 | [503](https://clerk.house.gov/evs/2008/roll503) | HR415 | 189/235 | 189/231 | 0/4 |
| 110 / 2 | 2008-07-16 | 1679 | [504](https://clerk.house.gov/evs/2008/roll504) | HR415 | 425/0 | 421/0 | 4/0 |
| 110 / 2 | 2008-07-16 | 1680 | [505](https://clerk.house.gov/evs/2008/roll505) | HR415 | 421/0 | 417/0 | 4/0 |
| 110 / 2 | 2008-07-24 | 1703 | [528](https://clerk.house.gov/evs/2008/roll528) | HR3999 | 416/1 | 413/1 | 3/0 |
| 110 / 2 | 2008-07-31 | 1726 | [551](https://clerk.house.gov/evs/2008/roll551) | HR1338 | 188/240 | 188/236 | 0/4 |
| 110 / 2 | 2008-07-31 | 1727 | [552](https://clerk.house.gov/evs/2008/roll552) | HR1338 | 426/1 | 422/1 | 4/0 |
| 110 / 2 | 2008-07-31 | 1728 | [553](https://clerk.house.gov/evs/2008/roll553) | HR1338 | 397/29 | 394/28 | 3/1 |
| 110 / 2 | 2008-07-31 | 1729 | [554](https://clerk.house.gov/evs/2008/roll554) | HR1338 | 410/16 | 406/16 | 4/0 |
| 110 / 2 | 2008-08-01 | 1733 | [558](https://clerk.house.gov/evs/2008/roll558) | HR6599 | 185/227 | 185/223 | 0/4 |
| 110 / 2 | 2008-08-01 | 1734 | [559](https://clerk.house.gov/evs/2008/roll559) | HR6599 | 329/86 | 326/85 | 3/1 |
| 110 / 2 | 2008-08-01 | 1735 | [560](https://clerk.house.gov/evs/2008/roll560) | HR6599 | 63/350 | 63/346 | 0/4 |
| 110 / 2 | 2008-08-01 | 1736 | [561](https://clerk.house.gov/evs/2008/roll561) | HR6599 | 143/275 | 143/271 | 0/4 |
| 110 / 2 | 2008-09-10 | 1755 | [580](https://clerk.house.gov/evs/2008/roll580) | HR3667 | 221/193 | 219/193 | 2/0 |
| 110 / 2 | 2008-09-10 | 1756 | [581](https://clerk.house.gov/evs/2008/roll581) | HR3667 | 418/0 | 415/0 | 3/0 |
| 110 / 2 | 2008-09-17 | 1775 | [600](https://clerk.house.gov/evs/2008/roll600) | HR6842 | 260/160 | 260/157 | 0/3 |
| 110 / 2 | 2008-09-18 | 1787 | [612](https://clerk.house.gov/evs/2008/roll612) | HR3036 | 383/23 | 380/23 | 3/0 |
| 111 / 1 | 2009-01-15 | 18 | [19](https://clerk.house.gov/evs/2009/roll019) | HR384 | 275/152 | 273/152 | 2/0 |
| 111 / 1 | 2009-01-15 | 19 | [20](https://clerk.house.gov/evs/2009/roll020) | HR384 | 151/274 | 151/271 | 0/3 |
| 111 / 1 | 2009-01-15 | 20 | [21](https://clerk.house.gov/evs/2009/roll021) | HR384 | 142/282 | 142/278 | 0/4 |
| 111 / 1 | 2009-01-15 | 21 | [22](https://clerk.house.gov/evs/2009/roll022) | HR384 | 426/0 | 422/0 | 4/0 |
| 111 / 1 | 2009-01-21 | 22 | [23](https://clerk.house.gov/evs/2009/roll023) | HR384 | 427/1 | 423/0 | 4/1 |
| 111 / 1 | 2009-01-28 | 41 | [42](https://clerk.house.gov/evs/2009/roll042) | HR1 | 134/302 | 134/296 | 0/6 |
| 111 / 1 | 2009-01-28 | 42 | [43](https://clerk.house.gov/evs/2009/roll043) | HR1 | 116/320 | 116/314 | 0/6 |
| 111 / 1 | 2009-01-28 | 43 | [44](https://clerk.house.gov/evs/2009/roll044) | HR1 | 170/266 | 170/260 | 0/6 |
| 111 / 1 | 2009-03-05 | 99 | [100](https://clerk.house.gov/evs/2009/roll100) | HR1106 | 263/164 | 258/164 | 5/0 |
| 111 / 1 | 2009-03-05 | 100 | [101](https://clerk.house.gov/evs/2009/roll101) | HR1106 | 211/218 | 211/213 | 0/5 |
| 111 / 1 | 2009-03-05 | 101 | [102](https://clerk.house.gov/evs/2009/roll102) | HR1106 | 423/2 | 418/2 | 5/0 |
| 111 / 1 | 2009-03-12 | 121 | [122](https://clerk.house.gov/evs/2009/roll122) | HR1262 | 140/284 | 140/279 | 0/5 |
| 111 / 1 | 2009-03-18 | 132 | [133](https://clerk.house.gov/evs/2009/roll133) | HR1388 | 388/36 | 382/36 | 6/0 |
| 111 / 1 | 2009-03-18 | 133 | [134](https://clerk.house.gov/evs/2009/roll134) | HR1388 | 261/168 | 255/168 | 6/0 |
| 111 / 1 | 2009-03-18 | 134 | [135](https://clerk.house.gov/evs/2009/roll135) | HR1388 | 175/256 | 175/250 | 0/6 |
| 111 / 1 | 2009-03-18 | 135 | [136](https://clerk.house.gov/evs/2009/roll136) | HR1388 | 372/57 | 366/57 | 6/0 |
| 111 / 1 | 2009-03-18 | 136 | [137](https://clerk.house.gov/evs/2009/roll137) | HR1388 | 283/147 | 277/147 | 6/0 |
| 111 / 1 | 2009-03-18 | 137 | [138](https://clerk.house.gov/evs/2009/roll138) | HR1388 | 339/93 | 333/93 | 6/0 |
| 111 / 1 | 2009-03-26 | 156 | [157](https://clerk.house.gov/evs/2009/roll157) | HR1404 | 420/0 | 415/0 | 5/0 |
| 111 / 1 | 2009-03-26 | 157 | [158](https://clerk.house.gov/evs/2009/roll158) | HR1404 | 420/0 | 415/0 | 5/0 |
| 111 / 1 | 2009-03-26 | 158 | [159](https://clerk.house.gov/evs/2009/roll159) | HR1404 | 422/0 | 417/0 | 5/0 |
| 111 / 1 | 2009-03-26 | 159 | [160](https://clerk.house.gov/evs/2009/roll160) | HR1404 | 418/2 | 413/2 | 5/0 |
| 111 / 1 | 2009-03-26 | 160 | [161](https://clerk.house.gov/evs/2009/roll161) | HR1404 | 148/272 | 148/267 | 0/5 |
| 111 / 1 | 2009-04-01 | 179 | [180](https://clerk.house.gov/evs/2009/roll180) | HR1664 | 228/198 | 228/192 | 0/6 |
| 111 / 1 | 2009-04-01 | 180 | [181](https://clerk.house.gov/evs/2009/roll181) | HR1664 | 246/180 | 240/180 | 6/0 |
| 111 / 1 | 2009-04-02 | 187 | [188](https://clerk.house.gov/evs/2009/roll188) | HCONRES85 | 84/348 | 81/346 | 3/2 |
| 111 / 1 | 2009-04-02 | 188 | [189](https://clerk.house.gov/evs/2009/roll189) | HCONRES85 | 111/322 | 111/317 | 0/5 |
| 111 / 1 | 2009-04-02 | 189 | [190](https://clerk.house.gov/evs/2009/roll190) | HCONRES85 | 113/318 | 109/317 | 4/1 |
| 111 / 1 | 2009-04-02 | 190 | [191](https://clerk.house.gov/evs/2009/roll191) | HCONRES85 | 137/293 | 137/289 | 0/4 |
| 111 / 1 | 2009-04-23 | 199 | [200](https://clerk.house.gov/evs/2009/roll200) | HR1145 | 424/0 | 419/0 | 5/0 |
| 111 / 1 | 2009-04-23 | 200 | [201](https://clerk.house.gov/evs/2009/roll201) | HR1145 | 423/1 | 418/1 | 5/0 |
| 111 / 1 | 2009-04-23 | 201 | [202](https://clerk.house.gov/evs/2009/roll202) | HR1145 | 194/236 | 194/232 | 0/4 |
| 111 / 1 | 2009-04-23 | 202 | [203](https://clerk.house.gov/evs/2009/roll203) | HR1145 | 160/271 | 160/265 | 0/6 |
| 111 / 1 | 2009-04-30 | 224 | [225](https://clerk.house.gov/evs/2009/roll225) | HR627 | 276/154 | 271/154 | 5/0 |
| 111 / 1 | 2009-04-30 | 225 | [226](https://clerk.house.gov/evs/2009/roll226) | HR627 | 284/149 | 279/149 | 5/0 |
| 111 / 1 | 2009-05-07 | 237 | [238](https://clerk.house.gov/evs/2009/roll238) | HR1728 | 245/176 | 240/176 | 5/0 |
| 111 / 1 | 2009-05-07 | 238 | [239](https://clerk.house.gov/evs/2009/roll239) | HR1728 | 171/252 | 171/247 | 0/5 |
| 111 / 1 | 2009-05-07 | 239 | [240](https://clerk.house.gov/evs/2009/roll240) | HR1728 | 167/259 | 167/254 | 0/5 |
| 111 / 1 | 2009-05-07 | 240 | [241](https://clerk.house.gov/evs/2009/roll241) | HR1728 | 171/255 | 171/250 | 0/5 |
| 111 / 1 | 2009-05-13 | 248 | [249](https://clerk.house.gov/evs/2009/roll249) | HR2187 | 270/160 | 264/160 | 6/0 |
| 111 / 1 | 2009-05-13 | 249 | [250](https://clerk.house.gov/evs/2009/roll250) | HR2187 | 432/2 | 426/2 | 6/0 |
| 111 / 1 | 2009-05-13 | 250 | [251](https://clerk.house.gov/evs/2009/roll251) | HR2187 | 425/7 | 419/7 | 6/0 |
| 111 / 1 | 2009-05-14 | 254 | [255](https://clerk.house.gov/evs/2009/roll255) | HR2187 | 334/97 | 329/97 | 5/0 |
| 111 / 1 | 2009-05-14 | 255 | [256](https://clerk.house.gov/evs/2009/roll256) | HR2187 | 433/0 | 428/0 | 5/0 |
| 111 / 1 | 2009-05-14 | 256 | [257](https://clerk.house.gov/evs/2009/roll257) | HR2187 | 433/0 | 428/0 | 5/0 |
| 111 / 1 | 2009-05-20 | 278 | [279](https://clerk.house.gov/evs/2009/roll279) | HR2352 | 427/0 | 422/0 | 5/0 |
| 111 / 1 | 2009-05-21 | 287 | [288](https://clerk.house.gov/evs/2009/roll288) | HR915 | 420/0 | 415/0 | 5/0 |
| 111 / 1 | 2009-05-21 | 288 | [289](https://clerk.house.gov/evs/2009/roll289) | HR915 | 417/2 | 412/2 | 5/0 |
| 111 / 1 | 2009-06-04 | 303 | [304](https://clerk.house.gov/evs/2009/roll304) | HR2200 | 219/211 | 219/206 | 0/5 |
| 111 / 1 | 2009-06-04 | 304 | [305](https://clerk.house.gov/evs/2009/roll305) | HR2200 | 310/118 | 306/117 | 4/1 |
| 111 / 1 | 2009-06-04 | 307 | [308](https://clerk.house.gov/evs/2009/roll308) | HR626 | 157/258 | 157/254 | 0/4 |
| 111 / 1 | 2009-06-10 | 319 | [320](https://clerk.house.gov/evs/2009/roll320) | HR2410 | 257/171 | 251/171 | 6/0 |
| 111 / 1 | 2009-06-10 | 320 | [321](https://clerk.house.gov/evs/2009/roll321) | HR2410 | 205/224 | 204/219 | 1/5 |
| 111 / 1 | 2009-06-10 | 321 | [322](https://clerk.house.gov/evs/2009/roll322) | HR2410 | 429/0 | 424/0 | 5/0 |
| 111 / 1 | 2009-06-10 | 322 | [323](https://clerk.house.gov/evs/2009/roll323) | HR2410 | 432/0 | 426/0 | 6/0 |
| 111 / 1 | 2009-06-10 | 323 | [324](https://clerk.house.gov/evs/2009/roll324) | HR2410 | 178/254 | 178/248 | 0/6 |
| 111 / 1 | 2009-06-10 | 324 | [325](https://clerk.house.gov/evs/2009/roll325) | HR2410 | 183/245 | 183/239 | 0/6 |
| 111 / 1 | 2009-06-10 | 325 | [326](https://clerk.house.gov/evs/2009/roll326) | HR2410 | 428/3 | 422/3 | 6/0 |
| 111 / 1 | 2009-06-16 | 349 | [350](https://clerk.house.gov/evs/2009/roll350) | HR2847 | 179/124 | 176/124 | 3/0 |
| 111 / 1 | 2009-06-17 | 352 | [353](https://clerk.house.gov/evs/2009/roll353) | HR2847 | 411/14 | 405/14 | 6/0 |
| 111 / 1 | 2009-06-17 | 353 | [354](https://clerk.house.gov/evs/2009/roll354) | HR2847 | 425/4 | 419/4 | 6/0 |
| 111 / 1 | 2009-06-17 | 354 | [355](https://clerk.house.gov/evs/2009/roll355) | HR2847 | 422/2 | 416/2 | 6/0 |
| 111 / 1 | 2009-06-18 | 355 | [356](https://clerk.house.gov/evs/2009/roll356) | HR2847 | 140/283 | 140/277 | 0/6 |
| 111 / 1 | 2009-06-18 | 356 | [357](https://clerk.house.gov/evs/2009/roll357) | HR2847 | 418/3 | 412/3 | 6/0 |
| 111 / 1 | 2009-06-18 | 357 | [358](https://clerk.house.gov/evs/2009/roll358) | HR2847 | 389/35 | 383/35 | 6/0 |
| 111 / 1 | 2009-06-18 | 358 | [359](https://clerk.house.gov/evs/2009/roll359) | HR2847 | 105/323 | 105/317 | 0/6 |
| 111 / 1 | 2009-06-18 | 359 | [360](https://clerk.house.gov/evs/2009/roll360) | HR2847 | 212/216 | 212/210 | 0/6 |
| 111 / 1 | 2009-06-18 | 361 | [362](https://clerk.house.gov/evs/2009/roll362) | HR2847 | 161/270 | 161/264 | 0/6 |
| 111 / 1 | 2009-06-18 | 362 | [363](https://clerk.house.gov/evs/2009/roll363) | HR2847 | 343/87 | 337/87 | 6/0 |
| 111 / 1 | 2009-06-18 | 363 | [364](https://clerk.house.gov/evs/2009/roll364) | HR2847 | 165/257 | 165/251 | 0/6 |
| 111 / 1 | 2009-06-18 | 364 | [365](https://clerk.house.gov/evs/2009/roll365) | HR2847 | 422/0 | 416/0 | 6/0 |
| 111 / 1 | 2009-06-18 | 365 | [366](https://clerk.house.gov/evs/2009/roll366) | HR2847 | 208/218 | 208/212 | 0/6 |
| 111 / 1 | 2009-06-18 | 366 | [367](https://clerk.house.gov/evs/2009/roll367) | HR2847 | 177/248 | 177/242 | 0/6 |
| 111 / 1 | 2009-06-18 | 367 | [368](https://clerk.house.gov/evs/2009/roll368) | HR2847 | 262/162 | 261/157 | 1/5 |
| 111 / 1 | 2009-06-18 | 368 | [369](https://clerk.house.gov/evs/2009/roll369) | HR2847 | 188/236 | 188/230 | 0/6 |
| 111 / 1 | 2009-06-18 | 369 | [370](https://clerk.house.gov/evs/2009/roll370) | HR2847 | 147/275 | 147/271 | 0/4 |
| 111 / 1 | 2009-06-18 | 370 | [371](https://clerk.house.gov/evs/2009/roll371) | HR2847 | 417/1 | 412/1 | 5/0 |
| 111 / 1 | 2009-06-18 | 371 | [372](https://clerk.house.gov/evs/2009/roll372) | HR2847 | 161/262 | 161/256 | 0/6 |
| 111 / 1 | 2009-06-18 | 372 | [373](https://clerk.house.gov/evs/2009/roll373) | HR2847 | 134/294 | 134/288 | 0/6 |
| 111 / 1 | 2009-06-18 | 373 | [374](https://clerk.house.gov/evs/2009/roll374) | HR2847 | 115/311 | 115/305 | 0/6 |
| 111 / 1 | 2009-06-18 | 374 | [375](https://clerk.house.gov/evs/2009/roll375) | HR2847 | 123/303 | 123/298 | 0/5 |
| 111 / 1 | 2009-06-18 | 375 | [376](https://clerk.house.gov/evs/2009/roll376) | HR2847 | 129/295 | 129/289 | 0/6 |
| 111 / 1 | 2009-06-18 | 376 | [377](https://clerk.house.gov/evs/2009/roll377) | HR2847 | 102/317 | 102/311 | 0/6 |
| 111 / 1 | 2009-06-18 | 377 | [378](https://clerk.house.gov/evs/2009/roll378) | HR2847 | 130/295 | 130/289 | 0/6 |
| 111 / 1 | 2009-06-18 | 378 | [379](https://clerk.house.gov/evs/2009/roll379) | HR2847 | 107/320 | 107/314 | 0/6 |
| 111 / 1 | 2009-06-18 | 379 | [380](https://clerk.house.gov/evs/2009/roll380) | HR2847 | 100/318 | 100/312 | 0/6 |
| 111 / 1 | 2009-06-18 | 380 | [381](https://clerk.house.gov/evs/2009/roll381) | HR2847 | 119/306 | 119/300 | 0/6 |
| 111 / 1 | 2009-06-18 | 381 | [382](https://clerk.house.gov/evs/2009/roll382) | HR2847 | 124/303 | 124/298 | 0/5 |
| 111 / 1 | 2009-06-24 | 433 | [435](https://clerk.house.gov/evs/2009/roll435) | HR2892 | 345/85 | 340/85 | 5/0 |
| 111 / 1 | 2009-06-24 | 434 | [436](https://clerk.house.gov/evs/2009/roll436) | HR2892 | 375/55 | 373/52 | 2/3 |
| 111 / 1 | 2009-06-24 | 435 | [437](https://clerk.house.gov/evs/2009/roll437) | HR2892 | 282/148 | 280/145 | 2/3 |
| 111 / 1 | 2009-06-24 | 436 | [438](https://clerk.house.gov/evs/2009/roll438) | HR2892 | 423/6 | 418/6 | 5/0 |
| 111 / 1 | 2009-06-24 | 437 | [439](https://clerk.house.gov/evs/2009/roll439) | HR2892 | 240/187 | 238/185 | 2/2 |
| 111 / 1 | 2009-06-24 | 438 | [440](https://clerk.house.gov/evs/2009/roll440) | HR2892 | 134/294 | 133/290 | 1/4 |
| 111 / 1 | 2009-06-24 | 439 | [441](https://clerk.house.gov/evs/2009/roll441) | HR2892 | 202/230 | 201/226 | 1/4 |
| 111 / 1 | 2009-06-24 | 440 | [442](https://clerk.house.gov/evs/2009/roll442) | HR2892 | 349/84 | 346/82 | 3/2 |
| 111 / 1 | 2009-06-24 | 441 | [443](https://clerk.house.gov/evs/2009/roll443) | HR2892 | 113/318 | 113/313 | 0/5 |
| 111 / 1 | 2009-06-24 | 442 | [444](https://clerk.house.gov/evs/2009/roll444) | HR2892 | 110/322 | 110/317 | 0/5 |
| 111 / 1 | 2009-06-24 | 443 | [445](https://clerk.house.gov/evs/2009/roll445) | HR2892 | 82/348 | 82/343 | 0/5 |
| 111 / 1 | 2009-06-24 | 444 | [446](https://clerk.house.gov/evs/2009/roll446) | HR2892 | 114/317 | 114/312 | 0/5 |
| 111 / 1 | 2009-06-24 | 445 | [447](https://clerk.house.gov/evs/2009/roll447) | HR2892 | 110/318 | 110/313 | 0/5 |
| 111 / 1 | 2009-06-24 | 446 | [448](https://clerk.house.gov/evs/2009/roll448) | HR2892 | 112/320 | 112/315 | 0/5 |
| 111 / 1 | 2009-06-25 | 451 | [453](https://clerk.house.gov/evs/2009/roll453) | HR2647 | 138/278 | 136/274 | 2/4 |
| 111 / 1 | 2009-06-25 | 452 | [454](https://clerk.house.gov/evs/2009/roll454) | HR2647 | 224/190 | 218/190 | 6/0 |
| 111 / 1 | 2009-06-25 | 453 | [455](https://clerk.house.gov/evs/2009/roll455) | HR2647 | 171/244 | 171/238 | 0/6 |
| 111 / 1 | 2009-06-25 | 454 | [456](https://clerk.house.gov/evs/2009/roll456) | HR2647 | 186/226 | 186/220 | 0/6 |
| 111 / 1 | 2009-06-25 | 455 | [457](https://clerk.house.gov/evs/2009/roll457) | HR2647 | 224/193 | 218/193 | 6/0 |
| 111 / 1 | 2009-06-25 | 456 | [458](https://clerk.house.gov/evs/2009/roll458) | HR2647 | 416/0 | 410/0 | 6/0 |
| 111 / 1 | 2009-06-26 | 465 | [467](https://clerk.house.gov/evs/2009/roll467) | HR2996 | 202/225 | 202/221 | 0/4 |
| 111 / 1 | 2009-06-26 | 466 | [468](https://clerk.house.gov/evs/2009/roll468) | HR2996 | 169/259 | 169/254 | 0/5 |
| 111 / 1 | 2009-06-26 | 467 | [469](https://clerk.house.gov/evs/2009/roll469) | HR2996 | 170/261 | 170/257 | 0/4 |
| 111 / 1 | 2009-06-26 | 468 | [470](https://clerk.house.gov/evs/2009/roll470) | HR2996 | 123/305 | 123/299 | 0/6 |
| 111 / 1 | 2009-06-26 | 469 | [471](https://clerk.house.gov/evs/2009/roll471) | HR2996 | 122/309 | 122/303 | 0/6 |
| 111 / 1 | 2009-06-26 | 470 | [472](https://clerk.house.gov/evs/2009/roll472) | HR2996 | 122/301 | 122/295 | 0/6 |
| 111 / 1 | 2009-06-26 | 471 | [473](https://clerk.house.gov/evs/2009/roll473) | HR2996 | 131/296 | 131/290 | 0/6 |
| 111 / 1 | 2009-06-26 | 472 | [474](https://clerk.house.gov/evs/2009/roll474) | HR2996 | 114/317 | 114/311 | 0/6 |
| 111 / 1 | 2009-07-08 | 481 | [483](https://clerk.house.gov/evs/2009/roll483) | HR2965 | 427/4 | 422/4 | 5/0 |
| 111 / 1 | 2009-07-09 | 496 | [498](https://clerk.house.gov/evs/2009/roll498) | HR2997 | 266/161 | 260/161 | 6/0 |
| 111 / 1 | 2009-07-09 | 497 | [499](https://clerk.house.gov/evs/2009/roll499) | HR2997 | 404/27 | 398/27 | 6/0 |
| 111 / 1 | 2009-07-09 | 498 | [500](https://clerk.house.gov/evs/2009/roll500) | HR2997 | 426/3 | 421/3 | 5/0 |
| 111 / 1 | 2009-07-09 | 499 | [501](https://clerk.house.gov/evs/2009/roll501) | HR2997 | 135/292 | 135/287 | 0/5 |
| 111 / 1 | 2009-07-09 | 500 | [502](https://clerk.house.gov/evs/2009/roll502) | HR2997 | 185/248 | 185/243 | 0/5 |
| 111 / 1 | 2009-07-09 | 501 | [503](https://clerk.house.gov/evs/2009/roll503) | HR2997 | 122/307 | 122/301 | 0/6 |
| 111 / 1 | 2009-07-09 | 502 | [504](https://clerk.house.gov/evs/2009/roll504) | HR2997 | 111/320 | 111/314 | 0/6 |
| 111 / 1 | 2009-07-09 | 503 | [505](https://clerk.house.gov/evs/2009/roll505) | HR2997 | 115/319 | 115/313 | 0/6 |
| 111 / 1 | 2009-07-09 | 504 | [506](https://clerk.house.gov/evs/2009/roll506) | HR2997 | 103/328 | 103/322 | 0/6 |
| 111 / 1 | 2009-07-09 | 505 | [507](https://clerk.house.gov/evs/2009/roll507) | HR2997 | 97/333 | 97/327 | 0/6 |
| 111 / 1 | 2009-07-09 | 506 | [508](https://clerk.house.gov/evs/2009/roll508) | HR2997 | 140/292 | 140/287 | 0/5 |
| 111 / 1 | 2009-07-09 | 514 | [516](https://clerk.house.gov/evs/2009/roll516) | HR3081 | 261/168 | 255/168 | 6/0 |
| 111 / 1 | 2009-07-09 | 515 | [517](https://clerk.house.gov/evs/2009/roll517) | HR3081 | 156/271 | 156/265 | 0/6 |
| 111 / 1 | 2009-07-09 | 516 | [518](https://clerk.house.gov/evs/2009/roll518) | HR3081 | 172/259 | 172/253 | 0/6 |
| 111 / 1 | 2009-07-09 | 517 | [519](https://clerk.house.gov/evs/2009/roll519) | HR3081 | 297/135 | 295/131 | 2/4 |
| 111 / 1 | 2009-07-09 | 518 | [520](https://clerk.house.gov/evs/2009/roll520) | HR3081 | 174/256 | 174/250 | 0/6 |
| 111 / 1 | 2009-07-09 | 519 | [521](https://clerk.house.gov/evs/2009/roll521) | HR3081 | 429/2 | 423/2 | 6/0 |
| 111 / 1 | 2009-07-09 | 520 | [522](https://clerk.house.gov/evs/2009/roll522) | HR3081 | 164/268 | 164/262 | 0/6 |
| 111 / 1 | 2009-07-10 | 526 | [528](https://clerk.house.gov/evs/2009/roll528) | HR3082 | 62/358 | 62/354 | 0/4 |
| 111 / 1 | 2009-07-15 | 541 | [543](https://clerk.house.gov/evs/2009/roll543) | HR3183 | 261/172 | 257/172 | 4/0 |
| 111 / 1 | 2009-07-15 | 542 | [544](https://clerk.house.gov/evs/2009/roll544) | HR3183 | 362/69 | 357/69 | 5/0 |
| 111 / 1 | 2009-07-15 | 543 | [545](https://clerk.house.gov/evs/2009/roll545) | HR3183 | 432/0 | 427/0 | 5/0 |
| 111 / 1 | 2009-07-15 | 544 | [546](https://clerk.house.gov/evs/2009/roll546) | HR3183 | 429/4 | 425/4 | 4/0 |
| 111 / 1 | 2009-07-15 | 545 | [547](https://clerk.house.gov/evs/2009/roll547) | HR3183 | 431/1 | 426/1 | 5/0 |
| 111 / 1 | 2009-07-16 | 553 | [555](https://clerk.house.gov/evs/2009/roll555) | HR3170 | 146/279 | 146/276 | 0/3 |
| 111 / 1 | 2009-07-16 | 554 | [556](https://clerk.house.gov/evs/2009/roll556) | HR3170 | 172/250 | 172/247 | 0/3 |
| 111 / 1 | 2009-07-16 | 555 | [557](https://clerk.house.gov/evs/2009/roll557) | HR3170 | 184/247 | 184/243 | 0/4 |
| 111 / 1 | 2009-07-16 | 556 | [558](https://clerk.house.gov/evs/2009/roll558) | HR3170 | 149/282 | 149/278 | 0/4 |
| 111 / 1 | 2009-07-16 | 557 | [559](https://clerk.house.gov/evs/2009/roll559) | HR3170 | 89/342 | 89/338 | 0/4 |
| 111 / 1 | 2009-07-16 | 558 | [560](https://clerk.house.gov/evs/2009/roll560) | HR3170 | 115/314 | 115/310 | 0/4 |
| 111 / 1 | 2009-07-16 | 559 | [561](https://clerk.house.gov/evs/2009/roll561) | HR3170 | 94/336 | 94/332 | 0/4 |
| 111 / 1 | 2009-07-16 | 560 | [562](https://clerk.house.gov/evs/2009/roll562) | HR3170 | 93/337 | 93/333 | 0/4 |
| 111 / 1 | 2009-07-16 | 561 | [563](https://clerk.house.gov/evs/2009/roll563) | HR3170 | 114/318 | 114/314 | 0/4 |
| 111 / 1 | 2009-07-16 | 562 | [564](https://clerk.house.gov/evs/2009/roll564) | HR3170 | 102/326 | 102/322 | 0/4 |
| 111 / 1 | 2009-07-16 | 563 | [565](https://clerk.house.gov/evs/2009/roll565) | HR3170 | 120/311 | 120/308 | 0/3 |
| 111 / 1 | 2009-07-16 | 564 | [566](https://clerk.house.gov/evs/2009/roll566) | HR3170 | 119/312 | 119/309 | 0/3 |
| 111 / 1 | 2009-07-16 | 565 | [567](https://clerk.house.gov/evs/2009/roll567) | HR3170 | 99/332 | 99/328 | 0/4 |
| 111 / 1 | 2009-07-16 | 566 | [568](https://clerk.house.gov/evs/2009/roll568) | HR3170 | 104/325 | 104/321 | 0/4 |
| 111 / 1 | 2009-07-16 | 567 | [569](https://clerk.house.gov/evs/2009/roll569) | HR3170 | 74/356 | 74/352 | 0/4 |
| 111 / 1 | 2009-07-17 | 576 | [578](https://clerk.house.gov/evs/2009/roll578) | HR3183 | 424/0 | 421/0 | 3/0 |
| 111 / 1 | 2009-07-17 | 577 | [579](https://clerk.house.gov/evs/2009/roll579) | HR3183 | 423/1 | 420/1 | 3/0 |
| 111 / 1 | 2009-07-17 | 578 | [580](https://clerk.house.gov/evs/2009/roll580) | HR3183 | 167/259 | 167/256 | 0/3 |
| 111 / 1 | 2009-07-17 | 579 | [581](https://clerk.house.gov/evs/2009/roll581) | HR3183 | 121/303 | 121/300 | 0/3 |
| 111 / 1 | 2009-07-17 | 580 | [582](https://clerk.house.gov/evs/2009/roll582) | HR3183 | 89/338 | 89/335 | 0/3 |
| 111 / 1 | 2009-07-17 | 581 | [583](https://clerk.house.gov/evs/2009/roll583) | HR3183 | 89/335 | 89/332 | 0/3 |
| 111 / 1 | 2009-07-17 | 582 | [584](https://clerk.house.gov/evs/2009/roll584) | HR3183 | 102/318 | 102/315 | 0/3 |
| 111 / 1 | 2009-07-17 | 583 | [585](https://clerk.house.gov/evs/2009/roll585) | HR3183 | 125/301 | 125/298 | 0/3 |
| 111 / 1 | 2009-07-17 | 584 | [586](https://clerk.house.gov/evs/2009/roll586) | HR3183 | 81/341 | 81/338 | 0/3 |
| 111 / 1 | 2009-07-17 | 585 | [587](https://clerk.house.gov/evs/2009/roll587) | HR3183 | 111/316 | 111/313 | 0/3 |
| 111 / 1 | 2009-07-17 | 586 | [588](https://clerk.house.gov/evs/2009/roll588) | HR3183 | 133/290 | 133/287 | 0/3 |
| 111 / 1 | 2009-07-17 | 587 | [589](https://clerk.house.gov/evs/2009/roll589) | HR3183 | 128/299 | 128/296 | 0/3 |
| 111 / 1 | 2009-07-17 | 588 | [590](https://clerk.house.gov/evs/2009/roll590) | HR3183 | 119/308 | 119/305 | 0/3 |
| 111 / 1 | 2009-07-23 | 618 | [620](https://clerk.house.gov/evs/2009/roll620) | HR3288 | 152/276 | 152/270 | 0/6 |
| 111 / 1 | 2009-07-23 | 619 | [621](https://clerk.house.gov/evs/2009/roll621) | HR3288 | 136/284 | 136/278 | 0/6 |
| 111 / 1 | 2009-07-23 | 620 | [622](https://clerk.house.gov/evs/2009/roll622) | HR3288 | 116/313 | 116/307 | 0/6 |
| 111 / 1 | 2009-07-23 | 621 | [623](https://clerk.house.gov/evs/2009/roll623) | HR3288 | 181/252 | 181/246 | 0/6 |
| 111 / 1 | 2009-07-23 | 622 | [624](https://clerk.house.gov/evs/2009/roll624) | HR3288 | 145/287 | 145/281 | 0/6 |
| 111 / 1 | 2009-07-23 | 623 | [625](https://clerk.house.gov/evs/2009/roll625) | HR3288 | 166/267 | 166/261 | 0/6 |
| 111 / 1 | 2009-07-23 | 624 | [626](https://clerk.house.gov/evs/2009/roll626) | HR3288 | 152/279 | 152/273 | 0/6 |
| 111 / 1 | 2009-07-23 | 625 | [627](https://clerk.house.gov/evs/2009/roll627) | HR3288 | 108/327 | 108/321 | 0/6 |
| 111 / 1 | 2009-07-23 | 626 | [628](https://clerk.house.gov/evs/2009/roll628) | HR3288 | 105/328 | 105/322 | 0/6 |
| 111 / 1 | 2009-07-23 | 627 | [629](https://clerk.house.gov/evs/2009/roll629) | HR3288 | 124/310 | 124/304 | 0/6 |
| 111 / 1 | 2009-07-23 | 628 | [630](https://clerk.house.gov/evs/2009/roll630) | HR3288 | 125/310 | 125/304 | 0/6 |
| 111 / 1 | 2009-07-23 | 629 | [631](https://clerk.house.gov/evs/2009/roll631) | HR3288 | 98/331 | 98/325 | 0/6 |
| 111 / 1 | 2009-07-23 | 630 | [632](https://clerk.house.gov/evs/2009/roll632) | HR3288 | 105/329 | 105/323 | 0/6 |
| 111 / 1 | 2009-07-23 | 631 | [633](https://clerk.house.gov/evs/2009/roll633) | HR3288 | 105/329 | 105/324 | 0/5 |
| 111 / 1 | 2009-07-23 | 632 | [634](https://clerk.house.gov/evs/2009/roll634) | HR3288 | 124/309 | 124/303 | 0/6 |
| 111 / 1 | 2009-07-23 | 633 | [635](https://clerk.house.gov/evs/2009/roll635) | HR3288 | 109/326 | 109/320 | 0/6 |
| 111 / 1 | 2009-07-24 | 639 | [641](https://clerk.house.gov/evs/2009/roll641) | HR3293 | 284/137 | 280/137 | 4/0 |
| 111 / 1 | 2009-07-24 | 640 | [642](https://clerk.house.gov/evs/2009/roll642) | HR3293 | 211/218 | 211/213 | 0/5 |
| 111 / 1 | 2009-07-24 | 641 | [643](https://clerk.house.gov/evs/2009/roll643) | HR3293 | 183/247 | 182/242 | 1/5 |
| 111 / 1 | 2009-07-24 | 642 | [644](https://clerk.house.gov/evs/2009/roll644) | HR3293 | 199/229 | 199/223 | 0/6 |
| 111 / 1 | 2009-07-30 | 659 | [661](https://clerk.house.gov/evs/2009/roll661) | HR3326 | 269/165 | 264/165 | 5/0 |
| 111 / 1 | 2009-07-30 | 660 | [662](https://clerk.house.gov/evs/2009/roll662) | HR3326 | 48/373 | 48/367 | 0/6 |
| 111 / 1 | 2009-07-30 | 661 | [663](https://clerk.house.gov/evs/2009/roll663) | HR3326 | 124/307 | 122/303 | 2/4 |
| 111 / 1 | 2009-07-30 | 662 | [664](https://clerk.house.gov/evs/2009/roll664) | HR3326 | 77/347 | 77/341 | 0/6 |
| 111 / 1 | 2009-07-30 | 663 | [665](https://clerk.house.gov/evs/2009/roll665) | HR3326 | 69/351 | 69/345 | 0/6 |
| 111 / 1 | 2009-07-30 | 664 | [666](https://clerk.house.gov/evs/2009/roll666) | HR3326 | 76/350 | 76/344 | 0/6 |
| 111 / 1 | 2009-07-30 | 665 | [667](https://clerk.house.gov/evs/2009/roll667) | HR3326 | 82/341 | 82/335 | 0/6 |
| 111 / 1 | 2009-07-30 | 666 | [668](https://clerk.house.gov/evs/2009/roll668) | HR3326 | 78/348 | 78/342 | 0/6 |
| 111 / 1 | 2009-07-30 | 667 | [669](https://clerk.house.gov/evs/2009/roll669) | HR3326 | 83/338 | 83/332 | 0/6 |
| 111 / 1 | 2009-07-30 | 668 | [670](https://clerk.house.gov/evs/2009/roll670) | HR3326 | 118/304 | 118/298 | 0/6 |
| 111 / 1 | 2009-07-30 | 669 | [671](https://clerk.house.gov/evs/2009/roll671) | HR3326 | 82/342 | 82/336 | 0/6 |
| 111 / 1 | 2009-07-30 | 670 | [672](https://clerk.house.gov/evs/2009/roll672) | HR3326 | 81/353 | 81/348 | 0/5 |
| 111 / 1 | 2009-07-30 | 671 | [673](https://clerk.house.gov/evs/2009/roll673) | HR3326 | 99/338 | 99/332 | 0/6 |
| 111 / 1 | 2009-09-16 | 703 | [705](https://clerk.house.gov/evs/2009/roll705) | HR3246 | 179/253 | 179/247 | 0/6 |
| 111 / 1 | 2009-09-16 | 704 | [706](https://clerk.house.gov/evs/2009/roll706) | HR3246 | 369/62 | 363/62 | 6/0 |
| 111 / 1 | 2009-09-16 | 705 | [707](https://clerk.house.gov/evs/2009/roll707) | HR3246 | 416/14 | 410/14 | 6/0 |
| 111 / 1 | 2009-09-17 | 708 | [710](https://clerk.house.gov/evs/2009/roll710) | HR3221 | 161/262 | 161/257 | 0/5 |
| 111 / 1 | 2009-09-17 | 709 | [711](https://clerk.house.gov/evs/2009/roll711) | HR3221 | 167/251 | 167/245 | 0/6 |
| 111 / 1 | 2009-09-17 | 710 | [712](https://clerk.house.gov/evs/2009/roll712) | HR3221 | 126/301 | 126/295 | 0/6 |
| 111 / 1 | 2009-09-17 | 711 | [713](https://clerk.house.gov/evs/2009/roll713) | HR3221 | 428/2 | 422/2 | 6/0 |
| 111 / 1 | 2009-09-17 | 712 | [714](https://clerk.house.gov/evs/2009/roll714) | HR3221 | 428/0 | 422/0 | 6/0 |
| 111 / 1 | 2009-09-17 | 713 | [715](https://clerk.house.gov/evs/2009/roll715) | HR3221 | 425/5 | 419/5 | 6/0 |
| 111 / 1 | 2009-09-17 | 714 | [716](https://clerk.house.gov/evs/2009/roll716) | HR3221 | 425/0 | 419/0 | 6/0 |
| 111 / 1 | 2009-09-17 | 715 | [717](https://clerk.house.gov/evs/2009/roll717) | HR3221 | 165/265 | 165/259 | 0/6 |
| 111 / 1 | 2009-10-22 | 799 | [801](https://clerk.house.gov/evs/2009/roll801) | HR3585 | 162/256 | 162/251 | 0/5 |
| 111 / 1 | 2009-10-22 | 800 | [802](https://clerk.house.gov/evs/2009/roll802) | HR3585 | 395/24 | 391/24 | 4/0 |
| 111 / 1 | 2009-10-22 | 801 | [803](https://clerk.house.gov/evs/2009/roll803) | HR3585 | 414/5 | 409/5 | 5/0 |
| 111 / 1 | 2009-10-22 | 802 | [804](https://clerk.house.gov/evs/2009/roll804) | HR3585 | 407/9 | 402/9 | 5/0 |
| 111 / 1 | 2009-10-22 | 803 | [805](https://clerk.house.gov/evs/2009/roll805) | HR3585 | 420/0 | 415/0 | 5/0 |
| 111 / 1 | 2009-10-22 | 804 | [806](https://clerk.house.gov/evs/2009/roll806) | HR3585 | 410/6 | 405/6 | 5/0 |
| 111 / 1 | 2009-10-23 | 810 | [812](https://clerk.house.gov/evs/2009/roll812) | HR3619 | 398/0 | 393/0 | 5/0 |
| 111 / 1 | 2009-10-29 | 826 | [828](https://clerk.house.gov/evs/2009/roll828) | HR3854 | 370/55 | 365/54 | 5/1 |
| 111 / 1 | 2009-11-04 | 843 | [845](https://clerk.house.gov/evs/2009/roll845) | HR3639 | 427/0 | 423/0 | 4/0 |
| 111 / 1 | 2009-11-04 | 844 | [846](https://clerk.house.gov/evs/2009/roll846) | HR3639 | 427/0 | 422/0 | 5/0 |
| 111 / 1 | 2009-11-04 | 845 | [847](https://clerk.house.gov/evs/2009/roll847) | HR3639 | 251/174 | 246/174 | 5/0 |
| 111 / 1 | 2009-11-04 | 846 | [848](https://clerk.house.gov/evs/2009/roll848) | HR3639 | 353/71 | 348/71 | 5/0 |
| 111 / 1 | 2009-11-04 | 847 | [849](https://clerk.house.gov/evs/2009/roll849) | HR3639 | 249/173 | 244/173 | 5/0 |
| 111 / 1 | 2009-11-06 | 867 | [869](https://clerk.house.gov/evs/2009/roll869) | HR2868 | 253/168 | 249/168 | 4/0 |
| 111 / 1 | 2009-11-06 | 868 | [870](https://clerk.house.gov/evs/2009/roll870) | HR2868 | 165/262 | 165/257 | 0/5 |
| 111 / 1 | 2009-11-06 | 869 | [871](https://clerk.house.gov/evs/2009/roll871) | HR2868 | 186/241 | 186/236 | 0/5 |
| 111 / 1 | 2009-11-06 | 870 | [872](https://clerk.house.gov/evs/2009/roll872) | HR2868 | 193/236 | 193/231 | 0/5 |
| 111 / 1 | 2009-11-06 | 871 | [873](https://clerk.house.gov/evs/2009/roll873) | HR2868 | 196/232 | 196/227 | 0/5 |
| 111 / 1 | 2009-11-18 | 897 | [899](https://clerk.house.gov/evs/2009/roll899) | HR3791 | 358/75 | 353/75 | 5/0 |
| 111 / 1 | 2009-11-18 | 898 | [900](https://clerk.house.gov/evs/2009/roll900) | HR3791 | 371/63 | 367/62 | 4/1 |
| 111 / 1 | 2009-12-10 | 951 | [953](https://clerk.house.gov/evs/2009/roll953) | HR4173 | 240/182 | 235/182 | 5/0 |
| 111 / 1 | 2009-12-10 | 952 | [954](https://clerk.house.gov/evs/2009/roll954) | HR4173 | 172/257 | 172/252 | 0/5 |
| 111 / 1 | 2009-12-10 | 953 | [955](https://clerk.house.gov/evs/2009/roll955) | HR4173 | 228/202 | 223/202 | 5/0 |
| 111 / 1 | 2009-12-10 | 954 | [956](https://clerk.house.gov/evs/2009/roll956) | HR4173 | 304/124 | 303/120 | 1/4 |
| 111 / 1 | 2009-12-10 | 955 | [957](https://clerk.house.gov/evs/2009/roll957) | HR4173 | 150/280 | 145/280 | 5/0 |
| 111 / 1 | 2009-12-10 | 956 | [958](https://clerk.house.gov/evs/2009/roll958) | HR4173 | 98/330 | 95/328 | 3/2 |
| 111 / 1 | 2009-12-10 | 957 | [959](https://clerk.house.gov/evs/2009/roll959) | HR4173 | 150/279 | 145/279 | 5/0 |
| 111 / 1 | 2009-12-11 | 958 | [960](https://clerk.house.gov/evs/2009/roll960) | HR4173 | 153/271 | 151/270 | 2/1 |
| 111 / 1 | 2009-12-11 | 959 | [961](https://clerk.house.gov/evs/2009/roll961) | HR4173 | 166/259 | 166/256 | 0/3 |
| 111 / 1 | 2009-12-11 | 960 | [962](https://clerk.house.gov/evs/2009/roll962) | HR4173 | 228/198 | 225/198 | 3/0 |
| 111 / 1 | 2009-12-11 | 961 | [963](https://clerk.house.gov/evs/2009/roll963) | HR4173 | 188/241 | 185/241 | 3/0 |
| 111 / 1 | 2009-12-11 | 962 | [964](https://clerk.house.gov/evs/2009/roll964) | HR4173 | 277/149 | 274/149 | 3/0 |
| 111 / 1 | 2009-12-11 | 963 | [965](https://clerk.house.gov/evs/2009/roll965) | HR4173 | 208/223 | 208/220 | 0/3 |
| 111 / 1 | 2009-12-11 | 964 | [966](https://clerk.house.gov/evs/2009/roll966) | HR4173 | 175/251 | 175/248 | 0/3 |
| 111 / 2 | 2010-02-03 | 1020 | [34](https://clerk.house.gov/evs/2010/roll034) | HR4061 | 417/5 | 412/5 | 5/0 |
| 111 / 2 | 2010-02-03 | 1021 | [35](https://clerk.house.gov/evs/2010/roll035) | HR4061 | 396/31 | 391/31 | 5/0 |
| 111 / 2 | 2010-02-03 | 1022 | [36](https://clerk.house.gov/evs/2010/roll036) | HR4061 | 419/3 | 414/3 | 5/0 |
| 111 / 2 | 2010-02-03 | 1023 | [37](https://clerk.house.gov/evs/2010/roll037) | HR4061 | 416/4 | 412/4 | 4/0 |
| 111 / 2 | 2010-02-03 | 1024 | [38](https://clerk.house.gov/evs/2010/roll038) | HR4061 | 417/4 | 412/4 | 5/0 |
| 111 / 2 | 2010-02-04 | 1025 | [39](https://clerk.house.gov/evs/2010/roll039) | HR4061 | 424/0 | 418/0 | 6/0 |
| 111 / 2 | 2010-02-04 | 1026 | [40](https://clerk.house.gov/evs/2010/roll040) | HR4061 | 419/4 | 413/4 | 6/0 |
| 111 / 2 | 2010-02-04 | 1027 | [41](https://clerk.house.gov/evs/2010/roll041) | HR4061 | 423/6 | 417/6 | 6/0 |
| 111 / 2 | 2010-02-04 | 1028 | [42](https://clerk.house.gov/evs/2010/roll042) | HR4061 | 430/0 | 424/0 | 6/0 |
| 111 / 2 | 2010-02-26 | 1055 | [69](https://clerk.house.gov/evs/2010/roll069) | HR2701 | 246/166 | 241/166 | 5/0 |
| 111 / 2 | 2010-02-26 | 1056 | [70](https://clerk.house.gov/evs/2010/roll070) | HR2701 | 401/11 | 396/11 | 5/0 |
| 111 / 2 | 2010-02-26 | 1057 | [71](https://clerk.house.gov/evs/2010/roll071) | HR2701 | 410/1 | 405/1 | 5/0 |
| 111 / 2 | 2010-04-15 | 1192 | [207](https://clerk.house.gov/evs/2010/roll207) | HR4715 | 294/109 | 291/109 | 3/0 |
| 111 / 2 | 2010-04-28 | 1212 | [227](https://clerk.house.gov/evs/2010/roll227) | HR5013 | 416/0 | 411/0 | 5/0 |
| 111 / 2 | 2010-04-28 | 1213 | [228](https://clerk.house.gov/evs/2010/roll228) | HR5013 | 417/2 | 412/2 | 5/0 |
| 111 / 2 | 2010-04-29 | 1219 | [234](https://clerk.house.gov/evs/2010/roll234) | HR2499 | 223/179 | 222/175 | 1/4 |
| 111 / 2 | 2010-04-29 | 1220 | [235](https://clerk.house.gov/evs/2010/roll235) | HR2499 | 164/236 | 163/232 | 1/4 |
| 111 / 2 | 2010-04-29 | 1221 | [236](https://clerk.house.gov/evs/2010/roll236) | HR2499 | 13/386 | 13/381 | 0/5 |
| 111 / 2 | 2010-04-29 | 1222 | [237](https://clerk.house.gov/evs/2010/roll237) | HR2499 | 301/100 | 297/99 | 4/1 |
| 111 / 2 | 2010-04-29 | 1223 | [238](https://clerk.house.gov/evs/2010/roll238) | HR2499 | 11/387 | 11/382 | 0/5 |
| 111 / 2 | 2010-04-29 | 1224 | [239](https://clerk.house.gov/evs/2010/roll239) | HR2499 | 112/285 | 111/281 | 1/4 |
| 111 / 2 | 2010-04-29 | 1225 | [240](https://clerk.house.gov/evs/2010/roll240) | HR2499 | 171/223 | 171/219 | 0/4 |
| 111 / 2 | 2010-05-06 | 1237 | [252](https://clerk.house.gov/evs/2010/roll252) | HR5019 | 180/237 | 180/232 | 0/5 |
| 111 / 2 | 2010-05-06 | 1238 | [253](https://clerk.house.gov/evs/2010/roll253) | HR5019 | 190/228 | 190/223 | 0/5 |
| 111 / 2 | 2010-05-12 | 1247 | [262](https://clerk.house.gov/evs/2010/roll262) | HR5116 | 417/6 | 411/6 | 6/0 |
| 111 / 2 | 2010-05-12 | 1248 | [263](https://clerk.house.gov/evs/2010/roll263) | HR5116 | 163/258 | 163/252 | 0/6 |
| 111 / 2 | 2010-05-12 | 1249 | [264](https://clerk.house.gov/evs/2010/roll264) | HR5116 | 254/173 | 248/173 | 6/0 |
| 111 / 2 | 2010-05-12 | 1250 | [265](https://clerk.house.gov/evs/2010/roll265) | HR5116 | 250/174 | 244/174 | 6/0 |
| 111 / 2 | 2010-05-12 | 1251 | [266](https://clerk.house.gov/evs/2010/roll266) | HR5116 | 413/10 | 407/10 | 6/0 |
| 111 / 2 | 2010-05-13 | 1252 | [267](https://clerk.house.gov/evs/2010/roll267) | HR5116 | 248/171 | 243/171 | 5/0 |
| 111 / 2 | 2010-05-13 | 1253 | [268](https://clerk.house.gov/evs/2010/roll268) | HR5116 | 419/0 | 414/0 | 5/0 |
| 111 / 2 | 2010-05-13 | 1254 | [269](https://clerk.house.gov/evs/2010/roll269) | HR5116 | 419/0 | 414/0 | 5/0 |
| 111 / 2 | 2010-05-27 | 1295 | [310](https://clerk.house.gov/evs/2010/roll310) | HR5136 | 421/0 | 417/0 | 4/0 |
| 111 / 2 | 2010-05-27 | 1296 | [311](https://clerk.house.gov/evs/2010/roll311) | HR5136 | 423/0 | 419/0 | 4/0 |
| 111 / 2 | 2010-05-27 | 1297 | [312](https://clerk.house.gov/evs/2010/roll312) | HR5136 | 341/85 | 337/85 | 4/0 |
| 111 / 2 | 2010-05-27 | 1298 | [313](https://clerk.house.gov/evs/2010/roll313) | HR5136 | 410/8 | 406/8 | 4/0 |
| 111 / 2 | 2010-05-27 | 1299 | [314](https://clerk.house.gov/evs/2010/roll314) | HR5136 | 372/52 | 368/52 | 4/0 |
| 111 / 2 | 2010-05-27 | 1300 | [315](https://clerk.house.gov/evs/2010/roll315) | HR5136 | 218/210 | 214/210 | 4/0 |
| 111 / 2 | 2010-05-27 | 1301 | [316](https://clerk.house.gov/evs/2010/roll316) | HR5136 | 193/231 | 191/229 | 2/2 |
| 111 / 2 | 2010-05-27 | 1302 | [317](https://clerk.house.gov/evs/2010/roll317) | HR5136 | 234/194 | 230/194 | 4/0 |
| 111 / 2 | 2010-05-27 | 1303 | [318](https://clerk.house.gov/evs/2010/roll318) | HR5136 | 253/172 | 249/172 | 4/0 |
| 111 / 2 | 2010-05-28 | 1318 | [333](https://clerk.house.gov/evs/2010/roll333) | HR5136 | 416/1 | 414/1 | 2/0 |
| 111 / 2 | 2010-06-10 | 1332 | [347](https://clerk.house.gov/evs/2010/roll347) | HR5072 | 417/3 | 412/3 | 5/0 |
| 111 / 2 | 2010-06-10 | 1333 | [348](https://clerk.house.gov/evs/2010/roll348) | HR5072 | 131/289 | 131/284 | 0/5 |
| 111 / 2 | 2010-06-10 | 1334 | [349](https://clerk.house.gov/evs/2010/roll349) | HR5072 | 106/316 | 106/311 | 0/5 |
| 111 / 2 | 2010-06-10 | 1335 | [350](https://clerk.house.gov/evs/2010/roll350) | HR5072 | 121/301 | 121/295 | 0/6 |
| 111 / 2 | 2010-06-10 | 1336 | [351](https://clerk.house.gov/evs/2010/roll351) | HR5072 | 420/4 | 414/4 | 6/0 |
| 111 / 2 | 2010-06-10 | 1337 | [352](https://clerk.house.gov/evs/2010/roll352) | HR5072 | 416/0 | 410/0 | 6/0 |
| 111 / 2 | 2010-06-17 | 1356 | [371](https://clerk.house.gov/evs/2010/roll371) | HR5297 | 420/0 | 414/0 | 6/0 |
| 111 / 2 | 2010-06-17 | 1357 | [372](https://clerk.house.gov/evs/2010/roll372) | HR5297 | 414/0 | 408/0 | 6/0 |
| 111 / 2 | 2010-06-17 | 1358 | [373](https://clerk.house.gov/evs/2010/roll373) | HR5297 | 418/3 | 413/3 | 5/0 |
| 111 / 2 | 2010-06-24 | 1373 | [388](https://clerk.house.gov/evs/2010/roll388) | HR5175 | 57/369 | 57/365 | 0/4 |
| 111 / 2 | 2010-06-24 | 1374 | [389](https://clerk.house.gov/evs/2010/roll389) | HR5175 | 274/152 | 270/152 | 4/0 |
| 111 / 2 | 2010-07-15 | 1427 | [444](https://clerk.house.gov/evs/2010/roll444) | HR5114 | 423/3 | 417/3 | 6/0 |
| 111 / 2 | 2010-07-15 | 1428 | [445](https://clerk.house.gov/evs/2010/roll445) | HR5114 | 421/0 | 415/0 | 6/0 |
| 111 / 2 | 2010-07-28 | 1463 | [480](https://clerk.house.gov/evs/2010/roll480) | HR5822 | 353/69 | 353/64 | 0/5 |
| 111 / 2 | 2010-07-28 | 1464 | [481](https://clerk.house.gov/evs/2010/roll481) | HR5822 | 128/296 | 128/291 | 0/5 |
| 111 / 2 | 2010-07-29 | 1471 | [488](https://clerk.house.gov/evs/2010/roll488) | HR5850 | 206/217 | 206/211 | 0/6 |
| 111 / 2 | 2010-07-29 | 1472 | [489](https://clerk.house.gov/evs/2010/roll489) | HR5850 | 197/225 | 197/219 | 0/6 |
| 111 / 2 | 2010-07-29 | 1473 | [490](https://clerk.house.gov/evs/2010/roll490) | HR5850 | 169/252 | 169/246 | 0/6 |
| 111 / 2 | 2010-07-29 | 1475 | [492](https://clerk.house.gov/evs/2010/roll492) | HR5850 | 177/247 | 177/241 | 0/6 |
| 111 / 2 | 2010-07-29 | 1476 | [493](https://clerk.house.gov/evs/2010/roll493) | HR5850 | 159/265 | 159/259 | 0/6 |
| 111 / 2 | 2010-07-29 | 1477 | [494](https://clerk.house.gov/evs/2010/roll494) | HR5850 | 129/293 | 129/287 | 0/6 |
| 111 / 2 | 2010-07-29 | 1478 | [495](https://clerk.house.gov/evs/2010/roll495) | HR5850 | 163/260 | 163/254 | 0/6 |
| 111 / 2 | 2010-07-29 | 1479 | [496](https://clerk.house.gov/evs/2010/roll496) | HR5850 | 157/267 | 157/261 | 0/6 |
| 111 / 2 | 2010-07-29 | 1480 | [497](https://clerk.house.gov/evs/2010/roll497) | HR5850 | 165/258 | 165/252 | 0/6 |
| 111 / 2 | 2010-07-29 | 1481 | [498](https://clerk.house.gov/evs/2010/roll498) | HR5850 | 159/264 | 159/258 | 0/6 |
| 111 / 2 | 2010-07-30 | 1490 | [507](https://clerk.house.gov/evs/2010/roll507) | HR3534 | 250/161 | 246/161 | 4/0 |
| 111 / 2 | 2010-07-30 | 1491 | [508](https://clerk.house.gov/evs/2010/roll508) | HR3534 | 404/1 | 400/1 | 4/0 |
| 111 / 2 | 2010-07-30 | 1492 | [509](https://clerk.house.gov/evs/2010/roll509) | HR3534 | 399/8 | 395/8 | 4/0 |
| 111 / 2 | 2010-07-30 | 1493 | [510](https://clerk.house.gov/evs/2010/roll510) | HR3534 | 258/149 | 254/149 | 4/0 |
| 111 / 2 | 2010-07-30 | 1494 | [511](https://clerk.house.gov/evs/2010/roll511) | HR3534 | 216/195 | 212/195 | 4/0 |
| 111 / 2 | 2010-09-16 | 1512 | [529](https://clerk.house.gov/evs/2010/roll529) | HR4785 | 402/0 | 398/0 | 4/0 |
| 111 / 2 | 2010-12-16 | 1629 | [646](https://clerk.house.gov/evs/2010/roll646) | HR4853 | 194/233 | 189/233 | 5/0 |

</details>
