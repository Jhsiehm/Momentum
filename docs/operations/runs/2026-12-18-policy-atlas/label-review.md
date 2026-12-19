# Policy atlas label review

## Sampling plan fixed before opening the classification output

Use all distinct canonical H.R. and S. IDs in the classification file. Rank ascending by SHA-256 of the UTF-8 string `atlas-review-v1`, newline, canonical ID. Break ties by ID. Do not use passage, law, prediction, error or other outcome information. Do not replace difficult cases.

1. Take the first 30 IDs by rank as the general sample.
2. Add the first unused ID for each of five checks in order, when available. The checks are unknown bill type, unknown industry, other or unclear mechanism, general sector and mixed sector.
3. Add unused IDs until there are 55. At each step choose the highest sum of 4 for a previously unseen nonfallback mechanism, 2 for a new known industry and 1 for a new specific sector. Break ties by the original rank. An unknown, unclear or other mechanism and a general, mixed or unknown sector receive no respective coverage points. Coverage is measured across all selected IDs.

Use the official introduced title and current policy and legislative subjects in GovInfo BILLSTATUS. Evaluate the proposed mechanism, broad public domain and narrower sector separately, without consulting later actions or bill text. A supported label describes a clear substantive component. Ambiguous means the available evidence cannot resolve the fit, or equally salient alternatives make a narrow assignment questionable. Wrong means a material contradiction or an unsupported assignment. Mark abstentions separately as justified or missed specificity. A missing title can justify an unknown mechanism, and a missing policy can justify an unknown industry or sector. Do not count abstentions as correct substantive labels. Report all cases and the general and enriched samples separately. Results concern metadata fit only. They cannot establish an unbiased population accuracy rate.

## Results

A reviewer separate from the classifier author checked **55 distinct IDs out of 56,626**. Five bills had a materially unsupported assignment, eight had an ambiguous one and two more had a missed opportunity for a narrower label. Twenty-four had three supported substantive labels. The remaining 16 had at least one justified abstention. No case was replaced. Every sampled policy value and legislative subject set matched the public XML, including two missing policies and 22 missing subject sets.

| Sample | Field | Substantive labels | Supported | Ambiguous | Wrong | Justified abstention | Missed specificity |
|---|---|---:|---:|---:|---:|---:|---:|
| First 30 by hash | Mechanism | 24 | 23 | 1 | 0 | 6 | 0 |
| First 30 by hash | Domain | 30 | 30 | 0 | 0 | 0 | 0 |
| First 30 by hash | Sector | 21 | 16 | 3 | 2 | 7 | 2 |
| Additional 25 | Mechanism | 23 | 19 | 2 | 2 | 2 | 0 |
| Additional 25 | Domain | 23 | 23 | 0 | 0 | 2 | 0 |
| Additional 25 | Sector | 21 | 18 | 2 | 1 | 4 | 0 |
| All 55 | Mechanism | 47 | 42 | 3 | 2 | 8 | 0 |
| All 55 | Domain | 53 | 53 | 0 | 0 | 2 | 0 |
| All 55 | Sector | 42 | 34 | 5 | 3 | 11 | 2 |

The first 30 cases had two wrong labels, four ambiguous labels and two missed opportunities. The additional 25 had three wrong and four ambiguous labels. Of the nonfallback labels present in the inventory, the sample covered 29 of 29 mechanisms, 24 of 24 domains and 39 of 147 sectors. It left 108 specific sectors unchecked. The five fallback checks each supplied one distinct case. The remaining 20 used the coverage rule.

The broad domain mostly translates an existing policy label. Agreement at that level says little about the identity of an economically affected industry. Narrow classifications have visible failure modes. A greenhouse gas reference was read as an oil and pipeline issue, an agency name was read as a disease topic, and an information service was read as a benefits change. These records were left unchanged.

## Individual assessments

The three rating columns refer to mechanism, domain and sector in that order. **S** means supported, **A** ambiguous, **W** wrong, **J** justified abstention and **M** missed specificity. An other statutory amendment is a substantive claim that a statute would change. Other or unclear mechanism, unknown, general and mixed count as abstentions. Each ID links to its official Congress.gov title page. Assessments used the frozen GovInfo XML. The [atlas](bills.tsv) records the full assigned labels.

### First 30 by hash

| Bill | Assigned mechanism | Assigned domain | Assigned sector | Type | Domain | Sector | Evidence and limitations |
|---|---|---|---|:---:|:---:|:---:|---|
| [hr6262-118](https://www.congress.gov/bill/118th-congress/house-bill/6262/titles) | Other / unclear mechanism | Defense and veterans | Intelligence and cybersecurity | J | S | S | Foreign intelligence surveillance is explicit. The title leaves the form of reform open. |
| [s4876-117](https://www.congress.gov/bill/117th-congress/senate-bill/4876/titles) | Penalties, offenses or civil liability | Justice and public safety | Controlled substances | S | S | S | Fentanyl distribution causing death would be punished as felony murder. |
| [hr10448-118](https://www.congress.gov/bill/118th-congress/house-bill/10448/titles) | Other / unclear mechanism | Health care | Health care — general | J | S | J | Loneliness is a health concern. The title gives a goal without naming a specific intervention. |
| [hr9295-117](https://www.congress.gov/bill/117th-congress/house-bill/9295/titles) | Other statutory amendment | Tribal affairs | Alaska and Hawaii | S | S | S | The Alaska Native settlement amendment concerns recognition of a village corporation. |
| [hr2586-115](https://www.congress.gov/bill/115th-congress/house-bill/2586/titles) | Study, audit or report | Foreign affairs and trade | Diplomacy and international organizations | S | S | A | An assessment of Russian subversion is explicit. Diplomacy is one of many subjects alongside intelligence and election interference. |
| [hr3307-118](https://www.congress.gov/bill/118th-congress/house-bill/3307/titles) | Other / unclear mechanism | Technology and communications | Broadband and telecommunications | J | S | S | Rural and Tribal broadband is explicit. Faster permitting gives little detail on the legal instrument. |
| [hr3090-117](https://www.congress.gov/bill/117th-congress/house-bill/3090/titles) | Grants and competitive awards | Transportation and infrastructure | Rail and transit | S | S | S | An interstate rail compact grant program directly supports each label. |
| [hr5922-118](https://www.congress.gov/bill/118th-congress/house-bill/5922/titles) | Other statutory amendment | Environmental services | Environmental services — mixed | S | S | J | Agricultural conservation contracts and climate mitigation both appear in the amendment. |
| [hr8499-117](https://www.congress.gov/bill/117th-congress/house-bill/8499/titles) | Prohibition or restriction | Energy and utilities | Oil gas and pipelines | S | S | W | Restrictions concern greenhouse-gas cost calculations across agencies. No oil, gas extraction or pipeline activity is specified. |
| [s3335-118](https://www.congress.gov/bill/118th-congress/senate-bill/3335/titles) | Grants and competitive awards | Justice and public safety | Policing and investigation | S | S | S | The grant program supports civilian duties in law enforcement agencies. |
| [hr2461-117](https://www.congress.gov/bill/117th-congress/house-bill/2461/titles) | Study, audit or report | Health care | Insurance and affordability | S | S | S | GAO would assess coverage of assistive devices. Coverage, insurance and costs also appear as subjects. |
| [hr8882-118](https://www.congress.gov/bill/118th-congress/house-bill/8882/titles) | Other tax or revenue change | Tax and public finance | Tax and public finance — general | S | S | J | Medical-expense treatment for cord blood banking changes the tax code. The precise tax instrument is unstated. |
| [s686-116](https://www.congress.gov/bill/116th-congress/senate-bill/686/titles) | Other statutory amendment | Education and training | Higher education | S | S | S | A Higher Education Act amendment addresses postsecondary access and public service careers. |
| [hr978-117](https://www.congress.gov/bill/117th-congress/house-bill/978/titles) | New program, institution or plan | Public administration | Public procurement | S | S | A | Federal agencies must plan worksite safety. Public contracts are a subject, but worker safety is more central than procurement. |
| [hr381-115](https://www.congress.gov/bill/115th-congress/house-bill/381/titles) | Other facility or place naming | Land, water and wildlife | Land, water and wildlife — mixed | S | S | J | Naming a mountain is explicit. Both a wilderness area and a national forest describe its setting. |
| [hr2291-118](https://www.congress.gov/bill/118th-congress/house-bill/2291/titles) | Prohibition or restriction | Foreign affairs and trade | Foreign aid and relief | S | S | A | The title limits Foreign Agricultural Service salaries and expenses. Its reference to foreign assistance may describe only the budget heading. |
| [hr7123-115](https://www.congress.gov/bill/115th-congress/house-bill/7123/titles) | Other / unclear mechanism | Foreign affairs and trade | Human rights and democracy | J | S | S | Condemnation of abuses against Turkic Muslims in Xinjiang does not specify an operative sanction. |
| [hr8950-118](https://www.congress.gov/bill/118th-congress/house-bill/8950/titles) | Mandate or standard | Business and consumer markets | Small business and entrepreneurship | S | S | S | Requiring penalties for small firms' false domestic-origin claims is a mandate. The type obscures the penalty detail. |
| [hr587-118](https://www.congress.gov/bill/118th-congress/house-bill/587/titles) | Medals, memorials and honors | Private legislation | Private legislation — general | S | S | J | A named individual's Medal of Honor fits the private legislation area. It does not establish an individual relief claim. |
| [s1373-118](https://www.congress.gov/bill/118th-congress/senate-bill/1373/titles) | Other / unclear mechanism | Health care | Health care — mixed | J | S | J | Overdose reversal spans medicines and addiction. How access would be increased is unclear. |
| [hr4375-118](https://www.congress.gov/bill/118th-congress/house-bill/4375/titles) | Eligibility, benefits or coverage | Health care | Medicare | S | S | S | Medicare payment coverage of home resiliency services is explicit. |
| [hr2252-118](https://www.congress.gov/bill/118th-congress/house-bill/2252/titles) | Prohibition or restriction | Agriculture and food | Agriculture and food — general | S | S | J | The bill limits agricultural extension funding. No dedicated extension sector is available. |
| [hr7028-117](https://www.congress.gov/bill/117th-congress/house-bill/7028/titles) | Other statutory amendment | Migration and borders | Citizenship and residency | S | S | S | This immigration amendment removes a naturalization residency condition for military spouses. The broad type misses the exception. |
| [hr1142-118](https://www.congress.gov/bill/118th-congress/house-bill/1142/titles) | Mandate or standard | Environmental services | Environmental services — general | S | S | M | Requiring economic review of endangered-species listings fits the available ecosystems category more closely than general environment. |
| [hr4911-118](https://www.congress.gov/bill/118th-congress/house-bill/4911/titles) | Grants and competitive awards | Justice and public safety | Policing and investigation | S | S | S | Pilot grants would place social workers with police. The policing assignment leaves out the mental health connection. |
| [s2838-117](https://www.congress.gov/bill/117th-congress/senate-bill/2838/titles) | Mandate or standard | Public administration | Congress and legislative procedure | S | S | S | GPO must create a public portal for congressional reports. Congressional operations is an explicit subject. |
| [hr7419-118](https://www.congress.gov/bill/118th-congress/house-bill/7419/titles) | Study, audit or report | Defense and veterans | Defense and veterans — general | S | S | M | The report specifically concerns military housing overseas. Service members or defense facilities could have been identified. |
| [s4713-116](https://www.congress.gov/bill/116th-congress/senate-bill/4713/titles) | Tax credits, deductions and exclusions | Tax and public finance | Credits and deductions | S | S | W | The mechanism includes exclusions. The sector names credits and deductions, both distinct from the unemployment income exclusion in the title and subject. |
| [s2373-117](https://www.congress.gov/bill/117th-congress/senate-bill/2373/titles) | Other / unclear mechanism | Energy and utilities | Nuclear energy | J | S | S | Nuclear energy is explicit and the proposal mixes supply chains, technology licensing and regulation. |
| [hr32-117](https://www.congress.gov/bill/117th-congress/house-bill/32/titles) | Eligibility, benefits or coverage | Health care | Insurance and affordability | A | S | S | The amendment governs individual health insurance. Coverage is the object, but the title leaves benefit or eligibility changes unclear. |

### Five fallback checks in plan order

| Bill | Assigned mechanism | Assigned domain | Assigned sector | Type | Domain | Sector | Evidence and limitations |
|---|---|---|---|:---:|:---:|:---:|---|
| [hr16-117](https://www.congress.gov/bill/117th-congress/house-bill/16/titles) | Unknown | Unknown | Unknown | J | J | J | The title reserves a number for the Minority Leader. No policy or topics are assigned. |
| [s187-115](https://www.congress.gov/bill/115th-congress/senate-bill/187/titles) | Private relief | Unknown | Unknown | S | J | J | Named private relief is clear. Missing policy justifies abstaining under the stated rule, although the private legislation subject is informative. |
| [s4623-117](https://www.congress.gov/bill/117th-congress/senate-bill/4623/titles) | Other / unclear mechanism | Public administration | Public procurement | J | S | S | Procurement innovation is the stated aim. A specific instrument is unclear. |
| [hr1789-118](https://www.congress.gov/bill/118th-congress/house-bill/1789/titles) | Penalties, offenses or civil liability | Agriculture and food | Agriculture and food — general | S | S | J | The title raises a civil penalty for foreign agricultural investment disclosure violations. The agriculture list has no investment-disclosure category. |
| [s1895-115](https://www.congress.gov/bill/115th-congress/senate-bill/1895/titles) | Reauthorization or extension | Tribal affairs | Tribal affairs — mixed | S | S | J | The reauthorization concerns Tribal housing. Multiple subjects fit land, governance and social services and there is no dedicated Tribal housing sector. |

### Twenty additional coverage cases

| Bill | Assigned mechanism | Assigned domain | Assigned sector | Type | Domain | Sector | Evidence and limitations |
|---|---|---|---|:---:|:---:|:---:|---|
| [s2128-116](https://www.congress.gov/bill/116th-congress/senate-bill/2128/titles) | Exception, exemption or waiver | Financial services | Consumer credit and finance | S | S | S | A bankruptcy means-test exception for reservists aligns with the consumer credit subject. |
| [hr7111-115](https://www.congress.gov/bill/115th-congress/house-bill/7111/titles) | Loans, guarantees or debt relief | Emergency management | Disaster recovery and insurance | A | S | S | The title requires transparency and notification of disaster loan recipients. Loans are involved, but the operative change is notice. |
| [hr4302-116](https://www.congress.gov/bill/116th-congress/house-bill/4302/titles) | Permission or authorization | Housing and community development | Housing affordability and supply | S | S | A | Data sharing by public housing agencies is authorized. The specific objective is services for homeless people, also a separate sector. |
| [hr5639-118](https://www.congress.gov/bill/118th-congress/house-bill/5639/titles) | Commission, board or task force | Labor and employment | Workforce and apprenticeships | S | S | S | Establishment of a workforce commission directly supports the labels. |
| [s1257-115](https://www.congress.gov/bill/115th-congress/senate-bill/1257/titles) | Funding authorization or restriction | Social and family services | Children and foster care | S | S | S | Electronic interstate placement of children in foster care includes explicit funding as well as a mandate. |
| [s2838-116](https://www.congress.gov/bill/116th-congress/senate-bill/2838/titles) | Disclosure, transparency or notice | Arts, history and sports | Athletics and recreation | S | S | S | The Olympic sports amendment explicitly calls for transparency at the Center for Safe Sport. |
| [hr2796-115](https://www.congress.gov/bill/115th-congress/house-bill/2796/titles) | Repeal, rescission or termination | Civil rights and liberties | Gender and sex equality | A | S | S | Repeal language is rhetorical and names no instrument. The assigned sex-discrimination subject supports the sector. |
| [hr6016-116](https://www.congress.gov/bill/116th-congress/house-bill/6016/titles) | Post office designation | Public administration | Postal services | S | S | S | Both introduced title entries designate the same Surprise, Arizona post office. Quotation marks differ. |
| [hr1031-116](https://www.congress.gov/bill/116th-congress/house-bill/1031/titles) | Land or property transfer | Tribal affairs | Tribal land and water | S | S | S | Land in San Diego County would be placed into trust for the Pala Band. |
| [hr8120-117](https://www.congress.gov/bill/117th-congress/house-bill/8120/titles) | Sanctions and trade restrictions | Foreign affairs and trade | Sanctions and export controls | S | S | A | Russia product import prohibitions are trade restrictions. An import ban could be a sanction, though the title gives no export restriction or rationale. |
| [hr2385-115](https://www.congress.gov/bill/115th-congress/house-bill/2385/titles) | Tariff or customs treatment | Foreign affairs and trade | Customs and market access | S | S | S | Television-component tariff inversions directly concern customs treatment. |
| [s3293-116](https://www.congress.gov/bill/116th-congress/senate-bill/3293/titles) | Pilot or demonstration | Agriculture and food | Nutrition and assistance | S | S | S | A school nutrition education pilot fits the named pilot mechanism and food sector. |
| [hr6434-117](https://www.congress.gov/bill/117th-congress/house-bill/6434/titles) | Conservation or heritage designation | Land, water and wildlife | Parks heritage and trails | W | S | S | The proposal creates a history network within the National Park Service. The agency name does not designate a conservation or heritage area. |
| [hr6126-118](https://www.congress.gov/bill/118th-congress/house-bill/6126/titles) | Appropriations and rescissions | Tax and public finance | Government spending | S | S | S | Supplemental emergency appropriations for the response to attacks in Israel are government spending. |
| [s51-116](https://www.congress.gov/bill/116th-congress/senate-bill/51/titles) | Recognition or charter | Tribal affairs | Tribal governance and recognition | S | S | S | Extending federal recognition to the Little Shell Tribe is explicit. |
| [hr1472-115](https://www.congress.gov/bill/115th-congress/house-bill/1472/titles) | Eligibility, benefits or coverage | Defense and veterans | Service members and families | S | S | S | The bill expands caregiver benefits and compensation for uniformed personnel. Veterans are also prominent. |
| [s3284-117](https://www.congress.gov/bill/117th-congress/senate-bill/3284/titles) | Eligibility, benefits or coverage | Defense and veterans | Veterans benefits and services | W | S | S | The proposal requires an information helpline. Existing benefit information is its subject and no benefit or eligibility change is specified. |
| [hr5325-118](https://www.congress.gov/bill/118th-congress/house-bill/5325/titles) | Other tax or revenue change | Tax and public finance | Excise and sales taxes | S | S | S | Water use during drought would face an excise tax. |
| [s2325-117](https://www.congress.gov/bill/117th-congress/senate-bill/2325/titles) | Grants and competitive awards | Justice and public safety | Firearms and explosives | S | S | S | State grants would support firearms licensing requirements. |
| [s1166-118](https://www.congress.gov/bill/118th-congress/senate-bill/1166/titles) | Study, audit or report | Health care | Medical research and disease | S | S | W | The Comptroller General would report on public health messaging. Disease appears in the agency name and no disease-specific or medical research activity is named. |

## Reproduction and scope

The [review script](../../../../scripts/review_stage_taxonomy_sample.py) reads the eight unscored columns of the frozen classification export, selects the IDs and retrieves the official introduced titles, current policy and legislative subjects from the matching GovInfo BILLSTATUS XML. It rejects unexpected columns, duplicate IDs or a changed plan. From the repository root with the frozen archives and taxonomy export available, run the command below.

```sh
python3 scripts/review_stage_taxonomy_sample.py
```

The first output line reports counts and hashes. The remaining 55 JSON lines give the selected IDs in review order, source metadata, XML hashes, assigned labels and exact policy and subject comparisons. Synthetic checks verified order invariance, the fallback priority and the first 30 hash-ranked IDs.

- Sampling plan SHA-256 before the results section `b954e0e62dc818e397e5391e0473ac417e4717ead5bf64a6c52a2c81f1f63f45`
- Classification input SHA-256 `f734436742a5f475d470c68ebc41555221a26b5b8505d8a43316a796ec6257a2`
- Review script SHA-256 `f46c5b4d5aec1283803a7dafc9173e264789ece8880591e41ad3e6103605ec29`

The plan was written locally before the classification export became available, without an outside time witness. Initial notes for the 30 hash-ranked IDs used raw archive metadata before the assigned labels were examined. The reviewer knew the taxonomy design and saw proposed labels during assessment. This was one qualitative review by an AI agent, without independent human adjudication, expert agreement measures or access to full bill text. The script reproduces selection and evidence. The ratings are judgments. The enriched cases intentionally overrepresent less common assignments. A single case in a category cannot establish its reliability. The assessment cannot determine historical availability of policy or subject labels, predictive value, legal effects or industry exposure. No model was fit or scored in this review.
