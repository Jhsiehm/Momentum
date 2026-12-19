"""Synthetic feature and temporal-isolation checks. No historical result input."""
import io
import json
import math
import unittest
from collections import Counter

from scripts import stage_priority_features as f


def bill(n, sponsor="A", joins=None, intro=1000, events=None, kind="hr", title=None):
    return f.Bill(f"{kind}{n}-117", kind, n, intro, sponsor, "D", title, joins or {}, events or {})


def graphs(prev=(), now=()):
    return f.Graph(prev, 1000), f.Graph(now, 2000)


class PriorityFeatures(unittest.TestCase):
    def test_forward_reverse_normalizers_exclude_focal_and_current_day(self):
        b = bill(1, joins={"B": [(1000, None, "R")]})
        prior = [bill(2, intro=980, joins={"B": [(985, None, "R")]}),
                 bill(3, intro=982), bill(4, "B", {"A": [(990, None, "D")]}, 980)]
        current = [b, bill(5, intro=1001, joins={"B": [(1002, None, "R")]}),
                   bill(6, intro=1002), bill(7, "B", {"A": [(1003, None, "D")]}, 1001),
                   bill(8, intro=1003, joins={"B": [(1003, None, "R")]})]
        result, _ = f.features(b, 1003, *graphs(prior, current), [], {})
        r = result["reciprocity"]
        self.assertEqual((r["prior_forward"], r["prior_reverse"], r["prior_mutual_share"]), (.5, 1, 1))
        self.assertEqual((r["rolling_forward"], r["rolling_reverse"], r["rolling_mutual_share"]), (.5, 0, 0))
        self.assertEqual((r["reverse_before_join"], r["reverse_within_90"], r["repeat_exchange_share"]), (1, 1, 0))
        later, _ = f.features(b, 1004, *graphs(prior, current), [], {})
        self.assertEqual(later["reciprocity"]["repeat_exchange_share"], 1)

    def test_no_future_perturbation(self):
        base = bill(21, joins={"B": [(1001, None, "D")]}, title=b"same")
        altered = base._replace(backers={"B": [(1001, 1004, "D")], "C": [(1009, None, "R")]},
                                events={"hearing": [1004], "rule": [1005], "origin": [1007]})
        reverse = bill(22, "B", {"A": [(1005, None, "D")]}, 1004)
        peer = bill(23, kind="s", intro=1005, title=b"same", events={"movement": [1007]})
        control = f.features(base, 1003, *graphs(now=[base]), [], {})
        check = f.features(altered, 1003, *graphs(now=[altered, reverse]), [("B", 1006, 1100)],
                           {("s", b"same"): [peer]})
        self.assertEqual(control, check)
        self.assertEqual(control[0]["reciprocity"]["rolling_forward"], 0)
        self.assertEqual(sum(len(g) for g in control[0].values()), 41)

    def test_coalition_prior_history(self):
        prior = [bill(1, "B", {"C": [(901, None, "R")]}, 900, {"origin": [902]}),
                 bill(2, "D", {"B": [(903, None, "R")]}, 901),
                 bill(3, "B", intro=902, events={"origin": [1000]})]
        b = bill(4, joins={"B": [(1000, None, "D")], "E": [(1002, None, "D")]})
        result, _ = f.features(b, 1002, *graphs(prior, [b]), [], {})
        a = result["coalition"]
        self.assertEqual((a["prior_passage_mean"], a["prior_passage_max"], a["prior_coverage"]), (.5, .5, .5))
        self.assertAlmostEqual(a["prior_reach_mean"], math.log(2))
        self.assertEqual((a["prior_cross_party_mean"], a["prior_selectivity_mean"]), (1, 0))
        self.assertEqual((a["post_intro_share"], a["withdrawal_share"]), (.5, 0))

    def test_reciprocation_requires_order(self):
        b = bill(1, joins={"B": [(1005, None, "R")]})
        for join, expected in ((914, (1, 0)), (915, (1, 1)), (1005, (0, 0)), (1006, (0, 0))):
            other = bill(2, "B", {"A": [(join, None, "D")]}, min(1001, join))
            previous, current = ([other], [b]) if join < 1000 else ([], [b, other])
            result, _ = f.features(b, 1010, *graphs(previous, current), [], {})
            ties = result["reciprocity"]
            self.assertEqual((ties["reverse_before_join"], ties["reverse_within_90"]), expected)

    def test_leadership_withdrawal_and_rejoin(self):
        b = bill(20, joins={"B": [(1000, 1005, "R"), (1007, None, "R")]})
        g = graphs(now=[b])
        for cut, n, lead, supporter in ((1000, 1, 1, 0), (1004, 1, 0, 1), (1005, 0, 0, 0), (1007, 1, 0, 1)):
            result, size = f.features(b, cut, *g, [("A", 999, 1004), ("B", 1004, 1008)], {})
            a = result["priority"]
            self.assertEqual((size, a["sponsor_leader"], a["leader_cosponsor"]), (n, lead, supporter))
            self.assertEqual((a["major_party_balance"], a["opposition_share"], a["low_number"]), (n, n, 1))
            self.assertEqual(a["bipartisan_launch"], int(cut < 1005))
            self.assertEqual(result["coalition"]["withdrawal_share"], 1-n)
            self.assertEqual(result["reciprocity"]["rolling_forward"], 0)

    def test_companion_intro_and_action_clipping(self):
        title = "To authorize local transit construction and infrastructure in 2022."
        key = f.title_key(title)
        self.assertTrue(key)
        self.assertEqual(f.title_key("A bill " + title), key)
        self.assertNotEqual(f.title_key(title.replace("2022", "2023")), key)
        self.assertIsNone(f.title_key("To amend the Act."))
        b = bill(23, title=key)
        peer = bill(24, kind="s", intro=1002, title=key, events={"movement": [1003], "origin": [1004]})
        indexes = {("s", key): [peer], ("hr", key): [b]}
        for d, expected in ((1001, (0, 0, 0)), (1002, (1, 0, 0)), (1003, (1, 1, 0)), (1004, (1, 1, 1))):
            a = f.priority(b, d, {}, [], indexes)
            self.assertEqual((a["companion_present"], a["companion_active"], a["companion_passed"]), expected)

    def test_hearings_reports_calendar_and_distinct_days(self):
        b = bill(1, events={"hearing": [1000, 1016], "calendar": [1015], "activity": [1008, 1009, 1014, 1015],
                            "committee": [1000], "report": [1015], "proceed": [1015]})
        a, z = f.schedule(b, 1014), f.schedule(b, 1015)
        self.assertEqual((a["heard"], a["recent_hearing"], a["recent_calendar"], a["action_burst"]), (1, 1, 0, 3))
        self.assertEqual((z["heard"], z["recent_hearing"], z["recent_calendar"], z["action_burst"]), (1, 0, 1, 3))
        self.assertAlmostEqual(z["days_since_hearing_log"], math.log(16))
        self.assertEqual((z["recent_report"], z["cloture_or_proceed"]), (1, 1))

    def test_xml_parsing_and_narrow_signal_types(self):
        raw = b"""<billStatus><bill><congress>117</congress><billType>HR</billType><billNumber>1</billNumber>
        <introducedDate>2021-02-01</introducedDate><sponsors><item><identifiers><bioguideId>A</bioguideId>
        </identifiers><party>D</party></item></sponsors>
        <cosponsors><item><bioguideId>B</bioguideId><sponsorshipDate>2021-02-03</sponsorshipDate></item></cosponsors>
        <titles><item><titleType>Official Title as Passed</titleType><title>An unrelated later long official title</title></item></titles>
        <actions><item><actionDate>2021-02-01</actionDate><type>Committee</type><text>Hearings held.</text></item>
        <item><actionDate>2021-02-01</actionDate><type>Committee</type><text>Mark-up session held.</text></item>
        <item><actionDate>2021-02-01</actionDate><type>Committee</type><text>Ordered to be reported.</text></item>
        <item><actionDate>2021-02-03</actionDate><type>Floor</type><actionCode>H1L210</actionCode></item>
        <item><type>Calendars</type><text>Placed on the calendar.</text></item></actions></bill></billStatus>"""
        audit = Counter()
        b = f.parse(raw, "BILLSTATUS-117hr1.xml", 117, "hr", audit)
        a = f.schedule(b, b.intro)
        self.assertEqual((a["heard"], a["marked_up"], a["ordered_report"], a["action_burst"]), (1, 1, 1, 1))
        self.assertEqual((a["rule_or_suspension"], a["recent_calendar"], audit["excluded_actions"]), (0, 0, 1))
        self.assertFalse(b.title)
        self.assertNotIn("hearing", f.signals("hr", "", "", "Committee", "Hearings scheduled."))
        self.assertNotIn("origin", f.signals("hr", "8000", "", "Floor", ""))
        self.assertIn("origin", f.signals("hr", "8000", "9", "Floor", ""))
        self.assertFalse(f.active_at(b, b.intro)[0])

    def test_query_guard(self):
        row = dict(id="s22-119", congress=119, stage="short_intro", checkpoint="2026-11-26", x={})
        def read(*items):
            return f.read_queries(io.StringIO("".join(json.dumps(i)+"\n" for i in items)))
        self.assertEqual(read(row)[1], 1)
        for invalid in [(row, row), (dict(row, y=1),), (dict(row, checkpoint="2026-11-27"),),
                        (dict(row, congress=118),), (dict(row, stage="bad"),)]:
            with self.assertRaises(ValueError):
                read(*invalid)


if __name__ == "__main__":
    unittest.main()
