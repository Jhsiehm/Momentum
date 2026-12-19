"""Synthetic boundary checks for service and state election context."""
from datetime import date, timedelta
import unittest

from scripts import agenda_context as a


class ContextTest(unittest.TestCase):
    def test_federal_calendar_and_horizons(self):
        for year, nov in ((2018, 6), (2020, 3), (2022, 8), (2024, 5), (2026, 3)):
            vote = date(year, 11, nov)
            self.assertEqual(a.general(year), vote)
            for days in (14, 90):
                before = a.election(vote - timedelta(days=days), days, "KY")
                self.assertEqual(before["general_in_window"], 1)
                self.assertEqual(before["midterm_in_window"], int(year % 4 == 2))
                self.assertEqual(a.election(vote-timedelta(days=days+1), days, "KY")["general_in_window"], 0)
                self.assertEqual(a.election(vote, days, "KY")["general_in_window"], 0)
                self.assertEqual(a.election(vote+timedelta(days=1), days, "KY")["post_midterm"], int(year % 4 == 2))

    def test_only_elapsed_regular_house_dates(self):
        self.assertEqual(sum(map(len, a.PRIMARY.values())), 251)
        # New York split in 2022. June was a Senate primary.
        self.assertEqual(a.election(date(2022, 6, 28), 90, "NY")["state_primary_0_30"], 0)
        for offset, flags in ((-1, (0, 0)), (0, (1, 0)), (30, (1, 0)), (31, (0, 1)),
                              (90, (0, 1)), (91, (0, 0))):
            row = a.election(date(2022, 8, 23) + timedelta(days=offset), 14, "NY")
            self.assertEqual((row["state_primary_0_30"], row["state_primary_31_90"]), flags)
        self.assertEqual(a.election(date(2026, 8, 10), 14, "AL")["state_primary_31_90"], 1)
        self.assertEqual(a.election(date(2026, 8, 11), 14, "AL")["state_primary_0_30"], 1)
        self.assertEqual(a.election(date(2026, 8, 7), 14, "LA")["primary_covered"], 0)
        self.assertEqual(a.election(date(2024, 6, 4), 14, "DC")["state_primary_0_30"], 1)

    def test_transfer_and_formal_caucus_gap(self):
        t = dict(party="Independent", caucus="Democrat", party_affiliations=[
            dict(start="2019-01-03", end="2024-05-31", party="Democrat"),
            dict(start="2024-05-31", end="2025-01-03", party="Independent", caucus="Democrat")])
        self.assertEqual(a.affiliation("M001183", t, "2024-05-30"), ("D", "D"))
        self.assertEqual(a.affiliation("M001183", t, "2024-05-31"), ("I", "D"))
        with self.assertRaises(ValueError):
            a.affiliation("M001183", t, "2019-01-02")
        k = dict(party="Independent", caucus="Republican")
        for day, side in (("2026-03-17", "R"), ("2026-03-18", "U"), ("2026-04-14", "U"), ("2026-04-15", "R")):
            self.assertEqual(a.affiliation("K000401", k, day), ("I", side))
        self.assertEqual(a.affiliation("A000367", dict(party="Libertarian"), "2020-07-20"), ("L", "U"))

    def test_seats_gaps_and_tie_breaks(self):
        senators = [(str(i), dict(chamber="Senate", state=str(i//2), district=None,
                                   party="Republican" if i % 2 else "Democrat"), "2019-01-03", "2025-01-03")
                    for i in range(100)]
        rep = ("h", dict(chamber="House", state="MA", district=1, party="Democrat"), "2019-01-03", "2022-05-01")
        seats = a.census(senators + [rep], "2021-01-20")
        self.assertEqual(seats["Senate"]["control"], "D")
        self.assertEqual(a.census(senators, "2021-01-19")["Senate"]["control"], "R")
        self.assertEqual(a.margin(seats, "D")["sponsor_controls_both"], 1)
        self.assertEqual(a.margin(seats, "D")["senate_sponsor_edge"], 0)
        self.assertEqual(a.margin(seats, "R")["house_sponsor_edge"], -1)
        self.assertEqual(a.margin(seats, "U")["house_sponsor_edge"], 0)
        self.assertEqual(a.census(senators + [rep], "2022-05-01")["House"]["vacant"], 435)
        with self.assertRaises(ValueError):
            a.census(senators + [rep, ("another", *rep[1:])], "2021-01-20")
        with self.assertRaises(ValueError):
            a.census(senators + [senators[0]], "2021-01-20")
