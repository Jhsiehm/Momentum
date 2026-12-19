# Priority, scheduling and member features

## Outcome-blind XML replay plan

Before selecting or inspecting review cases, fix six screens in this order for each Congress from 115 through 119.

1. Positive reverse support in the 90 days before a backer joined.
2. Earlier reverse support but none in those 90 days.
3. At least one recorded hearing by the checkpoint.
4. Recent committee work but no recorded hearing by the checkpoint.
5. Same-title opposite-chamber match with activity by the checkpoint.
6. Same-title opposite-chamber match without activity by the checkpoint.

For each screen and Congress sort qualifying feature rows by SHA-256 of the UTF-8 string `priority-xml-review-v1`, newline, canonical bill ID, newline, stage, newline, checkpoint date. Take the first as-yet unused bill. Retain shortfalls. Use one query per bill, at most 30 cases. Reconstruct the selected measures with a separate implementation reading pinned XML, without loading the feature builder, model code, evaluation results or case outcomes. For reverse support check all active members, the strict ordering and the 90-day boundary. For hearings compare dated held hearings and the 14-day recency flag. For title matches identify the opposite-chamber bill and inspect dated qualifying activity. Log discrepancies, ambiguities and omissions without changing the features.

## Extraction

The [extractor](../../../../scripts/stage_priority_features.py) produced **151,673 unique bill and stage rows across 43,867 bills**, with 41 finite numeric fields per row. Every active cosponsor count agreed with the independently prepared query input. This step used no evaluation labels, fitted no model and issued no forecasts. The figures below describe feature availability, never predictive accuracy.

Only the 12 pinned H.R. and S. [GovInfo BILLSTATUS](https://www.govinfo.gov/bulkdata/BILLSTATUS) archives for Congresses 114–119, their manifest, the dated role extract, the code and the label-free queries entered the network-disabled extraction container. The 114th supplies prior history for the 115th. Of 84,328 XML files, 83,637 entered the index. The exclusions were 666 introductions after November 26, 2026 and 25 reserved numbers. Of those indexed, 1,774 lacked one qualifying unique official introduced title. The parser omitted 2,457 undated, pre-introduction or post-cutoff actions and 1,334 unusable cosponsor rows, including dates after the cutoff. The effective checkpoint in the supplied rows ranges from January 3, 2017 through November 24, 2026. The same bill can enter different windows, including 14-day and 90-day windows.

### Source-time rules and meaning

- Each focal action must be on or after introduction and no later than the checkpoint. An active member joined by that date and has no withdrawal on or before it for the active stint. When a member leaves and rejoins, the most recent active join governs. A record dated on the checkpoint counts as available by end of day. These are event dates from current public renditions. They cannot prove what was visible to a forecaster that day. Sponsor and cosponsor party fields can also reflect corrected information.
- The [roster snapshot](https://github.com/unitedstates/congress-legislators/tree/869220c8d07fd1edbe61c100219e636d08aa97a8) supplies 49 dated role intervals. The two YAML digests are pinned before extracting only the Speaker and House or Senate majority and minority leaders and whips. The start date is inclusive and the end exclusive. Open roles beginning in the 119th end at the next Congress boundary for this calculation. An absent match means no recorded qualifying role. The roster is a secondary historical record and may omit a role or use a different label. No claim about a verified party agenda follows from leadership, bill number or bipartisan involvement.
- A counterpart must already be introduced in the same Congress in the other chamber. It needs an exact normalized official **title as introduced**, with at least five distinct substantive nonnumeric words. The scanner removes the optional opening “A bill”, applies Unicode normalization, case folding and punctuation tokenization, and retains years and numbers. No later titles, short titles or undated relationship links enter. Identical generic titles can conflate different bills. Related bills can use different wording. “Companion” is a proxy, never a verified relationship. Recorded activity of a counterpart includes qualifying committee work, floor consideration or passage. Origin passage uses Library of Congress source 9 codes 8000 for H.R. and 17000 for S.
- This schedule block uses recorded actions. It does not infer future hearings, floor reservations, canceled meetings or pre-notice publication dates. “Recent” covers the checkpoint and the preceding 14 calendar days unless the field specifies otherwise. A zero log recency can mean a same-day event or no event. Use the accompanying flags. Agenda notices, if analyzed separately, have distinct provenance.
- Historical graph edges count the first dated join per member and bill, even if later withdrawn. Prior means the immediately preceding Congress in the same chamber. Current graph counts use only days **strictly before** the checkpoint, removing the focal bill from the opportunity count and from the pair’s ties. A member moving chambers can have no prior history in the current chamber. Party and sponsorship opportunities are approximate. The denominator is the other member’s bills, with no adjustment for partial terms, issue fit or pairwise service overlap.
- Forward means a backer joined a bill sponsored by the focal sponsor. Reverse means the focal sponsor joined a bill sponsored by the backer. The two ordered features use only reverse joins before the backer joined this bill, across the two history periods. Same-day pairs do not establish order. A repeated tie could reflect common concerns, party, tenure, geography or ordinary cooperation. No quid pro quo, personal intent, direct influence or causal relationship is established.
- Unless a field says otherwise, fractions and means use the active backers as of the checkpoint with equal member weights. Missing history, absent events, empty groups and zero denominators map to numeric zero. The prior coverage field records observed participation. The historic passage share is descriptive, unadjusted and can be noisy for a small portfolio.

### Field dictionary

Nonzero counts use all 151,673 queries. Some zeros are real measured zeros and some denote absent evidence. They must not be interpreted as validated negative labels.

| Group | Field | Nonzero rows | Definition |
|---|---|---:|---|
| coalition | `recent_join_log` | 80,395 | Natural log of one plus active cosponsors who joined within 14 days. |
| coalition | `post_intro_share` | 22,242 | Fraction of active cosponsors whose current stint began after introduction. |
| coalition | `withdrawal_share` | 91 | Former cosponsors divided by all distinct members who had joined. Rejoined active members count as active. |
| coalition | `prior_coverage` | 104,817 | Fraction of active cosponsors with any recorded prior same-chamber sponsorship or cosponsorship. |
| coalition | `prior_passage_mean` | 95,043 | Mean prior share of each known backer’s own bills that passed the originating chamber. Zero if none sponsored. |
| coalition | `prior_passage_max` | 95,043 | Largest such share. A single sponsored bill can produce an extreme value. |
| coalition | `prior_cross_party_mean` | 104,533 | Mean prior share of each known backer’s joins on opposite-major-party bills. Includes zero if no joins. |
| coalition | `prior_reach_mean` | 104,507 | Mean natural log of one plus each known backer’s distinct prior supporters on their own bills. |
| coalition | `prior_selectivity_mean` | 104,817 | Among prior joiners, mean of one minus prior joins divided by total chamber bills sponsored by others. |
| coalition | `recurring_backer_share` | 98,440 | Fraction of active backers who joined another bill from this sponsor in either available period. |
| priority | `sponsor_leader` | 1,698 | Sponsor holds a recorded leadership role on the checkpoint date. |
| priority | `leader_cosponsor` | 4,889 | At least one active cosponsor holds such a role on that date. |
| priority | `low_number` | 224 | H.R. or S. number 1 through 20. A numbering proxy alone. |
| priority | `bipartisan_launch` | 59,422 | An active cosponsor from the other major party joined on the introduction date. |
| priority | `opposition_share` | 61,330 | Active cosponsors from the other major party divided by all active cosponsors. Zero for a sponsor outside D or R. |
| priority | `major_party_balance` | 61,460 | Twice the smaller of the D and R counts divided by their sum, including the sponsor. |
| priority | `companion_present` | 29,882 | At least one qualifying opposite-chamber title match by the checkpoint. |
| priority | `companion_active` | 3,803 | At least one match shows committee work, floor activity or passage by the checkpoint. |
| priority | `companion_passed` | 1,418 | At least one match passed its own chamber by the checkpoint. |
| reciprocity | `prior_forward` | 81,700 | Mean previous-Congress share of the sponsor’s bills joined by this backer. |
| reciprocity | `prior_reverse` | 79,952 | Mean previous-Congress share of each backer’s bills joined by the sponsor. |
| reciprocity | `prior_mutual_share` | 73,743 | Fraction of active backers with at least one previous-Congress join in both directions. |
| reciprocity | `rolling_forward` | 85,468 | Mean current-Congress share of other bills by the sponsor joined by the backer through yesterday. |
| reciprocity | `rolling_reverse` | 86,395 | Mean current-Congress share of bills by the backer joined by the sponsor through yesterday. |
| reciprocity | `rolling_mutual_share` | 72,215 | Fraction of active backers with earlier current-Congress joins in both directions. |
| reciprocity | `reverse_before_join` | 96,740 | Fraction of active backers whose bills the sponsor joined strictly before that backer’s current stint began. |
| reciprocity | `reverse_within_90` | 66,066 | Same temporal order with a gap of 1 through 90 calendar days. |
| reciprocity | `repeat_exchange_share` | 75,597 | Fraction of active backers with at least two joins in each direction across both history periods. |
| schedule | `heard` | 5,652 | Committee text records hearings held. |
| schedule | `marked_up` | 10,608 | Committee text reports a markup held or the bill marked up. |
| schedule | `ordered_report` | 12,350 | Committee action says the bill was ordered reported. |
| schedule | `recent_report` | 1,827 | Library of Congress source 9 code 5000 or 14000 in either chamber within 14 days. |
| schedule | `recent_calendar` | 1,814 | Calendar action begins with placement language within 14 days. |
| schedule | `recent_committee` | 16,561 | Substantive committee action within 14 days using the study’s screen. |
| schedule | `rule_or_suspension` | 3,404 | Dated House floor code H1L210, H1L220, H30000 or H30300 for a rule or suspension. |
| schedule | `cloture_or_proceed` | 119 | Floor text includes a cloture or motion-to-proceed reference. |
| schedule | `action_burst` | 22,751 | Distinct days with an action outside IntroReferral on the checkpoint date or preceding six days. |
| schedule | `days_since_committee_log` | 4,823 | Natural log of one plus the days since the last qualifying committee action. |
| schedule | `days_since_calendar_log` | 2,243 | Same measure for calendar placement. |
| schedule | `recent_hearing` | 4,892 | Held hearing within 14 days. |
| schedule | `days_since_hearing_log` | 944 | Natural log of one plus days since the last held hearing. |

### Validation and reproduction

The [nine synthetic tests](../../../../tests/test_stage_priority_features.py) passed locally and under optimized Python in the frozen offline image. The fixtures exercise withdrawal and rejoin, membership boundaries, strict prior-day direction, active denominator adjustment, timing exactly 14 or 90 days apart, future perturbation invariance, XML parsing, cohort dates, duplicate queries and rejection of outcome fields. An early local draft used a Python 3.10 dataclass option unavailable on the host. The completed extractor uses a named tuple. The initial role preparation established its digest, then a pinned rerun reproduced it. A first verification correctly stopped while the source queries were still being replayed separately on the host. The feature extraction itself had the original read-only file mounted. Once the identical input hash returned, a full key and finite-value verification passed without changing the features.

Run from the repository root with the pinned local roster repository, archives, queries and offline image in place. Use a new feature output directory for a fresh build. Do not replace an existing study record.

```sh
python3 -B scripts/stage_priority_features.py roles
python3 -B -m unittest tests.test_stage_priority_features -v
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
  --mount type=bind,source="$PWD/scripts/stage_priority_features.py",target=/study/scripts/stage_priority_features.py,readonly \
  --mount type=bind,source="$PWD/tests/test_stage_priority_features.py",target=/study/tests/test_stage_priority_features.py,readonly \
  sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515 -O -m unittest discover -s tests -p test_stage_priority_features.py -v
python3 -B scripts/stage_priority_features.py build
python3 -B scripts/stage_priority_features.py verify
python3 -B scripts/review_priority_features.py > data/priority-20261219/xml-review.json
```

The extractor pins the roster YAML blobs and the [separate review script](../../../../scripts/review_priority_features.py) pins the review plan, feature manifest, feature rows and raw ZIPs. The manifest retains counts by Congress and stage and individual source hashes. Local outputs are in `data/priority-20261219/`.

| Record | SHA-256 |
|---|---|
| Review plan prefix | `5a0c848450143293d4e074ba68409c84681b14ad572129b1fb0a46f765e3b90f` |
| Feature extractor | `e867d2fd0a45a97af64bbe20d05a1f023a6df0c7e9bad05037c6f9e00b5f36f9` |
| Tests | `064766c7653ae665d4641a5b8e939b47a9cd8ef42efa950f529e64ce402a0c3a` |
| XML review script | `6ded49211b28655127f229f0c06d604a314e99e3f31a4804bbe6a4af17039a0f` |
| Feature manifest | `6877b84a7263ecea6d5cb10003c32da4659cd8df5f8498435bb9f345da901c2b` |
| Feature rows | `0ab79ee7e3d3cc562a33945cabd0b16f3cd59d2f32035212de9df3a241eb34f6` |
| `leadership.json` | `36d652dc7dd135541c8ce21a0b424c97aca48e7ac9c0532b045ce10ca605d3a7` |
| `queries.jsonl` | `9c18b5bf9d73b8d27aa9491381f9d079516d9fa51b78dbfa4c68021ccb96afaf` |
| `BILLSTATUS-114-hr.zip` | `a0e6f66a4b1f13ff4df026fd9c95692caa173b2f1c4510b9d7e0d6db5b784950` |
| `BILLSTATUS-114-s.zip` | `0ab8114fa49d48d056db920f6841b3d5b8c6a223ee432c7b42b869c078c40331` |
| `BILLSTATUS-115-hr.zip` | `493b4a6974af962abde28ce49ce0a2f084e4cce8d63fac7acb241fe91c6a45f3` |
| `BILLSTATUS-115-s.zip` | `e7fc54a07ddf6d796ffba8f83a98e6c33fa0dfeea3c521c6721d5ed98dd27e9a` |
| `BILLSTATUS-116-hr.zip` | `b3775e79914a9db29b3a8d55ae13638020c44822dcecb9e4517371e093d01dde` |
| `BILLSTATUS-116-s.zip` | `e876253f4e3c8b58b28278c8e6e3b901eff0c336b74dfc6e90834d9d3af98132` |
| `BILLSTATUS-117-hr.zip` | `658b2d280e4e7972c86bfd810ebff0c9bb61c115b242de8c8774034dea08de03` |
| `BILLSTATUS-117-s.zip` | `69561f19333de31afd2e288700757f3794ecffa35287b9fb86bb2d5d313a1294` |
| `BILLSTATUS-118-hr.zip` | `8e7ca7dab50a7b9b977f021ec1b3231f8fedf82c33494553857b892fadfdba98` |
| `BILLSTATUS-118-s.zip` | `b883c7e54eb48cebacfb9e847293bd9e3a840e81bbff0575ac178840fd4d95d8` |
| `BILLSTATUS-119-hr.zip` | `0a50474bc48847dde98470016542a5e8d609aba7a0da7e310ad28c45872bdd92` |
| `BILLSTATUS-119-s.zip` | `85e85e659bc55a8d5ab286400c1056b3bff907727971a340d6c437fadc60c352` |
| `manifest.json` | `8fb76412bbbd68f3f10f3d97a92d291a0b239ec98f3b4d86b5fa1f00895e00ce` |
| `legislators-current.yaml` | `8663fa3c8d80e72ea75ab9d1deb281c0cbdacb2e1ed97586bd6bf45daf5a7aee` |
| `legislators-historical.yaml` | `b6ef36e1dae80227010a6844c53493fa4f66422c22a183fec9eadc2082ffb0f8` |
| Raw XML review results | `fb3ea370a0500528f36aba00cae8094081f6522a81ca1fad955401b21b271d3d` |

## XML review results

All 30 requested bill checks were available, with no substitutions or shortfalls. Independent code reconstructed the screened values in all 30 cases, including all 10 reverse-support pairs of measures, 10 hearing checks with flags and recency, and 10 opposite-chamber title and activity checks. This is a same-author, independently coded source replay. It does not validate the remaining fields or measure out-of-sample model performance. The plan prefix above was hashed locally before sampling without an external timestamp.

The ten reverse-support cases cover 58 active backer observations. Of these, 47 had prior support in reverse and 17 had it in the preceding 90 days. The ledger gives the shortest observed lag for each bill, with sponsor and backer Bioguide IDs. All earlier links are in the local XML review output. The five positive hearings were all same-day House subcommittee hearings. This leaves delayed and Senate hearings untested in the real sample. The hearing controls had no held hearing recorded by the checkpoint. No conclusion about actual absence follows from that silence.

All ten same-title cases had a dated opposite-chamber counterpart. Five had dated activity and five did not. Two counterparts were introduced on the same day as the checkpoint. The title of hr6884-117 and s3714-117 is broad enough that equality alone gives weak evidence of substantively equivalent language. No statutory body comparison was conducted. The screen deliberately tested hits and near misses, leaving the prevalence of missed counterparts or mislabeled activity unknown.

The pool column counts eligible feature rows before selecting a single unique bill per screen and Congress. All comparisons matched the raw reconstruction within the review script’s numerical tolerance. No classifier, feature or sample rule was changed after the replay.

| Bill ID | Query | Checkpoint | Screen | Pool | Date evidence |
|---|---|---|---|---:|---|
| hr3930-115 | intro_next | 2017-10-03 | recent reverse | 9,818 | 10/14 earlier and 3/14 recent. J000032 joined O000170’s hr3695-115 on 2017-09-26, 7 days before 2017-10-03. |
| hr2905-115 | intro_next | 2017-06-15 | older reverse | 5,584 | 1/1 earlier and 0/1 recent. Y000066 joined S001191’s hr4538-114 on 2016-06-28, 352 days before 2017-06-15. |
| hr2772-115 | committee_next | 2017-06-29 | hearing | 1,262 | Subcommittee hearing held on the checkpoint date. Recent, log recency 0. |
| hr6311-115 | first | 2018-07-25 | other committee | 3,084 | No held hearing recorded by this date. Both flags and recency are zero. |
| hr5841-115 | intro_next | 2018-05-16 | active counterpart | 769 | s2098-115 introduced 2017-11-08, foreign investment review, hearings on 2018-01-18. |
| hr2287-115 | day30 | 2017-06-01 | inactive counterpart | 2,930 | s1007-115 introduced 2017-05-02, land management offices, no qualifying action by checkpoint. |
| hr3058-116 | short_intro | 2019-06-03 | recent reverse | 9,318 | 7/8 earlier and 6/8 recent. J000032 joined S001185’s hr1763-116 on 2019-05-24, 10 days before 2019-06-03. |
| hr8069-116 | intro_next | 2020-08-18 | older reverse | 4,350 | 1/1 earlier and 0/1 recent. C001094 joined G000565’s hr3794-116 on 2019-07-17, 398 days before 2020-08-18. |
| hr2854-116 | committee_next | 2019-09-24 | hearing | 964 | Subcommittee hearing held on the checkpoint date. Recent, log recency 0. |
| hr3314-116 | short_committee | 2019-07-25 | other committee | 1,600 | No held hearing recorded by this date. Both flags and recency are zero. |
| s3351-116 | intro_next | 2020-02-27 | active counterpart | 397 | hr4704-116 introduced 2019-10-16, research grants, committee markup on 2019-11-14. |
| hr4769-116 | intro_next | 2019-10-21 | inactive counterpart | 2,552 | s2650-116 introduced 2019-10-21, Medicare Part D, no qualifying action by checkpoint. |
| s3631-117 | committee_next | 2022-04-05 | recent reverse | 18,381 | 5/5 earlier and 1/5 recent. W000817 joined G000359’s s2972-117 on 2022-01-13, 28 days before 2022-02-10. |
| hr4032-117 | intro_next | 2021-06-22 | older reverse | 7,341 | 1/3 earlier and 0/3 recent. A000376 joined O000171’s hr270-116 on 2019-01-08, 896 days before 2021-06-22. |
| hr3113-117 | committee_next | 2021-06-08 | hearing | 1,446 | Subcommittee hearing held on the checkpoint date. Recent, log recency 0. |
| hr8510-117 | committee_next | 2022-09-21 | other committee | 2,277 | No held hearing recorded by this date. Both flags and recency are zero. |
| s958-117 | second | 2022-09-29 | active counterpart | 1,120 | hr5141-117 introduced 2021-08-31, health center grants, subcommittee forwarding on 2022-09-14. |
| hr6884-117 | intro_next | 2022-03-01 | inactive counterpart | 8,009 | s3714-117 introduced 2022-02-28, a broad energy independence title, no qualifying action by checkpoint. |
| s4652-118 | intro | 2024-07-10 | recent reverse | 19,463 | 17/17 earlier and 5/17 recent. C001096 joined M001198’s s4532-118 on 2024-06-13, 27 days before 2024-07-10. |
| hr10063-118 | short_intro | 2024-10-29 | older reverse | 8,373 | 2/2 earlier and 0/2 recent. C001117 joined S001145’s hr9051-118 on 2024-07-15, 106 days before 2024-10-29. |
| hr8450-118 | committee | 2024-06-04 | hearing | 1,245 | Subcommittee hearing held on the checkpoint date. Recent, log recency 0. |
| hr1555-118 | committee_next | 2024-03-07 | other committee | 2,896 | No held hearing recorded by this date. Both flags and recency are zero. |
| hr9460-118 | short_committee | 2024-09-11 | active counterpart | 1,042 | s4698-118 introduced 2024-07-11, joint task forces, ordered report on 2024-07-31. |
| hr3459-118 | intro | 2023-05-18 | inactive counterpart | 8,678 | s307-118 introduced 2023-02-07, drone operations, no qualifying action by checkpoint. |
| hr1997-119 | day30 | 2025-04-09 | recent reverse | 9,086 | 2/6 earlier and 2/6 recent. H001100 joined E000300’s hr1680-119 on 2025-02-27, 11 days before 2025-03-10. |
| s4852-119 | day30 | 2026-07-22 | older reverse | 5,026 | 1/1 earlier and 0/1 recent. H001061 joined K000367’s s2456-119 on 2025-07-24, 333 days before 2026-06-22. |
| hr5063-119 | committee_next | 2025-12-02 | hearing | 735 | Subcommittee hearing held on the checkpoint date. Recent, log recency 0. |
| s2585-119 | committee_next | 2026-02-12 | other committee | 1,545 | No held hearing recorded by this date. Both flags and recency are zero. |
| hr10031-119 | day30 | 2026-09-02 | active counterpart | 475 | s4689-119 introduced 2026-06-04, literacy grants, ordered report on 2026-07-30. |
| hr1295-119 | intro_next | 2025-02-13 | inactive counterpart | 3,910 | s583-119 introduced 2025-02-13, executive reorganization, no qualifying action by checkpoint. |
