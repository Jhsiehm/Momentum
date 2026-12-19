"""Synthetic boundary and validation checks for the expanded daily panel."""
from datetime import date
import unittest

from scripts import expanded_control as c


def seat(bio, chamber="Senate", state="VT", district=None, party="Republican",
         start="2001-01-03", end="2007-01-03", **extra):
    term = dict(chamber=chamber, state=state, district=district, party=party,
                start=start, end=end, **extra)
    return bio, term, start, end


class ExpandedControlTests(unittest.TestCase):
    def test_control_is_dated_and_does_not_follow_headcount(self):
        for stamp, expected in (("2001-01-02", "R"), ("2001-01-03", "D"), ("2001-01-19", "D"),
                                ("2001-01-20", "R"), ("2001-06-05", "R"), ("2001-06-06", "D"),
                                ("2002-11-25", "D"), ("2003-01-03", "R"),
                                ("2021-01-19", "R"), ("2021-01-20", "D"), ("2025-01-03", "R")):
            self.assertEqual(c.control("senate", stamp), expected)
        self.assertEqual(c.census([seat("member")], "2002-11-25")["senate_control"], "D")
        self.assertEqual(c.control("house", "2023-10-10"), "R")
        with self.assertRaises(ValueError):
            c.control("senate", "2026-12-11")

    def test_independents_and_a_shared_boundary(self):
        shifts = [dict(party="Republican", start="2001-01-03", end="2001-06-06"),
                  dict(party="Independent", start="2001-06-06", end="2007-01-03", caucus="Democrat")]
        terms = [seat("J000072", party="Independent", party_affiliations=shifts),
                 seat("B001237", state="MN", party="Independent", start="2002-11-05"),
                 seat("G000280", "House", "VA", 5, party="Independent", end="2002-08-01")]
        before, after = (c.census(terms, d) for d in ("2001-06-05", "2001-06-06"))
        self.assertEqual((before["senate_r"], after["senate_d"], after["senate_independent"]), (1,1,1))
        self.assertEqual((after["house_r"], after["house_party_r"], after["house_independent"]), (1,0,1))
        late = c.census(terms, "2002-11-05")
        self.assertEqual((late["senate_unattached"], late["senate_independent"]), (1,2))
        self.assertEqual(c.census(terms,"2002-08-01")["house_r"], 0)

    def test_tie_is_separate_from_fifty_fifty_and_vacancies(self):
        terms = [seat(str(i), state=str(i//2), party="Republican" if i%2 else "Democrat")
                 for i in range(100)]
        for number, expected in ((100, (1,1,0)), (99, (0,0,1)), (98, (1,0,2))):
            row = c.census(terms[:number], "2001-01-03")
            self.assertEqual(tuple(row["senate_" + k] for k in ("tie", "full_tie", "vacant")), expected)

    def test_conflicts_and_control_calendar(self):
        for terms in ([seat("a"), seat("a", state="CA")],
                      [seat("a"), seat("b"), seat("c")],
                      [seat("a", "House", "VT", 0), seat("b", "House", "VT", 0)]):
            with self.assertRaises(ValueError):
                c.census(terms, "2001-03-04")
        terms = [seat("S000606", start="1997-01-07", end="2003-01-03")]
        rows = c.calendar(terms)
        self.assertEqual(len(rows), (date.fromisoformat(c.LAST)-date.fromisoformat(c.FIRST)).days + 1)
        self.assertEqual(rows["1999-07-12"]["senate_r"], 1)
        self.assertEqual(rows["1999-07-13"]["senate_unattached"], 1)
        self.assertEqual(rows["1999-11-01"]["senate_r"], 1)
        self.assertEqual(rows["2001-01-20"]["senate_control"], "R")
        self.assertEqual(rows["2001-06-06"]["senate_control"], "D")


if __name__ == "__main__":
    unittest.main()
