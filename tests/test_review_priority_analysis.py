"""No-fit synthetic examples for the secondary priority diagnostics."""
from math import exp, log1p, sqrt
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import review_priority_analysis as audit


def record(family, y, exposed, backers=1):
    return dict(congress=119, stage="committee", checkpoint="2026-04-01", family=family, observed=y,
                policy="Health", bill_type="Grant", p={k: .5 for k in audit.ARMS},
                x=dict(chamber="House", party="D", alignment="Majority", control="split", chair="No",
                       cosponsors=backers, age_days=1, month="03"),
                blocks=dict(priority=dict(sponsor_leader=0, companion_present=0),
                            season=dict(post_election=0, fiscal_month=0), notices=dict(posted=0),
                            schedule=dict(heard=1, recent_hearing=1, ordered_report=0, days_since_hearing_log=log1p(14)),
                            coalition=dict(recurring_backer_share=0., withdrawal_share=0.),
                            reciprocity=dict(rolling_mutual_share=exposed, reverse_within_90=exposed)))


class PriorityAnalysisReviewTests(unittest.TestCase):
    def test_dates_and_thresholds(self):
        row = record("f", 1, 0, 0)
        tags = audit.tags(row)
        self.assertEqual((tags["introduction_quarter"], tags["checkpoint_quarter"]), ("Q1", "Q2"))
        self.assertEqual((tags["hearing_age"], tags["rolling_mutual_share"]), ("0-14 days", "no backers"))
        row["blocks"]["schedule"]["days_since_hearing_log"] = log1p(15)
        with self.assertRaisesRegex(ValueError, "hearing"):
            audit.tags(row)
        row["blocks"]["schedule"]["recent_hearing"] = 0
        self.assertEqual(audit.tags(row)["hearing_age"], "15+ days")
        row["x"]["month"] = "04"
        with self.assertRaisesRegex(ValueError, "month"):
            audit.tags(row)

    def test_weighted_overlap_and_uncertainty(self):
        cases = [record("a", 0, 1), record("b", 0, 1), record("c", 0, 0), record("d", 1, 0),
                 record("e", 1, 1, 3), record("f", 0, 0, 2), record("g", 1, 1, 25), record("h", 1, 1, 0)]
        r = audit.matched(cases, "rolling_mutual_share")
        self.assertEqual((r["exposed"], r["controls"], r["matched_exposed"], r["matched_controls"]),
                         (4, 3, 3, 3))
        self.assertEqual((r["cells"], r["matched_stalls"], r["expected_stalls"], r["difference"]), (2, 2, 2, 0))
        self.assertAlmostEqual(r["se"], sqrt(.5*6/5)/3)
        cases[3]["family"] = "c"
        self.assertEqual(audit.matched(cases, "rolling_mutual_share")["se"], 0.)

    def test_nonoverlap_is_unavailable_and_not_zero(self):
        a, b = record("a", 0, 1), record("b", 1, 0)
        b["checkpoint"] = "2026-03-31"
        r = audit.matched([a, b], "reverse_within_90")
        self.assertEqual(r["cells"], 0)
        for key in ("expected_stalls", "difference", "se", "families"):
            self.assertIsNone(r[key])
        b["checkpoint"] = a["checkpoint"]
        b["family"] = "a"
        r = audit.matched([a, b], "reverse_within_90")
        self.assertEqual(r["difference"], 1.)
        self.assertIsNone(r["se"])

    def test_category_keys_deduplication_and_threshold(self):
        rows = [record("f", 1, 0), record("f", 0, 1)]
        values = list(audit.strata(rows))
        self.assertEqual(len({(r["group"], r["value"]) for r in values}), len(values))
        chamber, = [r for r in values if r["group"] == "chamber"]
        self.assertEqual((chamber["families"], chamber["n"], chamber["events"], chamber["stalls"]), (1, 2, 1, 1))
        self.assertEqual((chamber["full_brier"], chamber["full_expected"], chamber["full_correct"]), (.25, 1., 1))

    def test_prefix_suffix_replacement_and_tamper(self):
        row = record("x", 1, 1)
        arm = dict(extra_columns=["schedule:heard", "schedule:ordered_report", "schedule:recent_hearing"],
                   extra_mean=[0., .5, .5], extra_scale=[.5, .5, 1.],
                   levels=[["policy", "Health"], ["type", "Grant"], ["cell", "Health", "Grant"]],
                   coef=[-.25, .5, .5, 2., 3., .1, .2, .3])
        model = dict(arms=dict(full=arm), columns=["base"], mean=[0.], scale=[1.])
        total = -.25+.5+1.-2.+1.5+.6
        p = 1/(1+exp(-total))
        row["p"]["full"] = p
        with patch.object(audit.evidence, "raw_covariates", return_value={"base": 1.}):
            items = list(audit.sensitivities([row], model))
            for contribution, result in zip((1., -2., 1.5), items):
                q = 1/(1+exp(-(total-contribution)))
                self.assertAlmostEqual(result["brier_reduction"], (1-q)**2-(1-p)**2)
                self.assertAlmostEqual(result["mean_absolute_shift"], abs(q-p))
            row["p"]["full"] = 0.
            with self.assertRaisesRegex(ValueError, "logit"):
                list(audit.sensitivities([row], model))

    def test_enforces_lock_before_read(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "lock"):
                audit.review(Path(folder))
