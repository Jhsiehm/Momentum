"""Read a frozen committee-recall-v1 probability table. No training data or labels required."""
from bisect import bisect_right
from itertools import product
from pathlib import Path
import csv


ARMS = ("expanded108", "pooled")
BANDS = (14, 42, 90, 180, 365)
STATES = ("none", "referral", "work")
ORIGINS = ("hr", "s")
CELLS = tuple(product(ORIGINS, STATES, range(6), range(8)))


def cell(origin, prior, age_days, mask):
    """Resolve Sunday inputs to chamber, prior work, calendar age band and notice mask."""
    if origin not in ORIGINS or prior not in STATES:
        raise ValueError("Invalid origin chamber or prior committee state")
    if type(age_days) is not int or age_days < 0 or type(mask) is not int or not 0 <= mask <= 7:
        raise ValueError("Expected nonnegative integer calendar age and three-bit notice mask")
    return origin, prior, bisect_right(BANDS, age_days), mask


def load_model(path):
    """Accept either the published table or a reduced copy with just keys and probabilities."""
    result = {}
    with Path(path).open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t", strict=True):
            key = row["origin"], row["prior"], int(row["age_band"]), int(row["mask"])
            pair = tuple(float(row[name]) for name in ARMS)
            if key in result or not all(0 <= p <= 1 for p in pair):
                raise ValueError("Invalid or repeated committee probability")
            if not key[-1] and pair[0] != pair[1]:
                raise ValueError("Unexpected change without a notice")
            result[key] = pair
    if result.keys() != set(CELLS):
        raise ValueError("Incomplete committee probability table")
    return result


def probabilities(model, origin, prior, age_days, mask):
    """Return both estimates for one eligible week.

    Caller enforces eligibility, age since introduction as of Sunday and notice
    timing. Bits are hearing 1, markup 2 and other business 4. Known notice dates
    must be on or after introduction and before Sunday for the following week.
    """
    return dict(zip(ARMS, model[cell(origin, prior, age_days, mask)]))
