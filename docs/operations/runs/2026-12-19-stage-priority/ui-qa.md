# Priority comparison in Momentum · December 19, 2026

Open **More tools → Stage backtest → Priority, scheduling and coalition results**. The report loads only on expansion. Its fixed loopback GET endpoint serves [the local public summary](summary.json), SHA-256 `af77c3e5a276e624ab25ad6e8786bf5027440ea9138ae56b06eb740f54c7be88`. The page cannot issue forecasts or change a release decision.

## Checks

The [HTTP suite](../../../../tests/test_stage_backtest_http.py) used temporary report directories and a database constructor that immediately fails if opened. All nine HTTP tests and six [House source tests](../../../../tests/test_stage_floor_notices.py) passed with normal and optimized Python. Checks included the fixed path, no-store headers, rejected writes, wrong versions or modes, release eligibility, duplicate targets and incompatible 14-day and 90-day cohorts.

Playwright ran Chromium at 1280 × 780 and 390 × 844 in a temporary loopback fixture. The fixture copied only web assets and the public research files it needed. It stubbed chat, settings and monitoring and rejected database access. The final runs checked both synthetic and saved results over six groups and 40 target/group combinations. They checked three score choices, cohort counts, event denominators, warning and empty states, all ten model rows and 13 comparisons per nonempty cell, signed interval bounds, confusion counts, both screens, keyboard navigation, error recovery, escaped labels, no page overflow and JSON download equality. All browser requests were local GETs. The earlier three-group hierarchy, score filters, full-text search, policy table and original report also passed a regression run with the new panel closed. I visually checked desktop and narrow screenshots, including the introduction warning.

## Numerical exception

The notice timing rule requires a publication at or after introduction but strictly before the checkpoint. At introduction, this is impossible. The registered support test nevertheless returned positive results near 3.84 × 10⁻¹⁸ for the historical introduction-to-activity group and 3.26 × 10⁻¹⁸ for its autumn 14-day counterpart. The overview omits these rounding artifacts from supported gains. The detail table shows the raw support flag, original signed values and “No variation at introduction” for every introduction notice test. The browser checks exercised both the headline exclusion and the unchanged raw results. This interpretation does not modify the fitted models, stored scores or preregistered flags.

## Replay

```sh
python3 -m unittest tests.test_stage_backtest_http tests.test_stage_floor_notices
python3 -O -m unittest tests.test_stage_backtest_http tests.test_stage_floor_notices
node --check web/stage-priority.js
node --check web/stage-backtest.js
git diff --check -- engine/server.py web/stage-backtest.js web/research-lab.css tests/test_stage_backtest_http.py
```

The one-off browser fixture and checks are retained locally in ignored `data/priority-20261219/ui-qa/`. Start the fixture with `REAL=1 PYTHONPATH=. python3 -u data/priority-20261219/ui-qa/fixture.py`. Its first two lines give the port and temporary root for `node data/priority-20261219/ui-qa/check.cjs "$port" "$tmp"`. Omit `REAL=1` to test synthetic priority results. The existing hierarchy checks used `node data/hierarchy-20261219/ui-text-qa/check.cjs "$port" "$tmp"` against the fixture with the earlier public results. Stop the fixture after checking.

This verifies display and transport. It does not independently establish predictive accuracy, identify bargaining or exercise a live personal workspace, other browsers or assistive technologies.
