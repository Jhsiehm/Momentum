import unittest

from scripts.replay_enactment_receipt import RECEIPT, ranking, replay, rows_from_receipt


class TestEnactmentReceipt(unittest.TestCase):
    def test_published_metrics_reconcile_after_rounding(self):
        expected = {
            117: {
                "baseline": (0.024605135149743, 0.109896824649975, 17.967344238900),
                "context": (0.023638166028822, 0.099422497734013, 18.584341380813),
                "rate": (0.025819992698670, 0.123175349363543, 19.158338119854),
                "milestone": (0.023973248836199, 0.108127650306348, 16.513191153347),
            },
            118: {
                "baseline": (0.017264267194285, 0.080102010459599, 21.700120645559),
                "context": (0.016958479930334, 0.075243602179661, 19.914506736540),
                "rate": (0.018579253613804, 0.093916220901318, 22.506988320888),
                "milestone": (0.016961244289102, 0.077282081579112, 19.898299040153),
            },
        }
        result = replay()
        for period, arms in expected.items():
            for arm, (brier, logloss, expected_count) in arms.items():
                scores = result["periods"][period]["arms"][arm]
                self.assertAlmostEqual(scores["brier"], brier, delta=1e-12)
                self.assertAlmostEqual(scores["log_loss"], logloss, delta=1e-12)
                self.assertAlmostEqual(scores["expected"], expected_count, delta=1e-9)
        self.assertFalse(result["independent_validation"])
        self.assertEqual(result["new_predictions"], 0)

    def test_changed_receipt_stops(self):
        with self.assertRaisesRegex(ValueError, "hash"):
            rows_from_receipt(RECEIPT.read_bytes() + b" ")

    def test_rank_ties_and_zero_events(self):
        rows = [dict(bill=bill, context=p, y=y) for bill, p, y in (
            ("a", 0.8, 1), ("d", 0.5, 0), ("c", 0.5, 1), ("b", 0.5, 0), ("e", 0.1, 1))]
        top = ranking(rows, "context", 2)
        self.assertEqual(top["selected"], ["a", "b"])
        self.assertEqual((top["minimum_hits"], top["maximum_hits"]), (1, 2))
        self.assertEqual(top["precision"], 0.5)
        self.assertAlmostEqual(top["recall"], 1 / 3)
        self.assertAlmostEqual(top["lift"], 5 / 6)
        empty = ranking([r for r in rows if r["y"] == 0], "context", 20)
        self.assertIsNone(empty["recall"])
        self.assertIsNone(empty["lift"])
