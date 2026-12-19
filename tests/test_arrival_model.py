import unittest
from datetime import date

from engine.arrival_model import forecast, last_day
from scripts.build_arrival_model import build


def row(**updates):
    return dict(dict(id="hr1-118", intro="2023-01-04", congress=118, flags=[], committee=None,
                     floor=None, first=None, house=None, senate=None, law=None), **updates)


class Arrival(unittest.TestCase):
    def test_fixed_cells_and_at_risk_followup(self):
        model = build([row(committee="2023-01-11"), row(id="s3-118", floor="2023-01-04",
                                                       committee="2023-01-05"),
                       row(id="hr3-118", flags=["reserved number"])])
        self.assertEqual(len(model["cells"]), 270)
        self.assertEqual(model["counts"]["excluded_flags_or_no_intro"], 1)
        self.assertEqual(model["exposures"]["committee_7"], {"n": 3, "y": 3})
        self.assertEqual(model["exposures"]["passage_90"]["n"], 18)
        result = forecast(row(), date(2023, 1, 4), model)
        self.assertEqual(result["through"]["committee_7"], "2023-01-11")
        self.assertEqual(result["probabilities"]["advance_90"], max(result["probabilities"].values()))
        self.assertEqual(last_day(119), date(2027, 1, 2))
        end = forecast(row(), date(2025, 1, 1), model)
        self.assertEqual(set(end["through"].values()), {"2025-01-02"})
        self.assertFalse(forecast(row(), date(2025, 1, 2), model)["through"])

    def test_closed_status_and_source_boundaries(self):
        model = build([row()])
        self.assertEqual(set(forecast(row(committee="2023-01-04"), date(2023, 1, 4),
                                      model)["cells"]), {"passage_90"})
        self.assertFalse(forecast(row(house="2023-01-04"), date(2023, 1, 4), model)["cells"])
        for source in ([row(), row()], [row(congress=119)]):
            with self.assertRaises(ValueError):
                build(source)
        with self.assertRaises(ValueError):
            forecast(row(), date(2023, 1, 2), model)
