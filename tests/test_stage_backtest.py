"""Synthetic guards for the isolated stage proxy diagnostic."""
from pathlib import Path
import tempfile
import unittest

try:
    from engine import stage_backtest as sb
    import numpy as np
except ModuleNotFoundError as err:
    if err.name != "numpy":
        raise
    sb = None


def record(i,c=115):
    x = dict(chamber="House",party="D",alignment="Minority",other_alignment="Majority",
             control="H R / S D",chair="No",referrals=["hsju00"],month="01",days_left=500,
             age_days=0,previous_interval=None,prior_bills=5,prior_passed=1,prior_aligned=10,
             prior_compared=10,bipartisan=None,cosponsors=i,opposition=None,committee=0,
             floor=0,calendar=0,reported=0,actions=2,action_days=1,actions_30=2,recency=0)
    r = dict(id=f"hr{i}-{c}",stage="intro",family=f"{i}-{c}",congress=c,checkpoint="2021-01-03",
             horizon="2021-04-03",x=x,policy=None)
    if c<117:
        r["y"] = i % 2
    return r


@unittest.skipIf(sb is None,"Numerical study requires NumPy")
class TestStageBacktest(unittest.TestCase):
    def test_official_short_and_intermediary_family_links(self):
        rows = [dict(id="hr1-115",family="aa",short_family="x",related=[]),
                dict(id="s10-116",family="x",related=["s9-113"]),
                dict(id="hr11-118",family="b",related=["s9-113"])]
        self.assertEqual(len(set(sb.components(rows).values())),1)
        with self.assertRaises(ValueError):
            sb.components(rows+rows[:1])

    def test_no_label_in_prediction(self):
        r = record(1,117)
        sb.validate_rows([r],False)
        with self.assertRaises(ValueError):
            sb.validate_rows([dict(r,y=1)],False)
        with self.assertRaises(ValueError):
            sb.validate_rows([dict(r,horizon="2021-04-04")],False)
        with self.assertRaises(ValueError):
            sb.validate_rows([record(1),dict(record(2),family=record(1)["family"])],True)

    def test_checkpoint_allowlist_and_reporting(self):
        r = record(2)
        r["x"]["reported"] = 1
        r["stage"] = "day30"
        old = sb.features(r)
        r["x"].update(law=1,latest_action="passed",id="x")
        self.assertEqual(old,sb.features(r))
        self.assertEqual(old["core:reported"],1)
        self.assertEqual(old["activity:reported"],0)

    def test_no_test_statistics_or_categories(self):
        a,b = [record(1),record(2)],[record(3,117)]
        names,mean,scale,x,_ = sb.design(a,b)
        b[0]["policy"] = "An unseen category"
        b[0]["x"]["cosponsors"] = 300
        fields,m,s,xx,yy = sb.design(a,b)
        self.assertEqual(names,fields)
        for q,t in [(mean,m),(scale,s),(x,xx)]:
            np.testing.assert_array_equal(q,t)
        self.assertTrue((s>=.1).all())
        self.assertTrue(yy[0,fields.index("coalition:cosponsors")]>10)
        groups = [k.split(":")[0] for k in fields]
        arms = dict(sb.arms(groups))
        self.assertEqual(len(arms),12)
        for name,idx in arms.items():
            included = {groups[j] for j in idx}
            self.assertEqual("policy" in included,name=="policy")
            if name.startswith("without_"):
                self.assertNotIn(name[8:],included)

    def test_rate_reference_and_empty_cell(self):
        a,b = [record(1),record(2),record(3)],[record(2,117),record(3,118)]
        b[1]["x"]["chamber"] = "Senate"
        rate,p = sb.reference(a,b)
        self.assertEqual(rate,3/5)
        self.assertAlmostEqual(p[0],(2+5*((2+5*rate)/8))/8)
        self.assertAlmostEqual(p[1],rate)

    def test_convergence_and_class_metrics(self):
        x = np.array([[0.,0.],[0.,1.],[1.,0.],[1.,1.]])
        fit = sb.solve(x,np.array([0,0,1,1]))
        self.assertLessEqual(fit["gradient"],1e-7)
        self.assertGreater(fit["coef"][1],0)
        m = sb.metric(["b","a"],np.array([0,0]),np.array([.5,.5]))
        self.assertEqual(m["top_ids"],["a","b"])
        self.assertEqual(m["fp"],2)
        self.assertIsNone(m["positive_brier"])
        self.assertIsNone(m["recall"])
        with self.assertRaises(ValueError):
            sb.metric(["a"],np.array([1]),np.array([np.nan]))

    def test_bootstrap_whole_families_and_equal_period(self):
        rows = [record(1,117),record(2,118),record(3,118)]
        for r in rows:
            r["family"] = "same"
            r["p"] = {k:.4 for k in ["model","core","rate","baseline","policy"]+
                      ["without_"+g for g in sb.GROUPS]}
            r["p"]["model"] = .6
        v = sb.summarize("intro",{"n":2,"events":1},rows,np.array([1,0,0]),30)
        self.assertAlmostEqual(v["skill"],0)
        np.testing.assert_allclose(v["ci"],[0,0],atol=1e-15)
        self.assertEqual(v["bootstrap"]["families"],1)
        self.assertEqual(v["bootstrap"]["valid"],30)
        self.assertFalse(v["practical_screen"])
        self.assertTrue(v["single_class"])

    def test_manifest_fails_after_change(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sb.write(root/"output.json",[1,2])
            sb.freeze(root)
            sb.validate(root)
            (root/"output.json").write_text("[0]")
            with self.assertRaises(ValueError):
                sb.validate(root)
            with self.assertRaises(FileExistsError):
                sb.freeze(root)
