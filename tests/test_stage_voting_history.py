"""Small adverse and boundary cases for the member-history analysis."""
from collections import Counter
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts import stage_voting_history as votes, stage_member_match as match
from scripts.stage_history_export import tsv


class TestVotingHistory(unittest.TestCase):
    def test_question_specific_passage(self):
        for q in ("On Passage","On Passage of the Bill", "On Motion to Suspend the Rules and Pass, as Amended",
                  "Suspend Rules and Pass", "Supend the Rules and Pass Amended"):
            self.assertIsNotNone(votes.DECISION.fullmatch(q))
        for q in ("On Passage Over Veto", "On the Cloture Motion", "On Motion to Recommit",
                  "On Agreeing to the Amendment", "On Motion to Suspend the Rules and Agree"):
            self.assertIsNone(votes.DECISION.fullmatch(q))
        self.assertEqual(votes.bill_id("H.R. 23",118),"hr23-118")
        self.assertEqual(votes.bill_id("S. 23",118),"s23-118")
        for invalid in ("S.Amdt. 7", "H.Res. 4","S.J.Res. 20","HR003", "HR5 / S6", ""):
            self.assertEqual(votes.bill_id(invalid,118),"")

    def test_agreement_leaves_subject_out(self):
        tallies = Counter({"1":2,"6":1})
        self.assertIsNone(votes.party_match("1",tallies))
        self.assertEqual(votes.party_match("6",tallies),0)
        self.assertIsNone(votes.party_match("6",Counter({"6":1})))
        self.assertEqual(votes.party_match("6",Counter({"6":2})),1)
        for code in "02345789":
            self.assertIsNone(votes.party_match(code,tallies))

    def test_prior_bands_are_disjoint(self):
        self.assertEqual([votes.experience(x,y) for x,y in [(0,0),(0,4),(1,11),(1,10)]],
                         ["No prior bills","No prior passage","Below 10%, positive","10% or more"])
        self.assertEqual([votes.voting(x,y) for x,y in [(9,9),(8,10),(9,10),(19,20)]],
                         ["Under 10 comparisons","Below 90%","90% to under 95%","95% or more"])

    def test_numeric_id_and_nonmember(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/"casts.csv"
            p.write_text("chamber,rollnumber,icpsr,cast_code\nHouse,1,127.0,1\nHouse,1,128,0\n"
                         "President,1,99909,6\nHouse,2,127.0,9\n")
            self.assertEqual(list(votes.rollgroups(p)),[("1",[("127","1")]),("2",[("127","9")])])

    def test_writer(self):
        out = BytesIO()
        votes.tabrow(out,"a",0,1,None)
        self.assertEqual(out.getvalue(),b"a\t0\t1\t\n")
        for field in (" =4+2","-1","@name","+SUM(A1)"):
            with self.assertRaises(ValueError):
                votes.tabrow(out, field)
            with self.assertRaises(ValueError):
                tsv([{"field":field}])

    def test_standardize_to_high_group_and_exclude_outside_support(self):
        def row(policy, high, event):
            return {**dict.fromkeys(match.COMMON,"example"), "congress":"117", "policy":policy,
                    "agreement":"Below 90%", "prior_passage":"10% or more" if high else "No prior passage",
                    "intro_90":event}
        cases = [row("A",1,1),row("A",1,0),row("A",0,0),row("B",1,0),row("B",0,1),row("C",1,1)]
        r = list(match.compare(cases,"prior_passage"))[-1]
        self.assertEqual((r["high"],r["low"],r["unmatched_high"]),(3,2,1))
        self.assertAlmostEqual(r["low_weighted"],1/3)
        self.assertEqual(r["gap_points"],0)
        self.assertIsNone(list(match.compare(cases[:1],"prior_passage"))[0]["high_rate"])
