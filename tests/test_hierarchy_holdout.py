"""Synthetic tests for the 119th-Congress source extension. No real outcomes read."""
from datetime import date, timedelta
from hashlib import sha256
import unittest
from unittest.mock import patch

from scripts import hierarchy_holdout as source


def bill(**overrides):
    row = dict(id="hr10-119", congress=119, flags=[], chamber="House", intro="2025-02-01",
               party="R", sponsor="A000001", referrals=["hsag00"], committee=None, floor=None,
               first=None, second=None, resolve=None, house=None, senate=None, law=None)
    return dict(row, **overrides)


class CheckpointTests(unittest.TestCase):
    def test_all_nine_unchanged_when_complete(self):
        example = bill(committee="2025-02-02", floor="2025-02-03", first="2025-03-10",
                       house="2025-03-10", senate="2025-04-12", second="2025-04-12",
                       resolve="2025-04-13", law="2025-05-04")
        self.assertEqual(len(source.v1.STAGES), 9)
        for stage in source.v1.STAGES:
            with self.subTest(stage=stage):
                result = source.window(example, stage)
                self.assertEqual(result, source.v1.window(example, stage))
                self.assertEqual(result[0], "eligible")
                self.assertEqual(result[-1], 1)

    def test_full_horizon_inclusive_and_immature_even_with_advance(self):
        self.assertEqual(source.LATEST, date(2026, 7, 2))
        for stage in source.v1.STAGES:
            shift = 30 if stage == "day30" else 0
            key = source.v1.START.get(stage, stage)
            for days in (0, 1):
                target = source.LATEST + timedelta(days=days)
                row = bill(**{key: (target - timedelta(days=shift)).isoformat()})
                if days:
                    row.update(house="2026-07-04", law="2026-07-04")
                    with patch.object(source.v1, "window", side_effect=AssertionError("premature label")):
                        result = source.window(row, stage)
                    self.assertEqual((result[0], result[-1]), ("incomplete window", None))
                else:
                    self.assertEqual(source.window(row, stage), ("eligible", "2026-07-02", "2026-09-30", 0))
        for day, y in (("2026-09-30", 1), ("2026-10-01", 0)):
            self.assertEqual(source.window(bill(intro="2026-07-02", house=day), "intro")[-1], y)

    def test_exclusion_precedence(self):
        self.assertEqual(source.window(bill(flags=["reserved number"]), "first")[0], "reserved number")
        self.assertEqual(source.window(bill(intro=None), "intro")[0], "missing introduction")
        self.assertEqual(source.window(bill(), "committee")[0], "stage absent")
        self.assertEqual(source.window(bill(floor="2026-10-01"), "floor")[0], "post-cutoff checkpoint")
        self.assertEqual(source.window(bill(floor="2026-09-30"), "floor")[0], "incomplete window")
        self.assertEqual(source.window(bill(committee="2025-02-01"), "intro_next")[0], "same day")
        self.assertEqual(source.window(bill(floor="2025-01-10"), "floor")[0], "before introduction")
        for day in ("2026-07-02", "2026-09-30"):
            self.assertEqual(source.window(bill(intro="2026-06-02", house=day), "day30")[0],
                             "date boundary")

    def test_history_and_checkpoint_clipping(self):
        records = [bill(congress=c, house="2024-03-02") for c in (118, 119)]
        periods = [dict(congress=c, bio="A000001", aligned=2, compared=3) for c in (118, 119)]
        priors = source.v1.history(records, periods, {118})
        row = bill(floor="2025-04-01")
        ctx = source.context(row, PARTIES, [])
        x = source.v1.features(row, "intro", row["intro"],
                               ([(date(2025, 2, 2), True)], [(date(2025, 3, 5), None, "B000002", "D")]),
                               ctx, priors)
        self.assertEqual([x[k] for k in ("actions", "reported", "cosponsors", "floor")], [0]*4)
        self.assertEqual([x["prior_"+k] for k in ("bills", "passed", "compared", "aligned")], [1, 1, 3, 2])


PARTIES = {"119": {"House": {"majority": "R"}, "Senate": {"majority": "R"}}}


class RosterTests(unittest.TestCase):
    def test_strict_prior_and_no_carry_through_vacancy(self):
        snapshots = [dict(day=d, roles=roles) for d, roles in (
            ("2025-01-03", {}), ("2025-01-21", {"hsag00": "A000001"}),
            ("2025-03-04", {}), ("2025-03-05", {"hsag00": "B000002"}))]
        for day, expected in (("2025-01-03", "Unknown"), ("2025-01-21", "Unknown"),
                              ("2025-01-22", "Yes"), ("2025-03-05", "Unknown"),
                              ("2025-03-06", "No"), ("2026-02-01", "No")):
            result = source.context(bill(intro=day), PARTIES, snapshots)
            self.assertEqual(result["chair"], expected)
            self.assertEqual(result["control"], "H R / S R")
        multi = bill(intro="2025-03-07", referrals=["hsag00", "hsap00"])
        self.assertEqual(source.context(multi, PARTIES, snapshots)["chair"], "Unknown")

    def test_narrow_parser(self):
        entry = b"- name: C\n  party: majority\n  rank: 1\n  title: Chairwoman\n  bioguide: A000001\n"
        self.assertEqual(source.parse_roster(b"HSAG:\n"+entry), {"hsag00": "A000001"})
        self.assertEqual(source.parse_roster(b"HSAG01:\n"+entry), {})
        self.assertEqual(source.parse_roster(b"{}\n"), {})
        for raw in (entry*2, entry.replace(b"majority", b"minority"), entry.replace(b"A000001", b"N/A")):
            with self.assertRaises(ValueError):
                source.parse_roster(b"HSAG:\n"+raw)


class TypeTests(unittest.TestCase):
    def test_official_introduced_title_and_unknown(self):
        def classify(titles, **kw):
            items = "".join(f"<item><titleType>Official Title as Introduced</titleType><title>{t}</title></item>"
                            for t in titles)
            raw = ("<billStatus><bill><number>10</number><type>HR</type><congress>119</congress>"
                   f"<title>To impose sanctions.</title><titles>{items}</titles></bill></billStatus>").encode()
            return source.labels(raw, bill(sha256=sha256(raw).hexdigest(), **kw))
        self.assertEqual(classify([]), ("Unknown", "Unknown"))
        self.assertEqual(classify(["To require permits.", "To repeal the rules."])[1], "Unknown")
        self.assertEqual(classify(["To impose sanctions."], policy=" International Affairs "),
                         ("International Affairs", "Sanctions and trade restrictions"))


if __name__ == "__main__":
    unittest.main()
