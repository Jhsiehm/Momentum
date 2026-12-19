# Sponsorship histories for the stage panels

**Every one of the 7,284 distinct bills matched one named sponsor.** There are 88,845 cosponsorship records representing 88,841 distinct bill–member pairs. Four people withdrew and rejoined a bill. Across all 96,129 sponsor and cosponsor records, every Bioguide ID matched the separate service roster. Of 1,573 people in the roster, 1,549 appear at least once and 24 have no recorded role in this selection.

This December 18, 2026 inspection implements the sponsorship section of the [member history extension](../../research/STAGE_MEMBER_HISTORY_20261218.md). Its question was who sponsored and joined the selected bills, when those events were recorded, and which source limitations change how totals should be interpreted. It is a descriptive linkage study. No scoring, model fitting, outcome certification, feature tuning or live forecast occurred.

## Population and coverage

The [stage cohorts](../../research/STAGE_TRENDS_20261218.md) contain 7,278 unique bills after deduplicating the overlapping stages and panels. Twenty-four of the [30 illustrations](2026-12-18-stage-examples.md) were already present. H.R. 214, 221, 233, 237, 10179 and S. 1555 in the 119th contribute the six additional records. Non-bill measures and people without a specific reported role are excluded from the role ledger. Roster summaries deliberately retain the 24 zero-role members.

| Congress | Bills and sponsors | Distinct cosponsor pairs | Bills with no recorded cosponsor |
|---|---:|---:|---:|
| 106 | 124 | 2,430 | 30 |
| 107 | 99 | 2,757 | 30 |
| 108 | 102 | 1,832 | 32 |
| 109 | 92 | 2,321 | 33 |
| 110 | 100 | 3,238 | 17 |
| 111 | 92 | 2,359 | 25 |
| 112 | 57 | 1,976 | 12 |
| 113 | 38 | 726 | 6 |
| 114 | 77 | 1,522 | 14 |
| 115 | 117 | 1,882 | 12 |
| 116 | 368 | 9,558 | 25 |
| 117 | 589 | 12,994 | 51 |
| 118 | 2,601 | 23,883 | 551 |
| 119 | 2,828 | 21,363 | 702 |
| **Total** | **7,284** | **88,841** | **1,540** |

The 119th is ongoing. These counts describe the stage selection, which extends furthest back for the unusual resolving-differences path. They cannot be used as a member’s lifetime legislative output, support rate, win rate, agenda influence or measure of productivity across Congresses. Zero recorded links do not certify that no one joined a bill. The original URLs and person identifiers are retained in the local ledger. Names are labels, never join keys.

## Sources, role definitions and caveats

- For 7,061 bills from the 108th through 119th, the [GovInfo bill-status records](2026-12-18-stage-sources.md) produced 83,658 dated cosponsorship episodes. Each XML digest matched the selected source bytes. These episodes include 29,968 original cosponsorship flags and 32 withdrawal dates. The 32 withdrawals concern 31 distinct pairs. There are 83,626 distinct pairs with an observed episode without a recorded withdrawal. The convenience field `active` has that narrow meaning, even for expired bills. A withdrawal and a subsequent return can count in both columns.
- The [BICAM bills archive](https://downloads.bicam.net/bills/bicam_bills.zip) provided 223 sponsor and 5,187 cosponsor identities from the 106th and 107th. Its two relevant CSVs have only bill and member IDs. All 5,187 early cosponsor dates, original flags and withdrawals remain unavailable. Derived bill-level original, withdrawal and active counts are null there. Member aggregates count the observed GovInfo flags and report undated BICAM links separately. No date, status, party preference or vote was guessed to complete a row.
- For sponsor rows the bill introduction date marks the associated bill event. It does not certify the start date of the current named sponsor’s role or recover every sponsor succession. Only GovInfo cosponsorship dates are direct joining events. Member first and last dates use reported joining dates and bill introductions for sponsors. Rows without dates do not affect either endpoint.
- GovInfo party codes are the source’s recorded labels. Earlier sponsor party uses the [dated service roster](2026-12-18-stage-members.md) at introduction. Undated early cosponsors are assigned a party only when a single party is present during overlapping service in that chamber and Congress. Ambiguous parties remained blank for 25 of 5,187 early cosponsorships, involving G000280 (11), M000206 (7) and F000257 (7). A party recorded in a current rendition may differ from a member’s precise affiliation at an earlier point.
- Sponsor labels were 4,026 Republican, 3,231 Democratic, 24 I and 3 ID. Cosponsorship **episodes** were 46,915 D, 41,550 R, 345 I, 8 ID, 1 L, 1 Popular Democrat and 25 unresolved. Different party labels are preserved. The joined party history in a member summary lists observed labels, without implying that each was held simultaneously.
- A role is evidence only of sponsorship or cosponsorship. No committee attendance, reporting, chair role or individual vote is assigned from a bill listing a committee. The [chair analysis](2026-12-18-stage-chairs.md) uses a separate dated roster and identified referral panels. The [registered prior-Congress comparison](../../research/STAGE_MEMBER_HISTORY_20261218.md) needs the full previous Congress inventory and does not use these selected role counts as its denominator.

## Every rejoining case and disagreement

Three original cosponsors of [H.R. 6116 in the 118th](https://www.congress.gov/bill/118th-congress/house-bill/6116/cosponsors) were recorded on October 30, 2023 and withdrew November 1. L000596 rejoined April 16, 2024. G000578 and S001214 rejoined May 14, 2024. On [S. 1383 in the 119th](https://www.congress.gov/bill/119th-congress/senate-bill/1383/cosponsors), W000790 joined July 10, 2025, withdrew July 14, rejoined September 18 and withdrew again February 25, 2026. All eight episodes remain in the ledger and count as four distinct bill–cosponsor pairs. No member was counted both as sponsor and cosponsor of the same selected bill.

Of the 223 older bills, 220 link counts agree with BICAM’s separately reported totals. The exceptions are [H.R. 1654](https://www.congress.gov/bill/106th-congress/house-bill/1654/cosponsors), 6 reported versus 7 linked, [H.R. 1832](https://www.congress.gov/bill/106th-congress/house-bill/1832/cosponsors), 16 versus 17, and [H.R. 833](https://www.congress.gov/bill/106th-congress/house-bill/833/cosponsors), 106 versus 107. The review retained each named link. Withdrawals are one possible explanation, but the link table cannot adjudicate that question. The discrepancies do not alter the selected bills or the historical passage outcomes.

## Validation, files and replay

The [ledger builder](../../../scripts/stage_sponsors.py) reads checked XML members and the two pinned CSV ranges. Dates are required on all GovInfo cosponsor records. No observed join preceded introduction, no withdrawal preceded its join and no role date crossed the December 18 cutoff. A separate count from the saved tabular rows agreed with total roles, people, bills, party labels and repeat episodes. Member-level and bill-level distinct cosponsor totals both equal 88,841. Normal and optimized replays returned identical ledger and summary bytes. A separate human history audit, a source-independent proof of completeness, and a review of each member’s intent did not occur. No elapsed time or cost was measured.

The retained local files are [individual episodes and links](../../../data/stage-study/sponsors/roles.tsv), [bill summaries](../../../data/stage-study/sponsors/bills.json), [member summaries](../../../data/stage-study/sponsors/members.json), [coverage and repeat records](../../../data/stage-study/sponsors/audit.json), [count discrepancies](../../../data/stage-study/sponsors/count-review.json) and the [BICAM range manifest](../../../data/stage-study/sponsors/bicam/manifest.json). Raw histories remain in ignored storage. The Git copy includes code and this aggregate audit only. The baseline files come from the [official and early sources](2026-12-18-stage-sources.md), [stage illustrations](2026-12-18-stage-examples.md) and [member service audit](2026-12-18-stage-members.md).

The five [supplementary tests](../../../tests/test_stage_role_audit.py) passed under normal and optimized Python. They check separate receipt and referral events, tabling of reconsideration, second-passage exclusion, ambiguous party switches and withdrawal or rejoining counts. These are synthetic logic checks. They do not establish historical completeness.

```sh
python3 -m unittest tests.test_stage_role_audit -v
python3 -O -m unittest tests.test_stage_role_audit -v
# With the selected bill projection, roster and study archives in place
python3 -m scripts.stage_sponsors --acquire
python3 -m scripts.stage_sponsors
python3 -O -m scripts.stage_sponsors
```

The first command permits missing BICAM ranges to be fetched. Replays without that switch use only retained files. Pinned size, ETag, central-directory digest, content ranges, object version, decoded size, CRC and CSV hashes are checked. A changed public archive cannot silently replace this observation.

| Item | SHA-256 |
|---|---|
| Source code | `4e6388b8343c5c42123a549731258906d6712e3802179205874e740236e81aff` |
| Original bill selection | `9627b65105b6c7844439e212e70008fa87b56650a9328d61004cd78f94d0e29f` |
| Thirty illustrations | `727a841936adcef75c0425e577cbacdf8fca16a5bc69b00c0e5da6b7cf1590f9` |
| Member roster | `98e46745929f8337897172ea228657bbe02272d456d517c89903ea4ccbab1f7d` |
| BICAM range manifest | `4c92b64469d58e6edabae1c4d7c3ba2ea915b3030167a6729bcbc7d19902c032` |
| BICAM sponsors | `c8d0443e940d728e1e063003d2ca98424530101eae6529f7b5576a4313dfd298` |
| BICAM cosponsors | `365c8340a1a1eceae8ddf0d41f86d5718fbad728f3fca9b9949160edd619fb41` |
| BICAM bill metadata | `b1c21c729eedcc9868424d9f8813bf8d40c074d120445428ea90bbca99025832` |
| Role ledger | `61481930d8cacb28e921107755e8396d36ac90dd1e2a84fed7b9a6b94809b5a2` |
| Bill summaries | `2196a09700d9673a1969d1a9adcb13884c6302976ca37cbce9e2041046b335d9` |
| Member summaries | `85d2b02802de246e57351e215c376c4a488812c0a832204e1c1bdec73cb2e31f` |
| Role audit | `880d05f91c972b44d2cc97787863bf144a330da8d723782cd721106d02198d3b` |
| Count review | `77767286f6dd18fbf0c3f77842c2e3f805c49fb733231fda811be5e2ce73f677` |
