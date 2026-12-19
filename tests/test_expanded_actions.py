"""Earlier BILLSTATUS variants, event identity, date boundaries and duplicate controls."""
from collections import Counter
from xml.etree import ElementTree as ET
import unittest

from scripts import expanded_actions as a


def example(actions, panel="hsif00", sub="hsif14", activity=(), legacy=False):
    b = ET.fromstring("<bill><originChamber>House</originChamber><introducedDate>2005-01-04</introducedDate>"
                      "<actions/><committees/></bill>")
    dest = ET.SubElement(b.find("committees"), "billCommittees") if legacy else b.find("committees")
    p = ET.SubElement(dest, "item")
    ET.SubElement(p, "systemCode").text = panel
    ET.SubElement(p, "chamber").text = "House"
    ET.SubElement(p, "activities").append(ET.fromstring(
        "<item><name>Referred To</name><date>2005-01-04T13:20:00Z</date></item>"))
    unit = ET.SubElement(ET.SubElement(p, "subcommittees"), "item")
    ET.SubElement(unit, "systemCode").text = sub
    items = ET.SubElement(unit, "activities")
    for when, name in activity:
        x = ET.SubElement(items, "item")
        ET.SubElement(x, "date").text = when
        ET.SubElement(x, "name").text = name
    for when, code, text in actions:
        x = ET.SubElement(b.find("actions"), "item")
        ET.SubElement(x, "type").text = "Committee"
        ET.SubElement(x, "actionDate").text = when
        ET.SubElement(x, "text").text = text
        if code:
            ET.SubElement(ET.SubElement(ET.SubElement(x, "committees"), "item"), "systemCode").text = code
    return b


class ExpandedCommitteeTests(unittest.TestCase):
    def test_legacy_and_modern_committee_wrappers(self):
        for legacy in (True, False):
            b = example([], activity=[("2005-01-07T02:00:00Z", "Hearings by")], legacy=legacy)
            intro, panel, ev = a.extract(b, 109, Counter())
            self.assertEqual((intro, panel), ("2005-01-04", "hsif00"))
            self.assertEqual(ev, {("2005-01-06", "hsif00", "hearing"): 2})

    def test_recognize_older_phrasing(self):
        for label, text in [
                ("referral", "Committee on Governmental Affairs referred to Subcommittee on Management."),
                ("referral", "Late Referral to Subcommittee on Children (March 23, 2009)."),
                ("hearing", "Subcommittees on Fisheries and Forests held a joint hearing."),
                ("consideration", "Committee on Governmental Affairs. Began consideration of.")]:
            self.assertEqual(a.kinds("Committee", text, Counter()), {label})
        self.assertEqual(a.kinds("IntroReferral", "Committees on Aging and Small Business. Joint hearings held.",
                                 Counter()), {"hearing"})
        self.assertFalse(a.kinds("Floor", "Hearings held.", Counter()))
        self.assertFalse(a.kinds("IntroReferral", "Referred to committee for hearings.", Counter()))

    def test_different_measure_order(self):
        logs = Counter()
        self.assertFalse(a.kinds("Committee", "Measure incorporated into measure S.1321 ordered to be reported.", logs))
        self.assertFalse(a.kinds("Committee", "Provisions of measure incorporated into measure S. 1235, "
                                  "as amended, ordered to be reported.", logs))
        self.assertEqual(a.kinds("Committee", "Ordered to be reported. Amendment incorporated S. 111.", logs),
                         {"order"})
        self.assertEqual(logs["other_measure_order"], 2)

    def test_ambiguous_and_unattributed_orders(self):
        d = "2005-01-06"
        row = (d, None, "Ordered to be reported.")
        mark = (d, "hsif14", "Subcommittee consideration and markup session held.")
        second = (d, "hsju00", "Committee Hearings Held.")
        for actions in ([row], [mark, second, row]):
            self.assertIn((d, "unknown", "order"),
                          a.extract(example(actions, activity=[(d, "Markup by")]), 109, Counter())[2])
        b = example([mark, row], activity=[(d, "Markup by")])
        self.assertEqual(a.extract(b, 109, Counter())[2][d, "hsif00", "order"], 4)

    def test_deduplicate_incomplete_referral(self):
        d = "2005-02-01"
        left = (d, None, "Committee referred to Subcommittee on.")
        right = (d, "hsif14", "Committee referred to Subcommittee on Health.")
        for actions, flag in [([left], 5), ([left, right], 3)]:
            b = example(actions, activity=[(d, "Referred to")])
            self.assertEqual(a.extract(b, 109, Counter())[2], {(d, "hsif00", "referral"): flag})

    def test_date_limits_and_unknowns(self):
        b = example([("2005-01-03", "hsif14", "Hearings held."),
                     ("2007-01-03", "hsif14", "Hearings held."),
                     ("2005-01-15", None, "Hearings held."),
                     ("2005-02-10", "jcse00", "Hearings held.")],
                    activity=[("", "Markup by"), ("2005-01-16", "Hearings by")])
        _, _, e = a.extract(b, 109, Counter())
        self.assertEqual(e, {("2005-01-15", "unknown", "hearing"): 1,
                             ("2005-02-10", "jcse00", "hearing"): 1,
                             ("2005-01-16", "hsif00", "hearing"): 2})
        with self.assertRaises(ValueError):
            a.extract(example([], sub="hsag14"), 109, Counter())


if __name__ == "__main__":
    unittest.main()
