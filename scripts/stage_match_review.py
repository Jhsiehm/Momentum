"""Recompute the member overlap table from only two public bill-level TSVs."""
import csv
import json
from math import isclose
from pathlib import Path
import sqlite3


BASE = Path("docs/operations/runs/2026-12-18-stage-cases")


def read(file):
    with (BASE / file).open(encoding="utf8", newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def review():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE bill (id TEXT PRIMARY KEY, sponsor, congress INT,
                chamber, party, control, session, quarter, policy, chair, outcome INT)""")
    db.executemany("""INSERT INTO bill VALUES
                  (:id, :sponsor, :congress, :chamber, :party, :control, :session, :quarter,
                   :policy, :chair, :intro_90)""",
                   (row for row in read("opportunities.tsv") if row["intro_90"] in ("0", "1")))
    db.execute("""CREATE TABLE prior (id TEXT PRIMARY KEY, sponsor, previous INT,
                prior_passage, agreement, outcome INT)""")
    db.executemany("""INSERT INTO prior VALUES
                   (:id, :sponsor, :previous_congress, :prior_passage, :agreement, :intro_90)""",
                   read("prior-history.tsv"))
    matched = db.execute("""SELECT COUNT(*) FROM prior JOIN bill USING (id,sponsor,outcome)
                           WHERE previous + 1 = congress""").fetchone()[0]
    if any(matched != db.execute("SELECT COUNT(*) FROM " + name).fetchone()[0]
           for name in ["bill", "prior"]):
        raise ValueError("Inconsistent bill, member, Congress or outcome")
    expected = {}
    for name, other, upper, lower in [
            ("prior_passage", "agreement", "10% or more", "No prior passage"),
            ("agreement", "prior_passage", "95% or more", "Below 90%")]:
        # In SQLite an aggregate FILTER retains NULL when no matching rows
        # exist. Counts identify overlap before computing the lower-group mean.
        sql = f"""
            WITH strata AS (
                SELECT congress, COUNT(*) AS total,
                    COUNT(*) FILTER (WHERE {name} = ?1) AS h,
                    COUNT(*) FILTER (WHERE {name} = ?2) AS l,
                    SUM(outcome) FILTER (WHERE {name} = ?1) AS he,
                    SUM(outcome) FILTER (WHERE {name} = ?2) AS le
                FROM bill JOIN prior USING (id,sponsor,outcome)
                WHERE (?3 = 'All' OR congress = ?3)
                GROUP BY congress, chamber, party, control, session, quarter, policy,
                         chair, {other}
            )
            SELECT SUM(total-h-l) AS other_bands, SUM(h+l > 0) AS strata,
                   SUM(h*l > 0) AS supported,
                   SUM(h) FILTER (WHERE l > 0) AS high,
                   SUM(he) FILTER (WHERE l > 0) AS high_events,
                   SUM(h) FILTER (WHERE l = 0) AS unmatched_high,
                   SUM(l) FILTER (WHERE h > 0) AS low,
                   SUM(le) FILTER (WHERE h > 0) AS low_events,
                   SUM(l) FILTER (WHERE h = 0) AS unmatched_low,
                   TOTAL(1.0 * h * le/l) AS weighted_events
            FROM strata"""
        for period in [115, 116, 117, 118, "All"]:
            row = dict(db.execute(sql, (upper, lower, period)).fetchone())
            row["high_rate"] = row["high_events"] / row["high"]
            row["low_weighted"] = row.pop("weighted_events") / row["high"]
            row["gap_points"] = 100 * (row["high_rate"] - row["low_weighted"])
            expected[name, str(period)] = row
    cells = 0
    for reported in read("member-match.tsv"):
        key = (reported.pop("measure"), reported.pop("congress"))
        recomputed = expected.pop(key)
        if reported.keys() != recomputed.keys():
            raise ValueError(("Unexpected columns", key))
        for field, value in recomputed.items():
            if not isclose(value, float(reported[field]), abs_tol=1e-12, rel_tol=1e-12):
                raise ValueError((key, field, value, reported[field]))
            cells += 1
    if expected:
        raise ValueError(("Missing rows", list(expected)))
    return {"matched_bills": matched, "numeric_cells": cells, "status": "reconciled"}


if __name__ == "__main__":
    print(json.dumps(review(), sort_keys=True))
