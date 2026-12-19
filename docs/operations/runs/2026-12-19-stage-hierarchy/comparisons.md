# Paired results by checkpoint

Each target has its own risk set. Repeated bills across targets cannot be summed as unique bills. Brier is the mean squared probability error. Lower Brier and log loss are better. Accuracy and the four confusion counts use a 50% threshold. Expected is the sum of probabilities. Top shows hits among the 20 highest scores, or all bills if fewer. Ties use ascending ID.

Each difference subtracts the second arm. The limits are paired 95% family bootstrap percentiles. The practical contrasts subtract 98% of current loss. The same stage in both earlier Congresses is pooled by bill. Separate Congress tables follow below.

## New 119th families

20,615 evaluations on 6,402 bills.

| Target | Model | Events / N | Families | Expected | Brier | Log loss | Accuracy | TP | FP | TN | FN | Top |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [Introduction → activity](intro_next.tsv) | Current | 651/6382 | 5355 | 708.18 | 0.08420220 | 0.291346 | 89.71% | 49 | 55 | 5676 | 602 | 20/20 |
| [Introduction → activity](intro_next.tsv) | Hierarchy | 651/6382 | 5355 | 692.79 | 0.08255088 | 0.284126 | 89.77% | 65 | 67 | 5664 | 586 | 18/20 |
| [Introduction → activity](intro_next.tsv) | Type only | 651/6382 | 5355 | 698.48 | 0.08299635 | 0.286116 | 89.99% | 65 | 53 | 5678 | 586 | 19/20 |
| [Introduction → activity](intro_next.tsv) | Detailed | 651/6382 | 5355 | 677.85 | 0.08287612 | 0.285001 | 89.72% | 65 | 70 | 5661 | 586 | 17/20 |
| [Committee → floor or passage](committee_next.tsv) | Current | 152/832 | 786 | 302.37 | 0.18933057 | 0.552046 | 71.88% | 85 | 167 | 513 | 67 | 9/20 |
| [Committee → floor or passage](committee_next.tsv) | Hierarchy | 152/832 | 786 | 299.72 | 0.19650406 | 0.570318 | 68.87% | 71 | 178 | 502 | 81 | 7/20 |
| [Committee → floor or passage](committee_next.tsv) | Type only | 152/832 | 786 | 299.41 | 0.19381840 | 0.565176 | 69.95% | 75 | 173 | 507 | 77 | 7/20 |
| [Committee → floor or passage](committee_next.tsv) | Detailed | 152/832 | 786 | 298.17 | 0.19514895 | 0.567555 | 69.71% | 72 | 172 | 508 | 80 | 7/20 |
| [Floor → first passage](floor.tsv) | Current | 24/32 | 32 | 31.17 | 0.22221413 | 0.861513 | 75.00% | 24 | 8 | 0 | 0 | 19/20 |
| [Floor → first passage](floor.tsv) | Hierarchy | 24/32 | 32 | 31.16 | 0.22210886 | 0.859398 | 75.00% | 24 | 8 | 0 | 0 | 19/20 |
| [Floor → first passage](floor.tsv) | Type only | 24/32 | 32 | 31.16 | 0.22206295 | 0.859825 | 75.00% | 24 | 8 | 0 | 0 | 19/20 |
| [Floor → first passage](floor.tsv) | Detailed | 24/32 | 32 | 31.16 | 0.22207703 | 0.858931 | 75.00% | 24 | 8 | 0 | 0 | 19/20 |
| [First → second passage](first.tsv) | Current | 19/283 | 278 | 46.03 | 0.08265474 | 0.318031 | 90.46% | 3 | 11 | 253 | 16 | 4/20 |
| [First → second passage](first.tsv) | Hierarchy | 19/283 | 278 | 44.14 | 0.08105001 | 0.303325 | 90.81% | 4 | 11 | 253 | 15 | 4/20 |
| [First → second passage](first.tsv) | Type only | 19/283 | 278 | 44.47 | 0.08058636 | 0.305887 | 90.81% | 4 | 11 | 253 | 15 | 4/20 |
| [First → second passage](first.tsv) | Detailed | 19/283 | 278 | 44.46 | 0.08172833 | 0.305614 | 90.11% | 3 | 12 | 252 | 16 | 4/20 |
| [Both → law](second.tsv) | Current | 29/31 | 30 | 30.36 | 0.05179482 | 0.263939 | 93.55% | 29 | 2 | 0 | 0 | 19/20 |
| [Both → law](second.tsv) | Hierarchy | 29/31 | 30 | 30.45 | 0.05325146 | 0.249162 | 93.55% | 29 | 2 | 0 | 0 | 19/20 |
| [Both → law](second.tsv) | Type only | 29/31 | 30 | 30.45 | 0.05307341 | 0.251388 | 93.55% | 29 | 2 | 0 | 0 | 19/20 |
| [Both → law](second.tsv) | Detailed | 29/31 | 30 | 30.45 | 0.05329951 | 0.246481 | 93.55% | 29 | 2 | 0 | 0 | 19/20 |
| [Resolution → law](resolve.tsv) | Current | 4/4 | 4 | 3.99 | 0.00003935 | 0.003428 | 100.00% | 4 | 0 | 0 | 0 | 4/4 |
| [Resolution → law](resolve.tsv) | Hierarchy | 4/4 | 4 | 3.99 | 0.00003363 | 0.003186 | 100.00% | 4 | 0 | 0 | 0 | 4/4 |
| [Resolution → law](resolve.tsv) | Type only | 4/4 | 4 | 3.99 | 0.00003663 | 0.003315 | 100.00% | 4 | 0 | 0 | 0 | 4/4 |
| [Resolution → law](resolve.tsv) | Detailed | 4/4 | 4 | 3.99 | 0.00003363 | 0.003186 | 100.00% | 4 | 0 | 0 | 0 | 4/4 |
| [Introduction → first passage](intro.tsv) | Current | 116/6392 | 5360 | 258.74 | 0.01789702 | 0.087597 | 98.20% | 6 | 5 | 6271 | 110 | 7/20 |
| [Introduction → first passage](intro.tsv) | Hierarchy | 116/6392 | 5360 | 253.74 | 0.01778209 | 0.085748 | 98.19% | 4 | 4 | 6272 | 112 | 8/20 |
| [Introduction → first passage](intro.tsv) | Type only | 116/6392 | 5360 | 256.53 | 0.01787913 | 0.086621 | 98.20% | 5 | 4 | 6272 | 111 | 6/20 |
| [Introduction → first passage](intro.tsv) | Detailed | 116/6392 | 5360 | 247.21 | 0.01786295 | 0.085534 | 98.22% | 5 | 3 | 6273 | 111 | 7/20 |
| [Committee → first passage](committee.tsv) | Current | 150/832 | 786 | 300.44 | 0.18654589 | 0.544681 | 72.60% | 85 | 163 | 519 | 65 | 8/20 |
| [Committee → first passage](committee.tsv) | Hierarchy | 150/832 | 786 | 298.06 | 0.19369065 | 0.563074 | 69.95% | 71 | 171 | 511 | 79 | 7/20 |
| [Committee → first passage](committee.tsv) | Type only | 150/832 | 786 | 297.72 | 0.19123159 | 0.558426 | 70.79% | 75 | 168 | 514 | 75 | 7/20 |
| [Committee → first passage](committee.tsv) | Detailed | 150/832 | 786 | 296.56 | 0.19237160 | 0.560362 | 70.79% | 72 | 165 | 517 | 78 | 8/20 |
| [Day 30 → first passage](day30.tsv) | Current | 108/5827 | 4898 | 200.00 | 0.01688279 | 0.068449 | 97.72% | 21 | 46 | 5673 | 87 | 8/20 |
| [Day 30 → first passage](day30.tsv) | Hierarchy | 108/5827 | 4898 | 196.80 | 0.01804076 | 0.070693 | 97.61% | 22 | 53 | 5666 | 86 | 7/20 |
| [Day 30 → first passage](day30.tsv) | Type only | 108/5827 | 4898 | 199.09 | 0.01799695 | 0.070921 | 97.65% | 21 | 50 | 5669 | 87 | 7/20 |
| [Day 30 → first passage](day30.tsv) | Detailed | 108/5827 | 4898 | 196.27 | 0.01822853 | 0.070879 | 97.61% | 20 | 51 | 5668 | 88 | 6/20 |


| Target | Hierarchy skill | Detailed skill | Hierarchy − current | Type − current | Hierarchy − type | Detailed − current | Detailed − hierarchy | Hierarchy practical | Detailed practical | Support |
|---|---|---|---|---|---|---|---|---|---|---|
| Introduction → activity | +1.96% | +1.57% | -0.00259336 to -0.00070500 | -0.00190883 to -0.00052469 | -0.00104170 to +0.00018619 | -0.00233138 to -0.00030365 | -0.00009029 to +0.00075896 | -0.00089820 to +0.00097048 | -0.00063584 to +0.00137446 | Both ≥10 |
| Committee → floor or passage | -3.79% | -3.07% | +0.00195774 to +0.01230929 | +0.00024503 to +0.00859810 | -0.00037066 to +0.00577159 | +0.00048395 to +0.01118371 | -0.00254380 to -0.00011993 | +0.00573578 to +0.01611046 | +0.00420806 to +0.01496479 | Both ≥10 |
| Floor → first passage | +0.05% | +0.06% | -0.00027398 to +0.00002037 | -0.00029617 to -0.00003066 | -0.00011134 to +0.00021325 | -0.00032195 to +0.00000571 | -0.00006342 to -0.00000410 | +0.00184210 to +0.00704946 | +0.00184177 to +0.00700035 | Sparse |
| First → second passage | +1.94% | +1.12% | -0.00647620 to +0.00325139 | -0.00683084 to +0.00265296 | -0.00122364 to +0.00217134 | -0.00619028 to +0.00432504 | -0.00098719 to +0.00237813 | -0.00478571 to +0.00489007 | -0.00449374 to +0.00594042 | Both ≥10 |
| Both → law | -2.81% | -2.91% | -0.00056005 to +0.00524255 | -0.00055708 to +0.00471036 | -0.00008665 to +0.00058296 | -0.00060390 to +0.00545778 | -0.00006774 to +0.00023079 | -0.00031574 to +0.00743933 | -0.00033427 to +0.00763158 | Sparse |
| Resolution → law | +14.54% | +14.54% | -0.00001715 to +0.00000000 | -0.00000815 to +0.00000000 | -0.00000900 to -0.00000000 | -0.00001715 to +0.00000000 | +0.00000000 to +0.00000000 | -0.00001480 to +0.00000000 | -0.00001480 to +0.00000000 | Single class |
| Introduction → first passage | +0.64% | +0.19% | -0.00040689 to +0.00017484 | -0.00022379 to +0.00018980 | -0.00027615 to +0.00008029 | -0.00034062 to +0.00028178 | -0.00008901 to +0.00025563 | -0.00003688 to +0.00053196 | +0.00002106 to +0.00064391 | Both ≥10 |
| Committee → first passage | -3.83% | -3.12% | +0.00196302 to +0.01229106 | +0.00044555 to +0.00875917 | -0.00064741 to +0.00559727 | +0.00050600 to +0.01116678 | -0.00251351 to -0.00007082 | +0.00568490 to +0.01604270 | +0.00420745 to +0.01486746 | Both ≥10 |
| Day 30 → first passage | -6.86% | -7.97% | +0.00063740 to +0.00168384 | +0.00064154 to +0.00160764 | -0.00018822 to +0.00027348 | +0.00079429 to +0.00192505 | -0.00002353 to +0.00040235 | +0.00096582 to +0.00203623 | +0.00111969 to +0.00227049 | Both ≥10 |


## Previous test, 117th and 118th

76,379 evaluations on 23,312 bills.

| Target | Model | Events / N | Families | Expected | Brier | Log loss | Accuracy | TP | FP | TN | FN | Top |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [Introduction → activity](intro_next.tsv) | Current | 2215/23193 | 15161 | 2350.92 | 0.07646138 | 0.268318 | 90.67% | 295 | 243 | 20735 | 1920 | 17/20 |
| [Introduction → activity](intro_next.tsv) | Hierarchy | 2215/23193 | 15161 | 2316.89 | 0.07566197 | 0.264351 | 90.67% | 326 | 275 | 20703 | 1889 | 19/20 |
| [Introduction → activity](intro_next.tsv) | Type only | 2215/23193 | 15161 | 2327.12 | 0.07573761 | 0.265385 | 90.74% | 310 | 243 | 20735 | 1905 | 17/20 |
| [Introduction → activity](intro_next.tsv) | Detailed | 2215/23193 | 15161 | 2300.62 | 0.07573396 | 0.264793 | 90.70% | 325 | 266 | 20712 | 1890 | 18/20 |
| [Committee → floor or passage](committee_next.tsv) | Current | 498/3125 | 2559 | 845.45 | 0.14582571 | 0.449458 | 77.89% | 186 | 379 | 2248 | 312 | 8/20 |
| [Committee → floor or passage](committee_next.tsv) | Hierarchy | 498/3125 | 2559 | 827.17 | 0.14817168 | 0.455059 | 77.82% | 189 | 384 | 2243 | 309 | 11/20 |
| [Committee → floor or passage](committee_next.tsv) | Type only | 498/3125 | 2559 | 830.87 | 0.14614215 | 0.449984 | 78.14% | 185 | 370 | 2257 | 313 | 10/20 |
| [Committee → floor or passage](committee_next.tsv) | Detailed | 498/3125 | 2559 | 822.26 | 0.14750442 | 0.453272 | 78.11% | 185 | 371 | 2256 | 313 | 11/20 |
| [Floor → first passage](floor.tsv) | Current | 331/352 | 339 | 346.07 | 0.05126925 | 0.246625 | 94.32% | 330 | 19 | 2 | 1 | 20/20 |
| [Floor → first passage](floor.tsv) | Hierarchy | 331/352 | 339 | 346.08 | 0.05124472 | 0.246124 | 94.32% | 330 | 19 | 2 | 1 | 20/20 |
| [Floor → first passage](floor.tsv) | Type only | 331/352 | 339 | 346.07 | 0.05124475 | 0.246390 | 94.32% | 330 | 19 | 2 | 1 | 20/20 |
| [Floor → first passage](floor.tsv) | Detailed | 331/352 | 339 | 346.08 | 0.05123830 | 0.246059 | 94.32% | 330 | 19 | 2 | 1 | 20/20 |
| [First → second passage](first.tsv) | Current | 152/1248 | 1173 | 255.87 | 0.12098909 | 0.392362 | 83.17% | 27 | 85 | 1011 | 125 | 8/20 |
| [First → second passage](first.tsv) | Hierarchy | 152/1248 | 1173 | 255.04 | 0.12237201 | 0.391797 | 83.01% | 35 | 95 | 1001 | 117 | 8/20 |
| [First → second passage](first.tsv) | Type only | 152/1248 | 1173 | 254.42 | 0.12222633 | 0.391848 | 82.37% | 30 | 98 | 998 | 122 | 8/20 |
| [First → second passage](first.tsv) | Detailed | 152/1248 | 1173 | 256.12 | 0.12291680 | 0.392287 | 82.37% | 35 | 103 | 993 | 117 | 7/20 |
| [Both → law](second.tsv) | Current | 233/245 | 239 | 235.24 | 0.05365923 | 0.314334 | 94.69% | 232 | 12 | 0 | 1 | 20/20 |
| [Both → law](second.tsv) | Hierarchy | 233/245 | 239 | 235.79 | 0.05374261 | 0.314640 | 94.69% | 232 | 12 | 0 | 1 | 19/20 |
| [Both → law](second.tsv) | Type only | 233/245 | 239 | 235.63 | 0.05366368 | 0.314089 | 94.69% | 232 | 12 | 0 | 1 | 19/20 |
| [Both → law](second.tsv) | Detailed | 233/245 | 239 | 235.87 | 0.05347381 | 0.314315 | 94.69% | 232 | 12 | 0 | 1 | 19/20 |
| [Resolution → law](resolve.tsv) | Current | 31/35 | 35 | 34.88 | 0.11367647 | 0.691609 | 88.57% | 31 | 4 | 0 | 0 | 19/20 |
| [Resolution → law](resolve.tsv) | Hierarchy | 31/35 | 35 | 34.88 | 0.11366886 | 0.690500 | 88.57% | 31 | 4 | 0 | 0 | 19/20 |
| [Resolution → law](resolve.tsv) | Type only | 31/35 | 35 | 34.88 | 0.11366763 | 0.690476 | 88.57% | 31 | 4 | 0 | 0 | 19/20 |
| [Resolution → law](resolve.tsv) | Detailed | 31/35 | 35 | 34.88 | 0.11366886 | 0.690500 | 88.57% | 31 | 4 | 0 | 0 | 19/20 |
| [Introduction → first passage](intro.tsv) | Current | 449/23275 | 15173 | 724.23 | 0.01871765 | 0.087023 | 98.06% | 7 | 10 | 22816 | 442 | 7/20 |
| [Introduction → first passage](intro.tsv) | Hierarchy | 449/23275 | 15173 | 715.61 | 0.01854783 | 0.085456 | 98.05% | 10 | 14 | 22812 | 439 | 9/20 |
| [Introduction → first passage](intro.tsv) | Type only | 449/23275 | 15173 | 721.66 | 0.01867411 | 0.086150 | 98.05% | 8 | 14 | 22812 | 441 | 7/20 |
| [Introduction → first passage](intro.tsv) | Detailed | 449/23275 | 15173 | 713.40 | 0.01859038 | 0.085951 | 98.06% | 11 | 14 | 22812 | 438 | 9/20 |
| [Committee → first passage](committee.tsv) | Current | 489/3125 | 2559 | 842.40 | 0.14423953 | 0.444224 | 78.08% | 186 | 382 | 2254 | 303 | 7/20 |
| [Committee → first passage](committee.tsv) | Hierarchy | 489/3125 | 2559 | 824.02 | 0.14602280 | 0.448460 | 78.21% | 190 | 382 | 2254 | 299 | 11/20 |
| [Committee → first passage](committee.tsv) | Type only | 489/3125 | 2559 | 827.73 | 0.14400990 | 0.443644 | 78.62% | 187 | 366 | 2270 | 302 | 10/20 |
| [Committee → first passage](committee.tsv) | Detailed | 489/3125 | 2559 | 819.22 | 0.14528717 | 0.446629 | 78.50% | 184 | 367 | 2269 | 305 | 12/20 |
| [Day 30 → first passage](day30.tsv) | Current | 360/21781 | 14391 | 565.48 | 0.01524865 | 0.065813 | 98.11% | 47 | 98 | 21323 | 313 | 13/20 |
| [Day 30 → first passage](day30.tsv) | Hierarchy | 360/21781 | 14391 | 569.01 | 0.01560536 | 0.066758 | 98.14% | 60 | 105 | 21316 | 300 | 10/20 |
| [Day 30 → first passage](day30.tsv) | Type only | 360/21781 | 14391 | 569.51 | 0.01555438 | 0.066631 | 98.15% | 58 | 101 | 21320 | 302 | 8/20 |
| [Day 30 → first passage](day30.tsv) | Detailed | 360/21781 | 14391 | 564.33 | 0.01557740 | 0.066863 | 98.14% | 58 | 104 | 21317 | 302 | 10/20 |


| Target | Hierarchy skill | Detailed skill | Hierarchy − current | Type − current | Hierarchy − type | Detailed − current | Detailed − hierarchy | Hierarchy practical | Detailed practical | Support |
|---|---|---|---|---|---|---|---|---|---|---|
| Introduction → activity | +1.05% | +0.95% | -0.00124660 to -0.00036044 | -0.00105361 to -0.00038770 | -0.00037397 to +0.00021774 | -0.00121126 to -0.00025350 | -0.00013531 to +0.00027835 | +0.00028094 to +0.00116860 | +0.00032035 to +0.00127847 | Both ≥10 |
| Committee → floor or passage | -1.61% | -1.15% | -0.00020418 to +0.00488959 | -0.00175933 to +0.00232476 | +0.00074559 to +0.00332279 | -0.00096316 to +0.00433477 | -0.00128410 to -0.00003555 | +0.00271623 to +0.00779456 | +0.00194842 to +0.00725959 | Both ≥10 |
| Floor → first passage | +0.05% | +0.06% | -0.00005349 to +0.00000335 | -0.00004200 to -0.00001036 | -0.00001898 to +0.00002263 | -0.00006081 to -0.00000252 | -0.00001275 to -0.00000055 | +0.00059169 to +0.00143607 | +0.00058610 to +0.00142943 | Both ≥10 |
| First → second passage | -1.14% | -1.59% | -0.00192295 to +0.00466045 | -0.00175919 to +0.00418917 | -0.00096865 to +0.00123732 | -0.00163375 to +0.00540661 | -0.00048093 to +0.00158541 | +0.00052537 to +0.00704483 | +0.00081190 to +0.00783344 | Both ≥10 |
| Both → law | -0.16% | +0.35% | -0.00161012 to +0.00207627 | -0.00129229 to +0.00148370 | -0.00047868 to +0.00075549 | -0.00181853 to +0.00160083 | -0.00056279 to -0.00006406 | -0.00057769 to +0.00325122 | -0.00080403 to +0.00279648 | Both ≥10 |
| Resolution → law | +0.01% | +0.01% | -0.00001661 to +0.00000009 | -0.00001873 to -0.00000145 | -0.00000387 to +0.00000739 | -0.00001661 to +0.00000009 | +0.00000000 to +0.00000000 | +0.00056077 to +0.00453687 | +0.00056077 to +0.00453687 | Sparse |
| Introduction → first passage | +0.91% | +0.68% | -0.00031064 to -0.00002297 | -0.00014373 to +0.00006124 | -0.00022552 to -0.00002843 | -0.00030212 to +0.00005517 | -0.00004663 to +0.00013485 | +0.00006424 to +0.00034951 | +0.00007368 to +0.00043283 | Both ≥10 |
| Committee → first passage | -1.24% | -0.73% | -0.00076893 to +0.00432087 | -0.00227027 to +0.00178959 | +0.00071473 to +0.00331142 | -0.00159982 to +0.00374782 | -0.00136541 to -0.00008464 | +0.00212712 to +0.00720053 | +0.00129177 to +0.00662724 | Both ≥10 |
| Day 30 → first passage | -2.34% | -2.16% | +0.00010246 to +0.00060756 | +0.00007645 to +0.00053640 | -0.00003777 to +0.00014075 | +0.00005144 to +0.00060354 | -0.00012898 to +0.00007102 | +0.00040765 to +0.00091378 | +0.00035373 to +0.00090675 | Both ≥10 |

### Congress 117

| Target | Events / N | Current loss · accuracy | Hierarchy loss · accuracy | Type only loss · accuracy | Detailed loss · accuracy |
|---|---|---|---|---|---|
| Introduction → activity | 1016/11062 | 0.0728777 · 91.07% | 0.0718746 · 91.18% | 0.0720387 · 91.21% | 0.0718391 · 91.18% |
| Committee → floor or passage | 275/1464 | 0.1494895 · 75.75% | 0.1560541 · 75.07% | 0.1527842 · 75.20% | 0.1560941 · 74.80% |
| Floor → first passage | 228/234 | 0.0240907 · 97.44% | 0.0240736 · 97.44% | 0.0240697 · 97.44% | 0.0240692 · 97.44% |
| First → second passage | 96/686 | 0.1336751 · 80.90% | 0.1368813 · 80.90% | 0.1366593 · 79.74% | 0.1379392 · 80.32% |
| Both → law | 164/169 | 0.0335208 · 97.04% | 0.0335226 · 97.04% | 0.0332664 · 97.04% | 0.0334884 · 97.04% |
| Resolution → law | 22/24 | 0.0829742 · 91.67% | 0.0829691 · 91.67% | 0.0829679 · 91.67% | 0.0829691 · 91.67% |
| Introduction → first passage | 272/11097 | 0.0229659 · 97.54% | 0.0226481 · 97.54% | 0.0228199 · 97.55% | 0.0227360 · 97.56% |
| Committee → first passage | 269/1464 | 0.1471021 · 76.09% | 0.1529585 · 75.55% | 0.1497193 · 75.75% | 0.1530585 · 75.20% |
| Day 30 → first passage | 239/10424 | 0.0193125 · 97.66% | 0.0198457 · 97.68% | 0.0198142 · 97.68% | 0.0198691 · 97.66% |

### Congress 118

| Target | Events / N | Current loss · accuracy | Hierarchy loss · accuracy | Type only loss · accuracy | Detailed loss · accuracy |
|---|---|---|---|---|---|
| Introduction → activity | 1199/12131 | 0.0797292 · 90.31% | 0.0791156 · 90.21% | 0.0791106 · 90.31% | 0.0792856 · 90.27% |
| Committee → floor or passage | 223/1661 | 0.1425964 · 79.77% | 0.1412241 · 80.25% | 0.1402878 · 80.73% | 0.1399335 · 81.04% |
| Floor → first passage | 103/118 | 0.1051658 · 88.14% | 0.1051265 · 88.14% | 0.1051343 · 88.14% | 0.1051159 · 88.14% |
| First → second passage | 56/562 | 0.1055040 · 85.94% | 0.1046614 · 85.59% | 0.1046088 · 85.59% | 0.1045798 · 84.88% |
| Both → law | 69/76 | 0.0984407 · 89.47% | 0.0987055 · 89.47% | 0.0990209 · 89.47% | 0.0979152 · 89.47% |
| Resolution → law | 9/11 | 0.1806632 · 81.82% | 0.1806502 · 81.82% | 0.1806489 · 81.82% | 0.1806502 · 81.82% |
| Introduction → first passage | 177/12178 | 0.0148465 · 98.53% | 0.0148115 · 98.52% | 0.0148963 · 98.50% | 0.0148127 · 98.51% |
| Committee → first passage | 220/1661 | 0.1417164 · 79.83% | 0.1399097 · 80.55% | 0.1389777 · 81.16% | 0.1384376 · 81.40% |
| Day 30 → first passage | 121/11357 | 0.0115186 · 98.53% | 0.0117134 · 98.56% | 0.0116445 · 98.58% | 0.0116382 · 98.57% |


## 119th outside previous case lists

16,058 evaluations on 5,349 bills.

Earlier case lists selected bills by recorded stages. Removing their families eliminates four risk sets and leaves four other outcomes entirely negative. Only the introduction-to-activity outcome contains both classes.

| Target | Model | Events / N | Families | Expected | Brier | Log loss | Accuracy | TP | FP | TN | FN | Top |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [Introduction → activity](intro_next.tsv) | Current | 164/5345 | 4569 | 509.88 | 0.03587328 | 0.155394 | 96.54% | 12 | 33 | 5148 | 152 | 10/20 |
| [Introduction → activity](intro_next.tsv) | Hierarchy | 164/5345 | 4569 | 479.96 | 0.03515821 | 0.149389 | 96.43% | 12 | 39 | 5142 | 152 | 10/20 |
| [Introduction → activity](intro_next.tsv) | Type only | 164/5345 | 4569 | 490.84 | 0.03522817 | 0.151145 | 96.59% | 13 | 31 | 5150 | 151 | 9/20 |
| [Introduction → activity](intro_next.tsv) | Detailed | 164/5345 | 4569 | 470.37 | 0.03483716 | 0.147535 | 96.54% | 16 | 37 | 5144 | 148 | 11/20 |
| [Committee → floor or passage](committee_next.tsv) | Current | 0/226 | 220 | 74.77 | 0.15366429 | 0.463596 | 80.97% | 0 | 43 | 183 | 0 | 0/20 |
| [Committee → floor or passage](committee_next.tsv) | Hierarchy | 0/226 | 220 | 74.27 | 0.15520469 | 0.465324 | 75.66% | 0 | 55 | 171 | 0 | 0/20 |
| [Committee → floor or passage](committee_next.tsv) | Type only | 0/226 | 220 | 74.03 | 0.15329341 | 0.461607 | 76.99% | 0 | 52 | 174 | 0 | 0/20 |
| [Committee → floor or passage](committee_next.tsv) | Detailed | 0/226 | 220 | 73.77 | 0.15198445 | 0.457991 | 77.43% | 0 | 51 | 175 | 0 | 0/20 |
| Floor → first passage | No cases | — | — | — | — | — | — | — | — | — | — | — |
| First → second passage | No cases | — | — | — | — | — | — | — | — | — | — | — |
| Both → law | No cases | — | — | — | — | — | — | — | — | — | — | — |
| Resolution → law | No cases | — | — | — | — | — | — | — | — | — | — | — |
| [Introduction → first passage](intro.tsv) | Current | 0/5349 | 4571 | 192.71 | 0.00310057 | 0.037879 | 99.96% | 0 | 2 | 5347 | 0 | 0/20 |
| [Introduction → first passage](intro.tsv) | Hierarchy | 0/5349 | 4571 | 183.75 | 0.00303233 | 0.036136 | 99.96% | 0 | 2 | 5347 | 0 | 0/20 |
| [Introduction → first passage](intro.tsv) | Type only | 0/5349 | 4571 | 187.71 | 0.00311815 | 0.036942 | 99.96% | 0 | 2 | 5347 | 0 | 0/20 |
| [Introduction → first passage](intro.tsv) | Detailed | 0/5349 | 4571 | 179.36 | 0.00302920 | 0.035334 | 99.98% | 0 | 1 | 5348 | 0 | 0/20 |
| [Committee → first passage](committee.tsv) | Current | 0/226 | 220 | 73.91 | 0.15092303 | 0.457047 | 81.42% | 0 | 42 | 184 | 0 | 0/20 |
| [Committee → first passage](committee.tsv) | Hierarchy | 0/226 | 220 | 73.38 | 0.15202520 | 0.458048 | 78.32% | 0 | 49 | 177 | 0 | 0/20 |
| [Committee → first passage](committee.tsv) | Type only | 0/226 | 220 | 73.19 | 0.15042032 | 0.454913 | 79.65% | 0 | 46 | 180 | 0 | 0/20 |
| [Committee → first passage](committee.tsv) | Detailed | 0/226 | 220 | 72.95 | 0.14904950 | 0.451273 | 79.65% | 0 | 46 | 180 | 0 | 0/20 |
| [Day 30 → first passage](day30.tsv) | Current | 0/4912 | 4202 | 108.34 | 0.00329323 | 0.024588 | 99.69% | 0 | 15 | 4897 | 0 | 0/20 |
| [Day 30 → first passage](day30.tsv) | Hierarchy | 0/4912 | 4202 | 102.86 | 0.00346187 | 0.023548 | 99.65% | 0 | 17 | 4895 | 0 | 0/20 |
| [Day 30 → first passage](day30.tsv) | Type only | 0/4912 | 4202 | 103.68 | 0.00343265 | 0.023716 | 99.71% | 0 | 14 | 4898 | 0 | 0/20 |
| [Day 30 → first passage](day30.tsv) | Detailed | 0/4912 | 4202 | 103.39 | 0.00358280 | 0.023755 | 99.67% | 0 | 16 | 4896 | 0 | 0/20 |


| Target | Hierarchy skill | Detailed skill | Hierarchy − current | Type − current | Hierarchy − type | Detailed − current | Detailed − hierarchy | Hierarchy practical | Detailed practical | Support |
|---|---|---|---|---|---|---|---|---|---|---|
| Introduction → activity | +1.99% | +2.89% | -0.00134269 to -0.00006029 | -0.00108923 to -0.00019544 | -0.00050314 to +0.00037582 | -0.00175452 to -0.00030288 | -0.00066216 to +0.00002748 | -0.00062071 to +0.00065849 | -0.00103441 to +0.00041588 | Both ≥10 |
| Committee → floor or passage | -1.00% | +1.09% | -0.00839605 to +0.01160099 | -0.00799325 to +0.00729719 | -0.00355764 to +0.00731882 | -0.01180201 to +0.00853896 | -0.00566935 to -0.00071474 | -0.00527611 to +0.01462358 | -0.00858779 to +0.01152484 | Single class |
| Introduction → first passage | +2.20% | +2.30% | -0.00022791 to +0.00008950 | -0.00010233 to +0.00013346 | -0.00020293 to +0.00002395 | -0.00025665 to +0.00011530 | -0.00010932 to +0.00010789 | -0.00016216 to +0.00015010 | -0.00019152 to +0.00017584 | Single class |
| Committee → first passage | -0.73% | +1.24% | -0.00873090 to +0.01096093 | -0.00800902 to +0.00703300 | -0.00393049 to +0.00705751 | -0.01195277 to +0.00831650 | -0.00541712 to -0.00047115 | -0.00567694 to +0.01404170 | -0.00885657 to +0.01123221 | Single class |
| Day 30 → first passage | -5.12% | -8.79% | -0.00010699 to +0.00042259 | -0.00010132 to +0.00035615 | -0.00009896 to +0.00015407 | -0.00003079 to +0.00061403 | -0.00003199 to +0.00028143 | -0.00003621 to +0.00048837 | +0.00003742 to +0.00068075 | Single class |
