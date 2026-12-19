# Committee agenda view in Momentum · December 19, 2026

Open **More tools → Stage backtest → Committee agendas, party margins and elections**. The first expansion requests [the agenda comparison](summary.json) from a fixed local GET route. Expand **Separate weekly test of named notices** for [the weekly supplement](weekly-summary.json). Both views use public study files. Neither can change a model, issue a forecast or authorize release.

A positive stage comparison measures a reduction in Brier loss. The weekly supplement preserves its own registered subtraction order, so a negative change favors notices. Weekly counts use bill-weeks, and one bill can appear repeatedly. The all-week change shows separate intervals for Sunday checkpoints and extended families. The page states when an interval includes zero. The weekly view also cautions that a mixed agenda label cannot identify the purpose of each bill mention or establish what committee work occurred.

## Automated checks

All 11 read-only [HTTP tests](../../../../tests/test_stage_backtest_http.py) and eight [House extraction tests](../../../../tests/test_agenda_house.py) passed with normal Python and `-O`. The HTTP fixture rejected database access, unapproved versions and modes, duplicate groups and targets, incompatible target windows, missing or malformed weekly groups and write requests. It also checked no-store headers and fixed paths despite query arguments.

Playwright drove Chromium in a temporary loopback workspace at 1280 × 780 and 390 × 844. The fixture copied web assets and public summaries, substituted local responses for settings, chat and monitoring, and raised an error on any database access. All browser traffic used local GET requests.

The checks exercised both synthetic and published results. Across six evaluation groups and 33 target combinations they checked Brier, log loss and 50% accuracy views, all ten model rows, confusion counts, expected events, top hits, date groups, both interval types and all 12 contrasts for each nonempty cell. They also covered empty, single-outcome and low effective-group warnings, the 2% screen, navigation by keyboard, retry after a simulated error, escaped markup, both downloaded JSON files and page overflow. The weekly checks covered three Congresses, all weeks, named weeks and all eight notice combinations. They checked the two interval bounds, direction of change, both score rows and the 119th Congress week interval’s inclusion of zero. A separate regression run checked all 40 combinations in the previous priority report with the new view closed.

## Manual checks and limits

I reviewed screenshots of the overview, selected target and weekly supplement at desktop and phone widths. Wide tables have their own horizontal scroll area. The checks establish presentation and transport only. They do not independently assess the fitted probabilities, recover missing notices, test assistive technologies or other browsers, or exercise the user’s workspace.

## Inputs checked

- The agenda summary SHA-256 was `85f02485f8eaeacc60a1c2aabab448c611e44d7a3846af661da8117af187d8df`.
- The weekly summary SHA-256 was `432b2d549e02e7125344d8597a958752a948f0e9f90a76575df62a1ebfa81499`.

## Replay

```sh
python3 -m unittest tests.test_agenda_house tests.test_stage_backtest_http
python3 -O -m unittest tests.test_agenda_house tests.test_stage_backtest_http
node --check web/stage-agenda.js
node --check web/stage-backtest.js
git diff --check -- engine/server.py web/stage-backtest.js web/research-lab.css tests/test_stage_backtest_http.py
```

The temporary browser harness is retained locally under ignored `data/agenda-20261219/ui-qa/`. Run `REAL=1 PYTHONPATH=. python3 -u data/agenda-20261219/ui-qa/fixture.py`. Its first two lines identify the port and temporary root. In another shell run `node data/agenda-20261219/ui-qa/check.cjs "$port" "$tmp"`. Omit `REAL=1` for synthetic results. The prior regression command was `node data/priority-20261219/ui-qa/check.cjs "$port" "$tmp"`. Stop the fixture after checking.
