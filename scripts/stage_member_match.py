"""Tightly matched descriptive sensitivity comparisons using only the two public case tables."""
from collections import defaultdict, Counter
import csv
from pathlib import Path
from hashlib import sha256
from fractions import Fraction

if __package__:
    from .stage_history_export import PUBLIC, save_bytes, tsv
else:
    from stage_history_export import PUBLIC, save_bytes, tsv

RULES = {"prior_passage": ("10% or more","No prior passage","agreement"),
         "agreement": ("95% or more","Below 90%","prior_passage")}
COMMON = ("congress","chamber","party","control","session","quarter","policy","chair")


def rows(name):
    with (PUBLIC / name).open(newline="") as src:
        yield from csv.DictReader(src, delimiter="\t")


def combined():
    lookup = {r["id"]: r for r in rows("prior-history.tsv")}
    if len(lookup) != 53182:
        raise ValueError("Missing eligible member records")
    for r in rows("opportunities.tsv"):
        if r["intro_90"] in ("1","0"):
            prev = lookup.pop(r["id"])
            if r["intro_90"] != prev["intro_90"] or r["sponsor"] != prev["sponsor"]:
                raise ValueError(r["id"])
            yield {**r, **prev}
    if lookup:
        raise ValueError("Incomplete case joins")


def compare(cases, measure):
    high, low, other = RULES[measure]
    cells = defaultdict(Counter)
    totals = defaultdict(Counter)
    for r in cases:
        bucket = {high:"high",low:"low"}.get(r[measure], "other")
        for c in (r["congress"], "All"):
            totals[c][bucket] += 1
        if bucket == "other":
            continue
        g = cells[tuple(r[k] for k in COMMON+(other,))]
        g[bucket] += 1
        g[bucket+"_events"] += int(r["intro_90"])
    for c, base in sorted(totals.items()):
        groups = [g for k,g in cells.items() if c == "All" or k[0] == c]
        matched = [g for g in groups if g["high"] and g["low"]]
        tally = Counter()
        for g in matched:
            tally.update(g)
        n = tally["high"]
        expected = sum((Fraction(g["low_events"] * g["high"],g["low"]) for g in matched),Fraction())
        yield dict(measure=measure, congress=c, other_bands=base["other"], strata=len(groups),
            supported=len(matched), high=n, high_events=tally["high_events"], unmatched_high=base["high"]-n,
            low=tally["low"], low_events=tally["low_events"], unmatched_low=base["low"]-tally["low"],
            high_rate=tally["high_events"]/n if n else None, low_weighted=float(expected/n) if n else None,
            gap_points=float(100*(tally["high_events"]-expected)/n) if n else None)


if __name__ == "__main__":
    result = [r for k in RULES for r in compare(combined(),k)]
    payload = tsv(result)
    save_bytes(PUBLIC / "member-match.tsv",payload)
    print(payload.decode(),sha256(payload).hexdigest())
