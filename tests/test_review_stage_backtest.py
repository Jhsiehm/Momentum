"""Synthetic checks for the independent historical replay. No fitting."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts import review_stage_backtest as review


class ReviewChecks(unittest.TestCase):
    def test_input_parsers_fail_on_duplicates_nonfinite_and_uneven_records(self):
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "fixture"
            for text in ('{"n":1,"n":2}', '{"model":{"x":1,"x":2}}', '[NaN]', '[1e999]'):
                with self.subTest(text=text), self.assertRaises(ValueError):
                    source.write_text(text)
                    review.read_json(source)
            for text in ("id\tid\nx\ty", "id\tn\nx", "id\nx\ty"):
                with self.subTest(text=text), self.assertRaises(ValueError):
                    source.write_text(text)
                    list(review.table(source))

    def test_numerical_checks_do_not_accept_missing_or_nonfinite_values(self):
        for actual, expected in [(True, 1), (None, 1.0), ("inf", 1.0), ("nan", 1.0),
                                 (True, 1.0), ("", 0.0), (0, None)]:
            with self.subTest(actual=actual, expected=expected), self.assertRaises(ValueError):
                review.same(actual, expected, "fixture")
        self.assertEqual(review.sigmoid(-1000.0), 0.0)
        self.assertEqual(review.sigmoid(1000.0), 1.0)
        self.assertEqual(review.sigmoid(0.0), 0.5)

    def test_future_inventory_prior_screen_and_representative(self):
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            data = ["hr1-115\tintro\tfuture_family\tf1\t115",
                    "s2-115\tintro\tprior_exposure\tf2\t115",
                    "hr3-115\tintro\ttrain\tf3\t115",
                    "s4-116\tintro\tduplicate_train\tf3\t116",
                    "hr5-118\tintro\ttest\tf4\t118"]
            members = {"hr1-115": (115, "f1"), "s2-115": (115, "f2"),
                       "hr3-115": (115, "f3"), "s4-116": (116, "f3"),
                       "s99-117": (117, "f1"), "hr5-118": (118, "f4")}
            from hashlib import sha256
            if sha256(b"stage-proxy-v1\nhr3-115").digest() > sha256(b"stage-proxy-v1\ns4-116").digest():
                data[2] = data[2].replace("train", "duplicate_train")
                data[3] = data[3].replace("duplicate_train", "train")

            def replay(rows):
                (directory / "selection.tsv").write_text("id\tstage\trole\tfamily\tcongress\n" +
                                                         "\n".join(rows))
                return review.selection(directory, members, {"f1", "f4"}, {"f1", "f2"})

            self.assertEqual(len(replay(data)[0]), 5)
            for bad in ([data[0].replace("future_family", "train")] + data[1:],
                        [data[0], data[1].replace("prior_exposure", "train")] + data[2:],
                        data[:2] + [line.replace("duplicate_train", "train") for line in data[2:]],
                        data + [data[-1]]):
                with self.assertRaises(ValueError):
                    replay(bad)

    def test_metrics_ties_and_absent_class(self):
        values = [0.25] * 21
        keys = [f"hr{i}-118" for i in range(1, 22)]
        # hr9-118 sorts last lexicographically.
        y = [int(k == "hr9-118") for k in keys]
        got = review.metrics(keys, y, values)
        self.assertEqual(got["top_hits"], 0)
        self.assertEqual(got["top_n"], 20)
        self.assertAlmostEqual(got["brier"], (20*.25**2 + .75**2)/21)
        self.assertEqual(review.metrics(["x"], [0], [0.5])["expected"], .5)
        with self.assertRaises(ValueError):
            review.metrics(keys, y, [1.01]*21)

    def test_no_label_in_test_and_canonical_90_day_clock(self):
        members = {"hr1-117": (117, "f")}
        r = dict(stage="intro", id="hr1-117", congress=117, family="f",
                 checkpoint="2022-01-03", horizon="2022-04-03", policy=None,
                 x=dict(chamber="House", reported=0, days_left=365))
        review.verify_row(r, members, "test")
        for change in [dict(y=0), dict(horizon="2022-04-04"),
                       dict(family="e"), dict(x={**r["x"], "days_left": 364})]:
            with self.assertRaises(ValueError):
                review.verify_row({**r, **change}, members, "test")

    def test_score_equations_and_omission_masks_without_fitting(self):
        import math
        import numpy as np
        groups = ["core", *sorted(review.GROUPS), "policy"]
        d = len(groups)
        arms = {}
        for name in ["core", "model", "policy", *("without_"+g for g in review.GROUPS)]:
            keep = [i for i, g in enumerate(groups)
                    if g == "core" or name == "policy"
                    or (name != "core" and g != "policy" and name != "without_"+g)]
            arms[name] = dict(keep=keep, coef=[0.]*(1+len(keep)), objective=math.log(2.),
                              gradient=0., iterations=0)
        model = dict(columns=groups, groups=groups, penalty=.005, arms=arms)
        def check():
            return review.fitted_probabilities(model, np.zeros((2, d)), np.zeros((1, d)), [0, 1])
        p, grad = check()
        self.assertTrue(all(values == [.5] for values in p.values()))
        self.assertEqual(grad, 0.)
        for field, value in (("coef", [1.]+[0.]*(d-1)), ("keep", [0]),
                             ("objective", 1.), ("gradient", 1.)):
            old = arms["model"][field]
            arms["model"][field] = value
            with self.assertRaises(ValueError):
                check()
            arms["model"][field] = old

    def test_changed_manifest_and_invalid_certification(self):
        import json
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").write_text("frozen")
            (root / "hashes.json").write_text(json.dumps({"data": review.file_hash(root / "data")}))
            review.check_hashes(root)
            (root / "data").write_text("altered")
            with self.assertRaises(ValueError):
                review.check_hashes(root)
        with self.assertRaises(ValueError):
            review.check_claims({"stages": [{"release_eligible": True}]})

    def test_reference_and_unseen_cell_inheritance(self):
        def bill(chamber, days_left, reported, y=None):
            return dict(stage="day30", x=dict(chamber=chamber, days_left=days_left,
                                              reported=reported), y=y)
        a = [bill("House", 365, 1, 1), bill("House", 366, 1, 0), bill("House", 500, 0, 1)]
        b = [bill("House", 365, 1), bill("Senate", 600, 0), bill("House", 300, 0)]
        p = review.reference(a, b)
        self.assertEqual(p["rate"], [.6]*3)
        for value, want in zip(p["baseline"], [(1+5*4/7)/6, .6, 4/6]):
            self.assertAlmostEqual(value, want)

    def test_day30_does_not_repeat_report_feature(self):
        x = dict(chamber="House", days_left=300, age_days=30, previous_interval=None,
                 month="03", party="R", chair="Unknown", control="split", alignment="Majority",
                 other_alignment="Minority", referrals=[], prior_bills=0, prior_passed=0,
                 prior_aligned=0, prior_compared=0, cosponsors=0, opposition=None,
                 bipartisan=None, actions=1, action_days=1, actions_30=0, recency=30,
                 reported=1, committee=0, calendar=0, floor=0)
        row = dict(stage="day30", x=x, policy=None)
        v = review.raw_covariates(row)
        self.assertEqual((v["core:reported"], v["activity:reported"]), (1, 0))
        w = review.raw_covariates({**row, "stage": "floor"})
        self.assertEqual((w["core:reported"], w["activity:reported"]), (0, 1))
        self.assertIn("policy:area=Unknown", v)
