"""Synthetic hierarchy-auditor fixtures, with analytic coefficients and no fitting."""
from copy import deepcopy
from math import log
import unittest

try:
    import numpy as np
    from scripts import review_stage_hierarchy as audit
except ModuleNotFoundError as err:
    if err.name != "numpy":
        raise
    np = None


def row(kind="Budget", policy="Health", terms=None):
    return {"bill_type": kind, "policy": policy, "fine": [] if terms is None else terms}


@unittest.skipIf(np is None, "Numerical study requires NumPy")
class HierarchyReviewTests(unittest.TestCase):
    def test_missing_groups_and_zero_unseen_contribution(self):
        complete = row(terms=["term"])
        self.assertEqual(set(audit.memberships(complete, "hierarchy")),
                         {("type", "Budget"), ("policy", "Health"), ("cell", "Health", "Budget")})
        self.assertEqual(list(audit.memberships(complete, "type_only")), [("type", "Budget")])
        for kind in ("Unknown", "Other / unclear mechanism"):
            self.assertEqual(list(audit.memberships(row(kind), "hierarchy")), [("policy", "Health")])
            self.assertEqual(list(audit.memberships(row(kind, "Unknown"), "hierarchy")), [])
        names = {k: i for i, k in enumerate(audit.vocabulary([complete], "hierarchy"))}
        rows, keys = audit.offsets([row("X", "Y"), row("X")], names, "hierarchy")
        self.assertEqual(list(rows), [1])
        self.assertEqual(list(keys), [names[("policy", "Health")]])

    def test_training_only_detail_boundaries(self):
        group = [row(terms=["five", "four"]) for _ in range(4)] + [row(terms=["five"])]
        levels = audit.vocabulary(group, "specific")
        self.assertIn(("detail", "five"), levels)
        self.assertNotIn(("detail", "four"), levels)
        self.assertNotIn(("detail", "five"), audit.vocabulary(group, "hierarchy"))
        self.assertNotIn(("detail", "five"), audit.vocabulary(group, "type_only"))
        self.assertIn(("detail", "term"),
                      set(audit.memberships(row("Unknown", "Unknown", ["term"]), "specific")))
        for invalid in [["a", "a"], ["b", "a"], [" "], "term", [None]]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                audit.check_terms(invalid)

    def test_separation_across_targets_and_training_representatives(self):
        train = {k: [dict(id="hr1-115", family="old")] for k in audit.STAGES}
        test = {k: [dict(id="hr2-117", family="new"), dict(id="s4-118", family="new")]
                for k in audit.STAGES}
        audit.check_partitions(train, test)
        test["intro"][1]["family"] = "old"
        with self.assertRaises(ValueError):
            audit.check_partitions(train, test)
        test["intro"][1]["family"] = "new"
        train["intro"].append(dict(id="s8-116", family="old"))
        with self.assertRaises(ValueError):
            audit.check_partitions(train, test)

    def test_external_node_and_cross_title_link(self):
        links = [dict(id="s1-115", family="a", short_family="b", related=[]),
                 dict(id="hr3-118", family="b", related=["s88-114"]),
                 dict(id="hr8-119", family="c", related=["s88-114"]),
                 dict(id="hr17-119", family="d", related=[])]
        keys = audit.family_components(links)
        self.assertEqual(keys["s1-115"], keys["hr8-119"])
        self.assertNotEqual(keys["s1-115"], keys["hr17-119"])
        with self.assertRaises(ValueError):
            audit.family_components(links + links[:1])

    def test_grouped_percentiles_weight_bills_and_keep_pairs(self):
        fams = ["x", "x", "z", "m", "x"]
        data = np.array([[.1, .2, .3, .4], [.6, .1, .3, .2], [.9, .7, .2, .2],
                         [.1, .12, .03, .5], [.11, .7, .12, .73]])
        result = audit.score_intervals(fams, data, draws=151, seed=91)
        rng = np.random.default_rng(91)
        samples = []
        for index in rng.integers(3, size=(151, 3)):
            subset = [v for j in index for f, v in zip(fams, data) if f == sorted(set(fams))[j]]
            a, b, c, d = np.mean(subset, axis=0)
            samples.append([b-a, b-.98*a, c-a, b-c, d-a, d-b, d-.98*a])
        expected = np.percentile(samples, [2.5, 97.5], axis=0).T
        np.testing.assert_allclose([result[k] for k in audit.CONTRASTS], expected, atol=1e-14)
        with self.assertRaises(ValueError):
            audit.score_intervals([], [], 3, 4)

    def test_analytic_intercept_and_tamper_checks(self):
        # Two positives in six identical rows have an exact zero-gradient optimum.
        training = [dict(**row(terms=["term"]), y=i%3 == 0) for i in range(6)]
        for r in training:
            r["y"] = int(r["y"])
        holdout = [row("Unseen", "Unseen"), row(terms=["term"])]
        for arm in audit.ARMS[1:]:
            names = [list(k) for k in audit.vocabulary(training, arm)]
            params = [-log(2)] + [0.]*(len(names)+1)
            fit = dict(levels=names, support=[6]*len(names), gradient=0., iterations=4,
                       objective=log(3) - 2*log(2)/3, coef=params)
            def replay(candidate):
                return audit.check_arm(arm, candidate, training, holdout, np.zeros((6, 1)), np.zeros((2, 1)))
            values, norm, count = replay(fit)
            self.assertLess(norm, 1e-14)
            self.assertEqual(count, len(names))
            np.testing.assert_allclose(values, [1/3, 1/3], atol=1e-15)
            for key in ("levels", "support", "iterations", "objective", "gradient", "coef"):
                changed = deepcopy(fit)
                if key == "levels":
                    changed[key][0][0] = "invalid"
                elif key == "support":
                    changed[key][0] -= 1
                elif key == "coef":
                    changed[key][-1] = .001
                else:
                    changed[key] = 99
                with self.subTest(arm=arm, field=key), self.assertRaises(ValueError):
                    replay(changed)

    def test_frozen_interleaved_column_selection_and_identity(self):
        old = dict(columns=["x", "policy:area=Finance", "y"], mean=[1., 2., 3.], scale=[2., 1., 3.],
                   arms={"model": dict(keep=[0, 2], coef=[.1, .2, .3])})
        new = dict(columns=["x", "y"], mean=[1., 3.], scale=[2., 3.], sd=audit.SCALES, penalty=.005,
                   arms={a: {} for a in audit.ARMS})
        new["arms"]["current"] = dict(levels=[], coef=[.1, .2, .3])
        audit.align_design(old, new)
        new["arms"]["current"]["coef"][2] = .31
        with self.assertRaises(ValueError):
            audit.align_design(old, new)
        new["arms"]["current"]["coef"][2] = .3
        new["columns"][1] = "policy:area=Finance"
        with self.assertRaises(ValueError):
            audit.align_design(old, new)

    def test_empty_subgroup_cannot_claim_success(self):
        record = dict(id="resolve", n=0, events=0, train_n=1, train_events=1, families=0, coverage={},
                      sparse=True, single_class=True, draws=0, ci=None, intervals=None,
                      skill=None, specific_skill=None, practical_screen=False, specific_screen=False,
                      **{arm: None for arm in audit.ARMS})
        record["periods"] = [dict(congress=119, n=0, events=0, **{arm: None for arm in audit.ARMS})]
        self.assertEqual(audit.check_results(record, [], [119], [dict(y=1, **row())]), (0, 0.))
        record["specific_screen"] = True
        with self.assertRaises(ValueError):
            audit.check_results(record, [], [119], [dict(y=1, **row())])

    def test_one_row_can_contribute_three_details_and_both_main_effects(self):
        item = row(terms=["a", "b", "c"])
        levels = audit.vocabulary([item]*5, "specific")
        self.assertEqual(len(levels), 6)
        indices = {name: i for i, name in enumerate(levels)}
        rows, columns = audit.offsets([item, row(terms=["x"])], indices, "specific")
        self.assertEqual((sum(rows == 0), sum(rows == 1)), (6, 3))
        self.assertEqual(set(columns[rows == 0]), set(range(6)))

    def test_zero_current_loss_has_no_relative_skill(self):
        item = dict(id="s1-119", congress=119, family="f", observed=0,
                    p={a: 0. for a in audit.ARMS}, **row())
        metric = audit.old.metrics([item["id"]], [0], [0.])
        by_arm = {a: metric for a in audit.ARMS}
        data = dict(id="intro", n=1, events=0, families=1, train_n=1, train_events=1,
                    coverage={"policy": 1, "type": 1, "cell": 1}, sparse=True,
                    single_class=True, practical_screen=False, specific_screen=False,
                    skill=None, specific_skill=None, draws=10000, ci=[0., 0.],
                    intervals={k: [0., 0.] for k in audit.CONTRASTS}, **by_arm)
        data["periods"] = [dict(congress=119, n=1, events=0, **by_arm)]
        self.assertEqual(audit.check_results(data, [item], [119], [dict(y=1, **row())]), (14, 0))
        data["skill"] = 0
        with self.assertRaises(ValueError):
            audit.check_results(data, [item], [119], [dict(y=1, **row())])

    def test_strict_probability_and_gradient_checks(self):
        for number in (float("nan"), float("inf"), True, .001):
            with self.assertRaises(ValueError):
                audit.close(number, 0., "mutated")
        with self.assertRaises(ValueError):
            audit.score_intervals(["family"], [[.1, .2, .3, float("inf")]])
