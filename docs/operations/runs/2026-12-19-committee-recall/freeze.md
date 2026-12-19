# Running the new-bill ledger

The [registration](../../../research/BILL_FREEZE_20261219.md) at [ccc8c1d](https://github.com/Jhsiehm/Momentum/commit/ccc8c1daa70673cc19e5b781972b40f04a599408) fixes a **first observation** task. This opt-in ledger is separate from the retrospective [weekly ranking rules](../../../research/COMMITTEE_RECALL_20261219.md) and from certified day-30 issuance. It uses public [House](https://www.govinfo.gov/bulkdata/xml/BILLSTATUS/119/hr) and [Senate](https://www.govinfo.gov/bulkdata/xml/BILLSTATUS/119/s) indexes and individual GovInfo status XML. No API key, watchlist or hosted service is involved.

## Fit and evidence

The [builder](../../../../scripts/build_arrival_model.py) verified the [prior extraction](../2026-12-19-expanded-agenda/inputs/extracted-manifest.json) and all eleven per-Congress inputs. From 126,760 distinct H.R. and S. records in the 108th–118th Congresses, 379 failed the registered flag or missing-introduction checks and 14 more had no usable term window. There were 126,367 retained records. Each bill can contribute several of the nine age checkpoints and zero or more open targets. The [270 cells and per-Congress counts](arrival-model.json) have SHA-256 `b4e500240eff8137f57c3b62bf4e6abf04322f51262243bd6e74ebe28d3a6110`.

| Estimated event | Open checkpoint records | Recorded positives |
|---|---:|---:|
| First substantive committee work, 7 days | 996,009 | 11,668 |
| First advancement, 90 days | 996,009 | 64,983 |
| Origin passage, 90 days | 1,041,448 | 26,853 |

These are training counts, with no out-of-sample accuracy test of the arrival estimates. The independent arithmetic check reproduced all cell probabilities and exposure totals. One empty cell per target inherits its parent. Taking the maximum for advancement changes 17 of 90 chamber, age and remaining-time combinations when all targets are open. At intervening ages the lookup uses the nearest earlier age anchor, including age 365 for all later ages. The rate for a pooled time band can misrepresent a particular short horizon. Forecasts begin tomorrow Eastern time. Truncation at the end of the term can shorten every target. Historical current renditions and absence of an event in a closed term are imperfect outcome proxies.

From the repository root with the registered image and prior ignored extractions, the original fit used the following command. To verify, direct stdout to a fresh file, compare its digest and leave the original untouched.

```sh
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --tmpfs /tmp:rw,noexec,size=128m -v "$PWD/engine:/study/engine:ro" -v "$PWD/tests:/study/tests:ro" -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/web:/study/web:ro" -v "$PWD/docs:/study/docs:ro" -v "$PWD/data/expanded-20261219/extracted:/study/data/expanded-20261219/extracted:ro" sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515 -m scripts.build_arrival_model > data/committee-recall-20261219/arrival-model.json
shasum -a 256 data/committee-recall-20261219/arrival-model.json
```

## Operation

On a POSIX checkout with Python 3.9+ and Eastern time zone data, run the commands below from the repository root. Enabling scans immediately. A first activation uses the **fixed** historical baseline, so any later additions are discovered as well. The read-only view is under **More tools → Stage backtest → New bill estimates**. Other users start disabled. For a preexisting ledger, check status first.

```sh
python3 -B -m engine.bill_freeze status
python3 -B -m engine.bill_freeze enable
python3 -B -m engine.bill_freeze verify
# Optional per-login worker on this Mac, even with Momentum closed
python3 -B -m scripts.install_bill_freeze
launchctl print "gui/$(id -u)/org.momentum.bill-freeze-v1"
# Immediate scan while enabled
python3 -B -m engine.bill_freeze scan
```

The [server](../../../../engine/server.py) and optional [macOS login worker](../../../../scripts/install_bill_freeze.py) check whether four hours have elapsed every five minutes. A shared exclusive file lock serializes writers. The worker runs as the logged-in user from a minimal, pinned copy under `~/Library/Application Support/Momentum/bill-freeze-v1-<checkout-id>`. The installer stages only the standard-library Python modules and the two public inputs. It moves the private ledger directory on the same volume and replaces the checkout directory with a link to that single store. It checks the chain before and after, preserves the database inode and refuses a conflicting runtime. This lets the worker operate when the project is in Documents. Uninstalling unloads the worker and removes the property list. It deliberately retains the data, directory link and runtime. Sleep, logout, source problems or moving the checkout may delay capture. Look at last scan and errors. On macOS the worker sends stderr to ignored `data/bill-freeze/launch-error.log`. To stop both execution routes without deleting any record, run

```sh
python3 -B -m engine.bill_freeze disable
python3 -B -m scripts.install_bill_freeze --uninstall
```

## Audit boundary

The [journal](../../../../engine/bill_freeze.py) stores full compressed HTTP bodies, source digests, first-seen IDs, failures, issue timestamps, target cells, endpoints and probability receipts in ignored `data/bill-freeze/v1.sqlite`. Scans refuse a shrinking directory, an ambiguous identity or action history, a changed implementation or a modified model. Pending records are retried. A blocked record has no open forecast. Catch-up captures include activation-day introductions. An earlier known advance closes both first-work and advancement targets. Source revisions never issue a second probability. A later correction revealing an event already completed by issuance must disqualify the affected target at adjudication. No live outcome labeling or certified release is enabled.

Status checks the event chain and implementation pins. Verify additionally replays directories and receipts from stored bytes. Neither provides independent timestamping, source completeness guarantees or protection against deletion and replacement of the entire local store. Preserve the original database and pinned checkout on upgrades. Any new procedure requires a separately reviewed version. Never erase the existing chain to resume collection. The server route returns aggregate status and a maximum of 20 public bill summaries, without source bodies or database paths.

The [installer test](../../../../tests/test_install_bill_freeze.py) exercises failed-link rollback, idempotent installation, a shared inode and changed-byte refusal. The [synthetic lifecycle tests](../../../../tests/test_bill_freeze.py) exercise both chambers, holes below the maximum bill number, January rollover, catch-up, same-ID revisions, partial and blocked forecasts, stale or malformed XML, shrinkage, retries, immutable records and tampering. The [estimation tests](../../../../tests/test_arrival_model.py) cover age anchors, same-day events, shortened windows and observation eligibility.


## Activation on December 19

The [public activation record](activation.json) binds the census and local chain to [6ba7315](https://github.com/Jhsiehm/Momentum/commit/6ba7315654e517dd40ee612e3ec82eea170d1eeb). The opt-in was enabled at 08:14:22 UTC (03:14:22 Eastern). The scan finished at 08:14:31 UTC. Both directories exactly matched the baseline, with 11,572 H.R. and 6,056 S. IDs. There were no new IDs, issues, catch-ups, blocks, pending records or scan failures. The source hashes, receipt times, implementation hashes, four event seals and chain head are recorded there. The raw downloaded directories remain private. A direct parser check used H.R. 11578 and S. 6062 as real XML examples only. Neither was reissued.

The first login worker launch from Documents and a second with an explicit module path both failed to import the package. The corrected installer staged the isolated runtime above. The database inode was unchanged and a full replay matched the original status byte for byte. The installed worker returned exit 0 on load and on a second invocation through `launchctl kickstart`. Both were checks before the next four-hour deadline. The successful initial network scan was invoked through the CLI. A later unattended network cycle and a real new arrival have not been observed in this receipt. No synthetic bill was inserted into the live ledger.
