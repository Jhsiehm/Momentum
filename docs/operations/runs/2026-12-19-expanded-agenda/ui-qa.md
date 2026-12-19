# Expanded agenda view in Momentum · December 19, 2026

Open **More tools → Stage backtest → Expanded committee coverage and longer training history**. The [new report](../../../../web/stage-expanded.js) loads on first expansion. The [server](../../../../engine/server.py) reads the [stage report](summary.json) and, when available, appends the [strict sensitivity](strict.json) in memory. The stage download contains that combined response. The archived source files remain unchanged. The [weekly report](weekly-summary.json) and [committee coverage](committee-coverage.json) each load only when their own sections open.

The first-time 119th IDs can share a family with an earlier evaluation. The stricter sample excludes those relatives as well. Both overlap the all-119th group. The comparison selector changes the two displayed estimates while preserving the sample. The score selector switches between Brier loss, log loss and accuracy at 50%. Positive Brier gains favor the second estimate. The detailed tables include paired date-group and family intervals, outcome counts, the practical 2% check where applicable and all available model decisions. The 114th study has no frozen comparator or updated fit.

Weekly counts are in bill-weeks. A bill can contribute more than once. The weekly comparison shows gains for expanding the named-notice archive and adding earlier training years, with separate 95% intervals for weeks and families. The coverage search counts distinct bills by parent committee and distinct scheduled dates in the meetings column. Committee rows can overlap, and missing records cannot prove an absence of activity. The page also flags the [House omission audit](house.md#what-the-search-missed) of 80 excluded meetings. These views are retrospective. They cannot issue a forecast, authorize a release or change a stored study.

## Automated checks

All 13 [HTTP tests](../../../../tests/test_stage_backtest_http.py) and nine [House tests](../../../../tests/test_expanded_house.py) passed in ordinary and optimized Python. The temporary server disallowed all database access. HTTP checks cover fixed paths, no-store headers, read-only responses, allowed versions and windows, invalid and missing receipts, repeated cohort or target IDs, invalid counts, a malformed strict group and the optional supplement’s absence. The main report still loads without the sensitivity.

Playwright drove Chromium at 1280 × 780 and 390 × 844. A temporary loopback fixture copied the web assets and public results, substituted settings, chat and monitoring responses, raised on store access and recorded requests. Only local GET requests were observed. The checks ran with synthetic and published records.

- Round-trip numeric checks covered seven sample groups and 77 sample–target combinations. The harness compared every available model pair under all three score choices with the saved values. It also checked each contrast, both interval types, support and screen labels, confusion counts, expected events and top hits. Synthetic records covered empty cells, one outcome, low effective group counts, escaped labels and a simulated error followed by retry.
- Weekly checks covered four groups, six model rows, two all-week comparisons and 13 subgroup rows, including the eight combinations of notice types. Committee checks compared all 57 committee rows and each chamber filter, an exact committee-code search and an empty result.
- The browser opened targets by keyboard, checked return focus, verified all three downloadable responses, checked page width and observed no uncaught page errors. The real prior agenda view also passed its existing checks for six groups and 33 sample–target combinations with the expanded report closed.

## Manual checks and limits

I inspected the overview, selected target, weekly and coverage screenshots at desktop and phone sizes. Wide score tables use their own horizontal scroll area. These checks establish presentation and transport. They do not independently validate predictions or labels, prove source completeness, test a live workspace, assess screen readers or cover other browsers.

## Reproduction

```sh
python3 -m unittest tests.test_stage_backtest_http tests.test_expanded_house
python3 -O -m unittest tests.test_stage_backtest_http tests.test_expanded_house
node --check web/stage-expanded.js
node --check web/stage-backtest.js
git diff --check -- engine/server.py web/stage-backtest.js web/research-lab.css tests/test_stage_backtest_http.py
python3 -u data/expanded-20261219/ui-qa/run.py
REAL=1 python3 -u data/expanded-20261219/ui-qa/run.py
```

The two last commands use the machine-local, ignored browser harness with its installed Chromium and Playwright paths. The harness, screenshots and logs remain under `data/expanded-20261219/ui-qa/`. It does not run a fitting or prediction job.

## Source SHA-256 digests

- `summary.json` — `b3b1c0d077e69045ac102027ae16c646e8f292aa0d27b1d49b338435f7f3884d`
- `strict.json` — `e18dea4a2d6abafef92cb2f4be391312466034b4630e4b45de937945521fa571`
- `weekly-summary.json` — `7322d22e5d030b31a1a42723661e0e826d4f7d6045490abb218c4077f6940061`
- `committee-coverage.json` — `39e660158e8763e61e33f5de4206ce6348686d77b4a9a621414a90cca28f5307`
