"""Synthetic study checks. No archived inputs, estimates or evaluation labels are read."""
from collections import Counter
from math import isfinite, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from engine import committee_recall as engine
from scripts import committee_recall as study


def write(path, names, values):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("x") as f:
        study.writer(f, names).writerows(values)


class RecallTests(unittest.TestCase):
    def test_age_boundaries_and_typed_lookup(self):
        for threshold in engine.BANDS:
            lower = engine.cell("hr", "none", threshold-1, 4)
            upper = engine.cell("hr", "none", threshold, 4)
            self.assertEqual(lower[2]+1, upper[2])
        for row in [("hr", "none", -1, 0), ("s", "other", 0, 7), ("house", "work", 21, 4),
                    ("hr", "none", 0, 8), ("s", "work", True, False)]:
            with self.assertRaises(ValueError):
                engine.cell(*row)
        model = {("s", "referral", 5, 3): (.02, .44)}
        self.assertEqual(engine.probabilities(model, "s", "referral", 370, 3), {"expanded108": .02, "pooled": .44})

    def test_reduced_table_needs_no_counts(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"lookup.tsv"
            write(path, (*study.CELLS, *study.ARMS), [(*k, .03, .5 if k[3] else .03) for k in engine.CELLS])
            self.assertEqual(len(engine.load_model(path)), 288)
            original = path.read_text()
            for bad in (original.replace("0.03", "nan", 1), original.replace("0.03", "0.4", 1),
                        original+original.splitlines()[1]+"\n", original.rsplit("\n", 2)[0]+"\n"):
                path.write_text(bad)
                with self.assertRaises(ValueError):
                    engine.load_model(path)

    def test_partial_pooling_and_absent_support(self):
        data = {("hr","work",2,1):(1,0,"0.001"), ("hr","work",3,1):(9,8,"0.5"),
                ("hr","none",2,1):(1,1,"0.05"), ("s","none",0,1):(2,0,"0.4"),
                ("hr","none",1,2):(5,5,"0.4"), ("hr","none",1,0):(100000,100000,"0.0440"),
                ("hr","none",0,7):(0,0,"0.001"), ("hr","none",0,1):(0,0,"0.001")}
        result = {v[:4]:v[-1] for v in study.pooling(data)}
        all_named = (14+.5)/19
        hearing = (9+20*all_named)/33
        house = (9+20*hearing)/31
        prior = (8+10*house)/20
        self.assertAlmostEqual(float(result["hr","work",2,1]), 10*prior/11)
        self.assertAlmostEqual(float(result["hr","none",0,1]), (1+10*house)/11)
        self.assertEqual(float(result["hr","none",0,7]), all_named)
        self.assertEqual(result["hr","none",1,0], "0.0440")

    def test_offsets_ties_and_short_sunday(self):
        self.assertEqual(study.offsets("0|3", 4), {0, 3})
        for text in ("2|1", "2|2", "4", "-1"):
            with self.assertRaises(ValueError):
                study.offsets(text, 4)
        items = [("s"+str(i), (.02, .7 if i == 9 else .1)) for i in reversed(range(1, 12))]
        base, details = study.ranked(items, 0)
        self.assertEqual([name for _, name in base][:4], ["s1", "s10", "s11", "s2"])
        self.assertEqual(details[0], (20, 11, 11, .02, 11, 11, 0))
        self.assertEqual(details[1], (5, 11, 5, .02, 11, 5, 1))
        self.assertEqual(study.ranked(items, 1)[0][0], (.7, "s9"))

    def test_calibration_bin_edges_and_zero_labels(self):
        data = {(0.,.001,1,1):1, (.5,.1,0,1):2, (.8,1.,1,2):1}
        report = study.calibration(data)
        candidate = report["arms"]["pooled"]
        self.assertEqual([r["n"] for r in candidate["bins"]], [0,1,0,0,0,2,0,0,0,1])
        self.assertAlmostEqual(candidate["ece"], (.999+.2)/4)
        self.assertTrue(isfinite(report["arms"]["expanded108"]["logloss"]))
        self.assertEqual(study.calibration({}), dict(n=0, events=0, prevalence=None, arms={}))

    def test_paired_ratio_delta_includes_empty_clusters(self):
        blocks = {"family": {"f": [3,2,2,1]}, "week": {0:[1,1,1,0], 1:[1,1,1,1], 2:[1,0,0,0]}}
        d = study.paired([3,2,2,1], blocks, (2,1), (3,1))
        self.assertEqual(d["estimate"], .5)
        self.assertIsNone(d["family_ci95"])
        self.assertAlmostEqual(d["week_ci95"][1], .5+1.96*sqrt(3/16))
        self.assertIsNone(study.paired([1,0], blocks, (0,1))["estimate"])

    def test_eligibility_empty_slots_thresholds_and_confusion(self):
        g = study.Results("119")
        d = study.day("2025-02-02")
        for bid, j, y, pair in (("s2-119", 0, 1, (.10,.25)), ("s1-119", 1, 1, (.10,.25)),
                                ("s3-119", 2, 0, (.25,.50))):
            g.add("f", bid, d+j*7, 1, y, pair, (None, None))
        self.assertEqual(g.bests["p50","miss"]["id"], "s1-119")
        self.assertEqual(g.bests["p50","miss"]["ties"], 2)
        self.assertEqual(g.bests["top20","recovered"]["status"], "empty")
        result = g.report()["rules"]
        self.assertEqual(result["p25"]["pooled"]["alerts"], 3)
        self.assertEqual(result["p50"]["pooled"]["fp"], 1)
        self.assertEqual(result["p10"]["expanded108"]["tp"], 2)
        self.assertEqual(result["p25"]["vs_p50"]["pooled"]["recall"]["estimate"], 1)
        self.assertIsNone(result["p50"]["expanded108"]["precision"])
        self.assertIsNone(result["p50"]["delta"]["precision"]["estimate"])

    def test_recovered_and_lost_selection(self):
        r = study.Results("119_unscored")
        d = study.day("2025-02-09")
        for bid, ranks, pair in [("a",(21,20),(.2,.1)), ("b",(None,1),(.1,.8)), ("c",(20,21),(.4,.2))]:
            r.add("f", bid, d, 2, 1, pair, ranks)
        self.assertEqual(r.bests["top20","recovered"]["id"], "b")
        self.assertEqual(r.bests["top20","recovered"]["eligible"], 2)
        self.assertEqual(r.bests["top20","lost"]["id"], "c")

    def test_integrity_checks_fail_after_change(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/"file"
            p.write_text("a")
            checked = study.hashes([p])
            p.write_text("b")
            with self.assertRaisesRegex(ValueError, "Changed file"):
                study.verify(checked)

    def test_separated_phases_with_compressed_archived_runs(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            src, model, pred, score, trace = [root/v for v in ("src","model","pred","score","trace")]
            for p in (src, model, pred, score, trace):
                p.mkdir()
            prior = root/"old"
            files = [prior/"weekly-model.tsv", prior/"weekly-train.tsv"]
            data = [("expanded108", *k, 20, 18 if k[-1] else 0, "0.025") for k in engine.CELLS]
            write(files[0], ("arm", *study.CELLS, "n", "y", "enhanced"), data)
            write(files[1], ("arm", *study.CELLS, "n", "y"), [v[:-1] for v in data])
            input_rows, notices, actions = [], [], []
            old = {}
            for i, c in enumerate(("117","118","119")):
                bid = "hr1-"+c
                d = study.day(str(2021+2*i)+"-02-01")
                d += (-d)%7
                input_rows.append((bid,bid,0,study.iso(d),2,"hr","none",1,1,"0.025","0|1"))
                for j in range(2):
                    notices.append((bid,study.iso(d-1),study.iso(d+1+7*j),"hearing",bid))
                    actions.append((bid,study.iso(d+1+7*j),"hearing","hsif00"))
            write(prior/"weekly-cases.tsv", (*study.FEATURES, "positive_offsets"), input_rows)
            write(prior/"inputs/source-weekly.tsv", ("id","family","intro","previously_scored","role"),
                  [(r[0],r[1],study.iso(study.day(r[3])-18),r[2],"test") for r in input_rows])
            write(prior/"weekly-stops.tsv", ("id","stop"), [])
            write(prior/"actions/events.tsv", ("id","day","kind","panel"), actions)
            for name, pairs in (("house", notices),("senate", [])):
                write(prior/name/"notices.tsv", ("id","available","meeting","kind","event"), pairs)
            metrics = study.calibration({(.025,.8,1,1):2})["arms"]["expanded108"]
            old = {g: {"all":dict(n=2,events=2,arms={"expanded108":dict(metrics,misses=2,false_alarms=0)})}
                   for g in study.GROUPS}
            study.save(prior/"weekly-summary.json",old)
            with patch.multiple(study, SOURCE=src, MODEL=model, PRED=pred, SCORES=score, TRAIN_FILES=files,
                                PREV=prior):
                study.prepare(src, dict.fromkeys(study.GROUPS, 2), 3, 20*288)
                self.assertNotIn("positive_offsets", (src/"features.tsv").read_text())
                study.fit(model)
                study.predict(pred)
                self.assertEqual(len(list(study.table(pred/"rankings.tsv"))), 16)
                study.score(score)
                study.trace(trace)
                results = study.read(score/"summary.json")["groups"]["119_unscored"]
                self.assertEqual(results["rules"]["top20"]["expanded108"]["tp"], 2)
                self.assertAlmostEqual(results["rules"]["p50"]["pooled"]["recall"], 1.)
                self.assertEqual(sum(v["date_check"] == "NA" for v in study.table(trace/"errors.tsv")), 24)
                self.assertTrue(all(v["positive_offsets"] == "0|1" for v in study.table(score/"cases.tsv")))


if __name__ == "__main__":
    unittest.main()
