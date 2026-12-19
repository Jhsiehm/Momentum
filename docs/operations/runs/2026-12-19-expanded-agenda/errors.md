# Review of large misses and false alarms

Selected **88 of 132 requested slots** across 78 distinct IDs. 44 had no qualifying error. Each group and target contributes at most one miss and one false alarm at 0.50. Select the largest squared error, then lexical ID. The strict group overlaps the first-time group. No substitutes were used. The normalized-source check rederives start, end and event dates, including both passage dates and procedural bypasses, without attributing motives or certifying the source history. Links point to the official record, which can change after the snapshot.

The [review ledger](error-review.tsv) includes every pool, shortfall, baseline probability, sponsor and replay result. The sample is deliberately extreme and cannot estimate error prevalence.

## 119th · first-time stage-test IDs

| Target | Error | Pool | Bill | Forecast | Observed | Checkpoint to horizon | First event | Replay |
|---|---|---:|---|---:|---:|---|---|---|
| intro_next | miss | 157 | [hr5204-119](https://www.congress.gov/bill/119th-congress/house-bill/5204/all-actions) | 0.91% | 1 | 2025-09-08 to 2025-12-07 | committee 2025-09-10 | inside horizon |
| intro_next | false alarm | 28 | [s4827-119](https://www.congress.gov/bill/119th-congress/senate-bill/4827/all-actions) | 80.16% | 0 | 2026-06-18 to 2026-09-16 | — | absent in snapshot |
| committee_next | miss | 0 | — | — | — | — | — | No eligible error |
| committee_next | false alarm | 35 | [hr4552-119](https://www.congress.gov/bill/119th-congress/house-bill/4552/all-actions) | 81.74% | 0 | 2025-07-21 to 2025-10-19 | — | absent in snapshot |
| floor | miss | 0 | — | — | — | — | — | No eligible error |
| floor | false alarm | 1 | [s6-119](https://www.congress.gov/bill/119th-congress/senate-bill/6/all-actions) | 53.61% | 0 | 2025-01-20 to 2025-04-20 | — | absent in snapshot |
| first | miss | 0 | — | — | — | — | — | No eligible error |
| first | false alarm | 0 | — | — | — | — | — | No eligible error |
| second | miss | 0 | — | — | — | — | — | No eligible error |
| second | false alarm | 0 | — | — | — | — | — | No eligible error |
| resolve | miss | 0 | — | — | — | — | — | No eligible error |
| resolve | false alarm | 0 | — | — | — | — | — | No eligible error |
| intro | miss | 0 | — | — | — | — | — | No eligible error |
| intro | false alarm | 6 | [hr5304-119](https://www.congress.gov/bill/119th-congress/house-bill/5304/all-actions) | 56.96% | 0 | 2025-09-11 to 2025-12-10 | — | absent in snapshot |
| committee | miss | 0 | — | — | — | — | — | No eligible error |
| committee | false alarm | 35 | [hr4552-119](https://www.congress.gov/bill/119th-congress/house-bill/4552/all-actions) | 79.84% | 0 | 2025-07-21 to 2025-10-19 | — | absent in snapshot |
| day30 | miss | 0 | — | — | — | — | — | No eligible error |
| day30 | false alarm | 8 | [hr1602-119](https://www.congress.gov/bill/119th-congress/house-bill/1602/all-actions) | 71.13% | 0 | 2025-03-28 to 2025-06-26 | — | absent in snapshot |
| short_intro | miss | 0 | — | — | — | — | — | No eligible error |
| short_intro | false alarm | 0 | — | — | — | — | — | No eligible error |
| short_committee | miss | 0 | — | — | — | — | — | No eligible error |
| short_committee | false alarm | 0 | — | — | — | — | — | No eligible error |

## 119th · no prior evaluation relative

| Target | Error | Pool | Bill | Forecast | Observed | Checkpoint to horizon | First event | Replay |
|---|---|---:|---|---:|---:|---|---|---|
| intro_next | miss | 0 | — | — | — | — | — | No eligible error |
| intro_next | false alarm | 0 | — | — | — | — | — | No eligible error |
| committee_next | miss | 0 | — | — | — | — | — | No eligible error |
| committee_next | false alarm | 0 | — | — | — | — | — | No eligible error |
| floor | miss | 0 | — | — | — | — | — | No eligible error |
| floor | false alarm | 0 | — | — | — | — | — | No eligible error |
| first | miss | 0 | — | — | — | — | — | No eligible error |
| first | false alarm | 0 | — | — | — | — | — | No eligible error |
| second | miss | 0 | — | — | — | — | — | No eligible error |
| second | false alarm | 0 | — | — | — | — | — | No eligible error |
| resolve | miss | 0 | — | — | — | — | — | No eligible error |
| resolve | false alarm | 0 | — | — | — | — | — | No eligible error |
| intro | miss | 0 | — | — | — | — | — | No eligible error |
| intro | false alarm | 0 | — | — | — | — | — | No eligible error |
| committee | miss | 0 | — | — | — | — | — | No eligible error |
| committee | false alarm | 0 | — | — | — | — | — | No eligible error |
| day30 | miss | 0 | — | — | — | — | — | No eligible error |
| day30 | false alarm | 0 | — | — | — | — | — | No eligible error |
| short_intro | miss | 0 | — | — | — | — | — | No eligible error |
| short_intro | false alarm | 0 | — | — | — | — | — | No eligible error |
| short_committee | miss | 0 | — | — | — | — | — | No eligible error |
| short_committee | false alarm | 0 | — | — | — | — | — | No eligible error |

## 119th · previously scored

| Target | Error | Pool | Bill | Forecast | Observed | Checkpoint to horizon | First event | Replay |
|---|---|---:|---|---:|---:|---|---|---|
| intro_next | miss | 660 | [hr9772-119](https://www.congress.gov/bill/119th-congress/house-bill/9772/all-actions) | 0.91% | 1 | 2026-07-18 to 2026-10-16 | committee 2026-07-22 | inside horizon |
| intro_next | false alarm | 49 | [s1139-119](https://www.congress.gov/bill/119th-congress/senate-bill/1139/all-actions) | 78.71% | 0 | 2025-03-26 to 2025-06-24 | committee 2025-07-30 | outside horizon |
| committee_next | miss | 113 | [s2498-119](https://www.congress.gov/bill/119th-congress/senate-bill/2498/all-actions) | 0.87% | 1 | 2026-07-21 to 2026-10-19 | floor + first 2026-09-30 | inside horizon |
| committee_next | false alarm | 103 | [hr7764-119](https://www.congress.gov/bill/119th-congress/house-bill/7764/all-actions) | 88.23% | 0 | 2026-05-14 to 2026-08-12 | — | absent in snapshot |
| floor | miss | 1 | [s4668-119](https://www.congress.gov/bill/119th-congress/senate-bill/4668/all-actions) | 4.62% | 1 | 2026-08-05 to 2026-11-03 | origin 2026-09-28 | inside horizon |
| floor | false alarm | 2 | [hr8872-119](https://www.congress.gov/bill/119th-congress/house-bill/8872/all-actions) | 99.58% | 0 | 2026-06-03 to 2026-09-01 | — | absent in snapshot |
| first | miss | 14 | [hr4405-119](https://www.congress.gov/bill/119th-congress/house-bill/4405/all-actions) | 5.59% | 1 | 2025-11-18 to 2026-02-16 | second 2025-11-19 | inside horizon |
| first | false alarm | 13 | [s4164-119](https://www.congress.gov/bill/119th-congress/senate-bill/4164/all-actions) | 79.98% | 0 | 2026-03-23 to 2026-06-21 | — | absent in snapshot |
| second | miss | 2 | [hr7147-119](https://www.congress.gov/bill/119th-congress/house-bill/7147/all-actions) | 29.77% | 1 | 2026-03-27 to 2026-06-25 | enactment 2026-04-30 | inside horizon |
| second | false alarm | 2 | [hr6644-119](https://www.congress.gov/bill/119th-congress/house-bill/6644/all-actions) | 98.41% | 0 | 2026-03-12 to 2026-06-10 | enactment 2026-07-11 | outside horizon |
| resolve | miss | 0 | — | — | — | — | — | No eligible error |
| resolve | false alarm | 0 | — | — | — | — | — | No eligible error |
| intro | miss | 123 | [s4974-119](https://www.congress.gov/bill/119th-congress/senate-bill/4974/all-actions) | 0.51% | 1 | 2026-07-14 to 2026-10-12 | origin 2026-09-28 | inside horizon |
| intro | false alarm | 1 | [hr4669-119](https://www.congress.gov/bill/119th-congress/house-bill/4669/all-actions) | 51.58% | 0 | 2025-07-23 to 2025-10-21 | — | absent in snapshot |
| committee | miss | 111 | [s2498-119](https://www.congress.gov/bill/119th-congress/senate-bill/2498/all-actions) | 0.93% | 1 | 2026-07-21 to 2026-10-19 | origin 2026-09-30 | inside horizon |
| committee | false alarm | 102 | [hr7764-119](https://www.congress.gov/bill/119th-congress/house-bill/7764/all-actions) | 88.93% | 0 | 2026-05-14 to 2026-08-12 | — | absent in snapshot |
| day30 | miss | 114 | [hr9086-119](https://www.congress.gov/bill/119th-congress/house-bill/9086/all-actions) | 0.74% | 1 | 2026-07-02 to 2026-09-30 | origin 2026-09-16 | inside horizon |
| day30 | false alarm | 20 | [hr6332-119](https://www.congress.gov/bill/119th-congress/house-bill/6332/all-actions) | 83.56% | 0 | 2025-12-31 to 2026-03-31 | origin 2026-07-13 | outside horizon |
| short_intro | miss | 6 | [s5402-119](https://www.congress.gov/bill/119th-congress/senate-bill/5402/all-actions) | 4.17% | 1 | 2026-09-15 to 2026-09-29 | committee 2026-09-16 | inside horizon |
| short_intro | false alarm | 1 | [s5743-119](https://www.congress.gov/bill/119th-congress/senate-bill/5743/all-actions) | 53.31% | 0 | 2026-11-18 to 2026-12-02 | — | absent in snapshot |
| short_committee | miss | 2 | [s5045-119](https://www.congress.gov/bill/119th-congress/senate-bill/5045/all-actions) | 9.22% | 1 | 2026-09-16 to 2026-09-30 | floor + first 2026-09-29 | inside horizon |
| short_committee | false alarm | 0 | — | — | — | — | — | No eligible error |

## 118th

| Target | Error | Pool | Bill | Forecast | Observed | Checkpoint to horizon | First event | Replay |
|---|---|---:|---|---:|---:|---|---|---|
| intro_next | miss | 1049 | [hr7979-118](https://www.congress.gov/bill/118th-congress/house-bill/7979/all-actions) | 0.33% | 1 | 2024-04-15 to 2024-07-14 | committee 2024-04-17 | inside horizon |
| intro_next | false alarm | 135 | [hr8610-118](https://www.congress.gov/bill/118th-congress/house-bill/8610/all-actions) | 92.99% | 0 | 2024-06-04 to 2024-09-02 | committee 2024-09-18 | outside horizon |
| committee_next | miss | 110 | [s4698-118](https://www.congress.gov/bill/118th-congress/senate-bill/4698/all-actions) | 4.64% | 1 | 2024-07-31 to 2024-10-29 | floor + first 2024-09-19 | inside horizon |
| committee_next | false alarm | 251 | [hr7192-118](https://www.congress.gov/bill/118th-congress/house-bill/7192/all-actions) | 93.48% | 0 | 2024-02-06 to 2024-05-06 | floor + first 2024-06-03 | outside horizon |
| floor | miss | 3 | [hr21-118](https://www.congress.gov/bill/118th-congress/house-bill/21/all-actions) | 34.58% | 1 | 2023-01-26 to 2023-04-26 | origin 2023-01-27 | inside horizon |
| floor | false alarm | 9 | [hr8997-118](https://www.congress.gov/bill/118th-congress/house-bill/8997/all-actions) | 99.33% | 0 | 2024-07-23 to 2024-10-21 | — | absent in snapshot |
| first | miss | 45 | [hr7377-118](https://www.congress.gov/bill/118th-congress/house-bill/7377/all-actions) | 2.11% | 1 | 2024-07-22 to 2024-10-20 | second 2024-09-11 | inside horizon |
| first | false alarm | 21 | [s3553-118](https://www.congress.gov/bill/118th-congress/senate-bill/3553/all-actions) | 76.82% | 0 | 2023-12-14 to 2024-03-13 | — | absent in snapshot |
| second | miss | 1 | [hr3935-118](https://www.congress.gov/bill/118th-congress/house-bill/3935/all-actions) | 29.04% | 1 | 2024-05-09 to 2024-08-07 | enactment 2024-05-16 | inside horizon |
| second | false alarm | 6 | [s992-118](https://www.congress.gov/bill/118th-congress/senate-bill/992/all-actions) | 99.98% | 0 | 2023-12-04 to 2024-03-03 | enactment 2024-03-22 | outside horizon |
| resolve | miss | 0 | — | — | — | — | — | No eligible error |
| resolve | false alarm | 2 | [s2073-118](https://www.congress.gov/bill/118th-congress/senate-bill/2073/all-actions) | 100.00% | 0 | 2024-07-30 to 2024-10-28 | — | absent in snapshot |
| intro | miss | 172 | [hr5110-118](https://www.congress.gov/bill/118th-congress/house-bill/5110/all-actions) | 0.29% | 1 | 2023-08-01 to 2023-10-30 | origin 2023-09-26 | inside horizon |
| intro | false alarm | 12 | [hr6213-118](https://www.congress.gov/bill/118th-congress/house-bill/6213/all-actions) | 69.90% | 0 | 2023-11-03 to 2024-02-01 | — | absent in snapshot |
| committee | miss | 106 | [s4698-118](https://www.congress.gov/bill/118th-congress/senate-bill/4698/all-actions) | 4.48% | 1 | 2024-07-31 to 2024-10-29 | origin 2024-09-19 | inside horizon |
| committee | false alarm | 244 | [hr7192-118](https://www.congress.gov/bill/118th-congress/house-bill/7192/all-actions) | 93.43% | 0 | 2024-02-06 to 2024-05-06 | origin 2024-06-03 | outside horizon |
| day30 | miss | 85 | [s418-118](https://www.congress.gov/bill/118th-congress/senate-bill/418/all-actions) | 0.43% | 1 | 2023-03-16 to 2023-06-14 | origin 2023-04-26 | inside horizon |
| day30 | false alarm | 64 | [hr6983-118](https://www.congress.gov/bill/118th-congress/house-bill/6983/all-actions) | 91.55% | 0 | 2024-02-10 to 2024-05-10 | origin 2024-06-03 | outside horizon |
| short_intro | miss | 73 | [hr9461-118](https://www.congress.gov/bill/118th-congress/house-bill/9461/all-actions) | 0.81% | 1 | 2024-09-06 to 2024-09-20 | committee 2024-09-11 | inside horizon |
| short_intro | false alarm | 3 | [s5411-118](https://www.congress.gov/bill/118th-congress/senate-bill/5411/all-actions) | 65.82% | 0 | 2024-12-03 to 2024-12-17 | — | absent in snapshot |
| short_committee | miss | 10 | [hr8205-118](https://www.congress.gov/bill/118th-congress/house-bill/8205/all-actions) | 6.57% | 1 | 2024-09-19 to 2024-10-03 | floor + first 2024-09-25 | inside horizon |
| short_committee | false alarm | 2 | [hr8419-118](https://www.congress.gov/bill/118th-congress/house-bill/8419/all-actions) | 65.36% | 0 | 2024-09-19 to 2024-10-03 | — | absent in snapshot |

## 117th

| Target | Error | Pool | Bill | Forecast | Observed | Checkpoint to horizon | First event | Replay |
|---|---|---:|---|---:|---:|---|---|---|
| intro_next | miss | 802 | [s4608-117](https://www.congress.gov/bill/117th-congress/senate-bill/4608/all-actions) | 0.19% | 1 | 2022-07-26 to 2022-10-24 | committee 2022-07-28 | inside horizon |
| intro_next | false alarm | 204 | [s1258-117](https://www.congress.gov/bill/117th-congress/senate-bill/1258/all-actions) | 93.44% | 0 | 2021-04-20 to 2021-07-19 | committee 2021-10-06 | outside horizon |
| committee_next | miss | 56 | [s4458-117](https://www.congress.gov/bill/117th-congress/senate-bill/4458/all-actions) | 4.72% | 1 | 2022-07-13 to 2022-10-11 | floor + first 2022-08-04 | inside horizon |
| committee_next | false alarm | 408 | [hr7417-117](https://www.congress.gov/bill/117th-congress/house-bill/7417/all-actions) | 94.96% | 0 | 2022-05-11 to 2022-08-09 | — | absent in snapshot |
| floor | miss | 2 | [s914-117](https://www.congress.gov/bill/117th-congress/senate-bill/914/all-actions) | 15.91% | 1 | 2021-04-22 to 2021-07-21 | origin 2021-04-29 | inside horizon |
| floor | false alarm | 1 | [hr2842-117](https://www.congress.gov/bill/117th-congress/house-bill/2842/all-actions) | 99.99% | 0 | 2022-02-01 to 2022-05-02 | — | absent in snapshot |
| first | miss | 71 | [hr4521-117](https://www.congress.gov/bill/117th-congress/house-bill/4521/all-actions) | 1.05% | 1 | 2022-02-04 to 2022-05-05 | second 2022-03-28 | inside horizon |
| first | false alarm | 26 | [s4885-117](https://www.congress.gov/bill/117th-congress/senate-bill/4885/all-actions) | 86.04% | 0 | 2022-09-22 to 2022-12-21 | — | absent in snapshot |
| second | miss | 0 | — | — | — | — | — | No eligible error |
| second | false alarm | 4 | [hr5746-117](https://www.congress.gov/bill/117th-congress/house-bill/5746/all-actions) | 99.33% | 0 | 2021-12-14 to 2022-03-14 | — | absent in snapshot |
| resolve | miss | 0 | — | — | — | — | — | No eligible error |
| resolve | false alarm | 2 | [hr5746-117](https://www.congress.gov/bill/117th-congress/house-bill/5746/all-actions) | 99.58% | 0 | 2022-01-13 to 2022-04-13 | — | absent in snapshot |
| intro | miss | 247 | [s593-117](https://www.congress.gov/bill/117th-congress/senate-bill/593/all-actions) | 0.39% | 1 | 2021-03-04 to 2021-06-02 | origin 2021-05-13 | inside horizon |
| intro | false alarm | 69 | [hr8295-117](https://www.congress.gov/bill/117th-congress/house-bill/8295/all-actions) | 89.18% | 0 | 2022-07-05 to 2022-10-03 | — | absent in snapshot |
| committee | miss | 55 | [s4458-117](https://www.congress.gov/bill/117th-congress/senate-bill/4458/all-actions) | 4.70% | 1 | 2022-07-13 to 2022-10-11 | origin 2022-08-04 | inside horizon |
| committee | false alarm | 408 | [hr8237-117](https://www.congress.gov/bill/117th-congress/house-bill/8237/all-actions) | 94.70% | 0 | 2022-06-24 to 2022-09-22 | — | absent in snapshot |
| day30 | miss | 174 | [s2959-117](https://www.congress.gov/bill/117th-congress/senate-bill/2959/all-actions) | 0.69% | 1 | 2021-11-06 to 2022-02-04 | origin 2021-12-13 | inside horizon |
| day30 | false alarm | 87 | [hr7899-117](https://www.congress.gov/bill/117th-congress/house-bill/7899/all-actions) | 94.91% | 0 | 2022-06-26 to 2022-09-24 | origin 2022-11-14 | outside horizon |
| short_intro | miss | 29 | [hr8982-117](https://www.congress.gov/bill/117th-congress/house-bill/8982/all-actions) | 0.65% | 1 | 2022-09-26 to 2022-10-10 | floor + first 2022-09-29 | inside horizon |
| short_intro | false alarm | 8 | [s5298-117](https://www.congress.gov/bill/117th-congress/senate-bill/5298/all-actions) | 83.29% | 0 | 2022-12-19 to 2023-01-02 | — | absent in snapshot |
| short_committee | miss | 12 | [s3957-117](https://www.congress.gov/bill/117th-congress/senate-bill/3957/all-actions) | 0.16% | 1 | 2022-12-01 to 2022-12-15 | floor + first 2022-12-15 | inside horizon |
| short_committee | false alarm | 8 | [hr82-117](https://www.congress.gov/bill/117th-congress/house-bill/82/all-actions) | 76.76% | 0 | 2022-09-20 to 2022-10-04 | — | absent in snapshot |

## 114th · historical replication

| Target | Error | Pool | Bill | Forecast | Observed | Checkpoint to horizon | First event | Replay |
|---|---|---:|---|---:|---:|---|---|---|
| intro_next | miss | 993 | [s2308-114](https://www.congress.gov/bill/114th-congress/senate-bill/2308/all-actions) | 0.65% | 1 | 2015-11-19 to 2016-02-17 | floor + first 2015-12-10 | inside horizon |
| intro_next | false alarm | 131 | [hr322-114](https://www.congress.gov/bill/114th-congress/house-bill/322/all-actions) | 83.61% | 0 | 2015-01-13 to 2015-04-13 | committee 2015-07-22 | outside horizon |
| committee_next | miss | 269 | [s3183-114](https://www.congress.gov/bill/114th-congress/senate-bill/3183/all-actions) | 0.92% | 1 | 2016-09-13 to 2016-12-12 | floor + first 2016-11-30 | inside horizon |
| committee_next | false alarm | 64 | [hr5942-114](https://www.congress.gov/bill/114th-congress/house-bill/5942/all-actions) | 88.73% | 0 | 2016-09-08 to 2016-12-07 | — | absent in snapshot |
| floor | miss | 0 | — | — | — | — | — | No eligible error |
| floor | false alarm | 6 | [hr4889-114](https://www.congress.gov/bill/114th-congress/house-bill/4889/all-actions) | 99.95% | 0 | 2016-05-23 to 2016-08-21 | — | absent in snapshot |
| first | miss | 104 | [hr3236-114](https://www.congress.gov/bill/114th-congress/house-bill/3236/all-actions) | 6.38% | 1 | 2015-07-29 to 2015-10-27 | second 2015-07-30 | inside horizon |
| first | false alarm | 57 | [hr5607-114](https://www.congress.gov/bill/114th-congress/house-bill/5607/all-actions) | 87.90% | 0 | 2016-07-11 to 2016-10-09 | — | absent in snapshot |
| second | miss | 1 | [hr636-114](https://www.congress.gov/bill/114th-congress/house-bill/636/all-actions) | 6.64% | 1 | 2016-04-19 to 2016-07-18 | enactment 2016-07-15 | inside horizon |
| second | false alarm | 8 | [hr2576-114](https://www.congress.gov/bill/114th-congress/house-bill/2576/all-actions) | 98.86% | 0 | 2015-12-17 to 2016-03-16 | enactment 2016-06-22 | outside horizon |
| resolve | miss | 1 | [hr1295-114](https://www.congress.gov/bill/114th-congress/house-bill/1295/all-actions) | 14.46% | 1 | 2015-06-11 to 2015-09-09 | enactment 2015-06-29 | inside horizon |
| resolve | false alarm | 3 | [s2012-114](https://www.congress.gov/bill/114th-congress/senate-bill/2012/all-actions) | 95.13% | 0 | 2016-05-25 to 2016-08-23 | — | absent in snapshot |
| intro | miss | 343 | [s2308-114](https://www.congress.gov/bill/114th-congress/senate-bill/2308/all-actions) | 0.35% | 1 | 2015-11-19 to 2016-02-17 | origin 2015-12-10 | inside horizon |
| intro | false alarm | 22 | [hr1524-114](https://www.congress.gov/bill/114th-congress/house-bill/1524/all-actions) | 74.56% | 0 | 2015-03-23 to 2015-06-21 | — | absent in snapshot |
| committee | miss | 275 | [s3183-114](https://www.congress.gov/bill/114th-congress/senate-bill/3183/all-actions) | 0.87% | 1 | 2016-09-13 to 2016-12-12 | origin 2016-11-30 | inside horizon |
| committee | false alarm | 59 | [hr5-114](https://www.congress.gov/bill/114th-congress/house-bill/5/all-actions) | 92.01% | 0 | 2015-02-11 to 2015-05-12 | origin 2015-07-08 | outside horizon |
| day30 | miss | 228 | [hr1493-114](https://www.congress.gov/bill/114th-congress/house-bill/1493/all-actions) | 0.16% | 1 | 2015-04-18 to 2015-07-17 | origin 2015-06-01 | inside horizon |
| day30 | false alarm | 16 | [hr3738-114](https://www.congress.gov/bill/114th-congress/house-bill/3738/all-actions) | 72.30% | 0 | 2015-11-08 to 2016-02-06 | — | absent in snapshot |
| short_intro | miss | 43 | [hr6431-114](https://www.congress.gov/bill/114th-congress/house-bill/6431/all-actions) | 1.92% | 1 | 2016-12-02 to 2016-12-16 | floor + first 2016-12-07 | inside horizon |
| short_intro | false alarm | 4 | [hr5992-114](https://www.congress.gov/bill/114th-congress/house-bill/5992/all-actions) | 64.92% | 0 | 2016-09-12 to 2016-09-26 | — | absent in snapshot |
| short_committee | miss | 29 | [hr5859-114](https://www.congress.gov/bill/114th-congress/house-bill/5859/all-actions) | 4.06% | 1 | 2016-09-13 to 2016-09-27 | floor 2016-09-20 | inside horizon |
| short_committee | false alarm | 3 | [hr5942-114](https://www.congress.gov/bill/114th-congress/house-bill/5942/all-actions) | 83.12% | 0 | 2016-09-08 to 2016-09-22 | — | absent in snapshot |
