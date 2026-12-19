# Committee actions and panel identities

The pinned [GovInfo BILLSTATUS archive](https://www.govinfo.gov/bulkdata/BILLSTATUS) contains 84,328 H.R. and S. XML records for Congresses 114–119. Of these, 31,496 bills have at least one retained event and 11,435 have substantive work. Across 37 parent panels, the 61,437 retained event labels collapse to 44,192 distinct bill, parent and day combinations, including 15,619 with substantive work. The earliest and latest retained days are January 7, 2015 and December 10, 2026. The 119th Congress remains incomplete. This source extraction performed no model fitting, scoring, or attribution of legislative failure.

## Extraction and timing

The [parser](../../../../scripts/agenda_actions.py) validates the archive index hash, checks all twelve ZIP hashes, rejects unsafe declarations and matches each XML bill identity to its archive member. For the row key `id, day, panel, kind`, use one observation even when multiple subcommittees, duplicated actions or separate sources support the same parent on the same day. Distinct types may describe one meeting. A single meeting can touch many bills. These rows do not establish the count of separate meetings.

- Committee action wording must describe a held hearing, explicit markup, held consideration, successful order to report, or referral or re-referral to a subcommittee. The latter includes a source misspelling of subcommittee. A combined consideration and markup supplies both fields. A report, consent request, discharge, referral to a full committee, or consideration on the floor alone supplies none.
- Use each action's `actionDate` and its own `committees/item/systemCode`. Independently read parent and nested subcommittee `activities/item` entries for Hearings By, Markup By and subcommittee Referred To. Convert their zoned timestamps to Washington local dates. This moved 9 hearing, 73 markup and 136 subcommittee referral source entries across midnight relative to UTC. For example, S. 300 in the 119th Congress has a markup timestamp of February 21, 2025 at 00:57 UTC and a February 20 order to report. The local markup date is February 20. No inferred times are used.
- Markup requires the explicit action wording or an explicit structured markup attribute. The latter is common in the Senate even when the companion action only mentions an order. Orders are never treated as sufficient evidence of markup. Keep every distinct structured date meeting these rules, including dates with no corresponding action wording. For example, S. 3554 in the 118th Congress has two additional structured hearing dates on January 18 and February 1, 2024.
- Exclude work before introduction and dates after the earlier of December 18, 2026 and January 2 at the close of that Congress. A missing date produces no event. The source counts omitted before deduplication were 724 pre-introduction hearing entries, 8 pre-introduction markup entries, 4 pre-introduction consideration entries, and 2 subcommittee referral entries beyond the cutoff. A hearing on a subject before introduction carries a particularly strong risk of retrospective association.
- Lowercase the committee code and replace its final two digits with `00`. Retain official nonstanding committee prefixes. For an order lacking its own panel, use only a unique same-day markup on the same bill documented in both sources with no competing same-day panel. Exactly five orders met this rule. No retained event had an unknown parent. A future report or undated list of committees cannot supply that attribution.
- The auxiliary index uses all origin-chamber full panels with a recorded activity date prefix equal to introduction for Referred To or Reported Original Measure. It retains the previous study's date-prefix convention to reproduce the projection exactly. Separate codes with `|` and use `unknown` on 1,066 bills without an initial code. All 84,328 bill IDs, introduction dates and sets of initial codes matched the pinned projection. This index does not assign events.
- Action dates and reconstructed local days model the close of a calendar day. Current archive renditions can contain retroactive entries or revisions. No evidence here guarantees when each item first became public. Use a checkpoint cutoff in downstream modeling. Later events are never future schedules.

## Coverage

| Congress | XML bills | Hearing | Markup | Consideration | Order | Subreferral | Event rows | Bill-panel days |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 114 | 10,074 | 780 | 1,798 | 1,302 | 1,345 | 5,374 | 10,599 | 7,958 |
| 115 | 11,199 | 686 | 1,912 | 1,338 | 1,701 | 5,037 | 10,674 | 7,631 |
| 116 | 14,148 | 676 | 1,561 | 1,073 | 1,312 | 4,937 | 9,559 | 7,168 |
| 117 | 15,066 | 831 | 1,579 | 1,065 | 1,421 | 6,349 | 11,245 | 8,757 |
| 118 | 16,213 | 681 | 2,169 | 1,587 | 1,761 | 4,938 | 11,136 | 7,771 |
| 119 | 17,628 | 783 | 2,109 | 1,494 | 1,804 | 2,034 | 8,224 | 4,907 |
| All | 84,328 | 4,437 | 11,128 | 7,859 | 9,344 | 28,669 | 61,437 | 44,192 |

| Kind | Action only | Activity only | Both | Same-day inference | House panel | Senate panel |
|---|---:|---:|---:|---:|---:|---:|
| Hearing | 35 | 9 | 4,393 | 0 | 2,052 | 2,385 |
| Markup | 400 | 3,294 | 7,434 | 0 | 7,831 | 3,297 |
| Consideration | 7,859 | 0 | 0 | 0 | 7,827 | 32 |
| Order | 9,339 | 0 | 0 | 5 | 6,051 | 3,293 |
| Subreferral | 17 | 11 | 28,641 | 0 | 28,669 | 0 |

Subcommittee referrals were observed only for House panels. Many Senate markups are structured-only. These differences in documentation can masquerade as chamber differences in activity. Panel chamber can differ from bill origin. The rows do not record subject-only mentions in meeting notices, cancellation status, member attendance or minutes.

## Outcome-blind source check

Select one event for each Congress and kind by the smallest SHA-256 of the UTF-8 string `agenda-actions-review-v1`, bill ID, day, panel and kind, tab-separated without a trailing newline. Include all five inferred orders as a separate stratum. These are 35 distinct rows. Reopen each ZIP member, locate matching dated committee actions and structured activities independently of the parser and inspect wording, unit codes and local dates. The 30 sampled direct rows had the specified source evidence. All five additional orders had corroborating same-day markup and an order without an explicit committee code. Their panel identity remains an inference. No missing sample slots, discrepancies or replacements were observed.

This review targets positive extractions and the full set of inferred parents. It does not measure recall, assess the authenticity of unrecorded activity, or show that two attributes from the same government feed are independent. It was performed by the source implementer. The links open Congress.gov action histories. The ZIP members and structured activities control the replay because the action pages can change or omit structured-only fields.

| Bill | Day | Parent | Kind | Source | Evidence in the source record |
|---|---|---|---|---|---|
| [hr1769-114](https://www.congress.gov/bill/114th-congress/house-bill/1769/all-actions) | 2015-05-15 | hsvr00 | consideration | action | hsvr03 held a combined consideration and markup. |
| [hr3036-114](https://www.congress.gov/bill/114th-congress/house-bill/3036/all-actions) | 2016-06-15 | sseg00 | hearing | both | sseg04 held a hearing, with a dated hearing activity. |
| [hr3082-114](https://www.congress.gov/bill/114th-congress/house-bill/3082/all-actions) | 2016-05-25 | ssga00 | markup | activity | ssga00 recorded Markup By and the action reports an order. |
| [hr6302-114](https://www.congress.gov/bill/114th-congress/house-bill/6302/all-actions) | 2016-11-16 | hsgo00 | order | action | hsgo00 ordered reporting by voice vote. |
| [hr2490-114](https://www.congress.gov/bill/114th-congress/house-bill/2490/all-actions) | 2015-08-13 | hsas00 | referral | both | hsas02 received a subcommittee referral in both sections. |
| [hr2278-115](https://www.congress.gov/bill/115th-congress/house-bill/2278/all-actions) | 2018-06-27 | hsif00 | consideration | action | hsif18 held a combined consideration and markup. |
| [s441-115](https://www.congress.gov/bill/115th-congress/senate-bill/441/all-actions) | 2018-02-07 | sseg00 | hearing | both | sseg03 held a hearing, with a dated hearing activity. |
| [hr3109-115](https://www.congress.gov/bill/115th-congress/house-bill/3109/all-actions) | 2018-02-14 | ssga00 | markup | activity | ssga00 recorded Markup By and the action reports an order. |
| [hr6755-115](https://www.congress.gov/bill/115th-congress/house-bill/6755/all-actions) | 2018-09-13 | hsju00 | order | action | hsju00 ordered reporting by voice vote. |
| [hr662-115](https://www.congress.gov/bill/115th-congress/house-bill/662/all-actions) | 2017-02-07 | hswm00 | referral | both | hswm02 received a subcommittee referral in both sections. |
| [hr4611-116](https://www.congress.gov/bill/116th-congress/house-bill/4611/all-actions) | 2020-09-30 | hspw00 | consideration | action | hspw00 held a combined consideration and markup. |
| [hr3919-116](https://www.congress.gov/bill/116th-congress/house-bill/3919/all-actions) | 2020-11-17 | hsii00 | hearing | both | hsii00 held a hearing, with a dated hearing activity. |
| [hr935-116](https://www.congress.gov/bill/116th-congress/house-bill/935/all-actions) | 2019-10-23 | hsii00 | markup | both | hsii00 recorded Markup By and held a markup in the action record. |
| [s1289-116](https://www.congress.gov/bill/116th-congress/senate-bill/1289/all-actions) | 2019-05-15 | sscm00 | order | action | sscm00 ordered reporting favorably. |
| [hr2963-116](https://www.congress.gov/bill/116th-congress/house-bill/2963/all-actions) | 2019-05-24 | hspw00 | referral | both | hspw12 received a subcommittee referral in both sections. |
| [hr2872-117](https://www.congress.gov/bill/117th-congress/house-bill/2872/all-actions) | 2022-01-19 | hsii00 | consideration | action | hsii00 held a combined consideration and markup. |
| [hr6337-117](https://www.congress.gov/bill/117th-congress/house-bill/6337/all-actions) | 2022-02-03 | hsii00 | hearing | both | hsii10 held a hearing, with a dated hearing activity. |
| [hr2617-117](https://www.congress.gov/bill/117th-congress/house-bill/2617/all-actions) | 2021-11-03 | ssga00 | markup | activity | ssga00 recorded Markup By and the action reports an order. |
| [hr7780-117](https://www.congress.gov/bill/117th-congress/house-bill/7780/all-actions) | 2022-05-18 | hsed00 | order | action | hsed00 ordered reporting by recorded vote. |
| [hr8960-117](https://www.congress.gov/bill/117th-congress/house-bill/8960/all-actions) | 2022-11-01 | hsju00 | referral | both | hsju08 received a subcommittee referral in both sections. |
| [hr5523-118](https://www.congress.gov/bill/118th-congress/house-bill/5523/all-actions) | 2023-09-20 | hsba00 | consideration | action | hsba00 held a combined consideration and markup. |
| [hr2997-118](https://www.congress.gov/bill/118th-congress/house-bill/2997/all-actions) | 2023-06-22 | hsii00 | hearing | both | hsii10 held a hearing, with a dated hearing activity. |
| [hr6609-118](https://www.congress.gov/bill/118th-congress/house-bill/6609/all-actions) | 2024-02-06 | hsfa00 | markup | both | hsfa00 recorded Markup By and held a markup in the action record. |
| [hr2544-118](https://www.congress.gov/bill/118th-congress/house-bill/2544/all-actions) | 2023-05-24 | hsif00 | order | action | hsif00 ordered reporting by recorded vote. |
| [hr7673-118](https://www.congress.gov/bill/118th-congress/house-bill/7673/all-actions) | 2024-03-15 | hsif00 | referral | both | hsif03 received a subcommittee referral in both sections. |
| [hr826-119](https://www.congress.gov/bill/119th-congress/house-bill/826/all-actions) | 2026-05-20 | hssm00 | consideration | action | hssm00 held a combined consideration and markup. |
| [s2833-119](https://www.congress.gov/bill/119th-congress/senate-bill/2833/all-actions) | 2026-03-19 | sshr00 | hearing | both | sshr00 held a hearing, with a dated hearing activity. |
| [hr6207-119](https://www.congress.gov/bill/119th-congress/house-bill/6207/all-actions) | 2026-09-01 | hsif00 | markup | both | hsif17 recorded Markup By and held a markup in the action record. |
| [s389-119](https://www.congress.gov/bill/119th-congress/senate-bill/389/all-actions) | 2025-03-12 | sscm00 | order | action | sscm00 ordered reporting favorably. |
| [hr6002-119](https://www.congress.gov/bill/119th-congress/house-bill/6002/all-actions) | 2025-11-17 | hsvr00 | referral | both | hsvr10 received a subcommittee referral in both sections. |
| [hr1560-114](https://www.congress.gov/bill/114th-congress/house-bill/1560/all-actions) | 2015-03-26 | hlig00 | order | same day order | Order lacks a code. Only hlig00 has a corroborated same-day markup. |
| [hr5077-114](https://www.congress.gov/bill/114th-congress/house-bill/5077/all-actions) | 2016-04-29 | hlig00 | order | same day order | Order lacks a code. Only hlig00 has a corroborated same-day markup. |
| [hr5412-117](https://www.congress.gov/bill/117th-congress/house-bill/5412/all-actions) | 2021-09-30 | hlig00 | order | same day order | Order lacks a code. Only hlig00 has a corroborated same-day markup. |
| [hr7856-116](https://www.congress.gov/bill/116th-congress/house-bill/7856/all-actions) | 2020-07-31 | hlig00 | order | same day order | Order lacks a code. Only hlig00 has a corroborated same-day markup. |
| [hr8367-117](https://www.congress.gov/bill/117th-congress/house-bill/8367/all-actions) | 2022-07-20 | hlig00 | order | same day order | Order lacks a code. Only hlig00 has a corroborated same-day markup. |

## Reproduction and validation

Execute `python3 -B scripts/agenda_actions.py` at the repository root with the pinned archives and Docker image available. This mounts only the parser, archive manifest and twelve ZIP files read-only, with networking disabled and a separate temporary output directory. A second invocation reproduced identical bytes. The four files reside in ignored `data/agenda-20261219/actions/`. The evidence table repeats each event with its source label. The manifest records per-archive hashes, raw counts, exclusions and totals. It identifies the image by immutable digest. All event keys are unique and match their evidence keys.

Run `python3 -B -m unittest tests.test_agenda_actions -v` for [five synthetic tests](../../../../tests/test_agenda_actions.py). All five passed on the host and in the pinned container with Python optimization enabled. Cases include local-date rollovers, ambiguous parent identity, held versus planned work, failed orders and deduplication. The tests use synthetic examples only.

| Artifact | SHA-256 |
|---|---|
| `scripts/agenda_actions.py` | `5beb0b4b05d7a225205c2409d62efc7f1a8aeaf61e652810b17445bcd010b5ba` |
| `tests/test_agenda_actions.py` | `761a9f8ebc97678ed3f908d916018772fae436d839516beb86d19a78a8661b2c` |
| `data/stage-bulk/manifest.json` | `8fb76412bbbd68f3f10f3d97a92d291a0b239ec98f3b4d86b5fa1f00895e00ce` |
| `data/stage-study/projection3/index.json` | `62e18e31972292dc53491e7993103a7c25db873eae0696e4fb610a2c65066dda` |
| `data/agenda-20261219/actions/events.tsv` | `3f2561cbddb46ae05cefc01700648e568ecee9aef9a273c18530533cf872b800` |
| `data/agenda-20261219/actions/evidence.tsv` | `44c0d60f69cce0ecd404b86ca429f68d5413158060e6795974fdd9be5f208769` |
| `data/agenda-20261219/actions/inventory.tsv` | `b1d75adde42e339cf85fc633c41ceb21455034a068817bc7d46a956984325d6d` |
| `data/agenda-20261219/actions/manifest.json` | `d1622dcc3863ce6a90fbe7948b9ec56b45bb033d11f68a8fc6f9cd1740fe66f7` |
