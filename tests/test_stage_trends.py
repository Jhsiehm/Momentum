"""Contract tests for the exploratory study. No downloaded files required."""
from collections import Counter
from datetime import date, timedelta
import tempfile
import unittest
from pathlib import Path

from scripts import stage_correlates as rates, stage_trends as stages


def action(day, code="", typ="Floor", text="", source="9"):
    return dict(date=(date(2023, 2, 1) + timedelta(days=day)).isoformat(),
                code=code, type=typ, text=text, source=source)


def bill(*actions, ident="hr123-118"):
    return stages.classify(dict(id=ident, intro="2023-02-01", actions=actions, bipartisan=False,
                                sponsor="A000001", referrals=["hsju00"], party="R", policy="Law"))


class TestStageTrends(unittest.TestCase):
    def test_referral_calendar_and_rule_are_not_consideration(self):
        r = bill(action(0, typ="Committee", text="Referred to the Subcommittee."),
                 action(1, typ="Committee", text="Committee discharged."),
                 action(5, "H8D000", text="Sponsor changed.", source="2"),
                 action(6, typ="Calendars", text="Placed on the Union Calendar."))
        self.assertIsNone(r["committee"])
        self.assertIsNone(r["floor"])
        self.assertTrue(stages.attention(r)[1]["calendar"])

    def test_preintro_work_does_not_displace_in_window_work(self):
        r = bill(action(-2, typ="Committee", text="Hearings held."),
                 action(22, typ="Committee", text="Ordered to be Reported."))
        self.assertEqual(r["committee"], "2023-02-23")
        self.assertTrue(stages.attention(r)[1]["committee"])

    def test_both_chambers_and_resolution_are_different(self):
        r = bill(action(5, "8000"), action(6, "17000"), action(7, "H82000", "ResolvingDifferences", source="2"))
        self.assertEqual(r["second"], "2023-02-07")
        self.assertIsNone(r["resolve"])
        r = bill(action(8, "19500", "NotUsed"), action(6, "17000"), action(5, "8000"))
        self.assertEqual(r["resolve"], "2023-02-09")
        self.assertIsNone(bill(action(1, "8000"), action(2, "19500"))["resolve"])
        self.assertIsNone(bill(action(1, "8000", source="2"))["first"])

    def test_vote_can_recover_and_open_is_not_failure(self):
        self.assertEqual(bill(action(1, "9000"))["disposition"], "Failed passage vote")
        self.assertEqual(bill(action(1, "9000"), action(5, "8000"))["disposition"], "No law recorded")
        self.assertEqual(bill(action(1, "9000"), ident="hr123-119")["disposition"], "Open")
        r = bill(action(1, "8000"), action(5, "17000"), action(7, "31000", "President", "Vetoed by President."),
                 action(10, "36000", "BecameLaw"))
        self.assertEqual(r["disposition"], "Law")

    def test_ever_reached_ties_and_closure(self):
        rows = [bill(action(2, "8000"), ident=f"hr{i}-118") for i in (4, 1, 2)]
        rows.append(bill(action(3, "8000"), ident="hr1-119"))
        selected, info = stages.cohort(rows, "first", True, 2)
        self.assertEqual([x["id"] for x in selected], ["hr1-118", "hr2-118"])
        self.assertEqual(info["tied_excluded"], 1)

    def test_legacy_identity_and_mismatch(self):
        raw = (b"<billStatus><bill><billNumber>9</billNumber><billType>HR</billType>"
               b"<congress>117</congress><introducedDate>2021-01-03</introducedDate>"
               b"<title>Reserved for the Speaker.</title></bill></billStatus>")
        r = stages.classify(stages.extract(raw, "BILLSTATUS-117hr9.xml"))
        self.assertEqual(stages.attention(r)[0], "reserved number")
        with self.assertRaises(ValueError):
            stages.extract(raw, "BILLSTATUS-117hr2.xml")
        with self.assertRaises(ValueError):
            stages.extract(raw.replace(b"<bill>", b"<bill><type>HR</type>"), "BILLSTATUS-117hr9.xml")

    def test_90_day_clocks_have_different_boundaries(self):
        for d, hit in [(1, 1), (90, 1), (91, 0)]:
            self.assertEqual(rates.opportunity(bill(action(d, "8000")), "intro"), ("eligible", hit))
        for d in (30, 120):
            self.assertEqual(stages.attention(bill(action(d, "8000")))[0], "date boundary")
        self.assertEqual(rates.opportunity(bill(action(1, "8000")), "floor"), ("same day", None))
        self.assertTrue(stages.attention(bill(action(119, "8000")))[1]["event"])
        self.assertFalse(stages.attention(bill(action(121, "8000")))[1]["event"])
        r = bill()
        r["intro"] = "2024-10-05"
        self.assertEqual(rates.opportunity(r, "intro"), ("short window", None))

    def test_assignment_uncertainty_and_multiple_panels(self):
        parties = {"118": {"House": {"majority":"R"}, "Senate":{"majority":"D"}}}
        chairs = {"2023": {"hsju00": "A000001"}}
        r = bill()
        r["referrals"].append("other")
        self.assertEqual(rates.covariates(r, parties, chairs, [])["chair"], "Yes")
        changes = [dict(code="hsju00", start=r["intro"], end=r["intro"], chair=None)]
        self.assertEqual(rates.covariates(r, parties, chairs, changes)["chair"], "Unknown")
        r["sponsor"] = "B000001"
        self.assertEqual(rates.covariates(r, parties, chairs, [])["chair"], "Unknown")
        r["referrals"].pop()
        self.assertEqual(rates.covariates(r, parties, chairs, [])["chair"], "No")

    def test_senate_organization(self):
        parties = {"117": {"House": {"majority":"D"}, "Senate":{"majority":"D"}}}
        r = bill(ident="s1-117")
        r["intro"] = "2021-01-19"
        self.assertEqual(rates.covariates(r, parties, {}, [])["alignment"], "Majority")
        r["intro"] = "2021-01-20"
        self.assertEqual(rates.covariates(r, parties, {}, [])["alignment"], "Minority")

    def test_peers_weighted_to_chair_distribution(self):
        result = rates.compare({"a": Counter(Yes=4, No=100, No_hits=10, Yes_hits=1),
                                "b": Counter(Yes=1, No=1, No_hits=1), "c": Counter(Yes=3)})
        self.assertEqual(result["unmatched"], 3)
        self.assertAlmostEqual(result["peer_rate"], 0.28)
        self.assertEqual(rates.wilson(0, 0), (None, None))
        self.assertAlmostEqual(rates.wilson(0, 12)[0], 0)

    def test_output_is_append_only(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"receipt.json"
            stages.save(p, {"n": 1})
            stages.save(p, {"n": 1})
            with self.assertRaises(ValueError):
                stages.save(p, {"n": 2})
