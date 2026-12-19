# All target comparisons

[Study receipt](../2026-12-19-stage-priority.md) · [Methods](../../../research/STAGE_PRIORITY_20261219.md) · [Scores and paired intervals](summary.json) · [Variables](variables.tsv) · [Strata](strata.tsv) · [Stall comparisons](reciprocity.tsv) · [Errors](errors.md)

Lower Brier loss is better. Accuracy uses a 50% threshold. Core adds priority, procedure, member history and prior House postings to the hierarchy. Seasonal adds timing. Full also adds reciprocal support. Current is the original stage model. Target links open all paired cases. Input files include 56 added fields for training and evaluation. Model files include all arms.

Positive gains indicate reduced Brier. The four core signals compare refitted omissions to Core. Season compares Seasonal to Core. Reciprocity compares Full to Seasonal. Bold requires ten of each outcome and positive lower 95% bound. Screens also require improvement beyond 2% and no log-loss increase. Two literal flags for notices at introduction reflect floating-point noise. Those comparisons are labeled constant.

## New 119th families · 90 days

739 distinct bills and 2,101 windows. Cases recur across targets.

| Target | Events / N | Families | Current | Hierarchy | Core | Seasonal | Full | Accuracy, current / hierarchy / core / full | Screen |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| [Introduction → activity](intro_next.tsv) | 66 / 738 | 683 | 0.075698 | 0.077098 | 0.075554 | 0.076992 | 0.077030 | 91.33% / 91.06% / 90.79% / 90.79% | None |
| [Committee → floor / passage](committee_next.tsv) | 6 / 41 | 41 | 0.174461 | 0.176640 | 0.201014 | 0.185099 | 0.188666 | 73.17% / 73.17% / 73.17% / 73.17% | Sparse |
| [Floor → first passage](floor.tsv) | 0 / 1 | 1 | 0.488646 | 0.491777 | 0.519864 | 0.479296 | 0.479925 | 0.00% / 0.00% / 0.00% / 0.00% | Sparse |
| [First → second passage](first.tsv) | 0 / 1 | 1 | 0.522474 | 0.551161 | 0.525923 | 0.212817 | 0.265185 | 0.00% / 0.00% / 0.00% / 0.00% | Sparse |
| [Second → law](second.tsv) | 0 / 0 | 0 | — | — | — | — | — | — | No cases |
| [Resolution → law](resolve.tsv) | 0 / 0 | 0 | — | — | — | — | — | — | No cases |
| [Introduction → first passage](intro.tsv) | 10 / 738 | 683 | 0.013271 | 0.013473 | 0.013540 | 0.013501 | 0.013599 | 98.78% / 98.78% / 98.78% / 98.78% | None |
| [Committee → first passage](committee.tsv) | 6 / 41 | 41 | 0.173338 | 0.175928 | 0.199056 | 0.184303 | 0.187951 | 73.17% / 73.17% / 73.17% / 73.17% | Sparse |
| [Day 30 → first passage](day30.tsv) | 5 / 541 | 497 | 0.007903 | 0.007920 | 0.008025 | 0.008060 | 0.008239 | 99.08% / 99.08% / 99.08% / 99.08% | Sparse |

| Inputs and fits | Priority | Procedure | Coalition | Notices | Season | Reciprocity |
|---|---:|---:|---:|---:|---:|---:|
| [Introduction → activity](evidence/intro_next.tsv) · [fits](models/intro_next.json) | +0.000234 | **+0.001597** | -0.000243 | Constant | -0.001438 | -0.000037 |
| [Committee → floor / passage](evidence/committee_next.tsv) · [fits](models/committee_next.json) | -0.007661 | -0.011991 | -0.007548 | -0.000383 | +0.015915 | -0.003568 |
| [Floor → first passage](evidence/floor.tsv) · [fits](models/floor.json) | +0.119627 | +0.127450 | -0.243571 | +0.012579 | +0.040568 | -0.000629 |
| [First → second passage](evidence/first.tsv) · [fits](models/first.json) | +0.086055 | -0.013520 | -0.052027 | -0.006830 | +0.313106 | -0.052367 |
| [Second → law](evidence/second.tsv) · [fits](models/second.json) | — | — | — | — | — | — |
| [Resolution → law](evidence/resolve.tsv) · [fits](models/resolve.json) | — | — | — | — | — | — |
| [Introduction → first passage](evidence/intro.tsv) · [fits](models/intro.json) | -0.000051 | +0.000076 | -0.000008 | Constant | +0.000040 | -0.000098 |
| [Committee → first passage](evidence/committee.tsv) · [fits](models/committee.json) | -0.007598 | -0.011596 | -0.006472 | -0.000361 | +0.014753 | -0.003648 |
| [Day 30 → first passage](evidence/day30.tsv) · [fits](models/day30.json) | +0.000009 | +0.000180 | -0.000119 | -0.000015 | -0.000034 | -0.000179 |

| Target | Core gain [95% interval] | Full gain [95% interval] | Full gain over current [95% interval] |
|---|---:|---:|---:|
| Introduction → activity | +0.001543 [+0.000412, +0.002762] | +0.000068 [-0.001767, +0.001870] | -0.001332 [-0.004769, +0.002159] |
| Committee → floor / passage | -0.024374 [-0.039624, -0.009935] | -0.012026 [-0.033649, +0.007381] | -0.014205 [-0.052852, +0.021485] |
| Floor → first passage | -0.028086 [-0.028086, -0.028086] | +0.011852 [+0.011852, +0.011852] | +0.008721 [+0.008721, +0.008721] |
| First → second passage | +0.025237 [+0.025237, +0.025237] | +0.285976 [+0.285976, +0.285976] | +0.257289 [+0.257289, +0.257289] |
| Second → law | — | — | — |
| Resolution → law | — | — | — |
| Introduction → first passage | -0.000067 [-0.000286, +0.000164] | -0.000125 [-0.000551, +0.000256] | -0.000328 [-0.000910, +0.000175] |
| Committee → first passage | -0.023128 [-0.037884, -0.009160] | -0.012023 [-0.033205, +0.006853] | -0.014613 [-0.052543, +0.020283] |
| Day 30 → first passage | -0.000106 [-0.000953, +0.000551] | -0.000319 [-0.001130, +0.000295] | -0.000336 [-0.001680, +0.000803] |

## Returning 119th families · 90 days

766 distinct bills and 1,102 windows. Cases recur across targets.

| Target | Events / N | Families | Current | Hierarchy | Core | Seasonal | Full | Accuracy, current / hierarchy / core / full | Screen |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| [Introduction → activity](intro_next.tsv) | 10 / 113 | 112 | 0.072519 | 0.066308 | 0.064474 | 0.065112 | 0.065349 | 92.92% / 93.81% / 92.04% / 92.04% | None |
| [Committee → floor / passage](committee_next.tsv) | 11 / 97 | 97 | 0.181917 | 0.175861 | 0.194813 | 0.185195 | 0.185470 | 71.13% / 75.26% / 72.16% / 74.23% | None |
| [Floor → first passage](floor.tsv) | 4 / 5 | 5 | 0.164683 | 0.164808 | 0.179297 | 0.174160 | 0.162263 | 80.00% / 80.00% / 80.00% / 80.00% | Sparse |
| [First → second passage](first.tsv) | 2 / 42 | 40 | 0.090565 | 0.104561 | 0.122339 | 0.090999 | 0.088640 | 88.10% / 80.95% / 83.33% / 90.48% | Sparse |
| [Second → law](second.tsv) | 2 / 2 | 2 | 0.003700 | 0.003504 | 0.000046 | 0.000107 | 0.000056 | 100.00% / 100.00% / 100.00% / 100.00% | Sparse |
| [Resolution → law](resolve.tsv) | 1 / 1 | 1 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 100.00% / 100.00% / 100.00% / 100.00% | Sparse |
| [Introduction → first passage](intro.tsv) | 4 / 113 | 112 | 0.034106 | 0.034671 | 0.035388 | 0.035124 | 0.034977 | 96.46% / 96.46% / 96.46% / 96.46% | Sparse |
| [Committee → first passage](committee.tsv) | 11 / 97 | 97 | 0.181702 | 0.175268 | 0.193816 | 0.185821 | 0.186458 | 71.13% / 75.26% / 71.13% / 73.20% | None |
| [Day 30 → first passage](day30.tsv) | 15 / 632 | 583 | 0.018942 | 0.020048 | 0.019684 | 0.019687 | 0.019874 | 97.78% / 97.47% / 97.15% / 97.31% | None |

| Inputs and fits | Priority | Procedure | Coalition | Notices | Season | Reciprocity |
|---|---:|---:|---:|---:|---:|---:|
| [Introduction → activity](evidence/intro_next.tsv) · [fits](models/intro_next.json) | +0.000066 | +0.000443 | +0.001312 | Constant | -0.000638 | -0.000236 |
| [Committee → floor / passage](evidence/committee_next.tsv) · [fits](models/committee_next.json) | -0.000493 | -0.009660 | -0.010597 | -0.000279 | +0.009619 | -0.000276 |
| [Floor → first passage](evidence/floor.tsv) · [fits](models/floor.json) | +0.002011 | +0.004785 | -0.012276 | -0.001841 | +0.005137 | +0.011897 |
| [First → second passage](evidence/first.tsv) · [fits](models/first.json) | -0.026532 | +0.011194 | -0.003029 | +0.003757 | +0.031340 | +0.002359 |
| [Second → law](evidence/second.tsv) · [fits](models/second.json) | +0.000298 | +0.000636 | -0.000031 | +0.000039 | -0.000061 | +0.000051 |
| [Resolution → law](evidence/resolve.tsv) · [fits](models/resolve.json) | -0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | -0.000000 |
| [Introduction → first passage](evidence/intro.tsv) · [fits](models/intro.json) | -0.001435 | +0.000273 | +0.000434 | Constant | +0.000264 | +0.000147 |
| [Committee → first passage](evidence/committee.tsv) · [fits](models/committee.json) | -0.000502 | -0.009120 | -0.010753 | -0.000277 | +0.007996 | -0.000638 |
| [Day 30 → first passage](evidence/day30.tsv) · [fits](models/day30.json) | +0.000526 | +0.000120 | +0.000093 | -0.000205 | -0.000003 | -0.000187 |

| Target | Core gain [95% interval] | Full gain [95% interval] | Full gain over current [95% interval] |
|---|---:|---:|---:|
| Introduction → activity | +0.001833 [-0.002729, +0.005897] | +0.000959 [-0.003887, +0.005258] | +0.007171 [+0.001564, +0.013793] |
| Committee → floor / passage | -0.018952 [-0.039512, +0.001428] | -0.009609 [-0.027220, +0.007440] | -0.003553 [-0.027154, +0.020319] |
| Floor → first passage | -0.014489 [-0.043498, +0.000031] | +0.002545 [-0.001545, +0.009181] | +0.002420 [-0.001549, +0.008811] |
| First → second passage | -0.017778 [-0.052214, +0.007877] | +0.015921 [-0.015966, +0.047203] | +0.001925 [-0.036977, +0.036822] |
| Second → law | +0.003458 [+0.000006, +0.006910] | +0.003448 [+0.000006, +0.006890] | +0.003644 [+0.000004, +0.007284] |
| Resolution → law | +0.000000 [+0.000000, +0.000000] | -0.000000 [-0.000000, -0.000000] | -0.000000 [-0.000000, -0.000000] |
| Introduction → first passage | -0.000717 [-0.004876, +0.001937] | -0.000306 [-0.004867, +0.002734] | -0.000871 [-0.005072, +0.001757] |
| Committee → first passage | -0.018548 [-0.038854, +0.001524] | -0.011190 [-0.028971, +0.005944] | -0.004756 [-0.028351, +0.019041] |
| Day 30 → first passage | +0.000363 [-0.000572, +0.001272] | +0.000174 [-0.000642, +0.000953] | -0.000932 [-0.002432, +0.000420] |

## Previous 119th evaluation · 90 days

6,402 distinct bills and 20,615 windows. Cases recur across targets.

| Target | Events / N | Families | Current | Hierarchy | Core | Seasonal | Full | Accuracy, current / hierarchy / core / full | Screen |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| [Introduction → activity](intro_next.tsv) | 651 / 6,382 | 5,355 | 0.084202 | 0.082551 | 0.081059 | 0.081080 | 0.081065 | 89.71% / 89.77% / 89.99% / 89.94% | None |
| [Committee → floor / passage](committee_next.tsv) | 152 / 832 | 786 | 0.189331 | 0.196504 | 0.206636 | 0.195849 | 0.195001 | 71.88% / 68.87% / 66.47% / 68.39% | None |
| [Floor → first passage](floor.tsv) | 24 / 32 | 32 | 0.222214 | 0.222109 | 0.220585 | 0.235996 | 0.235595 | 75.00% / 75.00% / 75.00% / 71.88% | Sparse |
| [First → second passage](first.tsv) | 19 / 283 | 278 | 0.082655 | 0.081050 | 0.069696 | 0.069209 | 0.069647 | 90.46% / 90.81% / 92.58% / 91.17% | Core |
| [Second → law](second.tsv) | 29 / 31 | 30 | 0.051795 | 0.053251 | 0.057071 | 0.060579 | 0.060996 | 93.55% / 93.55% / 93.55% / 93.55% | Sparse |
| [Resolution → law](resolve.tsv) | 4 / 4 | 4 | 0.000039 | 0.000034 | 0.000001 | 0.000002 | 0.000001 | 100.00% / 100.00% / 100.00% / 100.00% | Sparse |
| [Introduction → first passage](intro.tsv) | 116 / 6,392 | 5,360 | 0.017897 | 0.017782 | 0.017554 | 0.017450 | 0.017371 | 98.20% / 98.19% / 98.23% / 98.23% | None |
| [Committee → first passage](committee.tsv) | 150 / 832 | 786 | 0.186546 | 0.193691 | 0.203749 | 0.192425 | 0.191536 | 72.60% / 69.95% / 66.35% / 68.99% | None |
| [Day 30 → first passage](day30.tsv) | 108 / 5,827 | 4,898 | 0.016883 | 0.018041 | 0.017671 | 0.017714 | 0.017521 | 97.72% / 97.61% / 97.79% / 97.85% | None |

| Inputs and fits | Priority | Procedure | Coalition | Notices | Season | Reciprocity |
|---|---:|---:|---:|---:|---:|---:|
| [Introduction → activity](evidence/intro_next.tsv) · [fits](models/intro_next.json) | **+0.000618** | **+0.000773** | +0.000131 | Constant | -0.000022 | +0.000016 |
| [Committee → floor / passage](evidence/committee_next.tsv) · [fits](models/committee_next.json) | +0.002125 | +0.000358 | -0.013295 | +0.000072 | **+0.010787** | +0.000848 |
| [Floor → first passage](evidence/floor.tsv) · [fits](models/floor.json) | +0.008289 | +0.007240 | -0.013398 | -0.000738 | -0.015411 | +0.000401 |
| [First → second passage](evidence/first.tsv) · [fits](models/first.json) | +0.002274 | **+0.004782** | **+0.002854** | **+0.001806** | +0.000488 | -0.000438 |
| [Second → law](evidence/second.tsv) · [fits](models/second.json) | +0.003190 | -0.002362 | +0.004825 | -0.005782 | -0.003508 | -0.000416 |
| [Resolution → law](evidence/resolve.tsv) · [fits](models/resolve.json) | -0.000001 | +0.000001 | +0.000005 | -0.000000 | -0.000001 | +0.000001 |
| [Introduction → first passage](evidence/intro.tsv) · [fits](models/intro.json) | +0.000139 | +0.000027 | +0.000080 | Constant | **+0.000104** | **+0.000079** |
| [Committee → first passage](evidence/committee.tsv) · [fits](models/committee.json) | +0.002194 | +0.000143 | -0.013079 | +0.000067 | **+0.011323** | +0.000889 |
| [Day 30 → first passage](evidence/day30.tsv) · [fits](models/day30.json) | -0.000026 | -0.000006 | -0.000092 | **+0.000476** | -0.000042 | **+0.000193** |

| Target | Core gain [95% interval] | Full gain [95% interval] | Full gain over current [95% interval] |
|---|---:|---:|---:|
| Introduction → activity | +0.001492 [+0.000960, +0.002039] | +0.001486 [+0.000928, +0.002051] | +0.003138 [+0.002049, +0.004214] |
| Committee → floor / passage | -0.010132 [-0.016997, -0.003180] | +0.001503 [-0.005652, +0.008794] | -0.005670 [-0.014259, +0.002938] |
| Floor → first passage | +0.001524 [-0.020274, +0.023132] | -0.013486 [-0.040993, +0.007069] | -0.013381 [-0.040995, +0.007236] |
| First → second passage | +0.011354 [+0.002894, +0.020725] | +0.011403 [+0.001446, +0.021783] | +0.013007 [+0.002622, +0.023770] |
| Second → law | -0.003820 [-0.011651, +0.000411] | -0.007744 [-0.023147, +0.000685] | -0.009201 [-0.028233, +0.001066] |
| Resolution → law | +0.000033 [-0.000000, +0.000099] | +0.000033 [+0.000000, +0.000098] | +0.000039 [+0.000000, +0.000115] |
| Introduction → first passage | +0.000228 [-0.000030, +0.000525] | +0.000411 [+0.000138, +0.000722] | +0.000526 [+0.000135, +0.000949] |
| Committee → first passage | -0.010058 [-0.016879, -0.003114] | +0.002155 [-0.004995, +0.009453] | -0.004990 [-0.013475, +0.003622] |
| Day 30 → first passage | +0.000369 [-0.000240, +0.001007] | +0.000520 [-0.000083, +0.001148] | -0.000638 [-0.001440, +0.000138] |

## Previous 117th and 118th evaluation · 90 days

23,312 distinct bills and 76,379 windows. Cases recur across targets.

| Target | Events / N | Families | Current | Hierarchy | Core | Seasonal | Full | Accuracy, current / hierarchy / core / full | Screen |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| [Introduction → activity](intro_next.tsv) | 2,215 / 23,193 | 15,161 | 0.076461 | 0.075662 | 0.075120 | 0.075125 | 0.075173 | 90.67% / 90.67% / 90.73% / 90.76% | None |
| [Committee → floor / passage](committee_next.tsv) | 498 / 3,125 | 2,559 | 0.145826 | 0.148172 | 0.153539 | 0.153118 | 0.151310 | 77.89% / 77.82% / 75.94% / 75.97% | None |
| [Floor → first passage](floor.tsv) | 331 / 352 | 339 | 0.051269 | 0.051245 | 0.048987 | 0.048108 | 0.047071 | 94.32% / 94.32% / 94.32% / 94.32% | None |
| [First → second passage](first.tsv) | 152 / 1,248 | 1,173 | 0.120989 | 0.122372 | 0.112507 | 0.111616 | 0.110820 | 83.17% / 83.01% / 84.54% / 84.70% | Core, Full |
| [Second → law](second.tsv) | 233 / 245 | 239 | 0.053659 | 0.053743 | 0.054525 | 0.055500 | 0.054037 | 94.69% / 94.69% / 94.29% / 94.69% | None |
| [Resolution → law](resolve.tsv) | 31 / 35 | 35 | 0.113676 | 0.113669 | 0.113259 | 0.113010 | 0.113215 | 88.57% / 88.57% / 88.57% / 88.57% | Sparse |
| [Introduction → first passage](intro.tsv) | 449 / 23,275 | 15,173 | 0.018718 | 0.018548 | 0.018435 | 0.018413 | 0.018403 | 98.06% / 98.05% / 98.02% / 98.06% | None |
| [Committee → first passage](committee.tsv) | 489 / 3,125 | 2,559 | 0.144240 | 0.146023 | 0.151098 | 0.150823 | 0.149036 | 78.08% / 78.21% / 76.16% / 76.48% | None |
| [Day 30 → first passage](day30.tsv) | 360 / 21,781 | 14,391 | 0.015249 | 0.015605 | 0.015267 | 0.015278 | 0.015195 | 98.11% / 98.14% / 98.13% / 98.12% | None |

| Inputs and fits | Priority | Procedure | Coalition | Notices | Season | Reciprocity |
|---|---:|---:|---:|---:|---:|---:|
| [Introduction → activity](evidence/intro_next.tsv) · [fits](models/intro_next.json) | **+0.000305** | -0.000074 | **+0.000343** | Constant | -0.000005 | -0.000048 |
| [Committee → floor / passage](evidence/committee_next.tsv) · [fits](models/committee_next.json) | -0.000196 | -0.000746 | -0.004900 | -0.000197 | +0.000421 | **+0.001808** |
| [Floor → first passage](evidence/floor.tsv) · [fits](models/floor.json) | **+0.003037** | **+0.002650** | -0.002157 | +0.000025 | +0.000879 | **+0.001037** |
| [First → second passage](evidence/first.tsv) · [fits](models/first.json) | **+0.003683** | **+0.003409** | -0.000374 | **+0.001093** | +0.000890 | +0.000796 |
| [Second → law](evidence/second.tsv) · [fits](models/second.json) | -0.001948 | -0.003746 | +0.002099 | -0.001624 | -0.000974 | +0.001463 |
| [Resolution → law](evidence/resolve.tsv) · [fits](models/resolve.json) | +0.000756 | -0.002524 | +0.000117 | +0.000023 | +0.000249 | -0.000205 |
| [Introduction → first passage](evidence/intro.tsv) · [fits](models/intro.json) | +0.000057 | -0.000030 | **+0.000083** | Constant | +0.000022 | +0.000010 |
| [Committee → first passage](evidence/committee.tsv) · [fits](models/committee.json) | -0.000278 | -0.000687 | -0.004601 | -0.000181 | +0.000275 | **+0.001787** |
| [Day 30 → first passage](evidence/day30.tsv) · [fits](models/day30.json) | -0.000008 | -0.000122 | **+0.000112** | **+0.000311** | -0.000010 | **+0.000083** |

| Target | Core gain [95% interval] | Full gain [95% interval] | Full gain over current [95% interval] |
|---|---:|---:|---:|
| Introduction → activity | +0.000542 [+0.000263, +0.000821] | +0.000489 [+0.000185, +0.000799] | +0.001288 [+0.000773, +0.001815] |
| Committee → floor / passage | -0.005367 [-0.008563, -0.002223] | -0.003138 [-0.006602, +0.000312] | -0.005484 [-0.009582, -0.001425] |
| Floor → first passage | +0.002258 [+0.000271, +0.004584] | +0.004174 [+0.000759, +0.008710] | +0.004199 [+0.000778, +0.008737] |
| First → second passage | +0.009866 [+0.005516, +0.014310] | +0.011552 [+0.005323, +0.017866] | +0.010169 [+0.003663, +0.016720] |
| Second → law | -0.000783 [-0.007601, +0.006041] | -0.000294 [-0.007497, +0.006166] | -0.000377 [-0.007742, +0.006357] |
| Resolution → law | +0.000410 [-0.000966, +0.002371] | +0.000454 [-0.000941, +0.002415] | +0.000462 [-0.000931, +0.002420] |
| Introduction → first passage | +0.000113 [-0.000006, +0.000238] | +0.000145 [+0.000005, +0.000288] | +0.000314 [+0.000107, +0.000524] |
| Committee → first passage | -0.005075 [-0.008238, -0.001952] | -0.003013 [-0.006482, +0.000420] | -0.004796 [-0.008909, -0.000716] |
| Day 30 → first passage | +0.000338 [+0.000030, +0.000656] | +0.000410 [+0.000093, +0.000739] | +0.000054 [-0.000335, +0.000448] |

## New late 119th families · 14 days

766 distinct bills and 776 windows. Cases recur across targets.

| Target | Events / N | Families | Current | Hierarchy | Core | Seasonal | Full | Accuracy, current / hierarchy / core / full | Screen |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| [Introduction → activity](short_intro.tsv) | 6 / 764 | 697 | 0.011923 | 0.011919 | 0.011356 | 0.008454 | 0.008538 | 98.82% / 99.08% / 99.21% / 99.35% | Sparse |
| [Committee → floor / passage](short_committee.tsv) | 0 / 12 | 12 | 0.025289 | 0.041847 | 0.034390 | 0.044451 | 0.040716 | 100.00% / 91.67% / 91.67% / 91.67% | Sparse |

| Inputs and fits | Priority | Procedure | Coalition | Notices | Season | Reciprocity |
|---|---:|---:|---:|---:|---:|---:|
| [Introduction → activity](evidence/short_intro.tsv) · [fits](models/short_intro.json) | +0.000080 | +0.000120 | +0.000361 | Constant | +0.002902 | -0.000084 |
| [Committee → floor / passage](evidence/short_committee.tsv) · [fits](models/short_committee.json) | +0.002465 | +0.004120 | +0.002204 | +0.000345 | -0.010061 | +0.003735 |

| Target | Core gain [95% interval] | Full gain [95% interval] | Full gain over current [95% interval] |
|---|---:|---:|---:|
| Introduction → activity | +0.000563 [+0.000055, +0.001100] | +0.003381 [+0.002350, +0.004504] | +0.003385 [+0.001966, +0.005056] |
| Committee → floor / passage | +0.007456 [-0.001166, +0.019189] | +0.001131 [-0.008455, +0.011195] | -0.015427 [-0.039763, +0.000999] |

## Autumn 117th and 118th · 14 days

3,003 distinct bills and 3,156 windows. Cases recur across targets.

| Target | Events / N | Families | Current | Hierarchy | Core | Seasonal | Full | Accuracy, current / hierarchy / core / full | Screen |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| [Introduction → activity](short_intro.tsv) | 108 / 2,808 | 2,468 | 0.033501 | 0.034244 | 0.033660 | 0.033042 | 0.033030 | 96.19% / 95.98% / 95.98% / 96.05% | None |
| [Committee → floor / passage](short_committee.tsv) | 23 / 348 | 333 | 0.065553 | 0.064344 | 0.058641 | 0.058718 | 0.059024 | 92.82% / 92.82% / 93.10% / 92.53% | Core |

| Inputs and fits | Priority | Procedure | Coalition | Notices | Season | Reciprocity |
|---|---:|---:|---:|---:|---:|---:|
| [Introduction → activity](evidence/short_intro.tsv) · [fits](models/short_intro.json) | +0.000210 | **+0.000437** | +0.000057 | Constant | +0.000618 | +0.000012 |
| [Committee → floor / passage](evidence/short_committee.tsv) · [fits](models/short_committee.json) | **+0.002550** | +0.003262 | +0.000098 | -0.001386 | -0.000077 | -0.000306 |

| Target | Core gain [95% interval] | Full gain [95% interval] | Full gain over current [95% interval] |
|---|---:|---:|---:|
| Introduction → activity | +0.000584 [+0.000079, +0.001144] | +0.001214 [+0.000284, +0.002144] | +0.000471 [-0.000730, +0.001635] |
| Committee → floor / passage | +0.005703 [+0.001553, +0.009808] | +0.005319 [-0.002034, +0.012804] | +0.006529 [-0.001366, +0.014549] |
