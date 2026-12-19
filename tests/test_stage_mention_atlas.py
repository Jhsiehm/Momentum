from collections import Counter, defaultdict
from unittest import TestCase

from scripts.stage_mention_atlas import METADATA, channels, tally


class TestMentionAtlas(TestCase):
    def test_do_not_join_across_renditions(self):
        meta = dict.fromkeys(METADATA, [])
        meta["subjects"] = ["country / Taiwan"]
        a = dict(version="ih", countries=["China"], concepts=[], areas=[])
        b = dict(version="rh", countries=["Ukraine"], concepts=["Trade / Export bans"], areas=[])
        got = channels(meta, [a, b])
        self.assertIn("country / China", got["introduced_body"])
        self.assertNotIn("action / Trade / Export bans", got["introduced_body"])
        self.assertIn("pair / Ukraine / Trade / Export bans", got["any_source"])
        self.assertNotIn("pair / Taiwan / Trade / Export bans", got["any_source"])
        self.assertNotIn("pair / China / Trade / Export bans", got["any_body"])

    def test_count_once_per_bill_and_exclude_119_from_historical_outcomes(self):
        meta = dict.fromkeys(METADATA, ["country / China"])
        a = dict(version="is", countries=["China"], concepts=[], areas=[])
        categories = channels(meta, [a, dict(a, version="enr")])
        counts = defaultdict(Counter)
        tally(counts, categories["any_source"], dict(congress="118", committee="", floor="", first="2023-02-07",
                                                     second="", law=""))
        tally(counts, categories["any_source"], dict(congress="119"))
        self.assertEqual(counts["country / China"], dict(historic=1, moved=1, first=1, second=0, law=0, ongoing=1))
