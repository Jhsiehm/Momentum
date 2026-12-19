"""Public calendar format, publication clocks and strict cross-study inclusion."""
from datetime import date
from pathlib import Path
import tempfile
import unittest

from scripts import expanded_house as ledger, expanded_house_capture as capture, expanded_house_events as index
from scripts.expanded_house_omissions import sample
from tests.test_agenda_house import DAY, FIRST, SECOND, THIRD, LAST, document, update, xml


class ExpandedHouse(unittest.TestCase):
    def rows(self, data):
        event, docs = ledger.record(data, "101", {DAY})
        return ledger.registers([event], {"101": docs})

    def test_month_requires_all_days(self):
        def data(n):
            return "".join(f'<td class="calendarRow11">ByDay.aspx?DayID=02{i:02}2024 '
                           f"ByEvent.aspx?EventID=1{i:02}</td>" for i in range(1, n+1)).encode()
        self.assertEqual(capture.month_rows(data(29), 2024, 2)[date(2024, 2, 29)], {"129"})
        with self.assertRaises(ValueError):
            capture.month_rows(data(28), 2024, 2)

    def test_all_panel_calendar_and_title_gates(self):
        raw = (b'<span id="LabelPageTitle">Tuesday, July 14, 2026</span>'
               b'<tr><a href="ByEvent.aspx?EventID=10" title="Various Measures">A</a></tr>'
               b'<tr><a href="ByEvent.aspx?EventID=11" title="H.R. 14 &amp; S. 2">B</a></tr>')
        self.assertEqual(capture.day_rows(raw, date.fromisoformat(DAY)),
                         {"10": "Various Measures", "11": "H.R. 14 & S. 2"})
        for title in ("Committee Business", "Various Measures", "H.R. 2", "S.1991", "Markup",
                      "Consideration of the budget", "Legislative hearing", "H. J. Res. 55"):
            self.assertTrue(index.BILL.search(title) or index.BUSINESS.search(title))
        with self.assertRaises(ValueError):
            capture.day_rows(raw, date(2026, 7, 15))

    def test_xml_locators_and_cache_are_bounded(self):
        self.assertEqual(index.direct_url("115500", "HMKP-118-AG09-20230501"),
                         "https://docs.house.gov/meetings/AG/AG09/20230501/115500/HMKP-118-AG09-20230501.xml")
        with self.assertRaises(ValueError):
            index.direct_url("../../", "HHRG-118-AG00-20230501")
        with tempfile.TemporaryDirectory() as d:
            source = index.EventSources(Path(d), prior=None)
            with self.assertRaises(ValueError):
                source.get("wrong", "https://example.com/meetings")
            with self.assertRaises(FileNotFoundError):
                source.get("absent", index.CLERK)

    def test_non_ec_and_select_panels(self):
        data = xml(code="JU00").replace(b'</subcommittees>', b'<committee-name id="IG02"/></subcommittees>')
        pr, nr = self.rows(data)
        self.assertEqual({r["panel"] for r in pr}, {"hsju00", "hlig02"})
        self.assertEqual((len(nr), nr[0]["id"]), (1, "hr101-119"))
        self.assertEqual(self.rows(xml(code=""))[0], [])
        self.assertEqual(self.rows(xml(code="QQ00"))[0], [])
        for code in ("FD", "VC", "EF", "MH", "ZS", "CN", "IJ"):
            self.assertEqual(self.rows(xml(code=code+"00"))[0][0]["panel"], "hs"+code.lower()+"00")

    def test_earlier_congress_backfill(self):
        raw = xml().replace(b'2026', b'2012').replace(b'"119"', b'"112"')
        e, docs = ledger.record(raw, "101", {"2012-07-14"})
        self.assertEqual((e["reason"], docs[0]["id"]), ("eligible", "hr101-112"))
        self.assertEqual(ledger.record(raw, "101", {DAY})[0]["reason"], "date_mismatch")
        self.assertEqual(self.rows(xml().replace(b'"119"', b'"112"')), ([], []))

    def test_revisions_cancellations_and_removals(self):
        for name in ("P", "C", "X"):
            self.assertEqual(self.rows(xml(status=name)), ([], []))
        self.assertEqual(self.rows(xml(changes=update(SECOND, ""))), ([], []))
        self.assertEqual(self.rows(xml(status="R", changes=update(FIRST))), ([], []))
        self.assertEqual(self.rows(xml(document(changes=update(THIRD, SECOND))))[1], [])
        self.assertEqual(self.rows(xml(document(changes=update(LAST))))[1], [])
        p, n = self.rows(xml(document(changes=update(THIRD), removed=LAST), status="R"))
        self.assertEqual((p[0]["available"], n[0]["available"]), (SECOND[:10], THIRD[:10]))

    def test_number_conflicts_and_linked_file(self):
        for doc in [document("H.R. 101", "S. 101"), document("123", "S. 125"),
                    document(filename="H.R. 102"), document("H.J. Res. 25")]:
            self.assertEqual(self.rows(xml(doc))[1], [])
        for linked in ("118HR101ih", "119S101is", "119HR102ih"):
            raw = xml().replace(b"</meeting-document>",
                    f'<files><file doc-url="https://docs.house.gov/BILLS-{linked}.pdf"/></files></meeting-document>'.encode())
            self.assertEqual(ledger.record(raw, "101", {DAY})[1][0]["reason"], "file_link_conflict")
        self.assertEqual(self.rows(xml(document("100", "1. S. 100, A proposal")))[1][0]["id"], "s100-119")

    def test_omissions_are_disjoint_fixed_and_reorder_invariant(self):
        keys = [str(i) for i in range(100000, 100100)]
        selected = set(keys[10:20])
        chosen = sample(keys, selected)
        self.assertEqual(chosen, sample(reversed(keys), selected))
        self.assertEqual(len(set(chosen)), 80)
        self.assertFalse(set(chosen) & selected)
        self.assertEqual(chosen[:3], sample(keys, selected, size=3))

    def test_distinct_old_rows_required(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"old.tsv"
            path.write_text("id\tevent\nhr1-119\t101\n")
            self.assertEqual(ledger.inclusion([{"id":"hr1-119", "event":"101"}], path), 1)
            with self.assertRaises(ValueError):
                ledger.inclusion([{"id":"hr1-119", "event":"102"}], path)
