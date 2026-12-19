"""Synthetic tests for dates, source resolution and review exclusions."""
from collections import Counter
from xml.etree import ElementTree as ET
import unittest

from scripts import agenda_actions as a


def record(actions=(), activity=(), sub=(), panel="hsif00", intro="2025-01-05"):
    b = ET.fromstring(f"<bill><introducedDate>{intro}</introducedDate><originChamber>House</originChamber>"
                      f"<actions/><committees><item><chamber>House</chamber><systemCode>{panel}</systemCode>"
                      "<activities/><subcommittees><item><systemCode>hsif14</systemCode><activities/>"
                      "</item></subcommittees></item></committees></bill>")
    for day, kind, txt, code in actions:
        t = ET.SubElement(b.find("actions"), "item")
        ET.SubElement(t, "actionDate").text = day
        ET.SubElement(t, "type").text = kind
        ET.SubElement(t, "text").text = txt
        if code:
            ET.SubElement(ET.SubElement(ET.SubElement(t, "committees"), "item"), "systemCode").text = code
    for path, items in (("", activity), ("subcommittees/item/", sub)):
        for name, day in items:
            s = ET.SubElement(b.find("committees/item/"+path+"activities"), "item")
            ET.SubElement(s, "name").text = name
            ET.SubElement(s, "date").text = day
    return a.extract(b, 119, Counter())


class CommitteeActionsTests(unittest.TestCase):
    def test_canonical_parent(self):
        self.assertEqual(a.parent("HSIF14"), "hsif00")
        self.assertEqual(a.parent("slia00"), "slia00")
        self.assertEqual(a.parent("hlig06"), "hlig00")
        self.assertEqual(a.parent("invalid"), "unknown")

    def test_holds_only(self):
        for t in ("Committee consideration held.", "Committee consideration held.Business meeting printed."):
            self.assertEqual(list(a.action_kinds(t)), ["consideration"])
        for t in ("Hearing scheduled", "Failed to report favorably", "Motion to order reported failed",
                  "Committee agreed to seek consideration under suspension of the rules", "Reported by Senator Y",
                  "Referred to the Committee on Veterans' Affairs", "Discharged from subcommittee"):
            self.assertEqual(list(a.action_kinds(t)), [])
        self.assertEqual(list(a.action_kinds("Re-referred to the Subcommittee on Health")), ["referral"])
        self.assertEqual(list(a.action_kinds("Hearing held prior to introduction")), ["hearing"])

    def test_same_day_and_timezones(self):
        evt = ("2025-01-06", "Committee", "Subcommittee Hearings Held.", "hsif14")
        _, panels, rows = record([evt, evt], [("Referred To", "2025-01-05T20:11:01Z")],
                                 [("Hearings by", "2025-01-07T03:00:15Z")])
        self.assertEqual(panels, "hsif00")
        self.assertEqual(rows, {("2025-01-06", "hsif00", "hearing"): 3})
        self.assertEqual(a.local_day("2025-06-11T04:01:00Z"), "2025-06-11")
        self.assertRaises(ValueError, a.local_day, "2025-01-05T03:15:01")

    def test_order_identity_requires_two_sources_and_a_unique_panel(self):
        order = ("2025-01-07", "Committee", "Ordered to be reported.", None)
        mark = ("2025-01-07", "Committee", "Committee consideration and Mark Up session held.", "hsif00")
        act = [("Markup By", "2025-01-07")]
        self.assertIn(("2025-01-07", "unknown", "order"), record([order, mark])[2])
        rows = record([order, mark], act)[2]
        self.assertEqual(rows[order[0], "hsif00", "order"], 4)
        self.assertEqual(rows[order[0], "hsif00", "markup"], 3)
        self.assertEqual(rows[order[0], "hsif00", "consideration"], 1)
        other = ("2025-01-07", "Committee", "Hearings held.", "hsju00")
        self.assertIn(("2025-01-07", "unknown", "order"), record([order, mark, other], act)[2])

    def test_exclusions_and_subcommittee_referrals(self):
        heard = [("2025-01-04", "Committee", "Hearings held.", "hsif14"),
                 ("2025-01-06", "Floor", "Hearings held.", "hsif14"),
                 ("2026-12-19", "Committee", "Hearings held.", "hsif14")]
        _, panels, rows = record(heard, [("Referred to", "2025-01-06"), ("Hearings by", "")],
                                 [("Referred to", "2025-01-07"), ("Reported by", "2025-01-08")])
        self.assertEqual(panels, "unknown")
        self.assertEqual(rows, {("2025-01-07", "hsif00", "referral"): 2})


if __name__ == "__main__":
    unittest.main()
