"""Artificial dates and counts only. No held-out data or fitted study tables are read."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from scripts import expanded_weekly as w


def candidate(bid, family):
    c = int(bid[-3:])
    return dict(id=bid, congress=c, family=family, previously_scored="0", role="train" if c <= 116 else "test")


def put(path, header, values):
    with path.open("x") as f:
        w.writer(f, header).writerows(values)


class ExpandedWeeklyTests(unittest.TestCase):
    def setUp(self):
        self.sun = w.day("2025-01-05")

    def test_family_selection_each_span_and_no_overlap(self):
        rows = [candidate(i, "a") for i in ("hr2-116", "s3-115", "hr1-108")]
        rows.extend([candidate("hr9-114", "b"), candidate("s1-119", "c"), candidate("s2-117", "c")])
        roster, short, long = w.select(reversed(rows))
        self.assertEqual(len(roster), 6)
        self.assertEqual(short, {"hr2-116"})
        self.assertEqual(long, {"hr1-108", "hr9-114"})
        for extra in (rows[0], candidate("s4-119", "a"), dict(rows[1], id="hr9-115", role="test")):
            with self.assertRaises(ValueError):
                w.select([*rows, extra])

    def test_new_notices_available_before_sunday_and_after_intro(self):
        s = self.sun
        old = [(s-2, s+2, "hearing")]
        new = [*old, *old, (s-1, s+7, "markup"), (s, s+7, "other"), (s-3, s+1, "other"),
               (s+6, s+8, "other")]
        actions = [(s, "referral"), (s+4, "order"), (s+8, "markup"), (s+9, "hearing")]
        self.assertEqual(list(w.rows_for("hr1-119", s-2, s+8, actions, old, new)),
                         [(s, ("referral", 0, 1, 3), 1), (s+7, ("work", 0, 0, 4), 1)])
        with self.assertRaises(ValueError):
            list(w.rows_for("hr1-119", s-2, s+8, actions, old, []))

    def test_term_and_stop_days_and_no_label_compression(self):
        s = self.sun
        rows = list(w.rows_for("s2-119", s, s+10, [(s+10, "order")], [], []))
        self.assertEqual(rows, [(s, ("none", 0, 0, 0), 0), (s+7, ("none", 0, 0, 0), 1)])
        alt = list(w.rows_for("s2-119", s, s+10, [(s+11, "order")], [], []))
        self.assertEqual(list(w.v1.compact(rows)), list(w.v1.compact(alt)))
        self.assertEqual(alt[1][-1], 0)
        self.assertEqual(list(w.rows_for("s2-119", s, s, [], [], [])), [])
        for c, last in ((108, "2004-12-26"), (119, "2026-11-29")):
            self.assertEqual(len(list(w.rows_for(f"s2-{c}", w.day(last), None, [], [], []))), 1)
            self.assertEqual(len(list(w.rows_for(f"s2-{c}", w.day(last)+1, None, [], [], []))), 0)

    def test_membership_and_notice_groups(self):
        self.assertEqual(w.groups("s3-117", "0"), ("117",))
        self.assertEqual(w.groups("hr1-119", "1"), ("119",))
        self.assertEqual(w.groups("s1-119", "0"), ("119", "119_unscored"))
        self.assertEqual(set(w.subsets(0, 5)), {"all", "5", "new_named", "named"})
        self.assertEqual(set(w.subsets(1, 3)), {"all", "3", "old_named", "named"})
        self.assertEqual(set(w.subsets(0, 0)), {"all", "0", "no_notice"})

    def test_gains_positive_and_distinct_clusters(self):
        stats = w.Summary(True)
        self.assertEqual(stats.report()["arms"], {})
        p = dict.fromkeys(w.ARMS, .25)
        p["expanded115"] = .5
        for fam in ("a", "b"):
            stats.update(fam, self.sun, 2, {1}, p, {k: w.metrics(2, 1, v) for k, v in p.items()})
        report = stats.report()
        pair = report["pairs"]["coverage"]
        self.assertEqual(pair["changed"], 4)
        self.assertEqual(pair["gain"], .0625)
        self.assertEqual(pair["family_ci95"], [.0625, .0625])
        self.assertAlmostEqual(pair["week_ci95"][0], .0625-.25*1.96)
        self.assertEqual(report["pairs"]["history"]["gain"], -.0625)
        self.assertEqual(report["arms"]["expanded115"]["false_alarms"], 2)
        self.assertEqual(report["arms"]["expanded115"]["misses"], 0)
        self.assertEqual(report["arms"]["old115"]["misses"], 2)

    def test_exact_error_ties_and_zero_probability(self):
        best, s = {}, self.sun
        for bid, start, p in (("s3-119", s, .2), ("hr1-119", s+14, 0.), ("hr1-119", s, 0.)):
            w.errors(best, "119", {"id": bid}, start, 2, {0, 1}, p)
        self.assertEqual(best["119", "miss"]["rank"], (-1., "hr1-119", s))
        self.assertEqual(best["119", "miss"]["ties"], 4)
        self.assertNotIn(("119", "false_alarm"), best)
        w.errors(best, "119", {"id": "s4-119"}, s, 3, {0}, .5)
        self.assertEqual(best["119", "false_alarm"]["rank"], (-.25, "s4-119", s+7))
        self.assertEqual(best["119", "false_alarm"]["ties"], 2)

    def test_binding_and_modified_code_rejected(self):
        main = dict(version="expanded-agenda-v2", image=w.v1.IMAGE, release_eligible=False,
                    inputs={str(w.REG): "required", "extra": "wrong"})
        w.registered(main, "required")
        for bad in (dict(main, release_eligible=True), dict(main, image="other"),
                    dict(main, version="stage-agenda-v1"), dict(main, inputs={"extra": "required"})):
            with self.assertRaises(ValueError):
                w.registered(bad, "required")
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/"p"
            p.write_text("before")
            seal = w.hashes([p])
            p.write_text("after")
            with self.assertRaises(ValueError):
                w.verify(seal)

    def test_separate_fit_prediction_score_and_traces(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            prep, model, pred, results, trace = [root/v for v in ("prep", "model", "pred", "results", "trace")]
            for path in (prep, model, pred, results, trace):
                path.mkdir()
            legacy, expanded, frozen = root/"old.tsv", root/"new.tsv", root/"frozen.tsv"
            source, events = root/"source.tsv", root/"events.tsv"
            with patch.multiple(w, PREP=prep, FIT=model, PRED=pred, SCORED=results, FROZEN=frozen,
                                SOURCE=source, EVENTS=events, LEGACY=[legacy], NOTICES=[expanded]):
                put(prep/"train.tsv", ("arm", "origin", "prior", "age_band", "mask", "n", "y"),
                    [("old115", "hr", "none", 1, 0, 140, 51)] +
                    [(tag, "hr", "none", 1, 0, 90, 1) for tag in w.TRAIN[1:]] +
                    [(tag, "hr", "none", 1, 1, 50, 50) for tag in w.TRAIN[1:]])
                w.fit(model)
                cells = list(w.table(model/"model.tsv"))
                self.assertEqual(len(cells), 864)
                self.assertTrue(all(c["base"] == c["enhanced"] for c in cells if c["arm"] == "old115"))
                put(frozen, ("origin", "prior", "age_band", "mask", "base", "enhanced"),
                    [(*key, .1, .2 if key[3] == 0 else .7) for key in w.v1.model({("hr", "none", 1, 0): (1, 0)})])
                put(prep/"features.tsv", w.KEYS,
                    [("hr1-119", "f1", 0, "2025-01-26", 2, "hr", "none", 1, 0, 0),
                     ("hr2-119", "f2", 1, "2025-01-26", 1, "hr", "none", 1, 0, 1)])
                w.predict(pred)
                self.assertTrue(all(v["frozen"] == "0.2" for v in w.table(pred/"forecasts.tsv")))
                put(prep/"labels.tsv", ("id", "positive_sundays"), [("hr1-119", "2025-02-02"), ("hr2-119", "NA")])
                w.score(results)
                summary = w.read(results/"summary.json")
                self.assertEqual(summary["119"]["all"]["n"], 3)
                self.assertEqual(summary["119_unscored"]["all"]["events"], 1)
                self.assertEqual(summary["119_unscored"]["named"]["n"], 0)
                self.assertEqual([r["positive_offsets"] for r in w.table(results/"cases.tsv")], ["1", "NA"])
                put(source, ("id", "intro", "previously_scored"), [("hr1-119", "2025-01-05", 0),
                                                                    ("hr2-119", "2025-01-05", 1)])
                put(events, ("id", "day", "panel", "kind"), [("hr1-119", "2025-02-03", "unknown", "order")])
                header = ("id", "available", "meeting", "kind", "event")
                put(legacy, header, [])
                put(expanded, header, [("hr2-119", "2025-01-25", "2025-01-28", "hearing", "2")])
                with patch.object(w, "stops", return_value={"hr1-119": None, "hr2-119": None}):
                    w.trace(trace)
                errors = list(w.table(trace/"errors.tsv"))
                self.assertEqual(len(errors), 8)
                self.assertEqual(sum(r["date_check"] == "pass" for r in errors), 3)
                self.assertEqual(sum(r["status"] == "empty" for r in errors), 5)
                self.assertEqual(errors[4]["first_event"], "2025-02-03")
                self.assertEqual(errors[5]["mask"], "1")


if __name__ == "__main__":
    unittest.main()
