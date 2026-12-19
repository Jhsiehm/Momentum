# Which bills mention these places and actions?

**A mention in a later version answers a different question from a mention at introduction.** Among 56,606 nonreserved H.R. and S. introductions in the 115th–118th Congresses, 680 bills named China or a recognized alias in an introduced title. That rises to 1,863 in introduced legislative bodies and 2,048 across any available body. One bill can match multiple locations, instruments and versions. Each row below counts a bill once.

In Momentum, open **More tools → Stage backtest → Find bills by mentions in full text**. Select a country or area, a named region and/or an action. Select introduced text only to restrict the source to IH and IS versions. Results show the matching version and session and link to bill text. Use **Search scores by policy, country or action** for the separate 90-day introduced-title comparison.

## How the hierarchy works

1. Start with the [official policy, domain, sector, type, subjects and initial referrals](../2026-12-18-policy-atlas/bills.tsv). The [expanded register](mentions.tsv) includes 119th Congress bills and the same rule-based mechanisms, industries and sectors. Bill type describes what legislation does, including reauthorization or restriction. The source chamber remains separate. Some mechanisms are unknown or too broad to assign.
2. Add one or more issue families and actions. For example, spending branches into appropriation language, making appropriations, authorizing them, continuing, supplemental, emergency, defense and foreign operations. An authorization does not itself supply money. Trade covers exports, controls and licensing, bans, imports, tariffs and agreements. Separate families cover diplomacy, assistance, defense, sanctions, foreign investment, semiconductors, critical minerals and domestic subjects. [All rules](../../../../scripts/hierarchy_detail.py) are inspectable.
3. A [geographic crosswalk](geography.md) adds region → subgroup → country or territory. Direct mentions of the Indo-Pacific or South China Sea are separate area labels. These classifications cross policy and mechanism. A technology bill can mention Taiwan and export controls without being classified as International Affairs. The phrase category for foreign adversaries records explicit language. A location alone does not establish an adversarial relationship.
4. The introduced-title scan found 22 issues, 62 actions, five regions, 22 subgroups, 58 named areas, 126 countries or territories and 478 observed country–action pairs across nonreserved 115–119 records. Same-field pairs require one title, summary or subject term. For legislative bodies, both labels must appear in the same physical version and session. They can still occur hundreds of pages apart. No source is joined to another to manufacture a pair.
5. Retain each [physical version](body-versions.tsv), all [bill-level labels](mentions.tsv), [channel-level rates](mention-rates.tsv) and [forecast-only terms](fine.tsv). A hyphen in a label column means no labels in that field. Check the version count to distinguish absent XML from zero hits. Large omnibus summaries create very long tag fields. Ten exceed Excel’s 32,767-character limit, including two beyond Python's default CSV limit. Use a TSV reader with a raised field limit as in the [verification script](../../../../scripts/check_stage_mentions.py). The Excel export uses grouped scores, not truncated omnibus fields.

## Descriptive counts and outcomes

Columns through Law cover the 115th–118th Congresses. The first two columns count exact source channels. First passage, both and law are **within the introduced-body matches**, over the entire historical bill’s life. This is a descriptive census including same-day events, without the model's family or time-window restrictions. Two rightmost columns count any-version matches for the completed and ongoing Congresses separately. No final rate for the open 119th is implied.

| Mention | Introduced titles | Introduced bodies | First passage | Both | Law | Any body 115–118 | Any body 119 |
|---|---:|---:|---:|---:|---:|---:|---:|
| China | 680 | 1,863 | 137 | 22 | 20 | 2,048 | 726 |
| Taiwan | 129 | 292 | 25 | 7 | 7 | 352 | 139 |
| Ukraine | 155 | 418 | 38 | 9 | 9 | 508 | 142 |
| Russia | 321 | 1,122 | 95 | 14 | 14 | 1,287 | 380 |
| Iran | 201 | 670 | 66 | 11 | 10 | 801 | 290 |
| Indo-Pacific | 26 | 195 | 13 | 2 | 2 | 250 | 91 |
| South China Sea | 7 | 59 | 4 | 1 | 1 | 92 | 10 |
| Export bans | 31 | 157 | 9 | 3 | 3 | 180 | 41 |
| Export controls and licensing | 65 | 574 | 65 | 9 | 8 | 671 | 271 |
| Sanctions | 517 | 1,954 | 179 | 23 | 22 | 2,119 | 616 |
| Appropriations | 887 | 16,692 | 1,000 | 263 | 255 | 17,260 | 4,384 |
| Making appropriations | 294 | 287 | 24 | 4 | 4 | 431 | 106 |
| Authorizing appropriations | 206 | 8,930 | 509 | 127 | 123 | 9,175 | 2,229 |
| Supplemental appropriations | 112 | 358 | 37 | 15 | 14 | 478 | 76 |
| Foreign adversary language | 81 | 355 | 30 | 3 | 3 | 426 | 296 |
| China + export bans | 2 | 48 | 5 | 1 | 1 | 66 | 13 |
| China + export controls | 15 | 245 | 28 | 4 | 4 | 330 | 134 |
| China + semiconductors | 2 | 91 | 3 | 0 | 0 | 128 | 80 |
| Taiwan + security assistance | 2 | 53 | 4 | 2 | 2 | 103 | 30 |
| Ukraine + appropriations | 15 | 183 | 19 | 6 | 6 | 268 | 62 |

The 79 China and export-ban matches across all sessions and Congresses include 59 in introduced text. A title can describe the legislation as making appropriations while the body uses agency-specific funding language. A reference can also repeal an existing restriction. Later amendments and enacted legislative packages have more chances to accumulate topics. In the completed period, **9/418 (2.15%)** of introduced-body Ukraine matches became law, compared with **34/508 (6.69%)** of any-body matches. That change in composition illustrates the risk of treating later mentions as early predictors.

## What the new-family comparison can support

These are separate 119th Congress 90-day **introduction → first activity** observations. Wilson intervals are nominal per fraction, treating bills as independent. For model comparisons use the [paired family intervals](comparisons.md) at target level. There are no subgroup significance or causal claims.

| Tag or policy | Training cases | Observed / evaluated | Families | Observed rate and 95% interval | Current → hierarchy → detailed Brier |
|---|---:|---:|---:|---|---|
| International Affairs | 490 | 88 / 473 | 396 | 18.60% (15.36–22.36) | .15120 → .15012 → .14994 |
| Armed Forces and National Security | 1,096 | 91 / 745 | 649 | 12.21% (10.06–14.76) | .09102 → .09232 → .09227 |
| China | 67 | 11 / 93 | 75 | 11.83% (6.73–19.95) | .10760 → .10799 → .10917 |
| Taiwan | 8 | 3 / 20 | 13 | 15.00% (5.24–36.04) | .15609 → .16526 → .15913 |
| Ukraine | 10 | 3 / 26 | 17 | 11.54% (4.00–28.98) | .11447 → .11044 → .10060 |
| Sanctions | 79 | 7 / 65 | 53 | 10.77% (5.32–20.60) | .11475 → .10798 → .10835 |
| Appropriations | 148 | 7 / 102 | 82 | 6.86% (3.36–13.49) | .05260 → .04197 → .03905 |
| Making appropriations | 19 | 4 / 9 | 5 | 44.44% (18.88–73.33) | .28037 → .20502 → .18497 |
| Authorizing appropriations | 30 | 1 / 5 | 5 | 20.00% (3.62–62.45) | .14073 → .14075 → .13127 |
| Export bans | 5 | 0 / 4 | 3 | 0% (0–48.99) | .00369 → .00498 → .00442 |
| Export controls and licensing | 10 | 9 / 32 | 26 | 28.13% (15.56–45.37) | .22698 → .23320 → .24134 |
| China + export controls | 4 | 2 / 2 | 2 | 100% (34.24–100) | .84252 → .85614 → .90250 |
| China + export bans | 0 | 0 / 0 | 0 | No estimate | No estimate |

In the last two rows neither pair reached the five-training-bill minimum. The model fell back to other supported terms. Of the example rows above only the two broad policy areas meet the descriptive screen of 100 cases, 50 families and at least ten of both outcomes. The [full comparison](category-scores.tsv) includes all zero cells for the specified focus pairs. Among the 14 qualifying broad policy groups, observed early movement ranged from 14/477 in Taxation to 42/213 in Public Lands and Natural Resources. Among 11 qualifying types, prohibitions or restrictions were at 23/512 and reauthorizations or extensions at 39/132. These extrema depend on the support rule. They describe first movement within 90 days, not enactment or an intrinsic property of the subject.

## Coverage, audit and failures

The [20 source archives](body-sources.json) supplied 91,262 XML documents from 73,862 bills. Each of 73,275 bills had an IH or IS rendition. Of the 74,254 inventory IDs, 392 lacked XML and 587 had later versions only. One introduced body was empty. There were 73,861 nonempty body IDs and 73,274 nonempty introduced-body IDs. H.R. 1516 in the 118th had two distinct reported House XML documents across sessions. Both hashes are preserved. The [gaps](coverage-gaps.json) distinguish absence from zero matches. The [scanner](../../../../scripts/stage_text_mentions.py) excludes metadata, form, explicitly deleted text and coded tables of contents. Quoted law and inserted provisions can match. 30,015 physical versions had no matching tag. No full-text, subject, later-title or summary labels entered the optimizer.

The [52-field semantic review](mention-review.md) filled all quotas. Of 40 screened positives, 39 supported the literal label and one was ambiguous. Six of 12 selected absences were misses, including three export bans, one control and two continuing appropriations. The other six were warranted abstentions. Proposals to terminate a ban and repeal controls illustrate why these are mention tags. The sample targeted difficult metadata, omits legislative bodies and supplies no population precision or recall. The classifiers were left fixed.

The [separate arithmetic check](mention-check.json) reconciled 287 cells from five countries, six actions, their 30 pairs and seven channels. The public rates include 219 observed cells, two only in the 119th. The check also reports 68 zero cells. Combining marginal lists would have introduced 24 false any-body and 442 false any-source bill–pair memberships in this slice. This verifies the grouping and deduplication of the saved tags. It does not validate meaning. The initial ad hoc read exceeded Python’s field limit. Raising that limit preserved the original rows.
