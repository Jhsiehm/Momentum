"""Independent training support, using synthetic predictors only."""
import unittest

from scripts import expanded_support as s


def sample(*points):
    group = s.Sample()
    for day,state,gap,tie in points:
        values = dict(house_gap=gap,senate_full_tie=tie,senate_tie=tie)
        group.add((day,state,tuple(values.get(k,0) for k in s.FIELDS)))
    return group


class SupportTest(unittest.TestCase):
    def test_skip_outcome_bytes(self):
        row = s.project(b'{"id":"s1-119","values":{"x":1},"y":not_a_number}')
        self.assertEqual(row,{"id":"s1-119","values":{"x":1}})
        with self.assertRaises(ValueError):
            s.project(b'{"id":"s2-119"}')

    def test_variable_clipping_vs_dropped_columns_and_empty(self):
        train = sample(("a","DR",2,0),("b","DD",4,0))
        held = sample(("a","RR",1,1),("a","RR",1,1),("b","DD",3,0),("c","DR",5,0))
        row = s.contrast(train,held)
        self.assertEqual((row["held_n"],row["held_dates"],row["held_switches"]),(4,3,2))
        self.assertEqual((row["any_clipped_n"],row["any_dropped_shift_n"],row["any_outside_n"]),(3,2,3))
        self.assertEqual((row["house_gap_clipped_rate"],row["unseen_control_rate"]),(.75,.5))
        self.assertEqual((row["senate_tie_dropped_shift_n"],row["senate_tie_clipped_n"]),(2,0))
        self.assertEqual((row["senate_full_tie_dropped_shift_n"],row["senate_full_tie_outside_n"]),(0,2))
        running = s.contrast(held,train)
        self.assertEqual((running["varying_candidates"],running["varying_fields"]),(3,2))
        self.assertEqual(row["varying_fields"],1)
        empty = s.contrast(train,s.Sample())
        self.assertEqual((empty["held_n"],empty["house_gap_held_min"],empty["any_clipped_rate"]),(0,"NA","NA"))
        with self.assertRaises(ValueError):
            s.contrast(s.Sample(),held)

    def test_strict_and_training_span(self):
        r = dict(congress=119,roles=["test","final"],seen=0,family="past")
        self.assertEqual(s.split(r,{"past"}),{"119","119_unscored"})
        self.assertEqual(s.split(r,set()),{"119","119_unscored","119_strict"})
        self.assertEqual(s.split(dict(r,seen=1),{"past"}),{"119","119_repeat"})
        hist = dict(congress=112,roles=["early","static","rolling"])
        self.assertEqual(s.split(hist,set()),{("early",112),("early",108),("static",108),("rolling",108)})
        self.assertEqual(s.split(dict(hist,congress=109),set()),{("early",108),("static",108),("rolling",108)})

    def test_control_is_not_headcount_and_independent_edge_is_zero(self):
        days = {"t":dict(house_d="200",house_r="233",house_control="R",house_vacant="2",house_unattached="0",
                         senate_d="49",senate_r="49",senate_control="D",senate_vacant="2")}
        values = {"party:party=I":1,"control:control=H R / S D":1,"margin:house_gap":33,
                  "margin:house_vacant":2,"margin:senate_vacant":2,"margin:senate_tie":1}
        point = s.seat_features(days,"t",values)
        self.assertEqual(point[1],"RD")
        self.assertEqual(point[2][s.FIELDS.index("house_edge")],0)
        with self.assertRaises(ValueError):
            s.seat_features(days,"t",{**values,"margin:senate_full_tie":1})


if __name__ == "__main__":
    unittest.main()
