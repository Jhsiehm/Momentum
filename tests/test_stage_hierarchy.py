"""Synthetic-only checks of split, text roles, fitting and scoring."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipIf
from xml.etree.ElementTree import fromstring

from scripts.hierarchy_detail import concepts, classify_channel
from scripts.hierarchy_documents import separate


try:
    import numpy as np
    from engine import stage_hierarchy as h
    from scripts.stage_hierarchy_inputs import components
except ModuleNotFoundError as err:
    if err.name != "numpy":
        raise
    np = None


class TitleChannels(TestCase):
    def test_titles_are_separate(self):
        r = separate(fromstring("""<bill><titles>
          <item><titleType>Official Title as Introduced</titleType><title>Taiwan aid</title></item>
          <item><titleType>Short Title(s) as Introduced</titleType><title>Export ban</title></item>
          <item><titleType>Official Title as Passed</titleType><title>China</title></item>
          </titles><subjects><legislativeSubjects><item><name>Ukraine</name></item></legislativeSubjects></subjects>
          <summaries><summary><text>Russia</text></summary></summaries></bill>"""))
        self.assertEqual(r["later_titles"], ["China"])
        self.assertEqual(r["subjects"], ["Ukraine"])
        self.assertEqual(r["summaries"], ["Russia"])
        terms = classify_channel(r["introduced"])
        self.assertIn("country / Taiwan", terms)
        self.assertIn("action / Trade / Export bans", terms)
        self.assertFalse(any(x.startswith("pair /") for x in terms))
        self.assertFalse(any(y in x for x in terms for y in ("China", "Russia", "Ukraine")))

    def test_appropriations(self):
        a = concepts("Making emergency supplemental appropriations for Ukraine")
        self.assertTrue({"Spending / "+k for k in ("Making appropriations", "Emergency appropriations",
                                                    "Supplemental appropriations")} <= a)
        b = concepts("To authorize appropriations for defense")
        self.assertIn("Spending / Authorization of appropriations", b)
        self.assertNotIn("Spending / Making appropriations", b)

    def test_bans_and_controls(self):
        t = classify_channel(["Prohibit the export of semiconductors to the PRC"])
        self.assertIn("pair / China / Trade / Export bans", t)
        self.assertIn("action / Technology / Semiconductors", t)
        for title in ("Export licensing", "To restrict the export of gas", "Export Control Reform Act"):
            terms = concepts(title)
            self.assertIn("Trade / Export controls and licensing", terms)
            self.assertNotIn("Trade / Export bans", terms)
        self.assertNotIn("Trade / Export bans", concepts("Prohibit imports and review exports"))


@skipIf(np is None, "Numerical study requires NumPy")
class TestHierarchy(TestCase):
    def test_external_bridge(self):
        rows = [dict(id="hr1-115", family="a", related=["s9-110"]),
                dict(id="s1-119", family="b", short_family="c", related=["s9-110"]),
                dict(id="hr2-119", family="c", related=[])]
        self.assertEqual(len(set(components(rows).values())), 1)
        with self.assertRaises(ValueError):
            components(rows+rows)

    def test_dense_score_equations(self):
        rows = [dict(policy="Health" if i % 2 else "Unknown", bill_type="Amendment" if i % 3 else "Unknown",
                     fine=["A", "B", "C", "D"] + (["rare"] if i < 4 else []), y=int(i % 7 < 2))
                for i in range(37)]
        x = np.arange(74).reshape(-1, 2)/74
        for arm in h.ARMS[1:]:
            fitted = h.solve(x, rows, arm)
            vocab = fitted["levels"]
            self.assertNotIn(("detail", "rare"), vocab)
            self.assertEqual(sum(k[0] == "detail" for k in vocab), 4 if arm == "specific" else 0)
            matrix = np.column_stack((np.ones(len(rows)), x,
                                      [[k in list(h.levels(r, arm)) for k in vocab] for r in rows]))
            w = np.asarray(fitted["coef"])
            g = matrix.T @ (1/(1+np.exp(-(matrix @ w)))-np.array([r["y"] for r in rows]))/len(rows)
            g += w*np.array([0., .005, .005]+[1/(len(rows)*h.SD[k[0]]**2) for k in vocab])
            self.assertLessEqual(np.max(abs(g)), 1e-7)
            self.assertAlmostEqual(fitted["gradient"], np.max(abs(g)), places=12)

    def test_missing_levels_and_label_firewall(self):
        r = dict(policy="Unknown", bill_type="Other / unclear mechanism", fine=["new"])
        self.assertEqual(h.group_index([r], "specific", [["detail", "existing"]]).size, 0)
        with self.assertRaisesRegex(ValueError, "Labeled"):
            h.predict([dict(stage="floor", y=1)], {"stage": "floor"})

    def test_censoring_and_invalid_terms(self):
        row = dict(id="s1-115", family="f", congress=115, checkpoint="2017-01-10", horizon="2017-04-10",
                   stage="intro", x={}, bill_type="Unknown", policy="Unknown", y=0, fine=[])
        with TemporaryDirectory() as d:
            path = Path(d)/"a"
            for change, err in ((dict(fine=["a", "a"]), "detail"), (dict(horizon="2017-04-11"), "Censored")):
                path.write_text(json.dumps({**row, **change})+"\n")
                with self.assertRaisesRegex(ValueError, err):
                    h.validated(path, path)

    def test_empty_and_single_class(self):
        model = dict(stage="second", train_n=2, train_events=1, arms={"hierarchy": {"levels": []}})
        result = h.summarize([], model, [119], draws=20)
        self.assertIsNone(result["specific_skill"])
        self.assertFalse(result["practical_screen"])
        row = dict(id="s1-119", family="s1-119", congress=119, observed=1, policy="Unknown",
                   bill_type="Unknown", current=.9, hierarchy=.95, type_only=.94, specific=.96)
        result = h.summarize([row], model, [119], draws=20)
        self.assertFalse(result["specific_screen"])
        self.assertTrue(result["single_class"])
        self.assertEqual(len(result["intervals"]), 7)
        self.assertAlmostEqual(result["ci"][0], .05**2-.1**2)
