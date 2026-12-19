"""Synthetic archive cases. No network, legislative results or forecast store."""
from datetime import date
import unittest

from scripts import stage_floor_notices as floor


def xml(name="H.R. 120", week="2017-01-09", congress=115, extra="", remove="", published=None):
    return f"""<floorschedule congress-num="{congress}" week-date="{week}"
       orig-publish-date="2017-01-03T12:00:00" update-date="2017-02-01T16:00:00">
      <publish-dates><publish-date date="2017-01-03T12:00:00"/>
        <publish-date date="2017-01-05T17:00:11.727"/>
        <publish-date date="2017-01-06T10:45:47.460"/>
        <publish-date date="2017-02-01T16:00:00"/></publish-dates>
      <category><floor-items><floor-item id="100" add-date="2017-01-05T16:39:47.777"
       publish-date="{published if published is not None else '2017-01-05T17:00:11.727'}"
       remove-date="{remove}"><legis-num>{name}</legis-num>
       <floor-text>See S. 2345</floor-text>{extra}
       <floor-subitems><floor-subitem add-date="2017-02-01T15:00:00">
       <legis-num>S. 112</legis-num></floor-subitem></floor-subitems>
      </floor-item></floor-items></category>
      </floorschedule>""".encode()


def item(**kw):
    week = date.fromisoformat(kw.get("week", "2017-01-09"))
    rows = floor.parse(xml(**kw), week)
    if len(rows) != 1:
        raise AssertionError("Expect exactly one primary item")
    return rows[0]


class HouseNoticeTests(unittest.TestCase):
    def test_congress_weeks_and_addresses(self):
        weeks = floor.weeks()
        self.assertEqual((len(weeks), len(set(weeks))), (520, 520))
        self.assertTrue(all(d.weekday() == 0 for d in weeks))
        self.assertEqual(floor.address(weeks[1]), "https://docs.house.gov/billsthisweek/20170109/20170109.xml")
        self.assertEqual(weeks[-1], date(2026, 12, 14))
        self.assertEqual(item(week="2017-01-02", congress=114)["status"], "congress_boundary")
        self.assertEqual(item(week="2017-01-02")["status"], "congress_boundary")
        self.assertEqual(item(congress=116)["status"], "congress_boundary")

    def test_direct_bill_only_ignoring_subitems_and_other_mentions(self):
        for number, bid in [("S. 23", "s23-115"), ("H. R. 8", "hr8-115"), ("HR 1", "hr1-115")]:
            self.assertEqual(item(name=number)["id"], bid)
        for other in ["H.Res. 15", "H. J. Res. 45", "Senate amendment to H.R. 30", "H.R. ____",
                      "H.R. 0", "S. 05", "H.R. 1 and H.R. 20", ""]:
            self.assertEqual(item(name=other)["status"], "no_direct_bill")

    def test_item_updates_delay_but_removal_does_not_rewrite_history(self):
        old = item(remove="2017-01-06T11:00:00")
        self.assertEqual((old["status"], old["available"]), ("eligible", "2017-01-05"))
        new = item(extra="""<updates><update-date date="2017-01-06T10:29:55.807"
            publish-date="2017-01-06T10:45:47.460"/></updates>""")
        self.assertEqual((new["status"], new["available"]), ("eligible", "2017-01-06"))
        self.assertIn("2017-01-06T10:29:55.807", new["updates"])
        self.assertIn("2017-01-06T10:45:47.460", new["updates"])
        self.assertEqual(floor.eligible([new, old, old]), [
            dict(id="hr120-115", week="2017-01-09", available="2017-01-05")])

    def test_new_attachment_is_distinct_from_bill_listing(self):
        rec = item(extra="""<files><file add-date="2017-01-06T10:29:56.280"
                    publish-date="2017-01-05T17:00:11.727"/></files>""")
        self.assertEqual(rec["available"], "2017-01-05")
        self.assertIn("2017-01-06T10:29:56.280", rec["files"])

    def test_no_backdating_for_gaps_or_invalid_timestamps(self):
        self.assertEqual(item(published="")["status"], "missing_or_invalid_timestamp")
        for stamp in ["2017-01-03T12:00:00", "2017-01-05T18:00:11.727"]:
            self.assertEqual(item(published=stamp)["status"], "unconfirmed_publication")
        rec = item(extra="""<updates><update-date date="2017-01-06T10:29:55.807"/></updates>""")
        self.assertEqual(rec["status"], "missing_or_invalid_timestamp")
        rec = item(extra="""<updates><update-date date="2017-02-01T10:00:00"
            publish-date="2017-02-01T16:00:00"/></updates>""")
        self.assertEqual(rec["status"], "after_week")
        self.assertEqual(floor.eligible([rec]), [])

    def test_invalid_source(self):
        for body in (b"<!ENTITY private 'foo'>", b"<html/>", xml(week="2017-01-16")):
            with self.assertRaises(ValueError):
                floor.parse(body, date(2017, 1, 9))
