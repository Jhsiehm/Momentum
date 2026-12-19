"""Synthetic bill-week boundary, partition, fitting, CI and reconstruction tests."""
from pathlib import Path
from unittest.mock import patch
import json
import math
import tempfile
import unittest

from scripts import agenda_weekly as a


class WeeklyTest(unittest.TestCase):
    def setUp(self):
        self.sunday = a.day("2025-01-05")

    def test_nonoverlapping_sundays_and_masks(self):
        sun = self.sunday
        self.assertEqual(a.sunday_of(sun), sun)
        self.assertEqual(a.sunday_of(sun+1), sun+7)
        self.assertEqual(a.sunday_of(sun+6), sun+7)
        notices = [(sun-2, sun+1, "hearing"), (sun-2, sun+1, "hearing"), (sun-1, sun+7, "markup"),
                   (sun, sun+5, "other"), (sun-3, sun+3, "other"), (sun+6, sun+8, "other")]
        self.assertEqual(dict(a.masks(sun-2, notices)), {sun: 3, sun+7: 4})
        self.assertEqual(dict(a.masks(sun, notices)), {sun+7: 4})
        with self.assertRaises(ValueError):
            a.masks(sun-1, [(sun+5, sun+5, "markup")])

    def test_work_day_versus_referral_and_future(self):
        s = self.sunday
        actions = [(s, "referral"), (s+7, "hearing"), (s+8, "order"), (s+10, "markup")]
        rows = list(a.weeks(s, 119, s+8, actions, [(s, s+7, "hearing")]))
        self.assertEqual(rows, [(s, ("referral", 0, 0), 1), (s+7, ("work", 0, 0), 1)])
        self.assertEqual(list(a.weeks(s, 119, s, actions, [])), [])
        self.assertEqual(list(a.weeks(s, 119, s+3, [(s+4, "order")], [])), [(s, ("none", 0, 0), 0)])
        self.assertEqual(list(a.weeks(s, 119, s+3, [(s, "order")], [])), [(s, ("work", 0, 0), 0)])
        self.assertEqual(list(a.weeks(s, 119, s+3, [(s+1, "referral")], [])), [(s, ("none", 0, 0), 0)])

    def test_complete_horizon_and_bands(self):
        self.assertEqual(list(a.weeks(a.day("2024-12-23"), 118, None, [], [])), [])
        self.assertEqual(len(list(a.weeks(a.day("2024-12-22"), 118, None, [], []))), 1)
        self.assertEqual(list(a.weeks(a.day("2026-12-06"), 119, None, [], [])), [])
        self.assertEqual(len(list(a.weeks(a.day("2026-11-29"), 119, None, [], []))), 1)
        s = self.sunday
        rows = list(a.weeks(s, 119, s+380, [], []))
        self.assertEqual([r[1][1] for r in rows[:3]], [0, 0, 1])
        self.assertEqual({r[1][1] for r in rows}, set(range(6)))

    def test_compact_does_not_observe_label(self):
        s = self.sunday
        features = [("none", 0, 0), ("none", 0, 0), ("work", 1, 0)]
        rows = [(s+7*i, x, i == 1) for i, x in enumerate(features)]
        expected = [(s, 2, features[0]), (s+14, 1, features[2])]
        self.assertEqual(list(a.compact(rows)), expected)
        self.assertEqual(list(a.compact((d, v, 0) for d, v, _ in rows)), expected)

    def test_family_exclusions(self):
        groups = {"a-115": "train", "b-116": "train", "c-115": "early", "d-117": "early",
                  "e-118": "pub", "f-117": "pub", "g-119": "only", "h-119": "only"}
        kept, audit = a.select({i: "date" for i in groups if i != "c-115"}, groups, {"f-117"})
        self.assertEqual([r[0] for r in kept], ["a-115", "g-119", "h-119"])
        self.assertEqual(audit["117"]["training_congress_family"], 1)
        self.assertEqual(audit["116"]["duplicate_training_family"], 1)

    def test_fallback_and_smoothing(self):
        t = {("hr", "none", 1, 0): (16, 2), ("s", "none", 1, 0): (12, 2),
             ("s", "none", 1, 3): (2, 2)}
        result = a.model(t)
        self.assertEqual(len(result), 288)
        for key in (("hr", "none", 1, 0), ("s", "none", 1, 4), ("hr", "work", 2, 0)):
            p, q, _, _, adjusted = result[key]
            self.assertEqual((p, adjusted), (q, 0))
        p, q, _, _, adjusted = result["s", "none", 1, 3]
        self.assertEqual(p, (4+100*.2)/114)
        self.assertEqual(q, (2+10*p)/12)
        self.assertEqual(adjusted, 1)

    def test_clusters_and_reconstruction(self):
        totals = a.Totals(True)
        totals.update("a", self.sunday, 2, {0}, .25, .5)
        totals.update("b", self.sunday, 2, {0}, .25, .5)
        report = totals.report()
        self.assertEqual(report["family_ci95"], [report["brier_delta"]]*2)
        self.assertAlmostEqual(report["week_ci95"][1], report["brier_delta"]+.25*1.96)
        self.assertEqual(report["base"]["misses"], 2)
        self.assertEqual(report["enhanced"]["false_alarms"], 2)
        self.assertEqual(report["enhanced"]["accuracy"], .5)
        self.assertIsNone(a.ci({"x": (2, .1)}, .05, 2))

    def test_registration_must_bind_exact_weekly_file(self):
        main = dict(version="stage-agenda-v1", image=a.IMAGE, release_eligible=False,
                    inputs={str(a.REG): "exact", "other": "incidental"})
        a.registered(main, "exact")
        with self.assertRaises(ValueError):
            a.registered(main, "incidental")
        with self.assertRaises(ValueError):
            a.registered(dict(main, release_eligible=True), "exact")

    def test_separate_fit_forecast_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, model, pred, results = [root/s for s in ("source", "model", "pred", "results")]
            for p in (source, model, pred, results):
                p.mkdir()
            with patch.multiple(a, SOURCE=source, MODEL=model, PRED=pred):
                (source/"train.tsv").write_text("origin\tprior\tage_band\tmask\tn\ty\n"
                                                "hr\tnone\t1\t0\t10\t1\nhr\tnone\t1\t1\t1\t1\n")
                a.fit(model)
                (source/"cases.tsv").write_text("\t".join(a.KEYS)+"\n"
                                                "hr1-119\th1\t2025-01-26\t2\thr\tnone\t1\t0\n"
                                                "hr1-119\th1\t2025-02-09\t1\thr\tnone\t1\t1\n")
                a.predict(pred)
                (source/"labels.tsv").write_text("id\tpositive_sundays\nhr1-119\t2025-02-02|2025-02-09\n")
                a.score(results)
                r = json.loads((results/"summary.json").read_bytes())["119"]
                self.assertEqual((r["all"]["n"], r["all"]["events"], r["named"]["events"]), (3, 2, 1))
                self.assertEqual([v["positive_offsets"] for v in a.table(results/"cases.tsv")], ["1", "0"])
                self.assertTrue(math.isfinite(r["all"]["base"]["logloss"]))


if __name__ == "__main__":
    unittest.main()
