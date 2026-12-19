"""Fixtures for paired post-scoring aggregation. No source data or model fit."""
import csv
import json
from pathlib import Path
import tempfile
import unittest

from scripts import hierarchy_category_scores as groups


class CategoryTests(unittest.TestCase):
    def test_rates_and_na(self):
        self.assertEqual(groups.wilson(0, 0), ("NA", "NA"))
        self.assertEqual(groups.wilson(4, 0)[0], 0.)
        self.assertEqual(groups.wilson(4, 4)[1], 1.)
        lo, hi = groups.wilson(100, 50)
        self.assertAlmostEqual(lo, .4038315303659956)
        self.assertAlmostEqual(hi, .5961684696340044)
        with self.assertRaises(ValueError):
            groups.wilson(3, 4)
        empty = groups.summarize([])
        for col in groups.METRICS+groups.DELTAS+["rate", "wilson_low", "wilson_high"]:
            self.assertEqual(empty[col], "NA")
        self.assertEqual([empty[k] for k in ("n", "families", "events", "sparse", "supported")],
                         [0, 0, 0, 1, 0])

    def test_pairs_require_a_shared_title(self):
        labels = ["country / Iran", "action / Trade / Export bans", "area / Middle East"]
        got = list(groups.groups("Trade", "Restrictions", list(map(groups.term_key, labels))))
        self.assertIn(("policy_type_action", "Trade | Restrictions | Trade / Export bans"), got)
        self.assertIn(("area", "Middle East"), got)
        pair = ("country_action", "Iran / Trade / Export bans")
        self.assertNotIn(pair, got)
        labels.append("pair / Iran / Trade / Export bans")
        self.assertIn(pair, list(groups.groups("Trade", "Restrictions", list(map(groups.term_key, labels)))))
        with self.assertRaises(ValueError):
            groups.term_key("source / unsupported")

    def test_accuracy_inclusive_and_first_minus_second(self):
        for bad in ("nan", "-1", "1.01"):
            with self.assertRaises(ValueError):
                groups.case(dict(family="A", observed="1", current=bad, hierarchy=.5, type_only=.8, specific=.9))
        pos = groups.case(dict(family="A", observed="1", current=.1, hierarchy=.5, type_only=.8, specific=.9))
        neg = groups.case(dict(family="A", observed="0", current=.5, hierarchy=.5, type_only=.8, specific=.1))
        score = groups.summarize([pos, neg])
        self.assertEqual((score["families"], score["n"], score["events"]), (1, 2, 1))
        self.assertEqual((score["current_accuracy"], score["hierarchy_accuracy"], score["specific_accuracy"]),
                         (0., .5, 1.))
        self.assertAlmostEqual(score["specific_minus_current"], -.52)
        self.assertAlmostEqual(score["hierarchy_minus_type_only"], -.09)
        for a, b in groups.PAIRS:
            self.assertAlmostEqual(score[a+"_minus_"+b], score[a+"_brier"]-score[b+"_brier"])

    def test_boundary_requires_all_three_minima(self):
        def evaluate(n=100, cases=10, families=50):
            rows = [groups.Case(str(i % families), int(i < cases), (0.,)*4, (True,)*4) for i in range(n)]
            got = groups.summarize(rows)
            return got["sparse"], got["supported"]
        self.assertEqual(evaluate(), (0, 1))
        self.assertEqual(evaluate(n=99), (0, 0))
        self.assertEqual(evaluate(cases=9), (1, 0))
        self.assertEqual(evaluate(cases=91), (1, 0))
        self.assertEqual(evaluate(families=49), (0, 0))

    def test_map_an_actual_conditional_component(self):
        arm = dict(coef=[-1., 8., .1, -.3, .2], support=[2, 1, 5],
                   levels=[["type", "Bill"], ["cell", "Health", "Bill"], ["detail", "country / Iran"]])
        model = dict(arms=dict(specific=arm), columns=["example"])
        direct = groups.offsets(model)
        self.assertEqual(direct[("policy_type", "Health | Bill")], (-.3, 1))
        self.assertEqual(direct[("country", "Iran")], (.2, 5))
        self.assertNotIn(("policy", "Health"), direct)
        arm["support"][-1] = 4
        with self.assertRaises(ValueError):
            groups.offsets(model)

    def test_output_and_frozen_input_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture(root)
            out = root/"categories"
            groups.build(root, out)
            rows = list(groups.table(out/"category-scores.tsv"))
            self.assertEqual(list(rows[0]), groups.FIELDS)
            index = {(r["stage"], r["cohort"], r["group"], r["level"]): r for r in rows}
            self.assertEqual(len(index), len(rows))
            self.assertEqual(set(r["stage"] for r in rows), set(groups.STAGES))
            r = index["intro", "historical", "policy", "Health"]
            self.assertEqual((r["train_n"], r["train_events"], r["families"], r["n"], r["events"],
                              r["specific_offset"]), ("1", "1", "1", "2", "1", "0.12"))
            r = index["intro", "fresh", "country_action", "China / Trade / Export bans"]
            self.assertEqual((r["n"], r["specific_offset"], r["current_brier"]), ("0", "NA", "NA"))
            r = index["intro", "fresh", "country", "China"]
            self.assertEqual((r["n"], r["train_n"], r["specific_brier"]), ("1", "0", "0.25"))
            self.assertEqual(groups.load(out/"manifest.json")["sha256"], groups.digest(out/"category-scores.tsv"))
            with self.assertRaises(ValueError):
                groups.build(root, out)
            for name in ("results/intro.tsv", "partition/fine.tsv", "fit/intro/model.json", "registration.json"):
                path = root/name
                original = path.read_bytes()
                path.write_bytes(original+b" ")
                with self.subTest(name=name), self.assertRaises(ValueError):
                    groups.bound_files(root)
                path.write_bytes(original)


def fixture(root):
    """All 9 targets, two historical periods, one fresh bill, one artificial training bill."""
    part, results = root/"partition", root/"results"
    part.mkdir()
    results.mkdir()
    arms = dict.fromkeys(groups.ARMS, dict(accuracy=.5, brier=.25))
    summary = dict(version="stage-hierarchy-v1", mode="retrospective", release_eligible=False, cohorts=[
        dict(id="fresh", stages=[dict(id=s, n=1, events=1, families=1,
                                      **dict.fromkeys(groups.ARMS, dict(accuracy=1., brier=.25))) for s in groups.STAGES]),
        dict(id="historical", stages=[dict(id=s, n=2, events=1, families=1, **arms) for s in groups.STAGES])])
    (results/"summary.json").write_text(json.dumps(summary))
    terms = {"hr1-115": [], "hr1-117": [], "hr1-118": [], "hr1-119": ["country / China"]}
    with (part/"fine.tsv").open("w", newline="") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow(["id", "terms"])
        for bid, words in terms.items():
            writer.writerow([bid, json.dumps(words)])
    model_files = {}
    with (part/"train.jsonl").open("w") as train, (part/"test.jsonl").open("w") as test:
        for stage in groups.STAGES:
            model = root/"fit"/stage/"model.json"
            model.parent.mkdir(parents=True)
            model.write_text(json.dumps(dict(stage=stage, train_n=1, train_events=1, columns=[],
                             arms=dict(specific=dict(levels=[["policy", "Health"]], support=[1], coef=[.3, .12])))))
            model_files["source/fit/"+stage+"/model.json"] = groups.digest(model)
            with (results/(stage+".tsv")).open("w", newline="") as f:
                writer = None
                for bid, labels in terms.items():
                    c = int(bid.split("-")[1])
                    row = dict(id=bid, stage=stage, congress=c, family="past" if c in (117, 118) else str(c),
                               checkpoint="date", policy="Health", bill_type="Budget")
                    if c == 115:
                        train.write(json.dumps(dict(**row, y=1, fine=labels))+"\n")
                        continue
                    test.write(json.dumps(dict(**row, fine=labels))+"\n")
                    score = dict(**row, observed=int(c != 117), **dict.fromkeys(groups.ARMS, .5))
                    if writer is None:
                        writer = csv.DictWriter(f, fieldnames=list(score), delimiter="\t")
                        writer.writeheader()
                    writer.writerow(score)
    reg = root/"registration.json"
    inputs = {"source/partition/"+f.name: groups.digest(f) for f in part.iterdir()}
    inputs["previous/partition/train.jsonl"] = "different, earlier study"
    inputs["previous/partition/test.jsonl"] = "different, earlier study"
    reg.write_text(json.dumps(dict(version="stage-hierarchy-v1", release_eligible=False, inputs=inputs)))
    (root/"forecast-lock.json").write_text(json.dumps(dict(registration=groups.digest(reg), files=model_files)))
    (results/"hashes.json").write_text(json.dumps({f.name: groups.digest(f) for f in results.iterdir()}))
