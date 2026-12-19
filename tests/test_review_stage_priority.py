"""Synthetic reviewer checks. No real data, parameter estimation or chronology changes."""
from copy import deepcopy
from datetime import date, timedelta
import json
from math import log
from pathlib import Path
import tempfile
import unittest

import numpy as np

from scripts import review_stage_priority as check


def bill(**changes):
    base = dict(congress=119, flags=[], chamber="House", intro="2026-09-12", committee=None,
                floor=None, first=None, second=None, house=None, senate=None, law=None)
    return {**base, **changes}


def sample(value):
    return dict(blocks={g: {"index": value} for g in check.ARMS["full"]})


class PriorityReviewTests(unittest.TestCase):
    def test_full_censoring_and_early_checkpoint(self):
        for day, valid in (("2026-07-02", False), ("2026-07-03", True),
                           ("2026-09-11", True), ("2026-09-12", False)):
            end = str(date.fromisoformat(day)+timedelta(days=90))
            row = dict(id="s2-119", congress=119, checkpoint=day, horizon=end)
            if valid:
                check.late_window(row)
            else:
                with self.assertRaises(ValueError):
                    check.late_window(row)
        self.assertIsNone(check.window(bill(intro="2026-11-27", committee="2026-11-28"), "short_intro"))
        self.assertIsNone(check.window(bill(intro="2024-12-20", congress=118), "short_intro"))
        self.assertEqual(check.window(bill(intro="2024-12-19", congress=118), "short_intro"),
                         ("2024-12-19", "2025-01-02", 0))

    def test_short_window_has_no_same_day_and_includes_last_day(self):
        self.assertIsNone(check.window(bill(committee="2026-09-12"), "short_intro"))
        self.assertEqual(check.window(bill(committee="2026-09-26"), "short_intro")[-1], 1)
        self.assertEqual(check.window(bill(committee="2026-09-27"), "short_intro")[-1], 0)
        self.assertEqual(check.window(bill(committee="2026-09-19", first="2026-10-03"), "short_committee"),
                         ("2026-09-19", "2026-10-03", 1))
        self.assertIsNone(check.window(bill(committee="2026-09-19", floor="2026-09-18"), "short_committee"))
        self.assertIsNone(check.window(bill(flags=["reserved number"]), "short_intro"))

    def test_day_30_ambiguous_boundaries_and_event_identity(self):
        for days, outcome in ((27, None), (30, None), (31, 1), (119, 1), (120, None), (121, 0)):
            item = bill(intro="2026-05-01", house=str(date(2026, 5, 1)+timedelta(days=days)))
            got = check.window(item, "day30")
            self.assertEqual(got[-1] if got else None, outcome)
        example = bill(intro="2026-08-01", house="2026-08-17", senate="2026-08-23",
                       first="2026-08-17", second="2026-08-23")
        self.assertEqual(check.window(example, "first")[-1], 1)
        self.assertEqual(check.window(example, "second")[-1], 0)
        self.assertIsNone(check.window(example, "resolve"))

    def test_later_family_exposure_crosses_targets(self):
        row = dict(id="hr1-119", family="a", prior_family="0", listed_family="1",
                   **dict.fromkeys(check.STAGES, "absent"))
        sibling = dict(row, id="s4-119", first="test", listed_family="0")
        unseen = dict(row, family="b", id="s2-119", listed_family="0")
        result = check.family_flags([row, sibling, unseen])
        self.assertEqual(result[row["id"]], ("a", False, True, True))
        self.assertEqual(result[unseen["id"]], ("b", False, False, False))
        with self.assertRaises(ValueError):
            check.family_flags([dict(row, prior_family="1"), sibling])
        with self.assertRaises(ValueError):
            check.family_flags([row, row])

    def test_omissions_are_nested_and_normalization_is_training_only(self):
        training = [sample(0), sample(2)]
        holdout = [sample(100)]
        holdout[0]["blocks"]["priority"]["novel"] = 8.
        for row in training+holdout:
            row["blocks"]["priority"]["constant"] = 1
        data = check.standardized(training, holdout)
        self.assertNotIn("priority:novel", data[0])
        self.assertEqual(data[2][data[0].index("priority:constant")], .1)
        expected = {"current": 0, "hierarchy": 0, "recommended": 5, "seasonal": 6, "full": 7,
                    "without_priority": 3, "without_schedule": 4, "without_notices": 4,
                    "without_coalition": 4, "without_season": 6}
        for name, width in expected.items():
            idx = [i for i, k in enumerate(data[0]) if k.split(":")[0] in check.ARMS[name]]
            fit = dict(extra_columns=[data[0][i] for i in idx], extra_mean=data[1][idx].tolist(),
                       extra_scale=data[2][idx].tolist())
            a, b = check.design_arm(name, fit, data, np.zeros((2, 1)), np.zeros((1, 1)))
            self.assertEqual((a.shape, b.shape), ((2, 1+width), (1, 1+width)))
            if width:
                self.assertEqual(max(b[0]), 99.)
                fit["extra_mean"][0] = .3
                with self.assertRaises(ValueError):
                    check.design_arm(name, fit, data, np.zeros((2, 1)), np.zeros((1, 1)))

    def test_no_unknown_blocks_or_nonfinite_features(self):
        for value in (None, float("nan"), float("inf"), "value"):
            with self.assertRaises(ValueError):
                check.extras(sample(value))
        bad = sample(.3)
        bad["blocks"]["label"] = {"event": 0}
        with self.assertRaises(ValueError):
            check.extras(bad)

    def test_frozen_interaction_and_unseen_offsets(self):
        model = dict(coef=[-1., 1., .2, .3, .5], levels=[["policy", "Trade"], ["type", "Grant"],
                                                       ["cell", "Trade", "Grant"]])
        items = [dict(policy="Trade", bill_type="Grant"), dict(policy="New", bill_type="Unknown")]
        p = check.frozen_predictions(model, items, np.array([[0.], [1.]]))
        np.testing.assert_allclose(p, [.5, .5])
        with self.assertRaises(ValueError):
            check.frozen_predictions(dict(model, coef=[0.]), items, np.ones((2, 1)))

    def test_short_logistic_score_equations(self):
        training = [dict(y=y) for y in (0, 1, 0, 1)]
        x = np.zeros((4, 1))
        model = dict(coef=[0., 0.], levels=[], gradient=0., objective=log(2))
        self.assertEqual(check.short_current(model, training, x), 0.)
        for changes in (dict(gradient=.001), dict(coef=[0., .001]), dict(objective=.123)):
            with self.assertRaises(ValueError):
                check.short_current(dict(model, **changes), training, x)

    def test_grouped_resampling_including_practical_and_omission_signs(self):
        labels = ["b", "a", "c", "c", "c"]
        rng = np.random.default_rng(42)
        loss = {name: rng.random(len(labels)) for name in check.ARMS}
        intervals = check.paired_intervals(labels, loss, check.COMPARISONS, seed=72, draws=137)
        draws = np.random.default_rng(72).integers(3, size=(137, 3))
        for label, (a, b, ratio) in check.COMPARISONS.items():
            means = []
            for sample_ids in draws:
                indexes = [i for j in sample_ids for i, key in enumerate(labels) if "abc"[j] == key]
                means.append(np.mean(ratio*loss[a][indexes] - loss[b][indexes]))
            np.testing.assert_allclose(intervals[label], np.percentile(means, [2.5, 97.5]), atol=1e-14)
        self.assertEqual(check.COMPARISONS["priority"], ("without_priority", "recommended", 1.))
        self.assertEqual(check.COMPARISONS["season_conditional"], ("without_season", "full", 1.))
        self.assertEqual(check.COMPARISONS["full_practical"], ("hierarchy", "full", .98))

    def test_empty_groups_cannot_show_a_screen_or_rates(self):
        item = dict(n=0, events=0, families=0, sparse=True, single_class=True, train_n=1, train_events=1,
                    arms=dict.fromkeys(check.ARMS), contrasts=dict.fromkeys(check.COMPARISONS),
                    full_screen=False, recommended_screen=False)
        self.assertEqual(check.verify_statistics(item, [], [dict(y=1)]), (0, 0.))
        for key in ("full_screen", "recommended_screen"):
            with self.assertRaises(ValueError):
                check.verify_statistics(dict(item, **{key: True}), [], [dict(y=1)])
        item["arms"]["current"] = {"accuracy": 0.}
        with self.assertRaises(ValueError):
            check.verify_statistics(item, [], [dict(y=1)])

    def test_lock_precedes_access_to_outcomes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaisesRegex(ValueError, "No forecast lock"):
                check.review(root)
            (root/"fit").mkdir()
            (root/"registration.json").write_text("{}")
            prediction = root/"fit"/"predictions.jsonl"
            prediction.write_text("locked")
            meta = dict(registration=check.old.file_hash(root/"registration.json"),
                        files={"prefix/fit/predictions.jsonl": check.old.file_hash(prediction)})
            (root/"forecast-lock.json").write_text(json.dumps(meta))
            check.check_lock(root)
            prediction.write_text("mutated")
            with self.assertRaisesRegex(ValueError, "lock drift"):
                check.check_lock(root)

    def test_positive_skill_clear_screen_and_detect_changed_metrics(self):
        # All cases have the same per-arm losses, so every family bootstrap draw is identical.
        train = [dict(y=0), dict(y=1)]
        errors = {arm: .25 for arm in check.ARMS}
        errors.update(current=.4, hierarchy=.3, recommended=.2, seasonal=.15, full=.1)
        rows = [dict(id=f"s{i}-119", family=str(i//3), observed=i%2,
                     p={arm: (1-e if i%2 else e) for arm, e in errors.items()}) for i in range(20)]
        report = dict(n=20, events=10, families=7, sparse=False, single_class=False,
                      train_n=2, train_events=1, full_screen=True, recommended_screen=True,
                      arms={}, contrasts={})
        for name in check.ARMS:
            report["arms"][name] = check.old.metrics([r["id"] for r in rows], [r["observed"] for r in rows],
                                                     [r["p"][name] for r in rows])
        for name, (base, candidate, ratio) in check.COMPARISONS.items():
            delta = ratio*errors[base]**2-errors[candidate]**2
            report["contrasts"][name] = dict(delta=delta, ci=[delta]*2, supported=delta>0.)
        n, peak = check.verify_statistics(report, rows, train)
        self.assertEqual(n, 26)
        self.assertLess(peak, 1e-14)
        for section, name, field in (("arms", "recommended", "top_hits"), ("contrasts", "season", "delta"),
                                     ("contrasts", "reciprocity", "supported")):
            changed = deepcopy(report)
            changed[section][name][field] = -1
            with self.assertRaises(ValueError):
                check.verify_statistics(changed, rows, train)

    def test_notice_cutoff_and_election_window(self):
        row = dict(congress=119, checkpoint="2026-09-08", horizon="2026-12-07", x={"age_days": 14})
        schedule = [(date(2026, 8, 24), date(2026, 9, 7)),
                    (date(2026, 9, 8), date(2026, 9, 14)),
                    (date(2026, 9, 9), date(2026, 9, 14))]
        season, postings = check.derived_blocks(row, schedule)
        self.assertEqual(sum(postings.values()), 0)
        self.assertEqual((season["pre_election"], season["fiscal_month"], season["fiscal_in_window"]), (1, 1, 1))
        self.assertAlmostEqual(season["post_election_share"], 34/90)
        schedule.append((date(2026, 8, 25), date(2026, 9, 7)))
        _, postings = check.derived_blocks(row, schedule)
        self.assertEqual(postings, dict(posted=1, recent_post=1, current_week=1, next_week=0))
        row.update(checkpoint="2026-11-03", horizon="2026-11-17")
        season, _ = check.derived_blocks(row, [])
        self.assertEqual((season["post_election"], season["pre_election"], season["post_election_share"]),
                         (0, 1, 1.))
        row.update(congress=117, checkpoint="2022-11-01", horizon="2022-11-15")
        season, _ = check.derived_blocks(row, [])
        self.assertAlmostEqual(season["post_election_share"], .5)
