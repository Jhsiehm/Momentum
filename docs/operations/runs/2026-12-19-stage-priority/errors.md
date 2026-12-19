# Largest full-model classification errors by target

**60 of 60 sampled errors matched the frozen event dates.** The sample contains 29 misses and 31 false alarms on 49 distinct bills. Of 80 requested slots, 4 had no evaluation cases and 16 had cases but no errors of the requested kind. No replacements were made.

Of the sampled false alarms, 6 had a qualifying event recorded after the horizon. This separates a timing error from an absence of recorded action through the snapshot. A missing event does not demonstrate permanent failure. The sample cannot determine why a bill advanced or stalled.

## Rule and interpretation

The [registered rule](../../../research/STAGE_PRIORITY_20261219.md#evaluation-and-error-review) selects one miss and one false alarm for each of 40 cohort and target combinations. A full-model probability of at least 50% predicts an event. A miss is an event predicted below 50%. A false alarm is a forecast at or above 50% without a recorded event in the window. The highest squared error in each group is selected using the unrounded forecast, with equal maxima broken by ascending canonical bill ID. The [case table](errors.tsv) preserves full probabilities, the number of tied maxima, denominators, both comparator probabilities, source dates, reconstructed labels and all missing slots.

The 90-day cohorts are fresh and returning 119th Congress families from July 3 through September 11, 2026, the earlier 119th evaluation through July 2 and the pooled historical 117th–118th evaluation. Returning families appeared in the earlier 119th evaluation. The 14-day cohorts are the late 119th and the autumn 117th–118th comparisons. The shorter targets remain separate throughout.

An introduction-to-activity event is the earliest substantive committee work, floor consideration or first passage. A committee-to-activity event is the earliest floor consideration or first passage. Floor, introduction, committee and day 30 otherwise target origin passage. First passage targets the other chamber. Second passage and resolution target enactment. A qualifying event must come after the checkpoint and by the horizon, including the final day except the excluded day-30 boundary cases. Dates shown after a horizon are descriptive only, including any recorded after the December 10 evaluation cutoff.

The review independently recalculates dates from the existing event projection. It does not independently classify raw legislative action text, establish archival completeness or validate the model. These extremes are deliberately unrepresentative. A bill can appear in several targets. The study is retrospective, and the review adds no fitted model, reclassification, parameter change or issued forecast.

## Sample coverage

| Cohort | Days | Targets | Cases | All misses | All false alarms | Selected | No cases | No such error | Date disagreements |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fresh | 90 | 9 | 2,101 | 88 | 18 | 10 | 4 | 4 | 0 |
| returning | 90 | 9 | 1,102 | 39 | 47 | 12 | 0 | 6 | 0 |
| prior119 | 90 | 9 | 20,615 | 935 | 502 | 15 | 0 | 3 | 0 |
| historical | 90 | 9 | 76,379 | 3,256 | 1,462 | 17 | 0 | 1 | 0 |
| late | 14 | 2 | 776 | 5 | 1 | 2 | 0 | 2 | 0 |
| autumn | 14 | 2 | 3,156 | 117 | 20 | 4 | 0 | 0 | 0 |

## Date traces and shortfalls

Counts show all errors of that kind over all cases for that target and cohort. A dash indicates an unavailable value. Bill links open the full Congress.gov actions page. The frozen projection governs the replay if a live page changes.

### fresh

| Target | Error | Count | Bill | Full probability | Loss | Checkpoint | Horizon | Recorded event and interpretation |
|---|---|---:|---|---:|---:|---|---|---|
| intro_next | miss | 62/738 | [hr10159-119](https://www.congress.gov/bill/119th-congress/house-bill/10159/all-actions) | 1.206% | 0.9760312 | 2026-08-27 | 2026-11-25 | Floor consideration and first passage on 2026-09-14. Event recorded on day 18 of 90. |
| intro_next | false alarm | 6/738 | [s4976-119](https://www.congress.gov/bill/119th-congress/senate-bill/4976/all-actions) | 76.617% | 0.5870155 | 2026-07-14 | 2026-10-12 | No qualifying event in the frozen record. |
| committee_next | miss | 6/41 | [s4974-119](https://www.congress.gov/bill/119th-congress/senate-bill/4974/all-actions) | 4.924% | 0.9039508 | 2026-07-22 | 2026-10-20 | Floor consideration and first passage on 2026-09-28. Event recorded on day 68 of 90. |
| committee_next | false alarm | 5/41 | [hr10158-119](https://www.congress.gov/bill/119th-congress/house-bill/10158/all-actions) | 82.545% | 0.6813704 | 2026-09-01 | 2026-11-30 | No qualifying event in the frozen record. |
| floor | miss | 0/1 | — | — | — | — | — | No errors of this kind. |
| floor | false alarm | 1/1 | [s5271-119](https://www.congress.gov/bill/119th-congress/senate-bill/5271/all-actions) | 69.277% | 0.4799250 | 2026-08-08 | 2026-11-06 | No qualifying event in the frozen record. |
| first | miss | 0/1 | — | — | — | — | — | No errors of this kind. |
| first | false alarm | 1/1 | [s5123-119](https://www.congress.gov/bill/119th-congress/senate-bill/5123/all-actions) | 51.496% | 0.2651846 | 2026-07-23 | 2026-10-21 | No qualifying event in the frozen record. |
| second | miss | — | — | — | — | — | — | No cases. |
| second | false alarm | — | — | — | — | — | — | No cases. |
| resolve | miss | — | — | — | — | — | — | No cases. |
| resolve | false alarm | — | — | — | — | — | — | No cases. |
| intro | miss | 9/738 | [s4974-119](https://www.congress.gov/bill/119th-congress/senate-bill/4974/all-actions) | 0.303% | 0.9939438 | 2026-07-14 | 2026-10-12 | Senate passage on 2026-09-28. Event recorded on day 76 of 90. |
| intro | false alarm | 0/738 | — | — | — | — | — | No errors of this kind. |
| committee | miss | 6/41 | [s4974-119](https://www.congress.gov/bill/119th-congress/senate-bill/4974/all-actions) | 4.662% | 0.9089334 | 2026-07-22 | 2026-10-20 | Senate passage on 2026-09-28. Event recorded on day 68 of 90. |
| committee | false alarm | 5/41 | [hr10158-119](https://www.congress.gov/bill/119th-congress/house-bill/10158/all-actions) | 82.471% | 0.6801438 | 2026-09-01 | 2026-11-30 | No qualifying event in the frozen record. |
| day30 | miss | 5/541 | [s5249-119](https://www.congress.gov/bill/119th-congress/senate-bill/5249/all-actions) | 2.108% | 0.9582841 | 2026-09-04 | 2026-12-03 | Senate passage on 2026-09-30. Event recorded on day 26 of 90. |
| day30 | false alarm | 0/541 | — | — | — | — | — | No errors of this kind. |

### returning

| Target | Error | Count | Bill | Full probability | Loss | Checkpoint | Horizon | Recorded event and interpretation |
|---|---|---:|---|---:|---:|---|---|---|
| intro_next | miss | 8/113 | [hr10204-119](https://www.congress.gov/bill/119th-congress/house-bill/10204/all-actions) | 2.199% | 0.9565112 | 2026-09-01 | 2026-11-30 | Floor consideration and first passage on 2026-09-14. Event recorded on day 13 of 90. |
| intro_next | false alarm | 1/113 | [s4993-119](https://www.congress.gov/bill/119th-congress/senate-bill/4993/all-actions) | 51.454% | 0.2647464 | 2026-07-15 | 2026-10-13 | No qualifying event in the frozen record. |
| committee_next | miss | 6/97 | [s2498-119](https://www.congress.gov/bill/119th-congress/senate-bill/2498/all-actions) | 0.354% | 0.9929270 | 2026-07-21 | 2026-10-19 | Floor consideration and first passage on 2026-09-30. Event recorded on day 71 of 90. |
| committee_next | false alarm | 19/97 | [hr9026-119](https://www.congress.gov/bill/119th-congress/house-bill/9026/all-actions) | 86.048% | 0.7404188 | 2026-07-22 | 2026-10-20 | Floor consideration and first passage on 2026-12-08. Event recorded 49 days after the horizon. |
| floor | miss | 0/5 | — | — | — | — | — | No errors of this kind. |
| floor | false alarm | 1/5 | [hr9237-119](https://www.congress.gov/bill/119th-congress/house-bill/9237/all-actions) | 89.872% | 0.8077046 | 2026-07-16 | 2026-10-14 | House passage on 2026-11-11. Event recorded 28 days after the horizon. |
| first | miss | 2/42 | [hr8205-119](https://www.congress.gov/bill/119th-congress/house-bill/8205/all-actions) | 7.742% | 0.8511479 | 2026-07-22 | 2026-10-20 | Second passage on 2026-09-28. Event recorded on day 68 of 90. |
| first | false alarm | 2/42 | [hr4647-119](https://www.congress.gov/bill/119th-congress/house-bill/4647/all-actions) | 77.824% | 0.6056557 | 2026-07-15 | 2026-10-13 | No qualifying event in the frozen record. |
| second | miss | 0/2 | — | — | — | — | — | No errors of this kind. |
| second | false alarm | 0/2 | — | — | — | — | — | No errors of this kind. |
| resolve | miss | 0/1 | — | — | — | — | — | No errors of this kind. |
| resolve | false alarm | 0/1 | — | — | — | — | — | No errors of this kind. |
| intro | miss | 4/113 | [hr10204-119](https://www.congress.gov/bill/119th-congress/house-bill/10204/all-actions) | 1.083% | 0.9784478 | 2026-09-01 | 2026-11-30 | House passage on 2026-09-14. Event recorded on day 13 of 90. |
| intro | false alarm | 0/113 | — | — | — | — | — | No errors of this kind. |
| committee | miss | 6/97 | [s2498-119](https://www.congress.gov/bill/119th-congress/senate-bill/2498/all-actions) | 0.363% | 0.9927561 | 2026-07-21 | 2026-10-19 | Senate passage on 2026-09-30. Event recorded on day 71 of 90. |
| committee | false alarm | 20/97 | [hr9026-119](https://www.congress.gov/bill/119th-congress/house-bill/9026/all-actions) | 86.622% | 0.7503455 | 2026-07-22 | 2026-10-20 | House passage on 2026-12-08. Event recorded 49 days after the horizon. |
| day30 | miss | 13/632 | [s5045-119](https://www.congress.gov/bill/119th-congress/senate-bill/5045/all-actions) | 0.993% | 0.9802310 | 2026-08-20 | 2026-11-18 | Senate passage on 2026-09-29. Event recorded on day 40 of 90. |
| day30 | false alarm | 4/632 | [hr9250-119](https://www.congress.gov/bill/119th-congress/house-bill/9250/all-actions) | 72.574% | 0.5266985 | 2026-07-10 | 2026-10-08 | No qualifying event in the frozen record. |

### prior119

| Target | Error | Count | Bill | Full probability | Loss | Checkpoint | Horizon | Recorded event and interpretation |
|---|---|---:|---|---:|---:|---|---|---|
| intro_next | miss | 580/6,382 | [s1593-119](https://www.congress.gov/bill/119th-congress/senate-bill/1593/all-actions) | 1.004% | 0.9800188 | 2025-05-05 | 2025-08-03 | Committee work on 2025-05-14. Event recorded on day 9 of 90. |
| intro_next | false alarm | 62/6,382 | [s2098-119](https://www.congress.gov/bill/119th-congress/senate-bill/2098/all-actions) | 73.212% | 0.5360058 | 2025-06-17 | 2025-09-15 | Committee work on 2026-02-04. Event recorded 142 days after the horizon. |
| committee_next | miss | 75/832 | [hr7831-119](https://www.congress.gov/bill/119th-congress/house-bill/7831/all-actions) | 1.652% | 0.9672369 | 2026-03-25 | 2026-06-23 | Floor consideration and first passage on 2026-06-02. Event recorded on day 69 of 90. |
| committee_next | false alarm | 188/832 | [hr3705-119](https://www.congress.gov/bill/119th-congress/house-bill/3705/all-actions) | 94.344% | 0.8900796 | 2025-06-11 | 2025-09-09 | No qualifying event in the frozen record. |
| floor | miss | 1/32 | [s2-119](https://www.congress.gov/bill/119th-congress/senate-bill/2/all-actions) | 39.847% | 0.3618414 | 2026-06-03 | 2026-09-01 | Senate passage on 2026-06-05. Event recorded on day 2 of 90. |
| floor | false alarm | 8/32 | [hr8872-119](https://www.congress.gov/bill/119th-congress/house-bill/8872/all-actions) | 99.105% | 0.9821871 | 2026-06-03 | 2026-09-01 | No qualifying event in the frozen record. |
| first | miss | 14/283 | [hr7148-119](https://www.congress.gov/bill/119th-congress/house-bill/7148/all-actions) | 2.101% | 0.9584242 | 2026-01-22 | 2026-04-22 | Second passage on 2026-01-30. Event recorded on day 8 of 90. |
| first | false alarm | 11/283 | [s3490-119](https://www.congress.gov/bill/119th-congress/senate-bill/3490/all-actions) | 93.496% | 0.8741437 | 2025-12-16 | 2026-03-16 | No qualifying event in the frozen record. |
| second | miss | 0/31 | — | — | — | — | — | No errors of this kind. |
| second | false alarm | 2/31 | [s1318-119](https://www.congress.gov/bill/119th-congress/senate-bill/1318/all-actions) | 99.997% | 0.9999456 | 2026-04-29 | 2026-07-28 | No qualifying event in the frozen record. |
| resolve | miss | 0/4 | — | — | — | — | — | No errors of this kind. |
| resolve | false alarm | 0/4 | — | — | — | — | — | No errors of this kind. |
| intro | miss | 110/6,392 | [s4123-119](https://www.congress.gov/bill/119th-congress/senate-bill/4123/all-actions) | 0.685% | 0.9863499 | 2026-03-17 | 2026-06-15 | Senate passage on 2026-03-19. Event recorded on day 2 of 90. |
| intro | false alarm | 3/6,392 | [hr4669-119](https://www.congress.gov/bill/119th-congress/house-bill/4669/all-actions) | 76.718% | 0.5885712 | 2025-07-23 | 2025-10-21 | No qualifying event in the frozen record. |
| committee | miss | 73/832 | [hr7831-119](https://www.congress.gov/bill/119th-congress/house-bill/7831/all-actions) | 1.723% | 0.9658376 | 2026-03-25 | 2026-06-23 | House passage on 2026-06-02. Event recorded on day 69 of 90. |
| committee | false alarm | 185/832 | [hr3705-119](https://www.congress.gov/bill/119th-congress/house-bill/3705/all-actions) | 94.099% | 0.8854579 | 2025-06-11 | 2025-09-09 | No qualifying event in the frozen record. |
| day30 | miss | 82/5,827 | [s4472-119](https://www.congress.gov/bill/119th-congress/senate-bill/4472/all-actions) | 0.516% | 0.9897126 | 2026-05-30 | 2026-08-28 | Senate passage on 2026-08-04. Event recorded on day 66 of 90. |
| day30 | false alarm | 43/5,827 | [hr8193-119](https://www.congress.gov/bill/119th-congress/house-bill/8193/all-actions) | 90.779% | 0.8240896 | 2026-05-02 | 2026-07-31 | House passage on 2026-09-16. Event recorded 47 days after the horizon. |

### historical

| Target | Error | Count | Bill | Full probability | Loss | Checkpoint | Horizon | Recorded event and interpretation |
|---|---|---:|---|---:|---:|---|---|---|
| intro_next | miss | 1,882/23,193 | [s4608-117](https://www.congress.gov/bill/117th-congress/senate-bill/4608/all-actions) | 0.086% | 0.9982781 | 2022-07-26 | 2022-10-24 | Committee work on 2022-07-28. Event recorded on day 2 of 90. |
| intro_next | false alarm | 261/23,193 | [s1720-117](https://www.congress.gov/bill/117th-congress/senate-bill/1720/all-actions) | 91.983% | 0.8460796 | 2021-05-19 | 2021-08-17 | No qualifying event in the frozen record. |
| committee_next | miss | 279/3,125 | [hr51-117](https://www.congress.gov/bill/117th-congress/house-bill/51/all-actions) | 0.126% | 0.9974826 | 2021-03-22 | 2021-06-20 | Floor consideration and first passage on 2021-04-22. Event recorded on day 31 of 90. |
| committee_next | false alarm | 472/3,125 | [hr8645-118](https://www.congress.gov/bill/118th-congress/house-bill/8645/all-actions) | 94.814% | 0.8989764 | 2024-06-12 | 2024-09-10 | No qualifying event in the frozen record. |
| floor | miss | 1/352 | [hr2-118](https://www.congress.gov/bill/118th-congress/house-bill/2/all-actions) | 44.633% | 0.3065453 | 2023-05-10 | 2023-08-08 | House passage on 2023-05-11. Event recorded on day 1 of 90. |
| floor | false alarm | 19/352 | [hr2842-117](https://www.congress.gov/bill/117th-congress/house-bill/2842/all-actions) | 99.961% | 0.9992140 | 2022-02-01 | 2022-05-02 | No qualifying event in the frozen record. |
| first | miss | 112/1,248 | [hr7377-118](https://www.congress.gov/bill/118th-congress/house-bill/7377/all-actions) | 0.255% | 0.9949124 | 2024-07-22 | 2024-10-20 | Second passage on 2024-09-11. Event recorded on day 51 of 90. |
| first | false alarm | 79/1,248 | [s3437-117](https://www.congress.gov/bill/117th-congress/senate-bill/3437/all-actions) | 97.731% | 0.9551375 | 2021-12-18 | 2022-03-18 | No qualifying event in the frozen record. |
| second | miss | 1/245 | [hr5681-117](https://www.congress.gov/bill/117th-congress/house-bill/5681/all-actions) | 9.991% | 0.8101681 | 2022-04-05 | 2022-07-04 | Enactment on 2022-04-19. Event recorded on day 14 of 90. |
| second | false alarm | 12/245 | [s1258-118](https://www.congress.gov/bill/118th-congress/senate-bill/1258/all-actions) | 99.996% | 0.9999210 | 2024-07-22 | 2024-10-20 | No qualifying event in the frozen record. |
| resolve | miss | 0/35 | — | — | — | — | — | No errors of this kind. |
| resolve | false alarm | 4/35 | [hr2670-118](https://www.congress.gov/bill/118th-congress/house-bill/2670/all-actions) | 99.985% | 0.9997079 | 2023-09-19 | 2023-12-18 | Enactment on 2023-12-22. Event recorded 4 days after the horizon. |
| intro | miss | 432/23,275 | [s418-118](https://www.congress.gov/bill/118th-congress/senate-bill/418/all-actions) | 0.218% | 0.9956449 | 2023-02-14 | 2023-05-15 | Senate passage on 2023-04-26. Event recorded on day 71 of 90. |
| intro | false alarm | 19/23,275 | [hr3061-118](https://www.congress.gov/bill/118th-congress/house-bill/3061/all-actions) | 70.710% | 0.4999876 | 2023-05-02 | 2023-07-31 | No qualifying event in the frozen record. |
| committee | miss | 266/3,125 | [hr51-117](https://www.congress.gov/bill/117th-congress/house-bill/51/all-actions) | 0.139% | 0.9972258 | 2021-03-22 | 2021-06-20 | House passage on 2021-04-22. Event recorded on day 31 of 90. |
| committee | false alarm | 469/3,125 | [hr8645-118](https://www.congress.gov/bill/118th-congress/house-bill/8645/all-actions) | 94.681% | 0.8964422 | 2024-06-12 | 2024-09-10 | No qualifying event in the frozen record. |
| day30 | miss | 283/21,781 | [hr51-117](https://www.congress.gov/bill/117th-congress/house-bill/51/all-actions) | 0.124% | 0.9975248 | 2021-02-03 | 2021-05-04 | House passage on 2021-04-22. Event recorded on day 78 of 90. |
| day30 | false alarm | 127/21,781 | [hr7645-118](https://www.congress.gov/bill/118th-congress/house-bill/7645/all-actions) | 95.284% | 0.9079116 | 2024-04-12 | 2024-07-11 | No qualifying event in the frozen record. |

### late

| Target | Error | Count | Bill | Full probability | Loss | Checkpoint | Horizon | Recorded event and interpretation |
|---|---|---:|---|---:|---:|---|---|---|
| short_intro | miss | 5/764 | [s5402-119](https://www.congress.gov/bill/119th-congress/senate-bill/5402/all-actions) | 1.881% | 0.9627333 | 2026-09-15 | 2026-09-29 | Committee work on 2026-09-16. Event recorded on day 1 of 14. |
| short_intro | false alarm | 0/764 | — | — | — | — | — | No errors of this kind. |
| short_committee | miss | 0/12 | — | — | — | — | — | No errors of this kind. |
| short_committee | false alarm | 1/12 | [hr10357-119](https://www.congress.gov/bill/119th-congress/house-bill/10357/all-actions) | 60.077% | 0.3609233 | 2026-09-16 | 2026-09-30 | No qualifying event in the frozen record. |

### autumn

| Target | Error | Count | Bill | Full probability | Loss | Checkpoint | Horizon | Recorded event and interpretation |
|---|---|---:|---|---:|---:|---|---|---|
| short_intro | miss | 97/2,808 | [s4945-117](https://www.congress.gov/bill/117th-congress/senate-bill/4945/all-actions) | 0.189% | 0.9962322 | 2022-09-22 | 2022-10-06 | Committee work on 2022-09-29. Event recorded on day 7 of 14. |
| short_intro | false alarm | 14/2,808 | [s5298-117](https://www.congress.gov/bill/117th-congress/senate-bill/5298/all-actions) | 80.559% | 0.6489724 | 2022-12-19 | 2023-01-02 | No qualifying event in the frozen record. |
| short_committee | miss | 20/348 | [s3957-117](https://www.congress.gov/bill/117th-congress/senate-bill/3957/all-actions) | 0.124% | 0.9975241 | 2022-12-01 | 2022-12-15 | Floor consideration and first passage on 2022-12-15. Event recorded on day 14 of 14. |
| short_committee | false alarm | 6/348 | [hr6969-118](https://www.congress.gov/bill/118th-congress/house-bill/6969/all-actions) | 76.849% | 0.5905702 | 2024-09-11 | 2024-09-25 | No qualifying event in the frozen record. |

## Reproduction

Run `python3 -B scripts/stage_priority_errors.py` from the repository root with the original locked run, score hashes, pinned projections and study image available. The [review utility](../../../../scripts/stage_priority_errors.py) verifies the registration, prediction files, score inputs and projection hashes before selecting cases. It checks all locked full, hierarchy and recommended probabilities against the score records and all full-model error counts against the summary. The read-only, network-disabled container receives no training records. It writes to a temporary directory and preserves existing reports with different bytes.

| Artifact | SHA-256 |
|---|---|
| Registration | `24940848d0fcfe42d487c68111018fd1825ec51d1b53bd3622bb130e9011c446` |
| Forecast lock | `eb95f7fd95b77b49dea843d45485a43c59c40bcfcd42effc2d9d0fd486658cf7` |
| Score hashes | `69388d8a4e2afb727064ad1c24df6e51e71008cc9db525cb89f67ae8513e5548` |
| Projection index | `62e18e31972292dc53491e7993103a7c25db873eae0696e4fb610a2c65066dda` |
| Review utility | `e56c89bd1342ffc38435660be6e7f7da2405671420b9666e00936c940f4925dc` |
| Case table | `82a04e775ee7584c5593ffab721f4bbf1049fd955358a50509dbc32d305d0e15` |
