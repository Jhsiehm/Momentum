"""Synthetic checks on the supplementary casebook and sponsorship aggregations."""
import unittest
from xml.etree.ElementTree import Element, SubElement

from scripts import stage_sponsors as roles
from scripts import stage_stalls as stalls


def record(*entries):
    bill = Element("bill")
    actions = SubElement(bill, "actions")
    for day, code, text in entries + (("2023-02-01", "8000", "Passed House."),):
        action = SubElement(actions, "item")
        for field, value in (("actionDate", day), ("actionCode", code), ("text", text)):
            SubElement(action, field).text = value
    return bill


class TestSupplementaryRoleAudit(unittest.TestCase):
    def setUp(self):
        self.row = dict(id="hr111-118", chamber="House", first="2023-02-01", latest_date="2023-04-05")

    def test_receipt_then_separate_reading_then_house_filing(self):
        bill = record(("2023-04-05", None, "Referred to the Subcommittee on Trade."),
                      ("2023-03-15", None, "Read twice and referred to the Committee on Finance."),
                      ("2023-02-02", None, "Received in the Senate."))
        self.assertEqual(stalls.trace(self.row, bill)[:2], ("Senate referral", "2023-03-15"))

    def test_tabling_reconsideration_is_not_tabling_the_bill(self):
        bill = record(("2023-02-01", "H38310", "Motion to reconsider laid on the table."))
        self.assertEqual(stalls.trace(self.row, bill)[0], "No receiving step found")

    def test_reject_second_passage_in_stalled_sample(self):
        with self.assertRaises(ValueError):
            stalls.trace(self.row, record(("2023-04-05", "17000", "Passed Senate.")))

    def test_undated_membership_requires_consistent_party(self):
        member = dict(terms=[dict(chamber="House", party_affiliations=[
            dict(start="1999-01-03", end="1999-08-01", party="Democrat"),
            dict(start="1999-08-01", end="2001-01-03", party="Republican")])])
        self.assertIsNone(roles.early_party(member, "House", 106, None))
        self.assertEqual(roles.early_party(member, "House", 106, "1999-06-15"), "D")
        self.assertEqual(roles.early_party(member, "House", 106, "1999-08-01"), "R")
        self.assertIsNone(roles.early_party(member, "Senate", 106, None))

    def test_withdrawal_rejoin_and_undated_link(self):
        first = dict(id="hr89-118", role="Cosponsor", date="2023-01-25", original=True,
                     withdrawn="2023-04-01", source="GovInfo")
        again = dict(first, date="2023-10-15", original=False, withdrawn=None)
        undated = dict(id="s15-106", role="Cosponsor", date=None, original=None,
                       withdrawn=None, source="BICAM")
        totals = roles.summarize([first, again, undated], "id")
        self.assertEqual(totals, dict(sponsored=0, cosponsored=2, original=1, withdrawn=1,
                                      active=1, undated_cosponsored=1, bills=2,
                                      first_date="2023-01-25", last_date="2023-10-15"))
        self.assertEqual(roles.summarize([first, dict(again, withdrawn="2024-02-01")], "id")["active"], 0)
