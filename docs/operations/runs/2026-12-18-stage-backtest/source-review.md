# December 18 stage backtest source review

**Zero mismatches** across 56,626 bill IDs, 509,634 dispositions and date windows, 176,166 eligible event indicators and 2,994,822 feature comparisons. The 12,956 recorded events are bill–target observations. The same bill can enter several targets. Counts precede the family and exposure screens in the [registered experiment](../../../research/STAGE_PROXY_BACKTEST_V1.md).

## Evidence

The source builder's author wrote a [separate replay](../../../../scripts/review_stage_backtest_source.py) after scoring. It imports no builder, classifier, fitter or evaluator. The Docker run exited successfully. It covered every H.R. and S. record in the four Congresses without sampling, fitting or rescoring.

| Congress and type | XML IDs | Windows | Eligible | Recorded events |
|---|---:|---:|---:|---:|
| 115/hr | 7,394 | 66,546 | 24,180 | 3,355 |
| 115/s | 3,805 | 34,245 | 12,029 | 819 |
| 116/hr | 9,062 | 81,558 | 28,125 | 2,268 |
| 116/s | 5,086 | 45,774 | 15,389 | 713 |
| 117/hr | 9,709 | 87,381 | 30,079 | 2,295 |
| 117/s | 5,357 | 48,213 | 16,645 | 851 |
| 118/hr | 10,564 | 95,076 | 32,674 | 1,969 |
| 118/s | 5,649 | 50,841 | 17,045 | 686 |

- **Identity.** The replay verified all eight source output hashes in the [registration](registration.json) and all eight archive and eight projection hashes in the two bound manifests. Each XML digest matched its projection. The raw bill type, number and Congress matched each inventory and family ID. Each unique ZIP member was consumed once. Every stream was exhausted.
- **Dates and indicators.** For all 56,626 bills, seven dates matched including absent values. They covered introduction, House and Senate passage, first and second passage, calendar placement and enactment. Raw XML passage required source 9 codes 8000 and 17000. Law dates used the enactment action type or signed and became-law prefixes. Committee work, floor and resolution dates came from the frozen projection. The replay used calendar-day lags and independently specified Congress closing dates to check every checkpoint, horizon, status and eligible indicator. A zero records no qualifying action in this source.
- **Features.** Each of 17 values matched on all 176,166 eligible rows. The XML checks covered chamber, party, initial referrals, active cosponsors, opposition, bipartisanship, action count, distinct action days, actions in the last 30 dates, recency, origin report and calendar placement. Activity ran from introduction through the checkpoint. Withdrawals through that date were excluded. Report flags required source 9 code 5000 for H.R. or 14000 for S. The five date-derived checks covered age, days left, previous interval, committee and floor indicators. The last three can depend on projected milestones.

## Dispositions

Every target reconciled to 56,626 opportunities. Prior includes early passage for day 30. Short includes incomplete day-30 windows. Boundary covers passage on day 30 or 120. There were no missing introduction or pre-introduction checkpoint exclusions.

| Target | Eligible | Reserved | Stage absent | Prior | Same day | Short | Boundary |
|---|---:|---:|---:|---:|---:|---:|---:|
| `intro_next` | 52,963 | 20 | 0 | 0 | 354 | 3,289 | 0 |
| `committee_next` | 7,450 | 20 | 48,876 | 72 | 5 | 203 | 0 |
| `floor` | 565 | 20 | 52,334 | 0 | 3,662 | 45 | 0 |
| `first` | 3,545 | 20 | 52,382 | 0 | 15 | 664 | 0 |
| `second` | 771 | 20 | 55,202 | 0 | 10 | 623 | 0 |
| `resolve` | 122 | 20 | 56,387 | 0 | 6 | 91 | 0 |
| `intro` | 53,182 | 20 | 0 | 0 | 131 | 3,293 | 0 |
| `committee` | 7,451 | 20 | 48,876 | 72 | 4 | 203 | 0 |
| `day30` | 50,117 | 20 | 0 | 621 | 0 | 5,840 | 28 |

## Reproduction

With the original run directory, frozen GovInfo archives, projections and registered image available locally, run this from the repository root.

```sh
python3 scripts/review_stage_backtest_source.py
```

The launcher mounts only the replay, registration, source directory, eight ZIPs and eight projections, all read-only. It disables networking and drops capabilities. It prints the JSON report to standard output and raises an error on a mismatch.

- Registration SHA-256 `bb3a193da597aad0571cc4e786d1cad97c884074a82b5378cfe0faf8f604f75f`
- Docker image `sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515`
- Replay SHA-256 `15278f1679ddf2a6f1dffcf51ab7b24c5a8dc84605c332b4791d724a6bec0a32`

For each archive the replay hashes the expected rows in projection and fixed target order. Each row includes identity, dates and disposition. Eligible rows also include the event indicator and 17 checked fields. Encoding is sorted-key compact JSON, one row per line with a trailing newline.

| Archive | SHA-256 of reconstructed rows |
|---|---|
| 115/hr | `4a5c4cdd2f7d312669a632d1a6a6b25d425651ab15a39fcab1c4f35fe8892eea` |
| 115/s | `63b24a24999d132a543f962895381dc2d9c80956eb7ff9a566e8100f8d3d7954` |
| 116/hr | `8f5b5d33a1674e1c2d8e68477b356304af12d35d0d9ffff186129c9a6730bc3f` |
| 116/s | `5d0da6d626081a425b36f5318142e0d186a9c80f971567400dcf66e6028905eb` |
| 117/hr | `679733539e3c0294b7f6130bf2d91b10ab9a2dd731ada173ae4c534fe1e249d3` |
| 117/s | `96d9541b7e27797ec53742cd8ff3d4a55f3133ff4e83869f4996c2227bd63715` |
| 118/hr | `1681330ac92a23d3c2ff4627e5cfab013c3c2d1a7b3b2baf010b4fa2ccb1e846` |
| 118/s | `2bedda51abedf48834bf2b7ba09e0fc17af2c0091c3b926a85c3c85bea9c5f99` |

## Limits

The replay establishes consistency under the registered proxy rules. It shares the source author's assumptions and the frozen public metadata. It provides no independent human adjudication of committee, floor or resolution actions, historical availability or omitted events. Family rows were checked by ID only. Title relationships, chair and control assignments, prior member histories, family partition and prediction calculations fall outside this review. It cannot establish forecast accuracy or qualify the model for live use.
