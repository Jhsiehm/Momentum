# Independent check of policy group totals, December 18, 2026

**All 16,003 historical groups and all 67,435 endpoint–group combinations reconciled.** The [reviewer](../../../../scripts/review_stage_policy_atlas.py) rebuilt category membership and arithmetic without importing the [producer](../../../../scripts/stage_policy_atlas.py). It checked the [atlas plan](../../../research/STAGE_POLICY_ATLAS_20261218.md) against the completed second export. The initial launch stopped at the shell mount argument before reading the inventory.

The original-source replay joined all 56,626 [bill records](bills.tsv) to the pinned family inventory, eight original bill projections and classification output. It verified each label, subject set, referral set and stage date. It derived passage from the originating chamber date and bicameral passage from both chambers' dates. Every enacted flag had a law date. The only exclusions were 20 reserved numbers. The 56,606 included bills represent 29,526 proxy families. The audit found 8,797 with substantive movement, 4,224 with originating passage, 1,404 with both chambers and 1,377 with a recorded law. There were 219 resolving-differences records. The mutually exclusive stopping counts were 47,809 without movement, 4,573 with activity before passage, 2,820 with one chamber, 27 with both chambers but no law and 1,377 with a law.

A separate NumPy implementation expanded unique labels into bill–group pairs. The [historical table](rates.tsv) covers 1,225,243 memberships and 784,147 checked numeric or missing fields. This includes all 829 eligibility flags marked rankable, four period counts per group, stops, event and split counts, rates, Wilson bounds, clustered standard errors from family-level hit and bill totals, and expected rates by Congress, origin and quarter of term. The final January tail was assigned to quarter eight. The stored gap is a proportion, so multiplying by 100 gives percentage points. The check covers eligibility for rankings, without checking a separate display's sort order.

The [window table](windows.tsv) covers all 76,379 locked cases, 1,490,176 memberships and 606,915 checked fields. The reviewer joined the [frozen case files](../2026-12-18-stage-backtest/score-hashes.json) by bill, Congress and family, then aggregated observed events, expected counts, both Brier errors, misses and false alarms. It verified the 0.5 decision threshold. Earlier [prediction checks](../2026-12-18-stage-backtest/review.json) cover individual loss values. Counts and keys required exact equality. Other values used absolute tolerance 1e−10 times the larger of one and the recomputed magnitude.

| Endpoint | Cases | Groups | Memberships |
| --- | ---: | ---: | ---: |
| intro_next | 23,193 | 11,955 | 412,868 |
| committee_next | 3,125 | 7,831 | 90,534 |
| floor | 352 | 4,015 | 15,808 |
| first | 1,248 | 6,080 | 38,931 |
| second | 245 | 3,302 | 11,726 |
| resolve | 35 | 2,291 | 4,690 |
| intro | 23,275 | 12,136 | 425,080 |
| committee | 3,125 | 7,831 | 90,534 |
| day30 | 21,781 | 11,994 | 400,005 |

Both offline Docker runs used the pinned Python 3.12.16 and NumPy 2.2.6 image. The optimized public replay and normal original-source replay returned identical counts and digests. The public run starts from the published bill register. The original run additionally requires the retained projection directory and classification file. From the repository root, use the following public replay.

```sh
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
  --mount type=bind,source="$PWD/scripts/review_stage_policy_atlas.py",target=/study/check.py,readonly \
  --mount type=bind,source="$PWD/docs/operations/runs/2026-12-18-stage-backtest",target=/study/docs/operations/runs/2026-12-18-stage-backtest,readonly \
  --mount type=bind,source="$PWD/docs/operations/runs/2026-12-18-policy-atlas",target=/study/rows,readonly \
  momentum-stage:v1 -O check.py rows
```

The original-source equivalent is `python scripts/review_stage_policy_atlas.py data/backtest-20261218/atlas2 --sources`. SHA-256 values for the reviewer and the three identical runtime and published files follow.

| File | SHA-256 |
| --- | --- |
| Reviewer | `f31d941b807730be7197759ed722d5db7e88727973af8f7ef40cc90c9e6098b3` |
| Bills | `053d4e2148f1349ec216c37987a47508c3a5ef9eb4868e7e9f321395d62e2a47` |
| Rates | `6eecb0533deee0c3f989ac97bd1251d1646bb4dd15dd1fbc8446be4a668f6327` |
| Windows | `bbc6f574b2432a91c829e82e813897cd20422fe3115ea23ec5152085f5d56780` |

Memberships overlap. Pooled case errors weight individual bills, unlike the original equal-Congress comparison. The check used known historical results and existing labels. It did not fit models, revisit raw XML, certify family relationships, validate label meaning or infer causation. The [separate label review](label-review.md) addresses the classifier's limitations.
