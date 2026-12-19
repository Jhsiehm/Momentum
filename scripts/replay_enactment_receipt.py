"""Reconcile the public November 11 enactment table without refitting.

This is an exposed, retrospective day-180 enactment diagnostic. Its results
cannot score passage. Top-20 rankings are descriptive, added after exposure.
"""

from hashlib import sha256
import json
from math import fsum, isfinite, log, log1p
from pathlib import Path
import re


RECEIPT = (Path(__file__).resolve().parents[1] / "docs/operations/runs"
           / "20261111-action-context-resolution.md")
EXPECTED = "b0052c652567d9cdefe88b56d87bc4feb2d643e3a7fefa8e4f534e3a55fff0ad"
ARMS = ("baseline", "context", "rate", "milestone")
PERIODS = (117, 118)


def rows_from_receipt(raw):
    """Read only the already-public table. Reject edits and changed coverage."""
    if sha256(raw).hexdigest() != EXPECTED:
        raise ValueError("Unexpected enactment receipt hash")
    body = raw.decode().split("## Every evaluation case\n", 1)[1]
    body = body.split("## All excluded candidate label cases\n", 1)[0]
    lines = [line for line in body.splitlines() if line.startswith("|")][2:]
    rows = []
    seen = set()
    for line in lines:
        bill, period, y, *values = (item.strip() for item in line.strip("|").split("|"))
        if (bill in seen or not re.fullmatch(r"(hr|s)[1-9]\d*-" + period, bill)
                or int(period) not in PERIODS or y not in {"0", "1"} or len(values) != 6):
            raise ValueError("Unexpected evaluation row: " + bill)
        seen.add(bill)
        p = dict(zip(ARMS, map(float, values[:4])))
        if any(not 0 <= value <= 1 for value in p.values()):
            raise ValueError("Invalid probability: " + bill)
        for arm, saved in zip(ARMS[:2], map(float, values[4:])):
            # Each printed probability and squared error is rounded to 12 places.
            if not isfinite(saved) or abs((p[arm] - int(y)) ** 2 - saved) > 1.6e-12:
                raise ValueError("Squared error mismatch: " + bill)
        rows.append(dict(bill=bill, period=int(period), y=int(y), **p))
    for period, size, events in ((117, 944, 25), (118, 1109, 21)):
        subset = [row for row in rows if row["period"] == period]
        if len(subset) != size or sum(row["y"] for row in subset) != events:
            raise ValueError("Evaluation denominator mismatch")
    return rows


def ranking(rows, arm, limit=20):
    """Report realized selection and attainable bounds across cutoff ties."""
    ranked = sorted(rows, key=lambda row: (-row[arm], row["bill"]))
    selected = ranked[:limit]
    boundary = selected[-1][arm]
    above = [row for row in ranked if row[arm] > boundary]
    ties = [row for row in ranked if row[arm] == boundary]
    slots = len(selected) - len(above)
    retained = sum(row["y"] for row in above)
    tied_events = sum(row["y"] for row in ties)
    hits = sum(row["y"] for row in selected)
    events = sum(row["y"] for row in rows)
    precision = hits / len(selected)
    return dict(
        selected=[row["bill"] for row in selected], hits=hits,
        precision=precision, recall=hits / events if events else None,
        lift=precision * len(rows) / events if events else None,
        boundary=boundary, tied=len(ties), slots=slots,
        minimum_hits=retained + max(0, slots - (len(ties) - tied_events)),
        maximum_hits=retained + min(slots, tied_events),
    )


def metrics(rows, arm):
    squared = [(row[arm] - row["y"]) ** 2 for row in rows]
    clipped = [max(1e-15, min(1 - 1e-15, row[arm])) for row in rows]
    logloss = -fsum(log(p) if row["y"] else log1p(-p) for p, row in zip(clipped, rows))
    return dict(brier=fsum(squared) / len(rows), log_loss=logloss / len(rows),
                expected=fsum(row[arm] for row in rows), top20=ranking(rows, arm))


def replay():
    rows = rows_from_receipt(RECEIPT.read_bytes())
    periods = {}
    for period in PERIODS:
        subset = [row for row in rows if row["period"] == period]
        periods[period] = dict(n=len(subset), events=sum(row["y"] for row in subset),
                               arms={arm: metrics(subset, arm) for arm in ARMS})
    means = {arm: {key: fsum(periods[c]["arms"][arm][key] for c in PERIODS) / len(PERIODS)
                   for key in ("brier", "log_loss")} for arm in ARMS}
    return dict(source_sha256=EXPECTED, target="own-bill enactment after day 180",
                periods=periods, equal_period=means, independent_validation=False,
                model_fits=0, new_predictions=0,
                interpretation="Exposed historical cases. Rankings are post hoc. No passage score.")


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2, sort_keys=True, allow_nan=False))
