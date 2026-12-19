"""Post-lock continuation constraints. No real cases or model estimation."""
from copy import deepcopy
from math import nextafter
import unittest

from scripts import review_priority_boundaries as audit


def affected_case():
    rows = [dict(family="a", observed=i % 2,
                 blocks={"notices": dict(posted=0, recent_post=0, current_week=0, next_week=0)},
                 p=dict(recommended=.9 if i % 2 else .1,
                        without_notices=nextafter(.9, 0) if i % 2 else nextafter(.1, 1))) for i in range(20)]
    item = dict(audit.difference_first(["a"]*20, rows), supported=True)
    return dict(cohort="historical", stage="intro_next", name="notices", item=item,
                estimate=0., ci=[0., 0.], train=[rows[0]], rows=rows)


class BoundaryTests(unittest.TestCase):
    def test_retains_both_directions_and_raw_intervals(self):
        data = affected_case()
        result = audit.exception(**data)
        self.assertTrue(result["producer"]["supported"])
        self.assertGreater(result["producer"]["ci"][0], 0.)
        self.assertFalse(result["independent"]["supported"])
        self.assertEqual(result["independent"]["ci"], [0., 0.])
        self.assertEqual(result["direction"], "producer only")
        self.assertEqual(result["difference_first"]["ci"], result["producer"]["ci"])

    def test_unrelated_comparisons_and_nonzero_features_fail(self):
        base = affected_case()
        for key, val in (("name", "season"), ("stage", "committee"), ("estimate", 5*audit.EPS),
                         ("ci", [0., 5*audit.EPS])):
            with self.subTest(key=key), self.assertRaises(ValueError):
                audit.exception(**dict(base, **{key: val}))
        for subset in ("train", "rows"):
            modified = deepcopy(base)
            modified[subset][0]["blocks"]["notices"]["posted"] = 1
            with self.assertRaisesRegex(ValueError, "Nonzero"):
                audit.exception(**modified)

    def test_wrong_probabilities_or_mislabeled_ci_cannot_pass(self):
        base = affected_case()
        modified = deepcopy(base)
        modified["rows"][-1]["p"]["recommended"] += .00001
        with self.assertRaisesRegex(ValueError, "roundoff"):
            audit.exception(**modified)
        for key, wrong in (("ci", [1e-20]*2), ("delta", 1e-20), ("supported", False)):
            modified = deepcopy(base)
            modified["item"][key] = wrong
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "reproduce"):
                audit.exception(**modified)
