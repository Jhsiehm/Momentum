# Independent replay of committee recall

**The locked comparison reproduced. The primary queue found one additional event in 2,000 reviews.** It recovered two positives and lost one, moving from 91 to 92 of 383. The gain was 0.261 percentage points. The Sunday-clustered 95% interval was −0.634 to +1.156 points. The family-clustered interval was −0.881 to +1.403. Neither interval separates a gain from no change.

The [registered protocol](../../../research/COMMITTEE_RECALL_20261219.md) assigned 20 reviews per Sunday within the older 119th unscored subset. These bills had already appeared in the expanded weekly study. Each of the four queues has its own hypothetical weekly capacity. The 119th subset overlaps the full 119th. Both primary queues had a probability tie at the last selected rank on 95 of 100 Sundays. Ascending canonical bill ID determined which equally ranked bills received the remaining slots.

## Matched top-20 results

Each row compares the fixed expanded108 reference with the pooled notice estimate. Recovered and lost refer to observed event weeks caught by exactly one arm. The last two columns are paired 95% intervals in percentage points for pooled recall minus reference recall.

| Queue | Eligible weeks | Events | Reviews per arm | Hits before → after | Recovered / lost | Recall change, points | Sunday interval | Family interval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 117 | 694,710 | 1,706 | 2,060 | 186 → 191 | 12 / 7 | +0.293 | −0.150 to +0.736 | −0.208 to +0.794 |
| 118 | 749,880 | 2,002 | 2,040 | 350 → 347 | 44 / 47 | −0.150 | −0.638 to +0.338 | −1.084 to +0.784 |
| 119 | 771,205 | 1,620 | 2,000 | 384 → 395 | 33 / 22 | +0.679 | −0.713 to +2.071 | −0.201 to +1.559 |
| 119 previously unscored | 416,996 | 383 | 2,000 | 91 → 92 | 2 / 1 | +0.261 | −0.634 to +1.156 | −0.881 to +1.403 |

The primary queue's precision rose from 4.55% to 4.60%. Its Brier score fell from 0.0007991901 to 0.0007968560. Its natural-log loss rose from 0.00625889 to 0.00628712. Lower values are better for both losses. The absolute Brier gain was 0.0000023341, with both intervals spanning zero. The [full score file](summary.json) retains all capacities, threshold tradeoffs, denominators, calibration bins and notice subsets.

## Verification scope

The [independent reviewer](../../../../scripts/review_committee_recall.py) used only the Python standard library and NumPy. It made zero fits, imported no model or scoring modules and ran after the score and trace exports. The [pre-fit record](review-preflight.md) covers the initial code review and synthetic checks. The [machine-readable replay](review.json) contains all group totals, primary rules, comparison intervals and receipt hashes.

- The replay checked the [registration](registration.json), implementation and prior archive hashes, [start record](fit-start.json), [forecast lock](forecast-lock.json), [score lock](score-hashes.json) and [trace lock](trace-hashes.json). It reproduced the byte digests of the prepared training totals, predictors, held offsets and the 204,898-run forecast stream from public [cells](model.tsv) and [cases](cases.tsv).
- Starting with the [111,953-bill roster](../2026-12-19-expanded-agenda/inputs/source-weekly.tsv) and [family ledger](../2026-12-19-expanded-agenda/inputs/source-families.tsv), the checker selected 43,095 lexical training representatives. Of these, 42,920 had 2,570,147 eligible bill-weeks. The held group comprised 36,182 bills, 2,215,795 distinct bill-weeks and 5,328 positive weeks. No registered training family intersected the evaluation families.
- It rebuilt Sundays, prior status, age, bitmasks and event indicators from [terminal dates](../2026-12-19-expanded-agenda/weekly-stops.tsv), [committee records](../2026-12-19-expanded-agenda/actions/events.tsv), [House schedules](../2026-12-19-expanded-agenda/house/notices.tsv) and [Senate schedules](../2026-12-19-expanded-agenda/senate/notices.tsv). It reconciled every training count against [weekly v2](../2026-12-19-expanded-agenda/weekly-train.tsv), every held outcome against the [old cases](../2026-12-19-expanded-agenda/weekly-cases.tsv), and every reference probability against the [old table](../2026-12-19-expanded-agenda/weekly-model.tsv).
- All 288 model cells passed the algebraic check within 1e−14. The largest absolute difference was 1.11 × 10⁻¹⁶. The registered verifier evaluated an extra multiplication and division on 16 unsupported named cells. A supplemental pass skipping zero-count cells reproduced every stored pooled probability exactly. The probability stream, fixed comparator and no-notice rule already matched exactly.
- The replay independently sorted each queue by Sunday, probability and ID using NumPy. It reconciled every one of 40,500 [ranked positions](rankings.tsv) and 3,240 [capacity boundaries](cutoffs.tsv), including tie pools. It also checked every threshold decision, both probability metrics, average forecasts, calibration errors, bin counts and rates, and all ten notice subsets within each group. It verified 136 paired comparisons with 272 interval pairs of endpoints, separately clustered by Sunday and family. Counts and nulls were exact. Floating summary comparisons used relative tolerance 1e−10 and absolute tolerance 1e−12.
- All 24 predeclared [error slots](selected.json) were filled. Each selected ID, Sunday, rank, probability, observed event, loss and tie count reconciled with the [error record](errors.tsv). A supplemental pass checked the recorded action and notice strings, including exclusions and terminal dates. The slots represent 15 distinct bill-weeks on 15 bills. The remaining slots repeat observations across questions or overlapping groups. This deliberately extreme sample cannot estimate source quality.

The study is a historical replay of previously exposed outcomes. It inherits the earlier roster, timing proxies, recorded floor dates and family graph. Agreement cannot establish missing congressional activity, real-time publication, independence of the design, passage prediction, or the accuracy of a new-bill intake forecast. The two intervals condition on the assigned ties and account for one clustering direction at a time. Neither interval adjusts for all comparisons, model estimation, archive gaps or future changes in Congress. No production or certification decision follows.

## Reproduction

Use an available pinned image and run from the repository root. Use an empty output directory. The first attempted local launch used unbraced zsh mount variables and failed before opening the registration. Bracing the variables resolved the mount issue. No study bytes changed and no training command ran.

```sh
set -eu
old=docs/operations/runs/2026-12-19-expanded-agenda
new=docs/operations/runs/2026-12-19-committee-recall
out=data/committee-recall-20261219/review
mkdir -p "${out}"
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --memory 3g \
    -v "$PWD/Dockerfile.stage-backtest:/study/Dockerfile.stage-backtest:ro" \
    -v "$PWD/docs/research/COMMITTEE_RECALL_20261219.md:/study/docs/research/COMMITTEE_RECALL_20261219.md:ro" \
    -v "$PWD/scripts/review_committee_recall.py:/study/scripts/review_committee_recall.py:ro" \
    -v "$PWD/scripts/committee_recall.py:/study/scripts/committee_recall.py:ro" \
    -v "$PWD/engine/committee_recall.py:/study/engine/committee_recall.py:ro" \
    -v "$PWD/tests/test_committee_recall.py:/study/tests/test_committee_recall.py:ro" \
    -v "$PWD/tests/test_review_committee_recall.py:/study/tests/test_review_committee_recall.py:ro" \
    -v "$PWD/${old}:/study/${old}:ro" -v "$PWD/${new}:/study/${new}:ro" -v "$PWD/${out}:/study/review" \
    sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515 \
    -O scripts/review_committee_recall.py --report review/review.json
cmp "${out}/review.json" "${new}/review.json"
```

The supplemental checks were run after the registered replay to explain the last-bit differences and inspect all selected trace strings. In the preceding Docker command add `-i` after `docker run`, keep the same mounts and image, and replace the final Python arguments with `-` to run this Python body from standard input.

<details>
<summary>Supplemental checks on public records</summary>

```python
from collections import defaultdict,Counter
import csv,json,datetime
from pathlib import Path
from scripts import review_committee_recall as r
models=list(r.records(r.NEW/"model.tsv"))
counts={r.cell(v):(int(v["n"]),int(v["y"])) for v in models}
diff=[]
for row in models:
 k=r.cell(row)
 if not k[-1]: continue
 saved=float(row["pooled"])
 if r.hierarchy(counts,k)!=saved:
  support={key:n for key,(n,y) in counts.items() if n}
  assert not counts[k][0] and r.hierarchy({i:counts[i] for i in support},k)==saved
  diff.append(k)
print("Zero-support cells with floating differences",len(diff))
assert all(not r.cell(row)[-1] or r.hierarchy({i:v for i,v in counts.items() if v[0]},r.cell(row))==float(row["pooled"]) for row in models)
errors=list(r.records(r.NEW/"errors.tsv"))
picked={z["id"] for z in errors if z["id"]!="NA"}
timing={z["id"]:z["intro"] for z in r.records(r.OLD/"inputs/source-weekly.tsv") if z["id"] in picked}
stops={z["id"]:z["stop"] for z in r.records(r.OLD/"weekly-stops.tsv") if z["id"] in picked}
events=defaultdict(list); notices=defaultdict(list)
for z in r.records(r.OLD/"actions/events.tsv"):
 if z["id"] in picked: events[z["id"]].append(z)
for chamber in ("house","senate"):
 for z in r.records(r.OLD/chamber/"notices.tsv"):
  if z["id"] in picked: notices[z["id"]].append((chamber,z))
cases=set()
for row in errors:
 k,day,end=row["id"],row["sunday"],row["horizon_end"]; cases.add((k,day))
 assert row["stop"]==stops.get(k,"NA")
 expected=Counter()
 for z in events[k]:
  if day<z["day"]<=end:
   tag="counted" if z["kind"]!="referral" and z["day"]<=stops.get(k,"9999") else "excluded"
   expected["/".join((z["day"],z["panel"],z["kind"],tag))]+=1
 assert expected==Counter(row["actions"].split("|") if row["actions"]!="NA" else [])
 expected.clear()
 for chamber,z in notices[k]:
  if day<z["meeting"]<=end:
   tag="used" if timing[k]<=z["available"]<day else "excluded"
   expected["/".join((chamber,z["event"],z["available"],z["meeting"],z["kind"],tag))]+=1
 assert expected==Counter(row["notices"].split("|") if row["notices"]!="NA" else [])
print("Source traces", len(errors),"unique bill-weeks",len(cases),"unique bills",len(picked))
for row in errors:
 if row['rule']=='top20' and row["kind"] in ("recovered","lost"):
  print(row["group"],row["kind"],row['eligible'])
```

</details>

| Evidence | SHA-256 |
|---|---|
| Registration | `e577547b22e11b4b08528b09d529ee2ba85881dba3a4470fa9207ebbdf0165f1` |
| Forecast lock | `d66e70ec9763a8420fff5ef3cea254dca92e465a652ddd29218cb5b6a4f7a067` |
| Reconstructed forecast stream | `70c0f929b980dd1418bbe9e2e87e45535177c2bd5e99cc0b74b9927848264d4d` |
| Case ledger | `929f640697ca44c07e22a09e5ed2d770895f814d0fc92dfb4c1571a7b8dfd733` |
| Score summary | `68fe4e42a639c1650facfc1fb79364ef67104534c41ed34b5c08b22561d83a67` |
| Independent output | `3ffb27117c809265b494921e3e98ff2fa152cdc2aeb4024df7a4e192dea6b2aa` |
