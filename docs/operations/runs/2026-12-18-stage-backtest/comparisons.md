# Stage proxy v1 · Numerical appendix

Read the [execution receipt](../2026-12-18-stage-backtest.md) for eligibility, caveats and reproducibility. Click a target for every case and error. The arrow runs from the smoothed reference to the full model. The [machine-readable results](summary.json) include all 14 methods, reliability bins, cutoff ties and ranked IDs.

## Primary comparisons

Brier and log loss give each Congress half the weight. Gain is relative Brier reduction. The difference interval uses full minus reference. The practical upper bound uses full minus 98% of reference. Negative values favor the model. A sparse flag means fewer than ten observations of one outcome in a period.

| Target | Train events / N | Test families | Brier | Gain | 95% difference interval | Practical upper | Log loss | Screen | Sparse |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [intro_next](intro_next.tsv) | 1,252 / 10,013 | 15,161 | 0.087707 → 0.076303 | +13.00% | -0.0128887 to -0.0098974 | -0.0081697 | 0.321663 → 0.267830 | Met | No |
| [committee_next](committee_next.tsv) | 637 / 1,975 | 2,559 | 0.162808 → 0.146043 | +10.30% | -0.0218110 to -0.0118199 | -0.0085553 | 0.496600 → 0.449909 | Met | No |
| [floor](floor.tsv) | 72 / 77 | 339 | 0.058784 → 0.064628 | -9.94% | -0.0027333 to +0.0146725 | +0.0160648 | 0.231059 → 0.315564 | Missed | Yes |
| [first](first.tsv) | 231 / 1,221 | 1,173 | 0.109033 → 0.119590 | -9.68% | +0.0034223 to +0.0175943 | +0.0197296 | 0.377194 → 0.388780 | Missed | No |
| [second](second.tsv) | 332 / 348 | 239 | 0.059341 → 0.065981 | -11.19% | -0.0048496 to +0.0164977 | +0.0177352 | 0.253616 → 0.390375 | Missed | Yes |
| [resolve](resolve.tsv) | 59 / 62 | 35 | 0.126774 → 0.131819 | -3.98% | -0.0039793 to +0.0174784 | +0.0217018 | 0.572448 → 0.803756 | Missed | Yes |
| [intro](intro.tsv) | 432 / 10,032 | 15,173 | 0.019740 → 0.018906 | +4.23% | -0.0012379 to -0.0004467 | -0.0000604 | 0.103107 → 0.087708 | Met | No |
| [committee](committee.tsv) | 635 / 1,975 | 2,559 | 0.161716 → 0.144409 | +10.70% | -0.0224132 to -0.0123999 | -0.0091707 | 0.493938 → 0.444559 | Met | No |
| [day30](day30.tsv) | 354 / 9,576 | 14,391 | 0.017041 → 0.015416 | +9.54% | -0.0023864 to -0.0008628 | -0.0005394 | 0.088904 → 0.066439 | Met | No |

## Results by Congress

Expected events sum the probabilities. Top hits use the same number of slots for both methods. Cutoff ties give the number sharing the final selected score, including those outside the list. Canonical bill ID resolves ties, so large reference ties limit ranking comparisons.

| Target | Congress | Events / N | Expected | Brier | Log loss | Accuracy | Top hits | Slots | Cutoff ties |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| intro_next | 117 | 1,016 / 11,062 | 1392.4 → 1256.6 | 0.085322 → 0.072878 | 0.316085 → 0.257228 | 90.82% → 91.07% | 1 → 17 | 20 | 2545 → 1 |
| intro_next | 118 | 1,199 / 12,131 | 1520.4 → 1094.3 | 0.090092 → 0.079729 | 0.327240 → 0.278432 | 90.12% → 90.31% | 1 → 18 | 20 | 2616 → 2 |
| committee_next | 117 | 275 / 1,464 | 439.0 → 399.0 | 0.161459 → 0.149490 | 0.491765 → 0.457066 | 81.22% → 75.75% | 4 → 8 | 20 | 381 → 1 |
| committee_next | 118 | 223 / 1,661 | 548.1 → 446.4 | 0.164157 → 0.142596 | 0.501434 → 0.442752 | 86.57% → 79.77% | 4 → 7 | 20 | 557 → 1 |
| floor | 117 | 228 / 234 | 221.5 → 231.6 | 0.019575 → 0.024091 | 0.087283 → 0.106370 | 97.44% → 97.44% | 20 → 20 | 20 | 129 → 1 |
| floor | 118 | 103 / 118 | 109.2 → 114.5 | 0.097992 → 0.105166 | 0.374834 → 0.524757 | 87.29% → 88.14% | 20 → 20 | 20 | 48 → 1 |
| first | 117 | 96 / 686 | 133.1 → 152.4 | 0.118261 → 0.133675 | 0.397728 → 0.424836 | 86.01% → 80.90% | 4 → 5 | 20 | 83 → 1 |
| first | 118 | 56 / 562 | 111.8 → 103.5 | 0.099804 → 0.105504 | 0.356659 → 0.352724 | 90.04% → 85.94% | 2 → 5 | 20 | 62 → 1 |
| second | 117 | 164 / 169 | 161.0 → 163.4 | 0.029367 → 0.033521 | 0.138688 → 0.190053 | 97.04% → 97.04% | 20 → 20 | 20 | 24 → 1 |
| second | 118 | 69 / 76 | 72.2 → 71.8 | 0.089314 → 0.098441 | 0.368544 → 0.590697 | 90.79% → 89.47% | 16 → 17 | 20 | 12 → 1 |
| resolve | 117 | 22 / 24 | 23.0 → 23.9 | 0.070438 → 0.082974 | 0.228070 → 0.501822 | 91.67% → 91.67% | 19 → 18 | 20 | 9 → 1 |
| resolve | 118 | 9 / 11 | 10.4 → 11.0 | 0.183109 → 0.180663 | 0.916826 → 1.105689 | 81.82% → 81.82% | 9 → 9 | 11 | 5 → 1 |
| intro | 117 | 272 / 11,097 | 466.1 → 356.0 | 0.024256 → 0.022966 | 0.118533 → 0.102465 | 97.55% → 97.54% | 2 → 7 | 20 | 4997 → 1 |
| intro | 118 | 177 / 12,178 | 513.7 → 368.2 | 0.015225 → 0.014846 | 0.087681 → 0.072951 | 98.55% → 98.53% | 1 → 5 | 20 | 5477 → 1 |
| committee | 117 | 269 / 1,464 | 437.7 → 398.0 | 0.160216 → 0.147102 | 0.488819 → 0.449875 | 81.63% → 76.09% | 3 → 9 | 20 | 381 → 1 |
| committee | 118 | 220 / 1,661 | 546.7 → 444.4 | 0.163215 → 0.141716 | 0.499057 → 0.439243 | 86.75% → 79.83% | 4 → 7 | 20 | 557 → 1 |
| day30 | 117 | 239 / 10,424 | 356.3 → 274.9 | 0.022465 → 0.019313 | 0.108414 → 0.081066 | 97.64% → 97.66% | 7 → 12 | 20 | 13 → 1 |
| day30 | 118 | 121 / 11,357 | 403.5 → 290.6 | 0.011616 → 0.011519 | 0.069395 → 0.051812 | 98.76% → 98.53% | 3 → 7 | 20 | 34 → 1 |

## Pooled classification and error by outcome

Pool individual observations across periods for this table. A probability of at least 50% predicts an event. Recall equals TP / (TP + FN). Class losses average squared errors separately for events and non-events. A high overall accuracy can coexist with many missed events.

| Target | Method | Events / N | Expected | Accuracy | TP | FP | TN | FN | Recall | Event Brier | Non-event Brier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| intro_next | baseline | 2,215 / 23,193 | 2912.8 | 90.45% | 0 | 0 | 20978 | 2215 | 0.00% | 0.767406 | 0.016061 |
| intro_next | model | 2,215 / 23,193 | 2350.9 | 90.67% | 295 | 243 | 20735 | 1920 | 13.32% | 0.628569 | 0.018166 |
| committee_next | baseline | 498 / 3,125 | 987.2 | 84.06% | 0 | 0 | 2627 | 498 | 0.00% | 0.402821 | 0.117410 |
| committee_next | model | 498 / 3,125 | 845.5 | 77.89% | 186 | 379 | 2248 | 312 | 37.35% | 0.380266 | 0.101383 |
| floor | baseline | 331 / 352 | 330.7 | 94.03% | 331 | 21 | 0 | 0 | 100.00% | 0.005522 | 0.681704 |
| floor | model | 331 / 352 | 346.1 | 94.32% | 330 | 19 | 2 | 1 | 99.70% | 0.001908 | 0.829303 |
| first | baseline | 152 / 1,248 | 244.9 | 87.82% | 0 | 0 | 1096 | 152 | 0.00% | 0.606113 | 0.041139 |
| first | model | 152 / 1,248 | 255.9 | 83.17% | 27 | 85 | 1011 | 125 | 17.76% | 0.522428 | 0.065315 |
| second | baseline | 233 / 245 | 233.3 | 95.10% | 233 | 12 | 0 | 0 | 100.00% | 0.002894 | 0.923052 |
| second | model | 233 / 245 | 235.2 | 94.69% | 232 | 12 | 0 | 1 | 99.57% | 0.009127 | 0.918330 |
| resolve | baseline | 31 / 35 | 33.4 | 88.57% | 31 | 4 | 0 | 0 | 100.00% | 0.003956 | 0.895520 |
| resolve | model | 31 / 35 | 34.9 | 88.57% | 31 | 4 | 0 | 0 | 100.00% | 0.000067 | 0.994151 |
| intro | baseline | 449 / 23,275 | 979.8 | 98.07% | 0 | 0 | 22826 | 449 | 0.00% | 0.906423 | 0.002085 |
| intro | model | 449 / 23,275 | 724.2 | 98.06% | 7 | 10 | 22816 | 442 | 1.56% | 0.827554 | 0.002807 |
| committee | baseline | 489 / 3,125 | 984.3 | 84.35% | 0 | 0 | 2636 | 489 | 0.00% | 0.403250 | 0.117021 |
| committee | model | 489 / 3,125 | 842.4 | 78.08% | 186 | 382 | 2254 | 303 | 38.04% | 0.377653 | 0.100939 |
| day30 | baseline | 360 / 21,781 | 759.8 | 98.22% | 10 | 37 | 21384 | 350 | 2.78% | 0.889833 | 0.002136 |
| day30 | model | 360 / 21,781 | 565.5 | 98.11% | 47 | 98 | 21323 | 313 | 13.06% | 0.676081 | 0.004143 |

## All model comparisons

Equal-period Brier loss. Rate is a single smoothed frequency per target. Core fits chamber, time band and the day-30 reporting indicator. Policy adds current annotations and may have hindsight bias. The final column is full minus policy. A positive difference favors adding policy.

| Target | Rate | Reference | Core | Full | Policy | Difference | 95% interval |
| --- | --- | --- | --- | --- | --- | --- | --- |
| intro_next | 0.0871380 | 0.0877070 | 0.0874243 | 0.0763035 | 0.0762169 | +0.0000866 | -0.0002513 to +0.0004164 |
| committee_next | 0.1612469 | 0.1628082 | 0.1621516 | 0.1460430 | 0.1513671 | -0.0053242 | -0.0077317 to -0.0028934 |
| floor | 0.0705461 | 0.0587836 | 0.0490949 | 0.0646282 | 0.0655926 | -0.0009644 | -0.0085483 to +0.0072764 |
| first | 0.1103292 | 0.1090327 | 0.1089599 | 0.1195896 | 0.1237707 | -0.0041812 | -0.0076290 to -0.0007429 |
| second | 0.0572940 | 0.0593406 | 0.0588972 | 0.0659808 | 0.0649103 | +0.0010705 | -0.0093066 to +0.0108344 |
| resolve | 0.1199100 | 0.1267738 | 0.1265213 | 0.1318187 | 0.1321035 | -0.0002847 | -0.0009745 to +0.0000998 |
| intro | 0.0197000 | 0.0197405 | 0.0196988 | 0.0189062 | 0.0188487 | +0.0000575 | -0.0000599 to +0.0001774 |
| committee | 0.1598680 | 0.1617158 | 0.1610409 | 0.1444093 | 0.1494808 | -0.0050715 | -0.0074970 to -0.0026343 |
| day30 | 0.0169201 | 0.0170406 | 0.0168108 | 0.0154156 | 0.0154028 | +0.0000128 | -0.0001191 to +0.0001454 |

## Each group removed in turn

Omitted-model loss minus full-model loss, conditional on the other groups. Positive values favor inclusion. The direction column highlights the same sign in both periods with a pointwise interval excluding zero. These 81 comparisons overlap. No multiplicity adjustment was made.

| Target | Removed | Brier without | 117th Δ | 118th Δ | Mean Δ | 95% interval | Direction |
| --- | --- | --- | --- | --- | --- | --- | --- |
| intro_next | Calendar and pace | 0.0763098 | +0.0000676 | -0.0000549 | +0.0000064 | -0.0001173 to +0.0001266 | Unclear |
| intro_next | Sponsor party | 0.0743404 | -0.0025111 | -0.0014152 | -0.0019631 | -0.0022542 to -0.0016819 | Hurt |
| intro_next | Party control and alignment | 0.0745207 | -0.0022458 | -0.0013197 | -0.0017828 | -0.0023869 to -0.0011731 | Hurt |
| intro_next | Committee chair | 0.0787621 | +0.0030813 | +0.0018360 | +0.0024586 | +0.0017888 to +0.0031400 | Helped |
| intro_next | Initial committees | 0.0811588 | +0.0054779 | +0.0042328 | +0.0048553 | +0.0040533 to +0.0056814 | Helped |
| intro_next | Prior sponsor record | 0.0765893 | +0.0006171 | -0.0000454 | +0.0002859 | +0.0000555 to +0.0005140 | Unclear |
| intro_next | Prior party agreement | 0.0757783 | -0.0005579 | -0.0004923 | -0.0005251 | -0.0006116 to -0.0004376 | Hurt |
| intro_next | Cosponsor support | 0.0773908 | +0.0019709 | +0.0002038 | +0.0010874 | +0.0005155 to +0.0016535 | Helped |
| intro_next | Procedural activity | 0.0763633 | +0.0000747 | +0.0000450 | +0.0000598 | +0.0000043 to +0.0001149 | Helped |
| committee_next | Calendar and pace | 0.1442247 | -0.0015997 | -0.0020368 | -0.0018183 | -0.0031667 to -0.0004812 | Hurt |
| committee_next | Sponsor party | 0.1459408 | -0.0029567 | +0.0027524 | -0.0001021 | -0.0011014 to +0.0009001 | Unclear |
| committee_next | Party control and alignment | 0.1501181 | -0.0017921 | +0.0099423 | +0.0040751 | +0.0020304 to +0.0061344 | Unclear |
| committee_next | Committee chair | 0.1453348 | -0.0010175 | -0.0003988 | -0.0007082 | -0.0011259 to -0.0003093 | Hurt |
| committee_next | Initial committees | 0.1448110 | -0.0004481 | -0.0020159 | -0.0012320 | -0.0042845 to +0.0018246 | Unclear |
| committee_next | Prior sponsor record | 0.1482549 | +0.0027929 | +0.0016309 | +0.0022119 | +0.0011916 to +0.0031796 | Helped |
| committee_next | Prior party agreement | 0.1459754 | -0.0022019 | +0.0020668 | -0.0000676 | -0.0014756 to +0.0013166 | Unclear |
| committee_next | Cosponsor support | 0.1497369 | +0.0025800 | +0.0048079 | +0.0036940 | +0.0019784 to +0.0053962 | Helped |
| committee_next | Procedural activity | 0.1467407 | -0.0008234 | +0.0022189 | +0.0006978 | -0.0013728 to +0.0028850 | Unclear |
| floor | Calendar and pace | 0.0730879 | -0.0013147 | +0.0182342 | +0.0084597 | +0.0000077 to +0.0192886 | Unclear |
| floor | Sponsor party | 0.0624219 | -0.0011787 | -0.0032339 | -0.0022063 | -0.0040032 to -0.0007166 | Hurt |
| floor | Party control and alignment | 0.0602473 | -0.0019587 | -0.0068032 | -0.0043810 | -0.0083285 to -0.0012055 | Hurt |
| floor | Committee chair | 0.0656456 | +0.0002454 | +0.0017894 | +0.0010174 | -0.0000681 to +0.0026062 | Unclear |
| floor | Initial committees | 0.0572906 | -0.0002719 | -0.0144034 | -0.0073376 | -0.0169951 to +0.0003498 | Unclear |
| floor | Prior sponsor record | 0.0637367 | -0.0001948 | -0.0015881 | -0.0008915 | -0.0023474 to +0.0005342 | Unclear |
| floor | Prior party agreement | 0.0629920 | +0.0012306 | -0.0045030 | -0.0016362 | -0.0054892 to +0.0017197 | Unclear |
| floor | Cosponsor support | 0.0653981 | +0.0003093 | +0.0012304 | +0.0007699 | -0.0000189 to +0.0016639 | Unclear |
| floor | Procedural activity | 0.0677790 | +0.0046403 | +0.0016613 | +0.0031508 | +0.0006802 to +0.0059810 | Helped |
| first | Calendar and pace | 0.1216142 | -0.0013138 | +0.0053630 | +0.0020246 | -0.0009704 to +0.0049848 | Unclear |
| first | Sponsor party | 0.1195318 | -0.0003316 | +0.0002161 | -0.0000577 | -0.0002567 to +0.0001394 | Unclear |
| first | Party control and alignment | 0.1195754 | -0.0017728 | +0.0017444 | -0.0000142 | -0.0009102 to +0.0008819 | Unclear |
| first | Committee chair | 0.1197813 | +0.0003451 | +0.0000385 | +0.0001918 | -0.0006850 to +0.0011090 | Unclear |
| first | Initial committees | 0.1107923 | -0.0099140 | -0.0076805 | -0.0087972 | -0.0133403 to -0.0043019 | Hurt |
| first | Prior sponsor record | 0.1187354 | -0.0008727 | -0.0008357 | -0.0008542 | -0.0017355 to +0.0000322 | Unclear |
| first | Prior party agreement | 0.1202238 | -0.0001137 | +0.0013821 | +0.0006342 | +0.0000981 to +0.0011904 | Unclear |
| first | Cosponsor support | 0.1258256 | +0.0073169 | +0.0051551 | +0.0062360 | +0.0033977 to +0.0091768 | Helped |
| first | Procedural activity | 0.1199694 | +0.0001533 | +0.0006064 | +0.0003798 | -0.0024671 to +0.0034072 | Unclear |
| second | Calendar and pace | 0.0721839 | +0.0063931 | +0.0060132 | +0.0062031 | +0.0006206 to +0.0128209 | Helped |
| second | Sponsor party | 0.0651715 | -0.0008495 | -0.0007690 | -0.0008093 | -0.0017067 to +0.0000423 | Unclear |
| second | Party control and alignment | 0.0657306 | +0.0008712 | -0.0013715 | -0.0002502 | -0.0036364 to +0.0036672 | Unclear |
| second | Committee chair | 0.0651151 | +0.0000310 | -0.0017624 | -0.0008657 | -0.0023422 to +0.0002043 | Unclear |
| second | Initial committees | 0.0673262 | +0.0031584 | -0.0004675 | +0.0013455 | -0.0073856 to +0.0094373 | Unclear |
| second | Prior sponsor record | 0.0662130 | -0.0000051 | +0.0004697 | +0.0002323 | -0.0013919 to +0.0021286 | Unclear |
| second | Prior party agreement | 0.0668445 | -0.0007315 | +0.0024590 | +0.0008638 | -0.0078498 to +0.0101178 | Unclear |
| second | Cosponsor support | 0.0703976 | +0.0004967 | +0.0083370 | +0.0044169 | +0.0007256 to +0.0092332 | Helped |
| second | Procedural activity | 0.0664137 | +0.0007095 | +0.0001564 | +0.0004329 | -0.0042631 to +0.0060290 | Unclear |
| resolve | Calendar and pace | 0.1316252 | -0.0011155 | +0.0007284 | -0.0001935 | -0.0019755 to +0.0011700 | Unclear |
| resolve | Sponsor party | 0.1315060 | +0.0001363 | -0.0007617 | -0.0003127 | -0.0014511 to +0.0003162 | Unclear |
| resolve | Party control and alignment | 0.1306379 | -0.0012813 | -0.0010803 | -0.0011808 | -0.0031289 to +0.0001203 | Unclear |
| resolve | Committee chair | 0.1319488 | +0.0000377 | +0.0002225 | +0.0001301 | -0.0000170 to +0.0003987 | Unclear |
| resolve | Initial committees | 0.1370502 | +0.0126791 | -0.0022162 | +0.0052315 | -0.0034719 to +0.0167299 | Unclear |
| resolve | Prior sponsor record | 0.1320141 | -0.0000794 | +0.0004703 | +0.0001954 | -0.0001437 to +0.0008189 | Unclear |
| resolve | Prior party agreement | 0.1318600 | -0.0000011 | +0.0000836 | +0.0000413 | -0.0000307 to +0.0001712 | Unclear |
| resolve | Cosponsor support | 0.1310475 | -0.0000356 | -0.0015068 | -0.0007712 | -0.0024334 to +0.0000727 | Unclear |
| resolve | Procedural activity | 0.1320777 | +0.0001590 | +0.0003591 | +0.0002590 | -0.0003795 to +0.0011624 | Unclear |
| intro | Calendar and pace | 0.0189452 | -0.0000100 | +0.0000880 | +0.0000390 | -0.0000510 to +0.0001302 | Unclear |
| intro | Sponsor party | 0.0188841 | -0.0000680 | +0.0000239 | -0.0000221 | -0.0000381 to -0.0000067 | Unclear |
| intro | Party control and alignment | 0.0189693 | -0.0001007 | +0.0002268 | +0.0000631 | -0.0000690 to +0.0001897 | Unclear |
| intro | Committee chair | 0.0188620 | +0.0000607 | -0.0001491 | -0.0000442 | -0.0002887 to +0.0001988 | Unclear |
| intro | Initial committees | 0.0187051 | +0.0000719 | -0.0004741 | -0.0002011 | -0.0004373 to +0.0000342 | Unclear |
| intro | Prior sponsor record | 0.0192503 | +0.0003232 | +0.0003650 | +0.0003441 | +0.0002555 to +0.0004362 | Helped |
| intro | Prior party agreement | 0.0188890 | -0.0000722 | +0.0000378 | -0.0000172 | -0.0000458 to +0.0000114 | Unclear |
| intro | Cosponsor support | 0.0188698 | +0.0002908 | -0.0003637 | -0.0000364 | -0.0002142 to +0.0001425 | Unclear |
| intro | Procedural activity | 0.0189566 | +0.0000642 | +0.0000366 | +0.0000504 | +0.0000227 to +0.0000818 | Helped |
| committee | Calendar and pace | 0.1426684 | -0.0015216 | -0.0019601 | -0.0017409 | -0.0031177 to -0.0003723 | Hurt |
| committee | Sponsor party | 0.1442589 | -0.0031967 | +0.0028960 | -0.0001504 | -0.0012145 to +0.0008979 | Unclear |
| committee | Party control and alignment | 0.1482742 | -0.0015381 | +0.0092680 | +0.0038649 | +0.0018626 to +0.0058554 | Unclear |
| committee | Committee chair | 0.1437226 | -0.0010057 | -0.0003678 | -0.0006867 | -0.0011221 to -0.0002723 | Hurt |
| committee | Initial committees | 0.1433876 | -0.0003053 | -0.0017381 | -0.0010217 | -0.0040663 to +0.0020287 | Unclear |
| committee | Prior sponsor record | 0.1469137 | +0.0032526 | +0.0017561 | +0.0025044 | +0.0015344 to +0.0034408 | Helped |
| committee | Prior party agreement | 0.1444308 | -0.0020142 | +0.0020571 | +0.0000215 | -0.0013895 to +0.0014322 | Unclear |
| committee | Cosponsor support | 0.1482373 | +0.0027220 | +0.0049340 | +0.0038280 | +0.0021540 to +0.0055147 | Helped |
| committee | Procedural activity | 0.1447526 | -0.0009708 | +0.0016575 | +0.0003433 | -0.0017841 to +0.0026016 | Unclear |
| day30 | Calendar and pace | 0.0154465 | +0.0000936 | -0.0000317 | +0.0000309 | -0.0000786 to +0.0001358 | Unclear |
| day30 | Sponsor party | 0.0154133 | +0.0000041 | -0.0000088 | -0.0000023 | -0.0000057 to +0.0000010 | Unclear |
| day30 | Party control and alignment | 0.0157798 | +0.0000553 | +0.0006731 | +0.0003642 | +0.0002282 to +0.0005011 | Helped |
| day30 | Committee chair | 0.0154175 | -0.0000308 | +0.0000346 | +0.0000019 | -0.0000279 to +0.0000317 | Unclear |
| day30 | Initial committees | 0.0152891 | +0.0000890 | -0.0003421 | -0.0001265 | -0.0004237 to +0.0001667 | Unclear |
| day30 | Prior sponsor record | 0.0155513 | +0.0001342 | +0.0001373 | +0.0001357 | +0.0000788 to +0.0001926 | Helped |
| day30 | Prior party agreement | 0.0154465 | +0.0000021 | +0.0000598 | +0.0000310 | -0.0000089 to +0.0000711 | Unclear |
| day30 | Cosponsor support | 0.0155900 | +0.0003568 | -0.0000080 | +0.0001744 | -0.0001167 to +0.0004578 | Unclear |
| day30 | Procedural activity | 0.0161609 | +0.0013718 | +0.0001189 | +0.0007453 | +0.0002315 to +0.0012565 | Helped |

## Largest errors at a 50% decision threshold

Post-score inspection of the highest squared error per target and direction, breaking ties by ID. 17 observations on 14 bills. Resolution had no miss. Dates come from the pinned action projection. A later date can fall outside the scoring window. A blank record cannot establish legislative defeat. The bill links point to current Congress.gov actions. This diagnostic uses the original evidence and has no human adjudication.

| Target | Bill | Error | Start | Through | Recorded target | Reference | Full |
| --- | --- | --- | --- | --- | --- | --- | --- |
| intro_next | [s4608-117](https://www.congress.gov/bill/117th-congress/senate-bill/4608/all-actions) | miss | 2022-07-26 | 2022-10-24 | 2022-07-28 | 8.58165% | 0.35813% |
| intro_next | [s1720-117](https://www.congress.gov/bill/117th-congress/senate-bill/1720/all-actions) | false alarm | 2021-05-19 | 2021-08-17 | None recorded | 14.30226% | 94.14385% |
| committee_next | [hr51-117](https://www.congress.gov/bill/117th-congress/house-bill/51/all-actions) | miss | 2021-03-22 | 2021-06-20 | 2021-04-22 | 42.28609% | 0.11711% |
| committee_next | [hr2577-118](https://www.congress.gov/bill/118th-congress/house-bill/2577/all-actions) | false alarm | 2023-10-02 | 2023-12-31 | None recorded | 42.28609% | 96.61963% |
| floor | [hr2-118](https://www.congress.gov/bill/118th-congress/house-bill/2/all-actions) | miss | 2023-05-10 | 2023-08-08 | 2023-05-11 | 99.55530% | 47.75309% |
| floor | [hr2842-117](https://www.congress.gov/bill/117th-congress/house-bill/2842/all-actions) | false alarm | 2022-02-01 | 2022-05-02 | None recorded | 89.60532% | 99.94528% |
| first | [hr3746-118](https://www.congress.gov/bill/118th-congress/house-bill/3746/all-actions) | miss | 2023-05-31 | 2023-08-29 | 2023-06-01 | 13.66685% | 1.02384% |
| first | [s3553-118](https://www.congress.gov/bill/118th-congress/senate-bill/3553/all-actions) | false alarm | 2023-12-14 | 2024-03-13 | None recorded | 30.84256% | 90.93065% |
| second | [s133-118](https://www.congress.gov/bill/118th-congress/senate-bill/133/all-actions) | miss | 2024-09-23 | 2024-12-22 | 2024-10-01 | 96.28151% | 36.01738% |
| second | [hr1734-118](https://www.congress.gov/bill/118th-congress/house-bill/1734/all-actions) | false alarm | 2023-06-22 | 2023-09-20 | 2023-12-19 | 97.15577% | 99.97789% |
| resolve | [s2073-118](https://www.congress.gov/bill/118th-congress/senate-bill/2073/all-actions) | false alarm | 2024-07-30 | 2024-10-28 | None recorded | 99.41259% | 99.90373% |
| intro | [s5125-118](https://www.congress.gov/bill/118th-congress/senate-bill/5125/all-actions) | miss | 2024-09-19 | 2024-12-18 | 2024-12-18 | 1.35510% | 0.24196% |
| intro | [hr8949-117](https://www.congress.gov/bill/117th-congress/house-bill/8949/all-actions) | false alarm | 2022-09-22 | 2022-12-21 | None recorded | 5.45461% | 69.11650% |
| committee | [hr51-117](https://www.congress.gov/bill/117th-congress/house-bill/51/all-actions) | miss | 2021-03-22 | 2021-06-20 | 2021-04-22 | 42.15226% | 0.12370% |
| committee | [hr2577-118](https://www.congress.gov/bill/118th-congress/house-bill/2577/all-actions) | false alarm | 2023-10-02 | 2023-12-31 | None recorded | 42.15226% | 96.73324% |
| day30 | [hr51-117](https://www.congress.gov/bill/117th-congress/house-bill/51/all-actions) | miss | 2021-02-03 | 2021-05-04 | 2021-04-22 | 4.05699% | 0.07207% |
| day30 | [hr5424-118](https://www.congress.gov/bill/118th-congress/house-bill/5424/all-actions) | false alarm | 2023-10-13 | 2024-01-11 | None recorded | 56.63928% | 80.00868% |

All rates use the original locked probabilities. No threshold optimization was performed.
