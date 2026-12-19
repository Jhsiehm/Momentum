# Country and action mentions in bill titles and subjects

## Sampling plan

The review uses only introduced titles and subject terms from the ten frozen GovInfo metadata files for H.R. and S. in Congresses 115–119. Select on fields and labels alone. A candidate field is one title or one legislative subject, with no joining across fields. No later titles, summaries, legislative outcomes, scores or body-text scans enter the review.

Within each group in order, sort by SHA-256 of the UTF-8 string `mention-review-v1`, newline, canonical bill ID, newline, exact field. Break ties by ID and field. Take previously unused bills, retain shortfalls and make no replacements outside the group.

1. From positive introduced-title labels, take four each for export bans, export controls and licensing, making appropriations and authorization of appropriations.
2. Take two introduced-title fields each with China, Taiwan and Ukraine cues, then one each with Russia, Iran, North Korea, South Korea, Japan and Canada cues. These lexical screens run independently of the assigned geography.
3. Take three title fields with direct regional language and four with potentially ambiguous geography. Take four fields with an explicit country and a trade, sanctions or appropriations label in the same title.
4. Take four title fields with export and restriction cues but neither narrow export label. Take three with appropriations and a making or authorization cue but neither narrow spending label.
5. Take three subject fields with export or appropriations cues and three with the three specifically requested country cues.

The maximum is 52 distinct bills. Inspect the exact field selected. Mark a screened positive as supported, ambiguous or wrong on literal meaning. For a missing label or ambiguous name, record a warranted abstention, a missed mention or an unresolved reading. Note differences between the literal match and the proposed legal action, including repeal, removal, mere reference, and whether any country is clearly the target. Check pairs only for same-field co-occurrence. A pair cannot establish who acts against whom. No changes to either classifier follow the sample.

## Results

Reviewed on December 19, 2026. **The four export gap cases all revealed omissions.** Three titles explicitly prohibit exporting a product and one discusses export controls and licenses. Two of the three spending gap cases explicitly make continuing appropriations. The seventh gap screen found an unrelated adjective and adverb. This deliberately difficult sample cannot estimate a population miss rate.

In the 40 fields that received the screened label, 39 support the literal mention, one is ambiguous and none clearly contradict the label. Those 39 include one proposal to end a ban and one to repeal restrictions. Of the 12 fields without the screened label, six are warranted abstentions and six show missed mentions. The observed counts evaluate one selected question per field. They do not establish the accuracy of every label attached to those bills.

### Coverage and interpretation

The [sampler](../../../../scripts/review_hierarchy_mentions.py) checked 74,254 unique bill IDs. It selected 52 distinct bills across 46 introduced title fields, including short titles, and six legislative subject fields. All quotas were filled. There were 39 House and 13 Senate bills, with 5, 11, 16, 12 and 8 bills from the 115th through 119th Congresses respectively. Pools count distinct eligible bills before removing previously sampled IDs and may overlap. A bill with several matching fields has more chances to receive a low hash.

S means supported on literal meaning, A ambiguous, W wrong, J justified abstention and M missed. The review checked only the label or absence targeted by each group. Other gaps noticed while reading are noted separately in the case log.

| Group | Pool | Requested | Reviewed | S | A | W | J | M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Export bans | 45 | 4 | 4 | 4 | 0 | 0 | 0 | 0 |
| Export controls and licensing | 113 | 4 | 4 | 4 | 0 | 0 | 0 | 0 |
| Making appropriations | 346 | 4 | 4 | 4 | 0 | 0 | 0 | 0 |
| Authorization of appropriations | 242 | 4 | 4 | 4 | 0 | 0 | 0 | 0 |
| China | 928 | 2 | 2 | 2 | 0 | 0 | 0 | 0 |
| Taiwan | 179 | 2 | 2 | 2 | 0 | 0 | 0 | 0 |
| Ukraine | 201 | 2 | 2 | 2 | 0 | 0 | 0 | 0 |
| Russia | 395 | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| Iran | 251 | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| North Korea | 61 | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| South Korea | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| Japan | 29 | 1 | 1 | 0 | 0 | 0 | 1 | 0 |
| Canada | 95 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| Direct area | 186 | 3 | 3 | 3 | 0 | 0 | 0 | 0 |
| Ambiguous name | 319 | 4 | 4 | 0 | 0 | 0 | 4 | 0 |
| Country and action | 728 | 4 | 4 | 4 | 0 | 0 | 0 | 0 |
| Export gap | 118 | 4 | 4 | 0 | 0 | 0 | 0 | 4 |
| Spending gap | 191 | 3 | 3 | 0 | 0 | 0 | 1 | 2 |
| Action subject | 1,977 | 3 | 3 | 3 | 0 | 0 | 0 | 0 |
| Place subject | 1,346 | 3 | 3 | 3 | 0 | 0 | 0 | 0 |
| Total | Overlap | 52 | 52 | 39 | 1 | 0 | 6 | 6 |

- The 16 narrow positive examples supported 4 of 4 screened labels in each action group. Export bans and export controls can describe existing law, repeal, an office, a proposed change of authority or a title alone. The four authorizations speak to authority to appropriate. No conclusion about actual disbursement follows from any of the 16 labels.
- The two title examples each for China, Taiwan and Ukraine were explicit. Japan as a lexical screen selected a US heritage reference, where the geographic label was appropriately withheld. Japan did appear separately in the trilateral cooperation example. The one ambiguous short title provides too little context to resolve Canada. The four name-collision screens all selected US addresses or locations. They leave Georgia, Jordan, Turkey, Guinea and Chad untested on real records here.
- All four selected country and action pairs concern sanctions. Three describe specified people. Two are close variants of the same proposal. None of the four provides a test of export or spending pair accuracy. A co-mention alone cannot identify a nationwide ban, recipient, payer or target.
- In the export gap cases, the scanner recognized the broad export term. A prohibition can govern several nouns separated by commas. The narrow rule did not carry the prohibition over to exportation. In the licensing example the wording puts licenses before exports and the overlapping arms reference absorbs the first export token. In the spending gap cases, continuing appropriations can be consumed by the continuing resolutions pattern without a separate match for making appropriations.
- The six subject selections cover only two distinct texts, Appropriations and China. No export, Taiwan or Ukraine subject was drawn. The single South Korea title candidate reflects the specific screen, which does not cover every alias. Pool sizes count screen matches, not all relevant legislation.

### Individual decisions

The links locate the bill on Congress.gov. The evidence reviewed was the selected field in the frozen GovInfo metadata, which can differ from a later display. The label column shows the relevant matches or abstention only. The sampler reproduces exact fields, all detected actions, countries and direct areas.

| No. | ID | Screen | Relevant match | Decision | Evidence and qualification |
|---:|---|---|---|---|---|
| 1 | [hr3488-118](https://www.congress.gov/bill/118th-congress/house-bill/3488/titles) | Export bans | Export bans | S | Would reinstate a ban covering domestic crude oil and natural gas. |
| 2 | [hr6851-119](https://www.congress.gov/bill/119th-congress/house-bill/6851/titles) | Export bans | Export bans | S | Would ban exports of domestically produced natural gas. |
| 3 | [hr3367-115](https://www.congress.gov/bill/115th-congress/house-bill/3367/titles) | Export bans | Export bans | S | Would terminate prohibitions on natural gas exports and imports. Counting this as imposing a ban would reverse the direction. The related import ban is also absent from the narrow labels. |
| 4 | [hr10531-118](https://www.congress.gov/bill/118th-congress/house-bill/10531/titles) | Export bans | Export bans | S | The short title names a gasoline export ban. It does not establish provisions or effect. |
| 5 | [hr4605-115](https://www.congress.gov/bill/115th-congress/house-bill/4605/titles) | Export controls and licensing | Export controls and licensing | S | Would repeal natural gas trade restrictions. The related import restriction is absent from the narrow labels. |
| 6 | [hr8036-119](https://www.congress.gov/bill/119th-congress/house-bill/8036/titles) | Export controls and licensing | Export controls and licensing | S | Names the Export Control Reform Act. The proposed rule process and a China assessment need not impose new restrictions on China. |
| 7 | [hr8689-119](https://www.congress.gov/bill/119th-congress/house-bill/8689/titles) | Export controls and licensing | Export controls and licensing | S | Names a proposed export controls office. Establishing an office differs from restricting a shipment. |
| 8 | [hr6259-117](https://www.congress.gov/bill/117th-congress/house-bill/6259/titles) | Export controls and licensing | Export controls and licensing | S | Would revise presidential authority over crude oil export licensing and restrictions. |
| 9 | [hr5918-118](https://www.congress.gov/bill/118th-congress/house-bill/5918/titles) | Making appropriations | Making appropriations | S | Explicit fiscal 2024 supplemental spending language. |
| 10 | [hr2968-116](https://www.congress.gov/bill/116th-congress/house-bill/2968/titles) | Making appropriations | Making appropriations | S | Explicit fiscal 2020 appropriations for Defense. The finer Defense appropriations tag is absent, since the agency appears after the verb phrase. |
| 11 | [hr220-117](https://www.congress.gov/bill/117th-congress/house-bill/220/titles) | Making appropriations | Making appropriations | S | Would make supplemental appropriations for farm stress programs. |
| 12 | [s4997-118](https://www.congress.gov/bill/118th-congress/senate-bill/4997/titles) | Making appropriations | Making appropriations | S | Would make supplemental fiscal 2024 appropriations for Veterans Affairs. |
| 13 | [hr6737-117](https://www.congress.gov/bill/117th-congress/house-bill/6737/titles) | Authorization of appropriations | Authorization of appropriations | S | Extends an authorization for the Lead Exposure Registry. |
| 14 | [s301-119](https://www.congress.gov/bill/119th-congress/senate-bill/301/titles) | Authorization of appropriations | Authorization of appropriations | S | Would authorize a $10 billion appropriation to Defense for border support. |
| 15 | [s261-116](https://www.congress.gov/bill/116th-congress/senate-bill/261/titles) | Authorization of appropriations | Authorization of appropriations | S | Extends authorization for wetlands projects through fiscal 2024. |
| 16 | [hr7829-117](https://www.congress.gov/bill/117th-congress/house-bill/7829/titles) | Authorization of appropriations | Authorization of appropriations | S | Would authorize annual commission appropriations through fiscal 2024. |
| 17 | [s1483-118](https://www.congress.gov/bill/118th-congress/senate-bill/1483/titles) | China | China, Russia | S | Names both governments in a purchase prohibition. Procurement alone does not imply an export ban. |
| 18 | [hr6482-116](https://www.congress.gov/bill/116th-congress/house-bill/6482/titles) | China | China | S | Names China in a pharmaceutical supply chain short title. |
| 19 | [hr4288-115](https://www.congress.gov/bill/115th-congress/house-bill/4288/titles) | Taiwan | Taiwan | S | Names Taiwan as the subject of security and international participation measures. |
| 20 | [hr3171-118](https://www.congress.gov/bill/118th-congress/house-bill/3171/titles) | Taiwan | Taiwan | S | Taiwan is part of a proposed representative office name. |
| 21 | [hr6423-115](https://www.congress.gov/bill/115th-congress/house-bill/6423/titles) | Ukraine | Ukraine | S | The short title refers to the occupation of Ukraine. |
| 22 | [hr7039-117](https://www.congress.gov/bill/117th-congress/house-bill/7039/titles) | Ukraine | Russia, Ukraine | S | Both combatants are named. The proposed exemption singles out participation on Ukraine’s behalf. |
| 23 | [hr6954-117](https://www.congress.gov/bill/117th-congress/house-bill/6954/titles) | Russia | China, Russia, Ukraine | S | A requested briefing links all three. Each has a distinct role. |
| 24 | [s472-118](https://www.congress.gov/bill/118th-congress/senate-bill/472/titles) | Iran | Iran | S | Iran’s nuclear program is the subject of a treaty procedure. |
| 25 | [hr4366-116](https://www.congress.gov/bill/116th-congress/house-bill/4366/titles) | North Korea | North Korea | S | The short title explicitly links North Korea and banking oversight. |
| 26 | [hr3429-119](https://www.congress.gov/bill/119th-congress/house-bill/3429/titles) | South Korea | Japan, South Korea | S | The US–Japan trilateral context supports interpreting ROK as the Republic of Korea. |
| 27 | [hr6434-117](https://www.congress.gov/bill/117th-congress/house-bill/6434/titles) | Japan | No country | J | Japanese American history in the National Park Service is a heritage reference. The title does not independently name Japan as a place. |
| 28 | [hr9783-119](https://www.congress.gov/bill/119th-congress/house-bill/9783/titles) | Canada | Canada | A | The all-capitals CANADA FIRE short title could refer to the country, a legislative acronym or both. The selected field alone cannot resolve this. |
| 29 | [hr3696-117](https://www.congress.gov/bill/117th-congress/house-bill/3696/titles) | Direct area | Indian Ocean, Indo-Pacific | S | Both areas appear explicitly in regional engagement language. |
| 30 | [hr6788-117](https://www.congress.gov/bill/117th-congress/house-bill/6788/titles) | Direct area | Europe | S | The location concerns wartime service in a medal bill. The bill need not propose a European policy. |
| 31 | [hr3524-117](https://www.congress.gov/bill/117th-congress/house-bill/3524/titles) | Direct area | Indo-Pacific | S | A direct regional reference in a proposal to increase US engagement. |
| 32 | [hr2717-116](https://www.congress.gov/bill/116th-congress/house-bill/2717/titles) | Ambiguous name | No country | J | Sandoval County, New Mexico is a US location. |
| 33 | [hr813-117](https://www.congress.gov/bill/117th-congress/house-bill/813/titles) | Ambiguous name | No country | J | Albuquerque, New Mexico is a US postal address. |
| 34 | [s3239-116](https://www.congress.gov/bill/116th-congress/senate-bill/3239/titles) | Ambiguous name | No country | J | New Jersey Avenue is a Washington, DC street. |
| 35 | [hr7606-118](https://www.congress.gov/bill/118th-congress/house-bill/7606/titles) | Ambiguous name | No country | J | Rio Grande, New Jersey is a US postal address. |
| 36 | [hr6447-119](https://www.congress.gov/bill/119th-congress/house-bill/6447/titles) | Country and action | China × sanctions | S | The specified persons would face sanctions for intellectual property theft in sectors of China’s economy. |
| 37 | [hr7608-118](https://www.congress.gov/bill/118th-congress/house-bill/7608/titles) | Country and action | China × sanctions | S | A near-duplicate of the preceding case in another Congress. Again the language targets persons. |
| 38 | [hr8931-116](https://www.congress.gov/bill/116th-congress/house-bill/8931/titles) | Country and action | Syria × sanctions | S | The proposal concerns additional sanctions with respect to Syria. The title omits further scope. |
| 39 | [s2933-117](https://www.congress.gov/bill/117th-congress/senate-bill/2933/titles) | Country and action | China × sanctions | S | Chinese party members and agency heads are specified, with a pandemic connection. |
| 40 | [hr7080-115](https://www.congress.gov/bill/115th-congress/house-bill/7080/titles) | Export gap | Exports only | M | The Arms Export Control Act and proposed export licenses are explicit. A procedural change to resolutions opposing sales or licenses warrants a controls mention without assuming a blanket ban. |
| 41 | [hr9981-118](https://www.congress.gov/bill/118th-congress/house-bill/9981/titles) | Export gap | Exports only | M | A prohibition spans several acts ending in exportation of atrazine pesticides. The export and import bans are absent. |
| 42 | [s3196-116](https://www.congress.gov/bill/116th-congress/senate-bill/3196/titles) | Export gap | Exports and import bans | M | A coordinated prohibition covers both importation and exportation of bear viscera. The export ban is absent. |
| 43 | [hr2325-117](https://www.congress.gov/bill/117th-congress/house-bill/2325/titles) | Export gap | Exports and import bans | M | The same bear product prohibition in a different Congress also lacks the export ban. |
| 44 | [s2789-117](https://www.congress.gov/bill/117th-congress/senate-bill/2789/titles) | Spending gap | Continuing resolutions | M | Explicitly making continuing appropriations. Both the making and broad appropriations tags are absent. |
| 45 | [s3402-116](https://www.congress.gov/bill/116th-congress/senate-bill/3402/titles) | Spending gap | No spending label | J | Appropriate and appropriately refer to disclosures and criminal liability. The broad screen found a word stem unrelated to spending. |
| 46 | [s4422-119](https://www.congress.gov/bill/119th-congress/senate-bill/4422/titles) | Spending gap | Continuing resolutions and appropriations | M | Explicitly making continuing appropriations for transportation security pay. A later reference to a funding lapse supplies the broad appropriations match only. |
| 47 | [hr3738-117](https://www.congress.gov/bill/117th-congress/house-bill/3738/subjects) | Action subject | Appropriations | S | The exact subject is Appropriations. It gives no authority to infer a making or authorizing action. |
| 48 | [s3701-116](https://www.congress.gov/bill/116th-congress/senate-bill/3701/subjects) | Action subject | Appropriations | S | The identical generic subject supports only the broad spending mention. |
| 49 | [hr7303-116](https://www.congress.gov/bill/116th-congress/house-bill/7303/subjects) | Action subject | Appropriations | S | The identical generic subject gives no spending direction or amount. |
| 50 | [hr7579-117](https://www.congress.gov/bill/117th-congress/house-bill/7579/subjects) | Place subject | China | S | The exact subject is China. The country’s role is unspecified. |
| 51 | [hr3244-118](https://www.congress.gov/bill/118th-congress/house-bill/3244/subjects) | Place subject | China | S | The same subject supports a country mention alone. |
| 52 | [s484-118](https://www.congress.gov/bill/118th-congress/senate-bill/484/subjects) | Place subject | China | S | The same subject gives no evidence of either support or opposition. |

### Scope and reproducibility

The reviewer wrote the geographic rules and reviewed the separately authored action rules. This was a single, unblinded AI review without an independent second annotation, legal interpretation or gold standard. The plan and rule hashes were fixed before the sample was read. The plan is a local record without an independent timestamp. Neither classifier was tuned after review. Only the metadata fields named in the sampling plan informed the judgments. The review used no legislative outcomes, no model fitting and no predictive test. It gives no estimate of calibration, predictive lift, corpus-wide precision or recall, and does not validate separate full-text or summary scans.

From the repository root with the frozen inputs available, run the following command. The directory and script mounts are read-only. The printed JSON Lines contain the ten source hashes, pool counts and all selected fields in review order.

```sh
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
  --mount type=bind,source="$PWD/scripts",target=/study/scripts,readonly \
  --mount type=bind,source="$PWD/docs/operations/runs/2026-12-19-stage-hierarchy/mention-review.md",target=/study/docs/operations/runs/2026-12-19-stage-hierarchy/mention-review.md,readonly \
  --mount type=bind,source="$PWD/data/hierarchy-20261219/documents",target=/study/data/hierarchy-20261219/documents,readonly \
  sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515 \
  -O -m scripts.review_hierarchy_mentions
```

The sample is retained locally as `data/hierarchy-20261219/geo/mention-audit.jsonl`. The [geographic method](geography.md) describes the country and area crosswalk. The [action and pair code](../../../../scripts/hierarchy_detail.py) defines the matched categories.

| Record | SHA-256 |
|---|---|
| Plan prefix through the newline at the end of the sampling plan | `45204fd05d082184d461c74f2d345bc54cedfadf437dc4ea6201a71a5522028b` |
| Sampler | `a996ab28dd0c170793e44ada88c4eee2098d1e0aaecb50b049f96e0bb056e9a9` |
| Action and pair rules | `a032e2d6dc2f1d3c3c96e0757e57956d866d4a34d42361f9f9df251614771759` |
| Geography rules | `e1d164c923a6751d5d6284de2d94aaf1d15a93e9131092860190db1adc60a2af` |
| Sampler output, including final newline | `d8ed37ffe3631362a56a0ddc7b57928e872ba525d93a682267288fdfac5317dd` |
| `115-hr.jsonl` | `ec5bd4533ad2b3a2b5adae1c57a11487e525c43d62b8af42ab3f6591dbc7024e` |
| `115-s.jsonl` | `51bb2398ee2f392d17dccf96c6a1f73ae1dc8e612275862549f8a74634b366bb` |
| `116-hr.jsonl` | `ca7b4b96b61b78e0cbe856c74b86177f6075305034fcdfce77acf6e57b802581` |
| `116-s.jsonl` | `815dd07eb3d78ba4b4f3ea1a0d24f4e4ca4b7d556d84088209ec1c94b2b18971` |
| `117-hr.jsonl` | `53d248a81c0544e8e604143380ab128d89b017af88a217e5e5070cab53fe53e0` |
| `117-s.jsonl` | `52bd2cfb42341a92a939eece1a821f4dbe89924ec01715507982214d151617ef` |
| `118-hr.jsonl` | `359cb052701c3c4c70f9ba79a5e99944ad201969e43e32cb39c16de43dc7b756` |
| `118-s.jsonl` | `de28f547260c037c410118951bc1546cfde5d5193a9928d7b5f354613e0359ec` |
| `119-hr.jsonl` | `315e2eeaedac027f415e5e06e89874ea79f606707f28ab2081172a3988b37d9d` |
| `119-s.jsonl` | `d20cecf6b1bfcc0c6c3056dad13989f8ecf92be37d6d68e54d1def7ee9261415` |
