"""Synthetic dated House postings, without bill status or outcome records."""
from datetime import date
import tempfile
from pathlib import Path
from unittest import TestCase

from scripts import agenda_house as house
from scripts import agenda_house_capture as capture


FIRST = "2026-07-10T17:00:00.150"
SECOND = "2026-07-12T14:01:00.220"
THIRD = "2026-07-13T14:01:00.300"
LAST = "2026-07-20T18:00:00.000"
DAY = "2026-07-14"


def update(when, published=None):
    if published is None:
        published = when
    return f'<update-date date="{when}" publish-date="{published}"/>'


def document(num="H.R. 101", text="", changes="", first=FIRST, removed="", kind="BR", filename=""):
    return f"""<meeting-document type="{kind}" add-date="{first}" publish-date="{first}"
    remove-date="{removed}"><legis-num>{num}</legis-num><description>{text}</description>
    <updates>{changes}</updates><filename-metadata><legis-num>{filename}</legis-num>
    </filename-metadata></meeting-document>"""


def xml(docs=None, changes=None, title="Markup of six bills", status="S",
        code="IF03", kind="HMTG", day=DAY):
    releases = "".join(f'<publish-date date="{s}"/>' for s in (FIRST, SECOND, THIRD, LAST))
    if docs is None:
        docs = document()
    if changes is None:
        changes = update(SECOND)
    return f"""<committee-meeting congress-num="119" meeting-type="{kind}" meeting-id="{kind}101"
    create-date="2026-07-07T11:00:00" orig-publish-date="{FIRST}" update-date="{LAST}">
    <current-status>{status}</current-status><publish-dates>{releases}</publish-dates>
    <meeting-details><updates>{changes}</updates>
    <subcommittees><committee-name id="{code}" parent-id="IF00"/></subcommittees>
    <meeting-date><calendar-date>{day}</calendar-date></meeting-date>
    <meeting-title>{title}</meeting-title></meeting-details>
    <meeting-documents>{docs}</meeting-documents></committee-meeting>""".encode()


class HouseAgendas(TestCase):
    def rows(self, raw):
        event, docs = house.record(raw, "101", DAY)
        return house.registers([event], {"101": docs})

    def test_distinct_meeting_and_document_clocks(self):
        panels, notices = self.rows(xml(document(changes=update(THIRD))))
        self.assertEqual(panels, [dict(panel="hsif03", available=SECOND[:10], meeting=DAY,
                                       kind="markup", event="101")])
        self.assertEqual(notices, [dict(id="hr101-119", available=THIRD[:10], meeting=DAY,
                                        kind="markup", event="101")])
        self.assertEqual(self.rows(xml())[1][0]["available"], SECOND[:10])

    def test_revisions_without_proof_do_not_backdate(self):
        for bad in (update(SECOND, ""), update(THIRD, SECOND), update("2026-07-11T00:00:00")):
            self.assertEqual(self.rows(xml(changes=bad)), ([], []))
            self.assertEqual(self.rows(xml(document(changes=bad)))[1], [])
        self.assertEqual(self.rows(xml(changes=update(LAST))), ([], []))
        self.assertEqual(self.rows(xml(document(first=LAST)))[1], [])
        self.assertEqual(self.rows(xml(status="R", changes=update(FIRST))), ([], []))
        self.assertEqual(len(self.rows(xml(status="R"))[1]), 1)

    def test_calendar_day_is_strict_and_congress_checked(self):
        self.assertEqual(self.rows(xml().replace(SECOND.encode(), b"2026-07-14T01:00:00")), ([], []))
        self.assertEqual(self.rows(xml(day="2026-07-15")), ([], []))
        self.assertEqual(self.rows(xml().replace(b'congress-num="119"', b'congress-num="118"')), ([], []))
        self.assertEqual(self.rows(xml(code="AG01")), ([], []))
        self.assertEqual(house.record(xml(), "101", (DAY, "2026-07-15"))[0]["reason"], "eligible")

    def test_direct_numbers_require_consistent_fields(self):
        docs = (document("H.Res. 94")+document("12")+document("123", "H.R. 124, Something else")
                +document("S. 10", filename="H.R. 10")+document("HR 984", text="S. 984")
                +document("HR 984", kind="CA")+document("001", "S. 001")
                +document("17", "H.R. 17, Infrastructure")+document("S. 31", "Some title")
                +document("91", "(2) H.R. 91")+document("82", "5.H.R. 82"))
        self.assertEqual([r["id"] for r in self.rows(xml(docs))[1]],
                         ["hr17-119", "hr82-119", "hr91-119", "s31-119"])

    def test_meeting_title_alone_is_not_a_bill_posting(self):
        p, n = self.rows(xml("", title="Legislative hearing on H.R. 123"))
        self.assertEqual((p[0]["kind"], n), ("hearing", []))
        for kind, expected in (("HHRG", "hearing"), ("HMKP", "markup"), ("HMTG", "other")):
            self.assertEqual(self.rows(xml(kind=kind, title="Business session"))[0][0]["kind"], expected)

    def test_prior_evidence_survives_removal_and_is_deduplicated(self):
        for status in ("S", "C", "P"):
            p, n = self.rows(xml(document(first=THIRD)+document(removed=LAST), status=status))
            self.assertEqual((len(p), len(n), n[0]["available"]), (1, 1, SECOND[:10]))
        self.assertEqual(self.rows(b""), ([], []))
        with self.assertRaises(ValueError):
            house.record(xml(), "100", DAY)
        inconsistent = xml().replace(b'HMTG101', b'HHRG101')
        self.assertEqual(house.record(inconsistent, "101", DAY)[0]["reason"], "type_conflict")

    def test_two_step_calendar_join(self):
        page = (b'EventSingle.aspx?EventID=44">Markup of Legislation</a></h2>'
                b'<span class="caldate"><span></span> July 14, 2026</span>')
        day = date.fromisoformat(DAY)
        self.assertEqual(capture.dates(capture.calendar(page)), [day])
        body = (b'<span id="LabelPageTitle">Tuesday, July 14, 2026</span>'
                b'<tr><a href="ByEvent.aspx?EventID=10" title="One">Committee on Agriculture</a></tr>'
                b'<tr><a href="ByEvent.aspx?EventID=11" title="Two">Committee on Energy and Commerce</a></tr>')
        self.assertEqual(list(capture.day_events(body, day)), [("11", "Two")])
        with self.assertRaises(ValueError):
            list(capture.day_events(body, date(2026, 7, 15)))

    def test_fail_closed_on_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = capture.Cache(Path(tmp))
            with self.assertRaises(FileNotFoundError):
                cache.get("absent", capture.CLERK)
            capture.save(cache.raw/"a.body", b"xml")
            capture.save(cache.raw/"a.json", capture.pack(dict(key="a", method="GET",
                         url=capture.CLERK, sha256="old", status=200)))
            with self.assertRaises(ValueError):
                cache.get("a", capture.CLERK)
