"""Synthetic contracts only. No historical backtest inputs or evaluation outcomes."""
from collections import Counter
from contextlib import ExitStack
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from scripts import stage_backtest_data as data


def day(n):
    return (date(2017, 1, 10) + timedelta(days=n)).isoformat()


def bill(**overrides):
    attrs = dict(id="hr123-115", congress=115, chamber="House", intro=day(0), flags=[],
                 party="D", sponsor="A123456", referrals=["hsju00"], title="A display title",
                 committee=None, calendar=None, floor=None, first=None, second=None,
                 resolve=None, house=None, senate=None, law=None, policy="Current annotation")
    return {**attrs, **overrides}


PARTIES = {"115": {"House": {"majority": "R"}, "Senate": {"majority": "R"}}}


def snapshot(r, xml, stage="day30", when=30, counts=None):
    attrs = data.rates.covariates(r, PARTIES, {}, [])
    dated = data.parse_dated(ET.fromstring(xml), r["intro"], r["chamber"], Counter())
    return data.features(r, stage, day(when), dated, attrs, counts or {})


class StageWindows(unittest.TestCase):
    def test_different_targets_and_day_90(self):
        r = bill(committee=day(4), floor=day(5), first=day(90), house=day(90),
                 senate=day(180), second=day(180), resolve=day(185), law=day(274))
        expected = {"intro": 1, "committee": 1, "floor": 1, "first": 1,
                    "second": 0, "resolve": 1, "day30": 1, "intro_next": 1, "committee_next": 1}
        self.assertEqual(set(expected), set(data.STAGES))
        for stage, y in expected.items():
            status, start, horizon, label = data.window(r, stage)
            self.assertEqual((status, label), ("eligible", y))
            self.assertEqual((date.fromisoformat(horizon)-date.fromisoformat(start)).days, 90)
        self.assertEqual(data.window(bill(house=day(91)), "intro")[-1], 0)
        self.assertEqual(data.window(bill(senate=day(1)), "intro")[-1], 0)

    def test_next_events_disallow_already_advanced_or_same_day(self):
        self.assertEqual(data.window(bill(committee=day(0)), "intro_next")[0], "same day")
        self.assertEqual(data.window(bill(floor=day(1)), "intro_next")[-1], 1)
        self.assertEqual(data.window(bill(first=day(1)), "intro_next")[-1], 1)
        r = bill(floor=day(3), committee=day(5), first=day(7))
        self.assertEqual(data.window(r, "committee_next")[0], "advanced already")
        for gap, status, label in [(0, "same day", None), (1, "eligible", 1),
                                   (90, "eligible", 1), (91, "eligible", 0)]:
            result = data.window(bill(committee=day(4), first=day(4+gap)), "committee_next")
            self.assertEqual((result[0], result[-1]), (status, label))

    def test_date_only_boundaries(self):
        for n, expected in [(29, "early passage"), (30, "date boundary"), (120, "date boundary")]:
            self.assertEqual(data.window(bill(house=day(n)), "day30")[0], expected)
        for n, y in [(31, 1), (119, 1), (121, 0)]:
            self.assertEqual(data.window(bill(house=day(n)), "day30"),
                             ("eligible", day(30), day(120), y))
        self.assertEqual(data.window(bill(house=day(0)), "intro")[0], "same day")
        self.assertEqual(data.window(bill(), "committee_next")[0], "stage absent")
        self.assertEqual(data.window(bill(intro=None), "day30")[0], "missing introduction")
        self.assertEqual(data.window(bill(floor=day(-1)), "floor")[0], "before introduction")
        for s in data.STAGES:
            self.assertEqual(data.window(bill(flags=["reserved number"]), s)[0], "reserved number")

    def test_end_of_congress_eligibility_even_with_early_hit(self):
        r = bill(intro="2018-10-05", house="2018-10-06", first="2018-10-06")
        for stage in ("intro", "intro_next"):
            self.assertEqual(data.window(r, stage)[0], "short window")
        self.assertEqual(data.window(r, "day30")[0], "incomplete window")
        self.assertEqual(data.window(bill(intro="2018-10-04"), "intro")[0], "eligible")


def cosponsor(key, start, party="R", withdrawn=None):
    end = "" if withdrawn is None else f"<sponsorshipWithdrawnDate>{day(withdrawn)}</sponsorshipWithdrawnDate>"
    return (f"<item><bioguideId>{key}</bioguideId><party>{party}</party>"
            f"<sponsorshipDate>{day(start)}</sponsorshipDate>{end}</item>")


def action(n, code, source="9"):
    return (f"<item><actionDate>{day(n)}</actionDate><actionCode>{code}</actionCode>"
            f"<sourceSystem><code>{source}</code></sourceSystem></item>")


class StagePredictors(unittest.TestCase):
    def test_post_cutoff_perturbations_do_not_change_x(self):
        r = bill(committee=day(4), floor=day(31), calendar=day(32))
        base = action(0, "1000") + action(10, "5000") + action(10, "5000")
        xml = "<bill><actions>{}</actions><cosponsors>{}</cosponsors></bill>"
        x = snapshot(r, xml.format(base, cosponsor("A", 30)))
        amended = bill(committee=day(4), floor=day(95), calendar=None, law=day(55), latest="Signed",
                       policy="Reassigned", title="New name", flags=["law metadata only"])
        late = base + action(31, "8000") + action(55, "36000")
        changed = snapshot(amended, xml.format(late, cosponsor("A", 30, withdrawn=31)+cosponsor("B", 31)))
        self.assertEqual(x, changed)
        self.assertEqual((x["actions"], x["actions_30"], x["action_days"], x["recency"]), (3, 2, 2, 20))
        self.assertEqual((x["reported"], x["committee"], x["floor"], x["calendar"]), (1, 1, 0, 0))
        self.assertEqual((x["previous_interval"], x["cosponsors"], x["opposition"], x["bipartisan"]),
                         (26, 1, 1, 1))
        self.assertFalse(set(x).intersection({"policy", "title", "family", "related", "id", "law", "y",
                                              "flags", "latest", "enacted", "sponsor", "disposition"}))

    def test_report_only_in_origin_from_loc_by_cutoff(self):
        for chamber, code in (("House", "5000"), ("Senate", "14000")):
            r = bill(chamber=chamber)
            for emitted, marker in [(action(30, code), 1), (action(31, code), 0),
                                    (action(-1, code), 0), (action(29, code, "2"), 0),
                                    (action(15, "14000" if chamber == "House" else "5000"), 0),
                                    (action(5, "1010") + action(6, "14900"), 0)]:
                x = snapshot(r, f"<bill><actions>{emitted}</actions></bill>")
                self.assertEqual(x["reported"], marker)

    def test_unique_active_people_and_withdrawal(self):
        items = (cosponsor("A", 0, withdrawn=30) + cosponsor("B", 30, "D") * 2 +
                 cosponsor("C", 31) + cosponsor("D", -1) + "<item><bioguideId>E</bioguideId></item>")
        xml = f"<bill><cosponsors>{items}</cosponsors></bill>"
        x = snapshot(bill(), xml)
        self.assertEqual((x["cosponsors"], x["opposition"], x["bipartisan"]), (1, 0, 0))
        x = snapshot(bill(party="I"), xml)
        self.assertIsNone(x["opposition"])
        self.assertIsNone(x["bipartisan"])
        self.assertIsNone(x["recency"])
        self.assertIsNone(snapshot(bill(), xml, "intro", 0)["previous_interval"])
        self.assertEqual(snapshot(bill(committee=day(30)), xml, "floor", 30)["previous_interval"], 0)

    def test_history_uses_previous_congress_across_chambers_only(self):
        p = dict(bio="A123456", congress=114, compared=3, aligned=2)
        counts = data.history([bill(congress=114, house=day(1)), bill(congress=113),
                               bill(congress=114, flags=["reserved number"]), bill(congress=115)],
                              [p, p, dict(p, congress=115, compared=999)], {114})
        counts["A123456", 115] = {"bills": 999}
        x = snapshot(bill(), "<bill/>", counts=counts)
        self.assertEqual([x[k] for k in ("prior_bills", "prior_passed", "prior_compared", "prior_aligned")],
                         [1, 1, 6, 4])

    def test_family_proxy_and_explicit_links(self):
        titles = ("<titles><item><titleType>Official Title as Introduced</titleType>"
                  "<title>To protect WILDLIFE, lands and waters in 2017.</title></item>"
                  "<item><titleType>Short Title(s) as Introduced</titleType>"
                  "<title>Wildlife Lands and Waters Act of 2017</title></item></titles>")
        related = "".join(f"<item><type>S</type><number>{n}</number><congress>115</congress>"
                          f"<relationshipDetails><item><type>{role}</type></item></relationshipDetails></item>"
                          for n, role in enumerate(["Identical bill", "Related bill", "Companion measure",
                                                    "Procedurally related", "Reintroduced bill"], 1))
        xml = ET.fromstring(f"<bill>{titles}<relatedBills>{related}</relatedBills></bill>")
        f = data.family_record(bill(), xml, Counter())
        self.assertEqual(f["family"], data.fingerprint("A bill to protect wildlife lands and waters in 2019"))
        self.assertEqual(f["short_family"], data.fingerprint("Wildlife Lands and Waters Act of 2021", True))
        self.assertEqual(f["related"], ["s1-115", "s3-115", "s5-115"])
        self.assertEqual(set(f), {"id", "family", "short_family", "related"})
        self.assertIsNone(data.fingerprint("The Freedom Act of 2021", True))
        self.assertEqual(data.family_record(bill(flags=["reserved number"]), xml, Counter())["family"],
                         "id:hr123-115")


class SyntheticPipeline(unittest.TestCase):
    def test_complete_run_only_mounts_requested_period_and_prior(self):
        with TemporaryDirectory() as folder, ExitStack() as stack:
            root = Path(folder)

            def put(name, payload):
                p = root / name
                p.write_text(json.dumps(payload) + "\n")
                return p

            files, archives = {}, []
            for k, chamber in [("hr", "House"), ("s", "Senate")]:
                for c in (114, 115):
                    name = f"BILLSTATUS-{c}-{k}"
                    raw = f"<billStatus><bill><introducedDate>{day(0)}</introducedDate></bill></billStatus>".encode()
                    r = bill(id=f"{k}123-{c}", congress=c, chamber=chamber, sha256=sha256(raw).hexdigest())
                    p = put(name+".jsonl", r)
                    files[p.name] = data.trends.digest(p)
                    if c == 115:
                        archive = root / (name+".zip")
                        with ZipFile(archive, "x") as z:
                            z.writestr(f"BILLSTATUS-{c}{k}123.xml", raw)
                        archives.append(dict(congress=c, bill_type=k, name=archive.name, bills=1,
                                             sha256=data.trends.digest(archive)))
            manifest = put("manifest.json", dict(archives=archives))
            index = put("index.json", dict(inputs=data.trends.digest(manifest), files=files))
            periods, chairs, changes, parties = put("periods", []), put("chairs", {}), put("changes", []), put("parties", PARTIES)
            pins = {p: data.trends.digest(p) for p in (manifest, index, periods, chairs, changes, parties)}
            stack.enter_context(patch.multiple(data, PROJECTION=root, ARCHIVES=manifest, PERIODS=periods,
                                               CHAIRS=chairs, CHANGES=changes, PINS=pins))
            stack.enter_context(patch.object(data.trends, "BULK", root))
            stack.enter_context(patch.object(data.rates, "PARTIES", parties))
            out = root / "generated"
            result = data.build(out, [115])
            self.assertEqual(result["diagnostics"]["inventory"], 2)
            for name, count in (("families", 2), ("dispositions", 18), ("rows", 6)):
                records = [json.loads(line) for line in (out / (name+".jsonl")).read_text().splitlines()]
                self.assertEqual(len(records), count)
                self.assertTrue(all("title" not in rec and rec["id"].endswith("-115") for rec in records))
            with self.assertRaises(FileExistsError):
                data.build(out, [115])
            periods.write_text("[]")
            with self.assertRaisesRegex(ValueError, "Changed input"):
                data.build(root / "different", [115])
            for bad in ([], [115, 115], [114], [119]):
                with self.assertRaises(ValueError):
                    data.build(root / "different", bad)


if __name__ == "__main__":
    unittest.main()
