"""Post-score diagnostics use stored slopes, never adjusted forecasts."""
from unittest import TestCase

from scripts.diagnose_agenda_margins import summarize


class MarginSupportTests(TestCase):
    def test_intercept_and_previous_coefficient_offset(self):
        model = dict(columns=["previous"], constant=["margin:tie"],
                     arms=dict(margins=dict(extra_columns=["margin:gap"], extra_scale=[2.],
                                             extra_mean=[40.], levels=[["policy", "A"]],
                                             coef=[1., 100., -.25, 3.])))
        train = [{"margin:gap": v, "margin:tie": 0} for v in (38, 42)]
        test = [{"margin:gap": v, "margin:tie": 1} for v in (8, 40)]
        gap, tie = summarize(train, test, model)
        self.assertEqual((gap["outside"], gap["mean_z"], gap["mean_logit_term"]), (1, -8, 2))
        self.assertNotIn("coefficient", tie)
        self.assertEqual(tie["outside"], 2)
        model["arms"]["margins"]["coef"].pop()
        with self.assertRaises(ValueError):
            summarize(train, test, model)
