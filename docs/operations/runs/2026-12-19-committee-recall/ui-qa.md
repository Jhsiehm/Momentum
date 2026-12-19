# Weekly committee alerts and new bill estimates in Momentum

December 19, 2026 · Read-only display checks

Open **More tools → Stage backtest**. The two new sections open independently. The [weekly comparison](summary.json) replays historical committee activity. The separate new bill panel reads the local research ledger for official GovInfo records on open and refresh. The historical model does not issue these estimates. Neither control enables a scan, sends an alert or changes a release decision.

## Weekly study

The browser default matched the [registered comparison](registration.json). Among 416,996 bill-weeks in the smaller 119th sample, both models flagged 2,000 cases each in 100 weeks. The baseline caught 91 of 383 events and the pooled model caught 92. Recall rose from 23.76% to 24.02% and precision from 4.55% to 4.60%. Both paired 95% intervals for recall included zero. In the descriptive 50% threshold comparison, the pooled model caught 29 more events using 52 more alerts. The sample excluded certain earlier lists, but its outcomes were available during study design.

Automated Chromium checks compared the two model columns, counts, tie weeks where applicable, paired changes and both intervals, and probability metrics with the saved file at all 28 selections per viewport. The checks included the four populations and seven rules, primary and descriptive labels, weekly budget text, and a JSON download equal to the source. The study file's SHA-256 was `68fe4e42a639c1650facfc1fb79364ef67104534c41ed34b5c08b22561d83a67`. Synthetic cases covered no alert from one or both models, no events, no eligible weeks and undefined rates and intervals.

## Official ledger

The real status function returned disabled and uninitialized before activation. After activation, the first scan completed at 08:14:31 UTC on December 19. Both browser sizes showed the verified local ledger with scheduled checks enabled, a four-hour interval, 17,628 previously seen bills, and zero discovered, frozen, prospective, catch-up, pending or blocked bills. No error or recent issuance was present. The scan timestamp and counts are an observation from that check. They do not establish continued scheduler execution or test a future real arrival.

The read-only HTTP tests also used a nonexistent temporary ledger and confirmed that opening status created no directory. Separate synthetic states tested manual refresh, reopening the panel, a disabled scheduler, pending and blocked records, the distinction between 0% and a missing estimate, prospective and catch-up labels, official House and Senate links, no recent records, escaping, failed verification and unavailable data. The server rejects demo data and replay cutoffs on this endpoint. It suppresses blocked probabilities, checks total counts and exposes at most 20 recent records from verified ledgers.

A unit test with mocked workers and no network checked that server startup starts the optional worker once and interrupt cleanup signals it to stop. The browser fixture never starts workers. These checks do not measure cadence or verify arrival-model calibration.

## Reproduction and scope

Run from the repository root with the study evidence in place.

```sh
python3 -m unittest tests.test_consumer tests.test_stage_backtest_http tests.test_bill_freeze
python3 -O -m unittest tests.test_stage_backtest_http
node --check web/committee-recall.js
node --check web/stage-backtest.js
git diff --check -- engine/server.py web/stage-backtest.js web/research-lab.css tests/test_stage_backtest_http.py
```

The combined test run passed 28 tests. The optimized HTTP run passed 17. Both JavaScript syntax checks and the whitespace check passed. The HTTP checks include fixed-path reads, malformed and missing evidence, rejection of writes, no caching, no workspace Store and field filtering.

A disposable browser harness and screenshots remain under ignored `data/committee-recall-20261219/ui-qa/`. The following commands require that local harness, Playwright and Chromium.

```sh
python3 data/committee-recall-20261219/ui-qa/run.py
REAL=1 LEDGER=1 python3 data/committee-recall-20261219/ui-qa/run.py
REAL=1 LEDGER=1 REGRESSION=1 python3 data/committee-recall-20261219/ui-qa/run.py
```

The harness serves copied web files and study summaries on loopback with the application handler. It stubs navigation data, blocks workspace Store access and rejects unexpected routes and writes. `REAL=1` selects the published study. `LEDGER=1` reads the actual status function for the first ledger request at each size, then exercises temporary test states. `REGRESSION=1` checks the earlier expanded agenda report, covering seven cohorts, 77 target rows, four weekly populations and 57 committees. Labels, metrics, download contents, keyboard toggling, retry, navigation, lack of browser errors and lack of page overflow passed at 1280 × 780 and 390 × 844.

Manual inspection of desktop and mobile screenshots covered the primary result, filter labels, column alignment and ledger totals. Mobile checks used Chromium viewport emulation. These checks verify presentation and local integration only. No model was fitted or rescored for UI verification.
