"""Regression checks for reporting and byte-for-byte public replay."""
from hashlib import sha256
import unittest

from engine import expanded_agenda as model, stage_backtest as v1
from scripts import expanded_report as report, replay_expanded_public as public


def example(n):
    return dict(id=f"hr{n}-119", stage="intro", observed="1", congress="119", candidate="0.01",
                frozen="0.7", checkpoint="2025-01-03", horizon="2025-04-03")


def record(n, when="2025-04-03"):
    return dict(id=f"hr{n}-119", intro="2025-01-03", house=when, senate=None, committee=None,
                floor=None, resolve=None, law=None, sponsor="Example")


class Reporting(unittest.TestCase):
    def test_review_boundary_and_absent(self):
        self.assertEqual(report.review(example(1), record(1))["review"], "inside horizon")
        empty = dict(example(1), observed="0")
        self.assertEqual(report.review(empty, record(1, "2025-04-04"))["review"], "outside horizon")
        self.assertEqual(report.review(empty, record(1, None))["review"], "absent in snapshot")
        self.assertEqual(report.review(example(1), record(1, None))["review"], "DISAGREEMENT")

    def test_largest_error_tie_and_shortage(self):
        rows = [example(22), example(11), dict(example(77), candidate=".3")]
        raw = {r["id"]: record(n) for r,n in zip(rows, (22, 11, 77))}
        miss, alarm = report.error_slots("119_unscored", "intro", rows, raw)
        self.assertEqual((miss["id"], miss["pool"]), ("hr11-119", 3))
        self.assertEqual((alarm["id"], alarm["pool"]), ("NA", 0))
        self.assertEqual(set(miss), set(alarm))

    def test_groups_allow_several_panels(self):
        r = example(1)
        r.update(policy="Agriculture",bill_type="Spending")
        groups = list(report.categories("119", "intro", [r], {r["id"]: dict(party="I", chamber="House")},
                      {r["checkpoint"]: dict(house_control="D", senate_control="R")},
                      {r["id"]: dict(panels=["hsju00","hsag00"], values={})}))
        self.assertEqual(len(groups), 8)
        self.assertTrue(all(g["sparse"] and g["gain"] < 0 for g in groups))
        self.assertIn("H D / S R", [g["level"] for g in groups])

    def test_stream_replay_and_tampering(self):
        r = dict(example(1), rolling_index=0, limited=".02", rolling=".03")
        item = dict(id=r["id"], stage="intro", p={k: float(r[k]) for k in model.ROLLING})
        expected = sha256((v1.encode(item)+"\n").encode()).hexdigest()
        self.assertEqual(report.verify_stream([r], "rolling", "intro", expected), expected)
        public.stream([public.convert(dict(r, seen="0", meeting_dates="NA",
            **{k:"NA" for k in model.EARLY}))], "intro", "rolling", expected)
        with self.assertRaises(ValueError):
            report.verify_stream([dict(r, limited=".04")], "rolling", "intro", expected)
