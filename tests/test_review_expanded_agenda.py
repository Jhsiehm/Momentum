"""Synthetic cases only. Do not open study labels or call any model optimizer."""
from datetime import date, timedelta
from hashlib import sha256
from math import log1p
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from scripts import review_expanded_agenda as r


class ExpandedAgendaReviewTests(unittest.TestCase):
    def test_no_family_leak_and_latest_representative(self):
        cases = {"hr1-109": ("x","train",1,None), "hr1-113": ("x","train",1,None),
                 "hr2-113": ("x","train",1,None), "hr9-116": ("x","train",1,None),
                 "hr2-111": ("past","train",1,None), "hr8-114": ("past","train",1,"2016-07-31"),
                 "hr9-114": ("sep","train",1,"2016-08-01"), "hr4-114": ("late","train",1,"2016-12-19"),
                 "hr5-114": ("other","train",1,"2016-12-20"), "hr1-118": ("middle","test",1,None),
                 "hr3-119": ("last","test",0,None)}
        selected = r.selection(cases, {"past","sep","late","other"})
        picked = min(("hr1-113","hr2-113"), key=lambda i: sha256(("stage-proxy-v1\n"+i).encode()).hexdigest())
        self.assertEqual(selected["early"], {picked})
        self.assertEqual(selected["past"], {"hr9-114","hr4-114"})
        self.assertEqual(selected["static"], {"hr9-116","hr8-114","hr9-114","hr4-114","hr5-114"})
        self.assertEqual(selected["rolling"], selected["static"] | {"hr1-118"})
        self.assertEqual(selected["final"], {"hr3-119"})
        self.assertEqual(selected["test"], selected["final"] | {"hr1-118"})
        with self.assertRaises(ValueError):
            r.selection(dict(cases, **{"hr4-119":("x","test",0,None)}),{"past"})

    def test_sparse_matrices_and_clipping_only_margins(self):
        rows = [dict(values={"old:x":1,"margin:y":-1,"expanded:z":.04,"prior:f":1,"timing:k":4}),
                dict(values={"margin:y":1,"timing:k":4})]
        test = [dict(values={"old:x":20,"margin:y":4,"expanded:z":.42,"timing:k":2,"testonly:f":1})]
        spec = dict(columns=["expanded:z","margin:y"],mean=[.02,0],scale=[.1,1],low=[0,-1],high=[.04,1])
        train, held, count = r.design(rows,test,"candidate",spec)
        self.assertEqual(count,1)
        np.testing.assert_allclose(train, [[.2,-1.],[-.2,1.]])
        np.testing.assert_allclose(held, [[4.,1.]])
        self.assertTrue(r.include("old:x","limited"))
        self.assertFalse(r.include("expanded:z","limited"))
        self.assertFalse(r.include("margin:y","rolling"))
        self.assertTrue(r.include("margin:senate_tie","candidate"))
        for arm in r.STATIC+r.ROLLING:
            self.assertFalse(r.include("margin:senate_full_tie",arm))
        self.assertFalse(r.include("prior:x","coverage"))
        self.assertEqual(r.training_subset([dict(congress=c) for c in range(108,114)], "early", "coverage"),
                         [dict(congress=112),dict(congress=113)])
        with self.assertRaises(ValueError):
            r.design(rows,test,"candidate",dict(spec, high=[.42,4]))

    def test_organizational_alignment_and_tie_flags(self):
        counts = dict(house_d="217",house_r="218",house_vacant="0",house_unattached="0",house_control="R",
                      senate_d="49",senate_r="49",senate_vacant="2",senate_unattached="0",senate_control="D")
        row = r.politics(dict(party="D",chamber="Senate"),counts)
        self.assertEqual(row["control:alignment=Majority"],1.)
        self.assertEqual(row["control:other_alignment=Minority"],1.)
        self.assertEqual((row["margin:senate_tie"],row["margin:senate_full_tie"],row["margin:house_edge"]),
                         (1,0,-1))
        independent = r.politics(dict(party="I",chamber="House"),counts)
        self.assertEqual((independent["control:alignment=Other"],independent["margin:house_edge"]),(1.,0))
        with self.assertRaises(ValueError):
            r.politics(dict(party="R",chamber="House"),dict(counts,house_d="218"))

    def test_no_future_panel_or_same_day_notice(self):
        stamp, bid = "2025-03-18","s1-119"
        inv = [dict(id=bid,panels="ssag00",intro="2025-03-01")]
        events = [dict(id=bid,day=d,kind="referral",panel=p) for d,p in
                  (("2025-03-18","ssju00"),("2025-03-19","ssbu00"))]
        activity = r.legacy.Activity(inv,events,[],[])
        named = [dict(id=bid,available=d,meeting=m,kind=k) for d,m,k in [
            ("2025-03-18","2025-03-22","markup"),("2025-03-17","2025-04-01","other"),
            ("2025-02-28","2025-03-20","hearing")]]
        panels = [dict(panel=p,available="2025-03-10",meeting="2025-03-24",kind=k) for p,k in
                  (("SSJU03","hearing"),("ssbu00","markup"),("ssag00","other"))]
        expanded = r.legacy.Activity(inv,[],named,panels)
        x = r.notice_values(activity,expanded,bid,stamp)
        self.assertEqual([x[k] for k in ("panel_hearing","panel_other","panel_markup","panel_days")],
                         [1,1,0,log1p(1)])
        self.assertEqual([x[k] for k in ("named_7","named_other","named_markup","named_hearing")],[0,1,0,0])
        self.assertEqual(expanded.dates[bid],{"2025-03-22","2025-04-01"})

    def test_date_and_family_replay_and_two_percent_screen(self):
        rows = [dict(id=str(i),observed=i%2,checkpoint=str(date(2025,1,4)+timedelta(days=i)),dates=[],
                     family=str(i),congress=119,seen=i%2,
                     p={k: (.75 if i%2 else .25) if k == "candidate" else .5 for k in r.STATIC+r.ROLLING})
                for i in range(20)]
        self.assertEqual(len(r.subset(rows,"119_unscored")),10)
        self.assertEqual(len(r.subset(rows,"119_repeat")),10)
        cell = dict(id="intro",days=90,n=20,events=10,blocks=20,effective_blocks=20.,families=20,
                    largest_block=1,sparse=False,arms={},contrasts={},screen=True)
        for arm in r.STATIC+r.ROLLING:
            cell["arms"][arm] = r.old.metrics([x["id"] for x in rows],[x["observed"] for x in rows],
                                             [x["p"][arm] for x in rows])
        for key,(a,b,factor) in r.PAIRED.items():
            delta = factor*cell["arms"][a]["brier"]-cell["arms"][b]["brier"]
            cell["contrasts"][key] = dict(delta=delta,date_ci=[delta]*2,family_ci=[delta]*2,supported=delta>1e-10)
        self.assertEqual(r.summary_cell(cell,rows,"119",draws=20)["comparisons"],15)
        cell["contrasts"]["practical"]["supported"] = False
        with self.assertRaises(ValueError):
            r.summary_cell(cell,rows,"119",draws=20)
        cell["contrasts"]["practical"]["supported"] = True
        cell["contrasts"]["total"]["family_ci"][1] += .01
        with self.assertRaises(ValueError):
            r.summary_cell(cell,rows,"119",draws=20)

    def test_empty_and_short_window(self):
        cell = dict(id="short_intro",days=14,n=0,events=0,blocks=0,effective_blocks=0.,families=0,
                    largest_block=0,sparse=True,arms=dict.fromkeys(r.EARLY),
                    contrasts=dict.fromkeys(k for k,(a,b,_) in r.PAIRED.items() if a in r.EARLY and b in r.EARLY),
                    screen=False)
        self.assertEqual(r.summary_cell(cell,[],"114")["comparisons"],0)
        with self.assertRaises(ValueError):
            r.summary_cell(dict(cell,screen=True),[],"114")
        case = dict(id="hr1-119",congress=119,stage="short_intro",checkpoint="2026-11-26",horizon="2026-12-10")
        r.window(case)
        with self.assertRaises(ValueError):
            r.window(dict(case,checkpoint="2026-11-27",horizon="2026-12-11"))

    def test_gradient_forecast_and_member_support_without_fitting(self):
        # Two balanced pairs per feature value make every score equation
        # exactly zero at the supplied coefficients, without fitting a model.
        rows = [dict(y=i%2,policy="P",bill_type="T",values={"x":i//2},congress=115)
                for i in range(4)]
        held = [dict(id="hr1-119",stage="intro",policy="P",bill_type="T",values={"x":1})]
        spec = dict(columns=["x"],low=[0.],high=[1.],mean=[.5],scale=[.5],train_n=4,train_events=2,
                    coef=[0.]*5,levels=[["cell","P","T"],["policy","P"],["type","T"]],
                    support=[4,4,4],iterations=0,gradient=0.,objective=log1p(1.))
        model = dict(stage="intro",version=r.VERSION,phase="rolling",arms=dict.fromkeys(r.ROLLING,spec))
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            where = root/"rolling/intro"
            where.mkdir(parents=True)
            (where/"model.json").write_text(json.dumps(model))
            prediction = dict(id="hr1-119",stage="intro",p=dict.fromkeys(r.ROLLING,.5))
            (where/"predictions.jsonl").write_text(json.dumps(prediction)+"\n")
            reviewed = r.replay_model(root,root,"rolling","intro",rows,held)
            self.assertEqual(reviewed["probabilities"],3)
            self.assertEqual(reviewed["max_error"],0.)
            for change in ({"gradient":.03},{"coef":[.01,0.,0.,0.,0.]},{"support":[4,3,4]}):
                changed = dict(model, arms=dict(model["arms"],candidate=dict(spec,**change)))
                (where/"model.json").write_text(json.dumps(changed))
                with self.assertRaises(ValueError):
                    r.replay_model(root,root,"rolling","intro",rows,held)

    def test_replay_dated_features_and_horizons(self):
        bill = dict(id="hr123-114",congress=114,chamber="House",party="D",intro="2015-04-01",
                    committee="2015-04-03",floor=None,first="2015-07-02",second=None,resolve=None,calendar=None,
                    house="2015-07-02",senate=None,law=None,flags=[],policy="Policy",bill_type="Type")
        self.assertEqual(r.prior.window(bill,"committee"),("2015-04-03","2015-07-02",1))
        self.assertEqual(r.prior.window(bill,"intro"),("2015-04-01","2015-06-30",0))
        obs = date(2015,4,3).toordinal()
        item = dict(row=bill,days=[["2015-04-01",0],["2015-04-03",1],["2015-04-04",1]],
                    members=[["2015-04-01","2015-04-03","a","R"],["2015-04-02",None,"b","D"]],
                    bill=[{"activity":[obs-7,obs-6,obs+1],"committee":[obs],"markup":[obs+1]}])
        x = dict(month="04",chamber="House",party="D",age_days=2,days_left=date(2017,1,3).toordinal()-obs,
                 cosponsors=1,opposition=0,bipartisan=0,referrals=[],actions=2,action_days=2,actions_30=2,
                 reported=1,recency=0,previous_interval=2,committee=1,calendar=0,floor=0,
                 **dict.fromkeys(("chair","control","alignment","other_alignment"),"Unknown"))
        block = dict.fromkeys(r.prior.FIELDS["schedule"].split(),0)
        block.update(action_burst=1,recent_committee=1)
        row = dict(id=bill["id"],stage="committee",congress=114,checkpoint="2015-04-03",
                   x=x,policy="Policy",bill_type="Type",blocks={"schedule":block})
        r.elapsed_fields(item,row)
        with self.assertRaises(ValueError):
            r.elapsed_fields(item,dict(row,x=dict(x,cosponsors=2)))
        with self.assertRaises(ValueError):
            r.elapsed_fields(item,dict(row,blocks={"schedule":dict(block,marked_up=1)}))

    def test_reconstruct_frozen_arm_including_unknown_offsets(self):
        old = dict(columns=["x"],mean=[1.],scale=[1.],train_n=2,train_events=1,
                   arms={"agenda":dict(coef=[0.,1.,1.,.5],levels=[["type","A"]],
                                      extra_columns=["z"],extra_mean=[0.],extra_scale=[2.])})
        arm = dict(columns=["prior:x","prior:z"],coef=[0.,1.,1.,.5],levels=[["type","A"]],
                   mean=[1.,0.],scale=[1.,2.],train_n=2,train_events=1)
        rows = [dict(bill_type=k,policy="Unknown",values={"prior:x":2.,"prior:z":-2.}) for k in ("A","B")]
        np.testing.assert_allclose(r.frozen_arm(old,arm,rows), [r.old.sigmoid(.5),.5])
        with self.assertRaises(ValueError):
            r.frozen_arm(old,dict(arm,coef=[1.,1.,1.,.5]),rows)


if __name__ == "__main__":
    unittest.main()
