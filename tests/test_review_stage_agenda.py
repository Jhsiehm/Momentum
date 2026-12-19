"""Synthetic no-fit agenda audit checks. No archive or experimental labels."""
import unittest
from datetime import date, timedelta
from math import log1p

import numpy as np

from scripts import review_stage_agenda as a


class AgendaAuditTests(unittest.TestCase):
    def test_transitive_dates_and_distinct_checkpoint_namespace(self):
        x, y, z = "2025-03-01", "2025-03-04", "2025-03-07"
        rows = [dict(dates=v, checkpoint=x) for v in ([z], [z, y], [x, y], [], [], ["2025-03-10"])]
        expected = ["d:"+x]*3 + ["c:"+x]*2 + ["d:2025-03-10"]
        self.assertEqual(a.components(rows), expected)
        self.assertEqual(a.components(rows[::-1]), expected[::-1])
        self.assertEqual(a.components([]), [])

    def test_elapsed_own_work_and_peer_windows(self):
        own, peer = "s1-119", "s2-119"
        intro, panel = "2025-01-03", "ssag00"
        inventory = [dict(id=i, panels=panel, intro=intro) for i in (own, peer)]
        check = date(2025, 5, 1)

        def event(i, age, k):
            return dict(id=i, panel=panel, day=str(check-timedelta(days=age)), kind=k)
        events = [event(own, 30, "hearing"), event(own, 14, "markup"), event(own, -1, "order"),
                  event(peer, 90, "order"), event(peer, 91, "hearing"), event(peer, 30, "markup"),
                  event(peer, 0, "hearing"), event(own, 0, "referral"), event(peer, 0, "referral")]
        evidence = a.Activity(inventory, events, [], [])
        out = evidence.values(own, str(check))
        meetings, batch = out["meetings"], out["batches"]
        self.assertEqual(meetings["work_days"], log1p(2))
        self.assertEqual(meetings["hearing_then_markup"], 1)
        self.assertEqual(meetings["markup_14"], 1)
        self.assertEqual(meetings["ordered_today"], 0)
        self.assertEqual(meetings["panel_days_90"], log1p(2))
        self.assertEqual(meetings["panel_hearing_days"], 0)
        self.assertEqual(meetings["other_bills_30"], log1p(1))
        self.assertEqual(batch["other_work"], log1p(1))
        self.assertEqual(batch["subreferral_cluster"], 1)
        self.assertEqual(batch["shared_meeting"], 0)
        self.assertNotIn("2025-05-01", evidence.dates[own])
        self.assertIn("2025-05-02", evidence.dates[own])

    def test_notices_visibility_and_clustering(self):
        i, panel = "hr42-118", "hsed00"
        inv = [dict(id=i, panels=panel, intro="2024-04-04")]
        notices = [dict(id=i, panel="HSED03", available=p, meeting=m, kind=k) for p, m, k in [
            ("2024-04-03", "2024-04-11", "other"), ("2024-04-04", "2024-04-19", "markup"),
            ("2024-04-05", "2024-04-12", "hearing"), ("2024-12-16", "2025-01-03", "other")]]
        agency = a.Activity(inv, [], notices, notices)
        self.assertEqual(agency.excluded["outside_bill_life"], 2)
        self.assertEqual(agency.dates[i], {"2024-04-19", "2024-04-12"})
        x = agency.values(i, "2024-04-05")["advance"]
        self.assertEqual([x[k] for k in ("named_7", "named_hearing", "named_markup", "panel_7", "panel_other")],
                         [0, 0, 1, 1, 1])
        self.assertEqual(agency.values(i, "2024-04-06")["advance"]["named_7"], 1)
        self.assertEqual(agency.values(i, "2024-04-12")["advance"]["named_hearing"], 0)
        self.assertEqual(agency.values(i, "2024-04-19")["advance"]["named"], 0)
        with self.assertRaises(ValueError):
            a.Activity(inv, [], [dict(notices[0], available="2024-04-11")], [])

    def test_training_only_constants_and_omissions(self):
        x = [dict(add=[2., 0., .02]), dict(add=[4., 0., .04])]
        test = [dict(add=[-50., 3., -5.])]
        train, held, mean, scale, variable = a.normalization(x, test, "add")
        np.testing.assert_allclose(mean, [3., 0., .03])
        np.testing.assert_allclose(scale, [1., .1, .1])
        np.testing.assert_equal(variable, [True, False, True])
        self.assertEqual(held[0, 1], 30.)
        self.assertEqual(train[0, 0], -1.)
        arm = dict(extra_columns=["a", "b"], extra_mean=[3., .03], extra_scale=[1., .1])
        a.arm_design(arm, ["a", "b"], mean[variable], scale[variable])
        with self.assertRaises(ValueError):
            a.arm_design(arm, ["b", "a"], mean[variable], scale[variable])

    def test_support_threshold_and_two_percent_rule(self):
        n = 20
        # Balanced classes, one distinct date and one family per row. Each
        # forecast has identical squared error across outcomes for each arm.
        train = [dict(y=0), dict(y=1)]
        rows = [dict(id=str(i), observed=i%2, date_block="d:"+str(i), extended="f"+str(i),
                     p={name: .5 if name in a.BASELINES else (.75 if i%2 else .25) for name in a.ARMS})
                for i in range(n)]
        report = dict(n=n, events=n//2, blocks=n, effective_blocks=float(n), families=n, largest_block=1,
                      sparse=False, train_n=2, train_events=1, agenda_screen=True, arms={}, contrasts={})
        for name in a.ARMS:
            report["arms"][name] = a.old.metrics([r["id"] for r in rows], [r["observed"] for r in rows],
                                                  [r["p"][name] for r in rows])
        for name, (first, second, fraction) in a.PAIRS.items():
            delta = fraction*report["arms"][first]["brier"]-report["arms"][second]["brier"]
            report["contrasts"][name] = dict(delta=delta, date_ci=[delta]*2, family_ci=[delta]*2,
                                               supported=delta > 1e-10)
        self.assertLess(a.summary_cell(report, rows, train, draws=25), 1e-12)
        report["contrasts"]["meetings"]["supported"] = True
        with self.assertRaises(ValueError):
            a.summary_cell(report, rows, train, draws=25)
        report["contrasts"]["meetings"]["supported"] = False
        report["contrasts"]["margin"]["family_ci"] = [-.4, .4]
        with self.assertRaises(ValueError):
            a.summary_cell(report, rows, train, draws=25)

    def test_empty_window_screen(self):
        record = dict(n=0, events=0, blocks=0, effective_blocks=0., largest_block=0, families=0,
                      sparse=True, train_n=1, train_events=0, arms=dict.fromkeys(a.ARMS),
                      contrasts=dict.fromkeys(a.PAIRS), agenda_screen=False)
        self.assertEqual(a.summary_cell(record, [], [dict(y=0)]), 0.)
        record["agenda_screen"] = True
        with self.assertRaises(ValueError):
            a.summary_cell(record, [], [dict(y=0)])
