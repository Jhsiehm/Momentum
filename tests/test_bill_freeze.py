import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from engine import bill_freeze as bf


def listing(k, ids, c=119):
    names = [f"BILLSTATUS-{c}-{k}.zip"] + [f"BILLSTATUS-{c}{k}{i}.xml" for i in ids]
    return ("<html><tbody>" + "".join(
        f'<tr data-name="{n}"><a href="/bulkdata/xml/BILLSTATUS/{c}/{k}/{n}">x</a></tr>'
        for n in names) + "</tbody></html>").encode()


def xml(k="hr", n=3, c=119, intro="2026-12-20", code="1000", text="Introduced", kind="IntroReferral"):
    chamber = "House" if k == "hr" else "Senate"
    return f"""<billStatus><bill><type>{k.upper()}</type><number>{n}</number><congress>{c}</congress>
      <originChamber>{chamber}</originChamber><introducedDate>{intro}</introducedDate>
      <actions><count>1</count><item><actionDate>{intro}</actionDate><type>{kind}</type>
      <sourceSystem><code>9</code></sourceSystem><actionCode>{code}</actionCode><text>{text}</text>
      </item></actions><latestAction><actionDate>{intro}</actionDate></latestAction>
      </bill></billStatus>""".encode()


class Freeze(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "private/v1.sqlite"
        self.stamp = "2026-12-19T15:00:00.000000Z"
        self.sources = {bf.inventory_url(119, k): listing(k, (1, 4)) for k in ("hr", "s")}
        self.calls = []
        for name, value in (("DB", self.path), ("utc_now", lambda: self.stamp),
                            ("inputs", lambda: ({"hr1-119", "hr4-119", "s1-119", "s4-119"},
                                                 json.loads(bf.MODEL.read_bytes())))):
            ctx = patch.object(bf, name, value)
            ctx.start()
            self.addCleanup(ctx.stop)

    def fetch(self, url):
        self.calls.append(url)
        item = self.sources[url]
        if isinstance(item, BaseException):
            raise item
        return item

    def command(self, name):
        return bf.operate(name, fetch=self.fetch)

    def activate(self):
        self.assertEqual(self.command("enable")["baseline"], 4)
        self.stamp = "2026-12-20T15:00:00.000000Z"
        self.sources[bf.inventory_url(119, "hr")] = listing("hr", (4, 1, 3))
        self.sources[bf.bill_url("hr3-119")] = xml()

    def test_readonly_and_opt_in_cadence(self):
        self.assertFalse(bf.status()["enabled"])
        self.command("due")
        self.assertFalse(self.path.parent.exists())
        self.command("enable")
        self.stamp = "2026-12-19T18:59:59.000000Z"
        self.command("due")
        self.assertEqual(len(self.calls), 2)
        self.stamp = "2026-12-19T19:00:00.000000Z"
        self.command("due")
        self.command("disable")
        self.command("scan")
        self.assertFalse(bf.status()["enabled"])
        self.assertEqual(len(self.calls), 4)

    def test_two_chambers_gap_fill_late_catchup_and_immutable_issue(self):
        self.activate()
        self.sources[bf.inventory_url(119, "s")] = listing("s", (4, 1, 2))
        self.sources[bf.bill_url("s2-119")] = xml("s", 2, intro="2026-12-19")
        s = self.command("scan")
        self.assertEqual((s["discovered"], s["prospective"], s["catchup"], s["pending"]), (2, 1, 1, 0))
        self.sources[bf.bill_url("hr3-119")] = xml(code="8000")
        self.assertEqual(self.command("scan")["recent"], s["recent"])
        self.assertEqual(self.calls.count(bf.bill_url("hr3-119")), 1)
        self.assertEqual(self.command("verify"), self.command("status"))
        self.assertFalse(bf.status()["release_eligible"])
        with sqlite3.connect(self.path) as conn:
            row = json.loads(conn.execute("SELECT payload FROM events WHERE subject='hr3-119'").fetchone()[0])
        self.assertEqual(row["start"], "2026-12-21")
        self.assertEqual(row["through"]["passage_90"], "2027-01-02")

    def test_retries_and_shrinking_census(self):
        self.activate()
        self.sources[bf.bill_url("hr3-119")] = xml(n=2)
        self.sources[bf.inventory_url(119, "s")] = listing("s", (1,))
        first = self.command("scan")
        self.assertEqual((first["pending"], first["frozen"]), (1, 0))
        self.assertIn("2 failed", first["last_error"])
        self.sources[bf.bill_url("hr3-119")] = TimeoutError()
        self.assertEqual(self.command("scan")["pending"], 1)
        self.sources[bf.bill_url("hr3-119")] = xml()
        self.sources[bf.inventory_url(119, "s")] = listing("s", (4, 1))
        self.assertIsNone(self.command("scan")["last_error"])
        self.assertEqual(self.command("verify")["prospective"], 1)

    def test_known_outcomes_target_suppression(self):
        self.activate()
        self.sources[bf.bill_url("hr3-119")] = xml(kind="Committee", text="Hearings held.")
        self.sources[bf.inventory_url(119, "s")] = listing("s", (1, 2, 4))
        self.sources[bf.bill_url("s2-119")] = xml("s", 2, code="17000")
        s = self.command("scan")
        self.assertEqual((s["blocked"], s["frozen"]), (1, 1))
        first, second = s["recent"]
        self.assertEqual(first["classification"], "blocked")
        self.assertEqual(set(first["probabilities"].values()), {None})
        self.assertIsNone(second["probabilities"]["advance_90"])
        self.assertGreater(second["probabilities"]["passage_90"], 0)

    def test_seals_source_bytes_and_replay(self):
        self.activate()
        self.command("scan")
        with sqlite3.connect(self.path) as db:
            for sql in ("DELETE FROM events", "UPDATE events SET subject='other'",
                        "UPDATE sources SET raw=NULL",
                        "INSERT OR REPLACE INTO events SELECT * FROM events WHERE seq=1",
                        "INSERT OR REPLACE INTO sources SELECT digest,x'30' FROM sources"):
                with self.assertRaises(sqlite3.IntegrityError):
                    db.execute(sql)
            db.execute("DROP TRIGGER immutable_sources_UPDATE")
            db.execute("UPDATE sources SET raw=?", (bf.gzip.compress(b"changed"),))
        with self.assertRaisesRegex(ValueError, "Changed source"):
            self.command("verify")
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER immutable_events_UPDATE")
            db.execute("UPDATE events SET subject='changed'")
        with self.assertLogs(level="ERROR"):
            self.assertEqual(bf.status()["integrity"], "failed")
        with self.assertRaisesRegex(ValueError, "Changed event"):
            self.command("scan")

    def test_invalid_evidence(self):
        self.activate()
        for raw in [xml(intro="2026-12-21"), xml(c=118), xml(code="17000"),
                    xml().replace(b"<count>1", b"<count>2"), xml().replace(b"<item>", b"<itemx>"),
                    xml().replace(b"<bill>", b"<bill><type>HR</type>"),
                    xml().replace(b"<bill>", b"<bill><updateDate>2026-12-21T00:00:00Z</updateDate>"),
                    b"<!DOCTYPE billStatus>" + xml()]:
            with self.assertRaises(ValueError):
                bf.observed(raw, "hr3-119", self.stamp)
        for raw in (listing("hr", (1, 1)), listing("s", (1,)), listing("hr", (1,))[:-10]):
            with self.assertRaises(ValueError):
                bf.directory(raw, 119, "hr")

    def test_rollover_first_new_term_census_and_short_followup(self):
        self.activate()
        self.assertEqual(bf.terms("2027-01-03T16:59:00Z"), [119])
        self.assertEqual(bf.terms("2027-01-03T17:00:00Z"), [120, 119])
        self.assertEqual(bf.terms("2027-04-03T16:00:00Z"), [120])
        self.stamp = "2027-01-04T14:00:00.000000Z"
        self.sources[bf.inventory_url(120, "hr")] = listing("hr", (), 120)
        self.sources[bf.inventory_url(120, "s")] = listing("s", (1,), 120)
        self.sources[bf.bill_url("s1-120")] = xml("s", 1, 120, intro="2027-01-04")
        s = self.command("scan")
        self.assertEqual((s["discovered"], s["blocked"], s["prospective"]), (2, 1, 1))
        self.assertIsNone(s["last_error"])
        self.assertEqual(self.command("verify"), s)
