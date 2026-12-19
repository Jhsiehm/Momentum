"""Synthetic tests for the post-lock sample and independent event derivation."""
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch
import csv
import json
import tempfile
import unittest

from scripts import stage_priority_errors as review


class ErrorTraceTests(unittest.TestCase):
    def test_threshold(self):
        self.assertEqual(review.kind(.5, 0), "false_alarm")
        self.assertEqual(review.kind(.5, 1), "correct")
        self.assertEqual(review.kind(.499, 1), "miss")

    def test_independent_dates(self):
        r = dict(id="s88-119", congress=119, intro="2026-01-01", committee="2026-01-05",
                 floor="2026-01-15", house="2026-03-04", senate="2026-02-02", law="2026-05-17",
                 resolve="2026-04-03")
        for tag, start, target in (
                ("intro_next", r["intro"], r["committee"]), ("short_intro", r["intro"], r["committee"]),
                ("committee_next", r["committee"], r["floor"]), ("short_committee", r["committee"], r["floor"]),
                ("intro", r["intro"], r["senate"]), ("day30", "2026-01-31", r["senate"]),
                ("committee", r["committee"], r["senate"]), ("floor", r["floor"], r["senate"]),
                ("first", r["senate"], r["house"]), ("second", r["house"], r["law"]),
                ("resolve", r["resolve"], r["law"])):
            days = 14 if tag in review.SHORT else 90
            horizon = (date.fromisoformat(start)+timedelta(days=days)).isoformat()
            item = dict(stage=tag, checkpoint=start, days=days, horizon=horizon, observed=1)
            check = review.evidence(r, item)
            self.assertEqual(check["event_date"], target)
            self.assertEqual(check["date_check"], "match")
            self.assertIn("/senate-bill/88/all-actions", check["url"])

    def test_eligibility_and_window_boundary(self):
        r = dict(id="hr78-118", congress=118, intro="2024-01-01", committee=None, floor=None,
                 house="2024-01-15", senate=None, law=None, resolve=None)
        entry = dict(stage="short_intro", days=14, checkpoint=r["intro"], horizon="2024-01-15", observed=1)
        self.assertEqual(review.evidence(r, entry)["replay_y"], 1)
        self.assertEqual(review.evidence(dict(r, house=r["intro"]), entry)["date_check"], "disagreement")
        self.assertEqual(review.evidence(dict(r, house=None), entry)["date_check"], "disagreement")
        late = review.evidence(dict(r, house="2024-01-16"), dict(entry, observed=0))
        self.assertEqual(late["date_check"], "match")
        self.assertIn("after the horizon", late["interpretation"])
        day30 = dict(stage="day30", days=90, checkpoint="2024-01-31", horizon="2024-04-30", observed=1)
        self.assertEqual(review.evidence(dict(r, house="2024-04-30"), day30)["date_check"], "disagreement")

    def test_maximum_ties_and_empty_cells(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            cohorts = {"fresh": ("intro",), "historical": ("intro",)}
            summary = dict(version="stage-priority-v1", mode="retrospective", release_eligible=False, cohorts=[
                dict(id="fresh", stages=[dict(id="intro", n=3, arms={"full": dict(fn=3, fp=0)})]),
                dict(id="historical", stages=[dict(id="intro", n=0, arms={"full": None})])])
            (root/"summary.json").write_text(json.dumps(summary))
            with (root/"intro.tsv").open("w") as scores, (root/"locked").open("w") as locked:
                for i, p in (("3", .15), ("2", .1), ("1", .1)):
                    data = dict(id="hr"+i+"-119", stage="intro", cohort="fresh", checkpoint="2026-07-03",
                                congress=119, family="family"+i)
                    arms = dict(full=p, hierarchy=.1, recommended=.2)
                    row = dict(**data, **arms, horizon="2026-10-01", observed=1, full_error="miss",
                               full_squared=(1-p)**2)
                    locked.write(json.dumps(dict(data, p=arms))+"\n")
                    if i == "3":
                        writer = csv.DictWriter(scores, fieldnames=list(row), delimiter="\t")
                        writer.writeheader()
                    writer.writerow(row)
            with patch.multiple(review, RESULTS=root, LONG=("intro",), SHORT=(), COHORTS=cohorts,
                                pred=lambda tag: root/"locked"):
                rows = review.sample()
            self.assertEqual(len(rows), 4)
            self.assertEqual((rows[0]["id"], rows[0]["tied_at_max"]), ("hr1-119", 2))
            self.assertEqual(rows[1]["status"], "no errors of this kind")
            self.assertEqual([x["status"] for x in rows[2:]], ["no cases", "no cases"])


if __name__ == "__main__":
    unittest.main()
