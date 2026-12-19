"""Regression tests for policy grouping, uncertainty and the two comparison populations."""
import unittest
from scripts import stage_policy_atlas as atlas


def bill(i, **values):
    row = dict(id=f"hr{i}-115", congress="115", family=str(i), chamber="House", intro="2017-01-06",
               first="", second="", committee="", floor="", law="", resolve="", policy="Health",
               bill_type="Study", industry="Medicine", sector="Testing", topics="A | B",
               referrals="a | b")
    row.update(values)
    row["stop"] = atlas.stop(atlas.outcomes(row))
    return row


class PolicyAtlasTests(unittest.TestCase):
    def test_progression_and_stop(self):
        for i, updates in enumerate(({}, {"floor": "x"}, {"first": "x"}, {"first": "x", "second": "x"},
                                      {"first": "x", "second": "x", "law": "x"})):
            row = bill(i, **updates)
            self.assertEqual(row["stop"], atlas.STOPS[i])
            self.assertEqual(sum(atlas.outcomes(row)), i)
        self.assertEqual(bill(1, committee="x")["stop"], "before_passage")

    def test_duplicate_topics_and_referrals_do_not_multiply(self):
        labels = list(atlas.groups(bill(1, topics="A | A | B", referrals="a | a")))
        self.assertEqual(len(labels), len(set(labels)))
        self.assertIn(("policy_topic", "Health", "B"), labels)
        self.assertIn(("sector", "Medicine", "Testing"), labels)
        self.assertEqual(sum(k[0] == "referral" for k in labels), 1)

    def test_exclusions_for_ranking(self):
        for name in ("Unknown", "Other tax or revenue change", "Arts — general", "Health — mixed"):
            self.assertFalse(atlas.eligible("sector", "Health", name, [50]*4, 100))
        self.assertTrue(atlas.eligible("sector", "Health", "Drug safety", [50]*4, 100))
        self.assertFalse(atlas.eligible("sector", "Health", "Drug safety", [29, 99, 99, 99], 200))
        self.assertFalse(atlas.eligible("topic", "", "Drug safety", [50]*4, 99))

    def test_quarters_and_indirect_comparison(self):
        self.assertEqual(atlas.cell(bill(1, intro="2019-01-02"))[-1], 8)
        items = {1: bill(1, first="x"), 2: bill(2, policy="Other"),
                 3: bill(3, policy="Other", chamber="Senate")}
        result = list(atlas.historical(items))
        health = next(r for r in result if r["dimension"] == "policy" and r["category"] == "Health")
        self.assertEqual(health["origin_gap"], .5)
        overall = next(r for r in result if r["dimension"] == "all")
        self.assertAlmostEqual(overall["origin_gap"], 0)
        self.assertEqual(overall["n"], 3)
        self.assertEqual(overall["stop_no_movement"], 2)

    def test_families_and_interval(self):
        rows = [bill(1), bill(2, family="1"), bill(3), bill(4, family="3")]
        self.assertAlmostEqual(atlas.family_se(rows, [1, 1, 0, 0], .5), .5)
        self.assertEqual(atlas.family_se(rows, [0]*4, 0), "")
        self.assertEqual(atlas.family_se(rows[:2], [0, 1], .5), "")
        lo, hi = atlas.wilson(10, 100)
        self.assertAlmostEqual(lo, .0552291370606751)
        self.assertAlmostEqual(hi, .17436566150491345)
