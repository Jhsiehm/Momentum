"""Synthetic only. These tests need no source, model or outcome archive."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from scripts import review_committee_recall as review


class Verification(unittest.TestCase):
    def test_temporal_boundaries(self):
        sun = review.ordinal("2026-01-04")
        work = [(sun,"referral"),(sun+7,"markup"),(sun+13,"hearing")]
        notices = [(sun-1,sun+7,1),(sun-2,sun+1,1),(sun-1,sun+1,4),
                   (sun,sun+1,2), (sun-4,sun+1,2), (sun+1,sun+8,2)]
        # Saturday and Monday notices, Sunday exclusion, pre-introduction exclusion, full horizon,
        # and exact terminal day. Each notice kind counts only once.
        values = list(review.weeks(sun-3,sun+14,sun+13,work,notices))
        self.assertEqual(values,[(sun,"referral",0,5,1),(sun+7,"work",0,2,1)])
        self.assertEqual(list(review.weeks(sun-3,sun+13,sun+12,work,notices)),values[:1])
        self.assertEqual(list(review.weeks(sun-3,sun+14,sun+12,work,notices))[-1][-1],0)
        self.assertEqual(list(review.weeks(sun,sun+13,sun,work,notices)),[])
        self.assertEqual(list(review.weeks(sun,sun+7,sun+8,[(sun+4,"referral")],[])),[(sun,"none",0,0,0)])

    def test_age_and_checkpoint(self):
        sun = review.ordinal("2026-01-04")
        values = list(review.weeks(sun,sun+400,sun+365,[],[]))
        self.assertEqual(values[0][0],sun)
        self.assertEqual([values[i][2] for i in (0,1,2,6,13,26,52)],[0,0,1,2,3,4,4])
        self.assertEqual(next(review.weeks(sun+1,sun+14,sun+14,[],[]))[0],sun+7)

    def test_recursive_identity_missing_and_zero_mask(self):
        key = ("s","work",1,2)
        counts = {key:(2,1),("hr","work",1,2):(3,3),("s","none",4,1):(5,0),("s","none",4,0):(200,200)}
        p = (4+.5)/11
        mask = (4+20*p)/25
        chamber = (1+20*mask)/22
        state = (1+10*chamber)/12
        self.assertAlmostEqual(review.hierarchy(counts,key),(1+10*state)/12)
        self.assertAlmostEqual(review.hierarchy(counts,("s","none",2,2)),chamber)
        self.assertEqual(review.hierarchy(counts,("s","none",2,7)),p)
        with self.assertRaises(ValueError):
            review.hierarchy(counts,("s","none",2,0))

    def test_offsets(self):
        self.assertEqual(review.offsets("NA",2),set())
        self.assertEqual(review.offsets("0|2",3),{0,2})
        for bad in ("0|0","1|0","-1","3"):
            with self.assertRaises(ValueError):
                review.offsets(bad,3)

    def test_budget_ties_and_short_week(self):
        days = np.array([4,2,4,4,2,4])
        ids = np.array([5,3,7,0,1,2])
        p = np.array([.25,.1,.5,.25,.1,.25])
        rank, weeks = review.ranks(days,ids,p)
        self.assertEqual(rank.tolist(),[4,2,1,2,1,3])
        self.assertEqual(review.boundary(p[weeks[1]],2),
                         dict(n=4,alerts=2,boundary_p=.25,tie_pool=3,tie_selected=1,tied=1))
        self.assertEqual(review.boundary(p[weeks[0]],5),
                         dict(n=2,alerts=2,boundary_p=.1,tie_pool=2,tie_selected=2,tied=0))

    def test_ratio_covariance_and_zero_contribution_cluster(self):
        y = np.array([1,1,0])
        a,b = np.array([0,1,0]),np.array([1,1,0])
        parts = review.paired([np.array([0,1,2]),np.array([0,0,0])],(a,y),(b,y))
        margin = 1.96*np.sqrt(3/16)
        self.assertEqual(parts["estimate"],.5)
        np.testing.assert_allclose(parts["week_ci95"],[.5-margin,.5+margin])
        self.assertIsNone(parts["family_ci95"])
        missing = review.paired([y,y],(a,np.zeros(3)),(b,y))
        self.assertTrue(all(x is None for x in missing.values()))

    def test_calibration_and_empty_bins(self):
        p = np.array([0.,.001,.25,.9,1.])
        y = np.array([0,1,0,1,1])
        result = review.calibration(y,p)
        self.assertEqual([slot["n"] for slot in result["bins"]],[1,1,0,0,0,0,1,0,0,2])
        self.assertEqual(result["bins"][-1]["rate"],1.)
        self.assertIsNone(result["bins"][3]["mean_p"])
        self.assertAlmostEqual(result["ece"],(.999+.25+.1)/5)
        stats = review.scores(y,p>=.25,2,1)
        self.assertEqual((stats["tp"],stats["tn"],stats["fp"],stats["fn"]),(2,1,1,1))
        self.assertEqual(stats["per_week"],1.5)

    def test_saved_claims_and_duplicate_fields(self):
        for result in ({"k":1.1},{"k":float("nan")},{"x":1.},{"k":True}):
            with self.assertRaises(ValueError):
                review.same(result,{"k":1.})
        with TemporaryDirectory() as temp:
            path = Path(temp)/"tmp"
            path.write_text('{"a": 1,"a": 2}')
            with self.assertRaises(ValueError):
                review.load(path)
            path.write_text("k\tk\n1\t2\n")
            with self.assertRaises(ValueError):
                list(review.records(path))

    def test_error_slots_and_probability_ties(self):
        rows = np.zeros(4,dtype=review.DT)
        rows["day"] = [1,3,2,2]
        rows["bill"] = [2,1,1,3]
        rows["y"] = [1,1,1,0]
        rows["pooled"] = [.01,.01,.01,.95]
        rows["base"] = [.03,.03,.03,.9]
        flags = {"pooled":{"p50":rows["pooled"] >= .5,"top20":np.array([1,0,0,1],dtype=bool)},
                 "expanded108":{"top20":np.array([0,1,0,1],dtype=bool)}}
        all_slots = list(review.extremes(rows,flags))
        self.assertEqual(all_slots[0],("p50","miss",3,3,2))
        self.assertEqual(all_slots[-2:], [("top20","recovered",1,1,0),("top20","lost",1,1,1)])


if __name__ == "__main__":
    unittest.main()
