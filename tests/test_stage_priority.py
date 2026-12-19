"""No government rows, evaluation labels or prior model files are needed here."""
from datetime import date
from unittest import TestCase, skipIf

try:
    import numpy as np
    from engine import stage_priority as model, stage_priority_analysis as analysis
    from scripts.stage_priority_inputs import calendar, notices
    from scripts.stage_priority_source import short_window, forward_window
except ModuleNotFoundError as e:
    if e.name != "numpy":
        raise
    np = None


@skipIf(np is None, "NumPy experiment")
class PriorityTests(TestCase):
    def test_time_proxy(self):
        for year, day in ((2018, 6), (2020, 3), (2022, 8), (2024, 5), (2026, 3)):
            self.assertEqual(calendar(date(year, 11, day), 14)["post_election"], 0)
            self.assertEqual(calendar(date(year, 11, day+1), 14)["post_election"], 1)
            self.assertEqual(calendar(date(year, 11, day-1), 14)["post_election_share"], 13/14)
            self.assertEqual(calendar(date(year-1, 12, 10), 14)["post_election"], 0)
        self.assertEqual(calendar(date(2026, 9, 16), 14)["fiscal_in_window"], 1)

    def test_notice_strictly_before(self):
        cutoff, week = date(2026, 11, 9), date(2026, 11, 16)
        r = dict(x=dict(age_days=3))
        for day in (5, 9, 10):
            self.assertEqual(sum(notices(r, cutoff, [(date(2026, 11, day), week)]).values()), 0)
        self.assertEqual(notices(r, cutoff, [(date(2026, 11, 6), week)]),
                         dict(posted=1, recent_post=1, current_week=0, next_week=1))

    def test_short_eligibility(self):
        r = dict(intro="2026-11-26", flags=[], congress=119, committee=None, floor=None, first="2026-12-10")
        self.assertEqual(short_window(r, "short_intro"), ("eligible", r["intro"], r["first"], 1))
        self.assertEqual(short_window(dict(r, first="2026-12-11"), "short_intro")[-1], 0)
        self.assertEqual(short_window(dict(r, intro="2026-11-27"), "short_intro")[0], "incomplete")
        self.assertEqual(short_window(dict(r, first=r["intro"]), "short_intro")[0], "same day or earlier")
        self.assertEqual(forward_window(r, "intro_next")[0], "incomplete")
        self.assertEqual(forward_window(dict(r, intro="2026-06-20", chamber="House", house=None), "day30")[1], "2026-07-20")

    @staticmethod
    def case(i):
        x = dict(cosponsors=2, age_days=0, chamber="House", days_left=388, month="01", previous_interval=None,
                 party="D", alignment="Majority", other_alignment="Minority", control="D/R", chair="No",
                 referrals=[], prior_bills=4, prior_passed=1, prior_compared=7, prior_aligned=5, opposition=0,
                 bipartisan=0, actions=1, action_days=1, actions_30=1, recency=0, committee=0, calendar=0,
                 reported=0, floor=0)
        return dict(id=str(i), family=str(i), policy="A", bill_type="B", congress=115, stage="short_intro",
                    checkpoint="2018-05-01", x=x,
                    blocks={group: {"value": int((i+1) % (j+2))} for j, group in enumerate(model.GROUPS["full"])})

    def test_new_arms_and_sensitivity(self):
        train = [dict(self.case(i), y=i % 2) for i in range(24)]
        held = [self.case(i) for i in range(24, 28)]
        fitted, p = model.estimate("short_intro", train, held, None)
        self.assertEqual(len(fitted["arms"]), 10)
        for name, arm in fitted["arms"].items():
            self.assertLessEqual(arm["gradient"], 1e-7)
            self.assertEqual(set(arm["extra_columns"]), {g+":value" for g in model.GROUPS[name]})
        obs = [dict(full=float(value), observed=i % 2) for i, value in enumerate(p["full"])]
        vals = list(analysis.sensitivities(held, obs, fitted))
        self.assertEqual(len(vals), 6)
        self.assertGreater(next(r for r in vals if r["variable"] == "priority:value")["brier_reduction"], 0.)
        with self.assertRaises(ValueError):
            model.estimate("short_intro", train, [dict(held[0], y=1)], None)
        with self.assertRaises(ValueError):
            model.estimate("short_intro", train, [dict(held[0], family="0")], None)

    def test_matched_exposure(self):
        rows = [self.case(i) for i in range(6)]
        for i, r in enumerate(rows):
            r["blocks"]["reciprocity"].update(rolling_mutual_share=int(i < 2))
        rows[4]["checkpoint"] = "2018-01-01"
        rows[5]["x"]["cosponsors"] = 0
        cases = [dict(observed=y) for y in (0, 0, 1, 0, 0, 0)]
        v = analysis.matched(rows, cases, "rolling_mutual_share")
        self.assertEqual((v["exposed"], v["controls"], v["matched_controls"]), (2, 3, 2))
        self.assertEqual(v["difference"], .5)
        self.assertIsNone(analysis.matched(rows[:2], cases[:2], "rolling_mutual_share")["difference"])

    def test_paired_orientation_and_empty(self):
        y = np.array([0, 1]*10)
        p = {k: np.full(20, .5) for k in model.GROUPS}
        p["recommended"] = y.copy()
        results = model.compare([str(i//2) for i in range(20)], y, p, 100)
        self.assertTrue(results["priority"]["supported"])
        self.assertEqual(results["recommended"]["ci"], [.25, .25])
        self.assertAlmostEqual(results["recommended_practical"]["delta"], .245)
        self.assertFalse(results["season"]["supported"])
        z = model.summarize([], dict(stage="first", train_n=3, train_events=2), 100)
        self.assertIsNone(z["arms"]["full"])
        self.assertTrue(z["sparse"])
        self.assertFalse(z["recommended_screen"])
