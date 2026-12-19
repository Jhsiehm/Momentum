# Standing committee chairs and bill sponsorship, December 18, 2026

**Bills sponsored by a chair of an initial referral panel more often recorded passage in the originating chamber within the next 90 days.** In Congresses 115–118 the observed figures were 221/1,588 (13.92%) for chair sponsors and 1,113/48,857 (2.28%) for known nonchairs. Another 102/2,737 (3.73%) had unresolved chair status. After matching by Congress, chamber, sponsor party, year within the Congress and policy, comparable chair bills recorded 13.98% against a peer rate of 2.77%, a difference of 11.21 percentage points. Committee chairs can sponsor bills that already have leadership support, agreement or a procedural route. These counts cannot distinguish those explanations from the effect of holding a chair.

## Scope and measurements

This is a retrospective descriptive extension of the [stage study](../../research/STAGE_TRENDS_20261218.md) under a [separate local analysis plan](../../research/STAGE_CORRELATES_20261218.md). The question is whether a sponsor who chairs an origin-chamber committee named on the introduction date has a higher recorded 90-day advancement frequency. The stage, policy, roster and source formats were exposed during development. No blinded registration, fitted model, predictive test, forecast issuance, qualification of negative labels, independent human adjudication or change to the passage protocol occurred. There is no prior model score or before/after test to compare. We did not estimate timing or cost.

We used the first source-9 House 8000 or Senate 17000 action for passage of the sponsor's own bill in its chamber of origin. Time zero is **the end of the introduction date**, distinct from Passage90's day-30 checkpoint. Days 1–90 inclusive count as events. Of 56,626 H.R. and S. inventory records, exclusions comprised 20 reserved numbers, 131 same-day advances and 3,293 with insufficient time before Congress end, leaving 53,182. We found 1,436 recorded events. No recognized event in the window is an observed count of zero, without certification of complete historical coverage. The aggregate denominator includes every eligible introduction, including those with unknown chair status.

Each eligible bill appears once. The [extractor](../../../scripts/stage_trends.py) uses same-date top-level committee activity named “Referred to” or “Reported original measure” in the chamber of origin, ignoring capitalization. We compared each committee code with the sponsor's Bioguide ID, using the [annual map](2026-12-18-stage-chairs-by-year.json) plus [dated overrides](2026-12-18-stage-chair-transitions.json). A positive requires a match on any initial panel. A negative requires a known sponsor and one or more initial panels with complete role coverage and no match. A chair of an unrelated panel is not a positive. This rule does not measure subcommittee roles, rank, referrals after the first day, influence through a different committee, or leadership outside the 36 standing panels.

| Congress | Chair events / bills | Nonchair events / bills | Unknown events / bills | Matched chair events / bills | Weighted peer rate | Matched difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 115 | 64 / 298 | 442 / 9,792 | 20 / 459 | 64 / 297 | 5.57% | +15.98 pp |
| 116 | 61 / 404 | 263 / 12,196 | 38 / 677 | 61 / 404 | 2.51% | +12.58 pp |
| 117 | 53 / 478 | 249 / 12,980 | 24 / 697 | 53 / 478 | 2.32% | +8.77 pp |
| 118 | 43 / 408 | 159 / 13,889 | 20 / 904 | 43 / 402 | 1.50% | +9.20 pp |
| Total | 221 / 1,588 | 1,113 / 48,857 | 102 / 2,737 | 221 / 1,581 | 2.77% | +11.21 pp |

House chair sponsors had 179/752 events and nonchairs 966/32,423, with 75/1,400 unknown. Senate chair sponsors had 42/836 events and nonchairs 147/16,434, with 27/1,337 unknown. The original grouped 95% Wilson intervals are 12.30–15.71% for all chair bills, 2.15–2.41% for nonchair bills and 3.08–4.50% for unknown. They ignore repeated sponsors, related bills, shared sessions, source errors and multiple comparisons. No matched uncertainty interval was estimated. Do not read the difference as a causal effect.

The [comparison](../../../scripts/stage_correlates.py) uses exact Congress × chamber × recorded party × session year × broad policy groups. There were 1,129 nonempty groups among known roles. Of these, 359 contained both groups. For each comparable chair-sponsored bill we assigned the nonchair event proportion of its group, then averaged over those 1,581 bills. The resulting 43.8156 expected events divided by 1,581 gives 2.7714%. The underlying peer pool was 707/23,550. Its crude rate has different weights. None of the seven unmatched chair bills advanced within the window. They were s1426-115, s1664-118, s2488-118, s3947-118, s4003-118, s4289-118 and s567-118. Matching does not account for specific committee jurisdiction, sponsor experience, bill content, calendar priority, bill families or other confounding.

### Coverage and reviewed exceptions

- Known chair status covered 50,445/53,182 eligible bills (94.85%). Unknown cases break down into 1,602 with a date exclusion, 563 lacking a same-date origin referral and 572 with an uncovered committee. These reasons are mutually exclusive in the [reviewer](../../../scripts/stage_chairs_review.py). The date exclusion takes priority over an uncovered panel for a bill with referrals. No eligible bill lacked a sponsor ID.
- Twelve bills had both a known chair match and an uncovered referral to the House Permanent Select Committee on Intelligence. The positive rule retained hr1512-117, hr2529-116, hr2660-116, hr2738-117, hr3364-115, hr3524-117, hr3989-115, hr4469-117, hr4563-118, hr5925-115, hr6172-116 and hr6470-117. The three recorded events were hr3364-115, hr5925-115 and hr6172-116.
- Three Jan 1–2 introductions in the closing days of a Congress fall into odd calendar years although the ending Congress was in its second year. The case export at review used odd-year parity for session. None entered the eligible comparison. H.R.7400 and H.R.7401 in 115 had short windows, and S.5086 in 116 advanced the same day.
- The source uses the printed date prefix on committee activities. A UTC timestamp crossing midnight, later correction or missing entry can affect matching. Roster revisions and modern bill histories were inspected retrospectively. Neither availability at introduction nor true appointment time for every record is certified.

## Chair reconstruction

The [roster builder](../../../scripts/stage_chairs.py) reads pinned revisions of the public [congress-legislators project](https://github.com/unitedstates/congress-legislators). It uses the last change to committee membership before the end of June 30 UTC each year. Source dates below are **commit dates**, which can differ from formal appointment dates. We selected exactly 20 House and 16 Senate standing panels for each of the eight calendar years. Each full committee had exactly one explicit Chair, Chairman or Chairwoman record with a Bioguide ID. The annual map covers 288/288 slots. No assignment came from inferring a chair based on who sponsored bills. We excluded select, joint, special, subcommittee and vice-chair roles. Four-letter codes become lowercase with a 00 suffix for the Congress.gov join.

| Year | Pinned membership file | SHA-256 |
| --- | --- | --- |
| 2017 | [2017-05-26](https://github.com/unitedstates/congress-legislators/blob/d1a52b5050862afa237a5279dca23cc4b8bb3c42/committee-membership-current.yaml) | `3efcd4a4b22fc40e0e85f59ce03e1f45e00581f30978982b9b7e48013ac455d9` |
| 2018 | [2018-05-12](https://github.com/unitedstates/congress-legislators/blob/fcf7859d6613b147e3ad2944c7bf417ebfa15a75/committee-membership-current.yaml) | `9db6a95e25d4087e200ef677bcc0caae1fa8725dbef141bcfb28c221e999190f` |
| 2019 | [2019-05-03](https://github.com/unitedstates/congress-legislators/blob/2579cea09991d24a121ae6a5c5ad613077f3945f/committee-membership-current.yaml) | `454b6fe95e553e0732eb1e19247cdf24f7b3ca23ef87f783651c00acbb64319a` |
| 2020 | [2020-05-22](https://github.com/unitedstates/congress-legislators/blob/d254b1a7f847a4e6387d2f25a6323c1cd31129be/committee-membership-current.yaml) | `a6c3f6aa9de8f4a4c1b9a8155970a206c54c4921accd44b268add5559c30ebbf` |
| 2021 | [2021-05-15](https://github.com/unitedstates/congress-legislators/blob/0d87f6bb8f3afffb23fa34d8dd6d0487ad535571/committee-membership-current.yaml) | `68239eb9595cb8275a30ffafe0bb0218a8ce8e817b0eb1d177bb515469cf5314` |
| 2022 | [2022-06-23](https://github.com/unitedstates/congress-legislators/blob/bde6163b1328b372bf7fde15e6ba8c3eb2c0e95b/committee-membership-current.yaml) | `0252ed1cbe4005c78694f6e81f4fd9e07e473715573261aa594e49f766fce9e5` |
| 2023 | [2023-06-06](https://github.com/unitedstates/congress-legislators/blob/98e8dceb1a11f11efec77b616e6bc344d38e2233/committee-membership-current.yaml) | `bf67ba480098edbdef7ca5e02124c2bfdfb0d54eff634cec298b087a0d25da57` |
| 2024 | [2024-06-28](https://github.com/unitedstates/congress-legislators/blob/c22da268b57fe3a392a142674b78c5e7a21acb49/committee-membership-current.yaml) | `fef66889b41e76ef4bb50fce4fce415d5d417108e1a0adb8e3a1d72ebc3b3dbf` |

The 310 non-overlapping date overrides include 300 explicit unknown intervals and ten chair assignments. Intervals are inclusive. A null value overrides the annual lookup. It cannot fall back to a known ID. We treat appointment or transfer dates themselves as uncertain because a bill's introduction date does not establish which event came first. We also mark January 1–2 in a changeover year unknown for every panel. These are conservative analysis choices, not claims of legal vacancy. The annual snapshot may lag a transition, so matching uses the overrides before considering the base roster.

### Opening windows and succession evidence

- In 115 the initial House exclusions extend through January 3, 2017 under H.Res.6 and Senate exclusions through January 5 under S.Res.7. The House elected Gowdy on June 13 (H.Res.381). The January 2018 House Budget window extends through January 11 (H.Res.685). [Cochran's resignation](https://www.senate.gov/states/MS/timeline.htm) and S.Res.456 govern Appropriations and Rules. The [Arizona Senate record](https://www.senate.gov/states/AZ/senators.shtml) dates McCain's death to August 25. The [Senate's Oklahoma history](https://www.senate.gov/states/OK/timeline.htm) gives September 5 for Inhofe, while S.Res.623 lists September 6. We retained uncertainty through the latter date. His ID I000024 also appears in the [closing roster](https://github.com/unitedstates/congress-legislators/blob/fc5647af4535a397710afa98dd97eef2516253ac/committee-membership-current.yaml).
- In 116 House panels opened in three groups on January 3, 4 and 9, 2019 under H.Res.7, 24 and 31. S.Res.12 on January 9 lists majority members without explicit chair designations. We conservatively keep the Senate unknown through the dated [January 16 Senate calendar](https://www.govinfo.gov/content/pkg/CCAL-116scal-2019-01-16/html/CCAL-116scal-2019-01-16-pt2.htm). For Oversight the [committee history](https://www.govinfo.gov/content/pkg/CRPT-116hrpt710/pdf/CRPT-116hrpt710.pdf) records Cummings's death on October 17 and Maloney's selection on November 20. H.Res.725 elects her on November 21. Acting leadership before formal election is left unknown. For Veterans' Affairs the unknown window runs from December 31 through [Moran's January 7 confirmation](https://www.veterans.senate.gov/2020/1/sen-moran-confirmed-as-chairman-of-the-senate-veterans-affairs-committee).
- In 117 the House dates are January 4, 11 and 12, 2021 under H.Res.9, 22 and 35. S.Res.28 names Senate chairs February 3. The [House Ethics history](https://ethics.house.gov/wp-content/uploads/2023/12/98-15.pdf) records Deutch stepping down September 30, 2022. The [committee statement](https://ethics.house.gov/press-releases/statement-regarding-new-leadership-committee-ethics/) confirms Susan Wild as acting chair October 5. We include her documented acting role after that date. Her ID W000826 appears on the pinned Ethics roster.
- In 118 the House dates are January 10 and 25 and February 1, 2023 under H.Res.14, 56 and 84. Senate chairs appear in S.Res.30 on February 2. [Menendez stepped aside on September 22](https://www.democrats.senate.gov/newsroom/press-releases/majority-leader-schumer-statement-on-senator-bob-menendez). S.Res.370 names Cardin and Shaheen on September 27. H.Res.1133 names Cole and Burgess on April 11, 2024. The transition file keeps the previous roles until each applicable window.

### Official election texts and retained checksums

These are the 21 GovInfo HTML texts checked for formal appointments and membership dates. The original documents stay under ignored `data/stage-study/chair-official/`. The manual date decisions above are implemented in code and preserved as a derived JSON table. Each official link identifies the exact chamber text.

| Resolution package | SHA-256 |
| --- | --- |
| [115hres381eh](https://www.govinfo.gov/content/pkg/BILLS-115hres381eh/html/BILLS-115hres381eh.htm) | `e7ca285a832af4a74e033d3959a475128adb7788ba5a4a8e34815c97993d59a1` |
| [115hres685eh](https://www.govinfo.gov/content/pkg/BILLS-115hres685eh/html/BILLS-115hres685eh.htm) | `cbbcdc4c640f2dc6533780c9a44ef452d9fa83297233d747bde68260a587c14e` |
| [115hres6eh](https://www.govinfo.gov/content/pkg/BILLS-115hres6eh/html/BILLS-115hres6eh.htm) | `89878f7d28ea0ba79085e4dc872ec8e72e4ba6f4989e650657ec509e0fea7cfb` |
| [115sres456ats](https://www.govinfo.gov/content/pkg/BILLS-115sres456ats/html/BILLS-115sres456ats.htm) | `fb4641d8a01bb5c48a357d6bc6f082d106ff3073441985ee2dfd52c065bd405a` |
| [115sres623ats](https://www.govinfo.gov/content/pkg/BILLS-115sres623ats/html/BILLS-115sres623ats.htm) | `c06d4132d62dda88b5c5c85d21884434b950d9c19118df5f4dfcc799064c1619` |
| [115sres7ats](https://www.govinfo.gov/content/pkg/BILLS-115sres7ats/html/BILLS-115sres7ats.htm) | `40853a3275ad81c13076b6ddf03ca3647b4d96dec4bacd25b2b03efda1edd1e7` |
| [116hres24eh](https://www.govinfo.gov/content/pkg/BILLS-116hres24eh/html/BILLS-116hres24eh.htm) | `4dc3df04d0be1f22edbc7e2e11c69ebed34bdf1e58347ce05f87bf7d58da38c0` |
| [116hres31eh](https://www.govinfo.gov/content/pkg/BILLS-116hres31eh/html/BILLS-116hres31eh.htm) | `a52e11a84855e3f20ea97f839f7c363de338cf6c52cbded54aef54305e393ff0` |
| [116hres725eh](https://www.govinfo.gov/content/pkg/BILLS-116hres725eh/html/BILLS-116hres725eh.htm) | `7e907b14a18ab9a68fc9cd2bd35d059ebe918a10500d05287ce44733cd3d912f` |
| [116hres7eh](https://www.govinfo.gov/content/pkg/BILLS-116hres7eh/html/BILLS-116hres7eh.htm) | `514c43d15da379d741f216ed04370c81d76e719c132bbb87a25cbb65ef1df0f2` |
| [116sres12ats](https://www.govinfo.gov/content/pkg/BILLS-116sres12ats/html/BILLS-116sres12ats.htm) | `974e70879e8144124ee6dc814072fb666c0d47fbc8c06c5020b624c14edebf4b` |
| [117hres22eh](https://www.govinfo.gov/content/pkg/BILLS-117hres22eh/html/BILLS-117hres22eh.htm) | `9e39fc876fcab5baa809d67e52aaebe743f47fa5c74fa61cf822f3a08db54ef8` |
| [117hres35eh](https://www.govinfo.gov/content/pkg/BILLS-117hres35eh/html/BILLS-117hres35eh.htm) | `6cd53dc520dea68a6967f49d7138f5c03069b6dae5329593ab2fe62e0f171a2c` |
| [117hres9eh](https://www.govinfo.gov/content/pkg/BILLS-117hres9eh/html/BILLS-117hres9eh.htm) | `8d6072ff5de861d3c5956cbce33e13cdff9ef70165e86631c3ad9fb0883bd05d` |
| [117sres28ats](https://www.govinfo.gov/content/pkg/BILLS-117sres28ats/html/BILLS-117sres28ats.htm) | `4a6f661c5780376dc5d31efaf2254dc62a072297f71d0ef79ce6f0fd8b0220cd` |
| [118hres1133eh](https://www.govinfo.gov/content/pkg/BILLS-118hres1133eh/html/BILLS-118hres1133eh.htm) | `c07d11bc17e0d920d875f1d6f84047a0270f97be12bc56ddcaeb6ccd445d8330` |
| [118hres14eh](https://www.govinfo.gov/content/pkg/BILLS-118hres14eh/html/BILLS-118hres14eh.htm) | `1aec7f02ceb82e8ad4358c94baa1a4d4ea830c897b7c950d5e111905c84c1556` |
| [118hres56eh](https://www.govinfo.gov/content/pkg/BILLS-118hres56eh/html/BILLS-118hres56eh.htm) | `7753b0d72dcc6f2c0c6ca6f9c44c715386002dd9e71d21f95a95d2dd8bb12603` |
| [118hres84eh](https://www.govinfo.gov/content/pkg/BILLS-118hres84eh/html/BILLS-118hres84eh.htm) | `ef33cfce392ff9f5df4c249e757a23c275afd12e52ca5d0381b6bfe89c00e25f` |
| [118sres30ats](https://www.govinfo.gov/content/pkg/BILLS-118sres30ats/html/BILLS-118sres30ats.htm) | `9fd7b4c62fabc012f2b2d5c5425b03c4b750d5d3ae4f9260881811ae9512c9c1` |
| [118sres370ats](https://www.govinfo.gov/content/pkg/BILLS-118sres370ats/html/BILLS-118sres370ats.htm) | `ad2922369fcdb2ec5a806887e8d6af104bbdfa1809978998b0bcd432e430d746` |

## Review and reproduction

A second YAML parser (Ruby's `YAML.safe_load`) agreed with all 288 extracted IDs. Additional history checks at December 15 in year one and October 1 and December 20 in year two showed three stale or absent roster entries across 432 committee-date comparisons. On December 15, 2019, House Oversight lacked a chair entry despite H.Res.725. On October 1, 2022, House Ethics still listed Deutch during our unknown window. On December 20 that panel had no chair entry despite Wild's appointment. The official-date overrides above address all three. This finite check does not verify every day or exclude all unrecorded acting appointments.

A separate reviewer of the sponsorship analysis, who prepared the roster but did not author the correlates runner, executed a [standalone XML replay](../../../scripts/stage_chairs_review.py) without importing the stage or rate modules. It checked the five output checksums and reconstructed the sponsor, referral list, introduction date, chair match and introduction endpoint directly from all 56,626 XML bodies. All 15 chair counts and rates and all five matched summaries reconciled, with exact fractional peer weighting and absolute numerical tolerance 10⁻¹². There were no row discrepancies. This is an agent review of the computation against the specified rules. It is not independent human certification of the roster, source completeness or semantic truth, and does not check other milestone, party-control or analog outputs.

| Record | SHA-256 |
| --- | --- |
| [Annual lookup](2026-12-18-stage-chairs-by-year.json) | `258c17e823d7e901362aab95f81f3b293cdc565b3a50fdf4d04b26d75bbaac89` |
| [Date exceptions](2026-12-18-stage-chair-transitions.json) | `e1dec8964576ee769bae4213624fde4eb0ba8ff678d46e043e04dca4228bd48d` |
| [Roster builder](../../../scripts/stage_chairs.py) | `9c04670b0dcae93f5baff4138c0c27f28a5dc2468763e511fd63f58854433f96` |
| [Review script](../../../scripts/stage_chairs_review.py) | `4de82d030d965ea1d6372ffc98868499a59f00d80baf95fb75018765011bfd7c` |
| [Review output](../../../data/stage-study/chair-review.json) | `674dd7cc3d902bf15ca388f1f4edc74dcc359c491eb2afc5acb69c28588f8875` |
| [All case assignments](../../../data/stage-study/assoc/cases.json) | `34fd59c8288087990a4845924a75f272b75f4b8a213984dc20239b6ac6e24969` |
| [All rate groups](../../../data/stage-study/assoc/rates.json) | `7e9c2162a79c50fbdfb9e9e39bf6ffac4bab7c72ff78ffc98134190762af7e8e` |
| [Strata](../../../data/stage-study/assoc/strata.json) | `54a0bceb07bb4a2c71f1e712f7c789228c651ad31fe7b43e80b2adaad5f7af1f` |
| [Matched summary and source bindings](../../../data/stage-study/assoc/summary.json) | `016c380857eea37f1fa3a4fd812dcf5beaa0614c4535554c3ed087ba5acba752` |

The following commands run at the repository root. Only the initial bare clone requires network access. The roster builder passed normal and optimized replay with identical output and refuses to overwrite different bytes. The annual table and date exceptions are committed separately to make the bill analysis portable without a new historical lookup. The direct review needs the eight downloaded bill archives and the recorded correlates run. The data files are ignored locally.

```sh
git clone --bare --single-branch https://github.com/unitedstates/congress-legislators.git data/stage-study/chair-history.git
python3 -m scripts.stage_chairs
python3 -O -m scripts.stage_chairs
cmp data/stage-study/chairs-by-year.json docs/operations/runs/2026-12-18-stage-chairs-by-year.json
cmp data/stage-study/chair-transitions.json docs/operations/runs/2026-12-18-stage-chair-transitions.json
python3 -m scripts.stage_chairs_review data/stage-study/assoc
```
