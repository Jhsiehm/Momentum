# Classifying the 115th–118th Congress bill inventory

The [v1 classifier](../../scripts/stage_taxonomy.py) describes 56,626 H.R. and S. records for the [historical policy comparisons](STAGE_POLICY_ATLAS_20261218.md). It produces one row per canonical bill ID, including reserved numbers. The rate analysis separately determines eligibility. No outcome, action after introduction, passage date, prediction, display title, sponsor identity or fitted weights enter a rule. Current policy and subject annotations can nevertheless reflect later developments. These are retrospective descriptions.

## What the columns mean

- **Policy, topics and referrals** preserve the official policy area, each unique official legislative subject and each initial origin-chamber committee code. The [frozen projection](../../scripts/stage_trends.py) takes committee referrals and original reports on the introduction date. Subject and committee lists use sorted unique values separated by ` | `. Missing fields remain `Unknown`. The 1,070 subject labels and 39 referral codes overlap across records.
- **Bill type** uses a fixed priority list of 29 regular expressions on the official title as introduced. The first match assigns one mechanism. Narrow actions such as post office naming outrank general amendment wording. Multiple mechanisms can therefore be lost. Missing or conflicting wording and reserved numbers yield `Unknown`. A present title without a match yields `Other / unclear mechanism`. The mechanism code is in `basis`. No title is exported.
- **Industry and sector** use a manual crosswalk from 33 official policy areas to 24 broad industries or public domains. These labels describe the bill's area of activity, without identifying a regulated company or conferring an official industry code. A postal naming rule directly identifies public administration and postal services. Other missing policy labels leave both levels unknown.
- **Sector evidence** uses the domain's fixed vocabulary. Each candidate gets a pair consisting of a title match indicator and the count of distinct normalized subjects matching its expression. Compare the title indicator first and then the count. A unique winner gets its label, ties for positive evidence get the domain's mixed label and no matching evidence gets the general label. Alphabetical subject order has no effect. The `basis` field records the mechanism key, domain source, title support when present, matching subject count and any tie.

The first extraction stopped at [H.R. 1449](https://www.congress.gov/bill/116th-congress/house-bill/1449/titles) because two introduced official titles differed by quotation marks. The completed run compares distinct normalized word sequences after Unicode normalization, case folding, non-ASCII-alphanumeric separator replacement and whitespace collapse. It leaves 77 records with competing wordings and 20 reserved numbers without a mechanism. No record was replaced.

## Coverage and known limitations

Of 56,626 records, 210 lack policy, 16,622 lack subjects and 735 lack initial referral codes. There are 41,219 specific sector assignments, 7,697 mixed, 7,502 general and 208 unknown. Mechanisms include 524 post office designations, 2,549 studies, audits or reports, 9,937 unclear and 97 unknown. Coverage cannot establish semantic accuracy.

The [independent review](../operations/runs/2026-12-18-policy-atlas/label-review.md) selected 30 general and 25 targeted cases. The reviewer found five materially unsupported cases, eight ambiguous cases and two missed opportunities for specificity. All 55 policy and subject sets matched their XML. Known failures include greenhouse gas terminology matched to pipelines (H.R. 8499, 117th), a tax exclusion classified in the credits and deductions sector (S. 4713, 116th), a park network treated as a heritage designation (H.R. 6434, 117th), an information helpline treated as a benefits change (S. 3284, 117th), and public health messaging treated as research (S. 1166, 118th). The rules and table remain as reviewed. The sample does not estimate overall accuracy. See the [analysis receipt](../operations/runs/2026-12-18-policy-atlas.md) for the case review and outcome-based comparisons.

## Offline replay

Use the locally retained [GovInfo archives](../operations/runs/2026-12-18-stage-sources.md), projection3 and the stage Docker image. The classifier pins the two manifests and verifies every archive, projection, XML hash and bill identity. Existing outputs must match byte for byte. Six synthetic [logic tests](../../tests/test_stage_taxonomy.py) and the complete extraction passed under ordinary and optimized Python in the same offline image. No forecasts were issued or modified.

```sh
mkdir -p data/backtest-20261218/taxonomy
run_momentum_taxonomy() {
  docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
    -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/tests:/study/tests:ro" \
    -v "$PWD/data/stage-study/projection3:/study/data/stage-study/projection3:ro" \
    -v "$PWD/data/stage-bulk:/study/data/stage-bulk:ro" \
    -v "$PWD/data/backtest-20261218/taxonomy:/study/data/backtest-20261218/taxonomy:rw" \
    momentum-stage:v1 "$@"
}
run_momentum_taxonomy -m unittest tests.test_stage_taxonomy -v
run_momentum_taxonomy -O -m unittest tests.test_stage_taxonomy -v
run_momentum_taxonomy -m scripts.stage_taxonomy
run_momentum_taxonomy -O -m scripts.stage_taxonomy
```

| Item | SHA-256 |
|---|---|
| Docker image | `aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515` |
| Projection index | `62e18e31972292dc53491e7993103a7c25db873eae0696e4fb610a2c65066dda` |
| Archive manifest | `8fb76412bbbd68f3f10f3d97a92d291a0b239ec98f3b4d86b5fa1f00895e00ce` |
| Classifier | `6a689b77c8cde23f7e19e734499421ba735606a2e41f10519dc8678cb7c2d2da` |
| Tests | `d1e8c482a65a0ab5b68a144606f309a5475b643446d3adfddbe5faa7a0d1d734` |
| Local classification.tsv | `f734436742a5f475d470c68ebc41555221a26b5b8505d8a43316a796ec6257a2` |
| Local coverage.json | `af97944a283479c4264e63d25b211b6aa1bba331588035ec208153bb04a59f87` |
