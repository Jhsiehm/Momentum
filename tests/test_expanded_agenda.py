"""No historical outcomes, trained stores or network access needed."""
from contextlib import redirect_stdout
from datetime import date
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from engine import expanded_agenda as model
from scripts import expanded_source as source, expanded_partition as part, expanded_design as design
from scripts import expanded_docker as driver, expanded_senate as senate, expanded_coverage as coverage


def fake(i, c=116):
    day = f"{1787+2*c}-03-01"
    return dict(id=f"hr{i}-{c}", family=f"{i}-{c}", congress=c, stage="intro", checkpoint=day,
                horizon=day[:4]+"-05-30", policy="Health", bill_type="Appropriation",
                values={"base:x": i % 3, "margin:gap": i % 6, "old:direct": int(i % 4 == 1),
                        "expanded:direct": int(i % 4 > 1), "base:constant": 1, "prior:x": i})


class DesignTests(unittest.TestCase):
    def test_transitive_graph_includes_outside_vertices(self):
        rows = [dict(id=k, related=r, family=t, short_family=s) for k, r, t, s in (
            ("s1-114", ["other"], "p", ""), ("s2-111", ["other"], "", "z"),
            ("hr1-119", [], "z", ""), ("hr2-119", [], "x", ""))]
        self.assertEqual(source.union(rows), {"s1-114": "hr1-119", "s2-111": "hr1-119",
                                              "hr1-119": "hr1-119", "hr2-119": "hr2-119"})

    def test_precise_eligibility(self):
        r = dict(congress=119, flags=[], intro="2026-11-26", committee="2026-12-10",
                 floor=None, first=None, house=None, senate=None)
        self.assertEqual(source.risk(r, "short_intro"), ("eligible", "2026-11-26", "2026-12-10", 1))
        self.assertEqual(source.risk(dict(r, intro="2026-11-27"), "short_intro")[0], "incomplete")
        self.assertEqual(source.risk(dict(r, committee=r["intro"]), "short_intro")[0], "same day or earlier")
        self.assertEqual(source.risk(dict(r, intro="2026-09-11"), "short_intro")[0], "before late period")

    def test_earlier_replication(self):
        r = dict(congress=113, stage="intro", role="train", family="f", rolling=1)
        self.assertIn("early", design.opportunities(r, set()))
        self.assertNotIn("early", design.opportunities(r, {"f"}))
        r.update(congress=114, stage="short_intro", checkpoint="2016-07-31")
        self.assertNotIn("past", design.opportunities(r, set()))
        r["checkpoint"] = "2016-08-01"
        self.assertIn("past", design.opportunities(r, set()))

    def test_seat_gap_sign_and_control_change(self):
        members = dict(house_d=211, house_r=220, house_vacant=4, house_unattached=0, senate_d=50,
                       senate_r=50, senate_vacant=0, senate_tie=1, senate_full_tie=1,
                       house_control="R", senate_control="D")
        x, gap = design.political(dict(party="R", chamber="Senate"), members)
        self.assertEqual((x["alignment"], x["other_alignment"]), ("Minority", "Majority"))
        self.assertEqual((gap["house_gap"], gap["house_edge"], gap["senate_edge"]), (9, 9, 0))
        x, gap = design.political(dict(party="I", chamber="Senate"), members)
        self.assertEqual((x["alignment"], gap["house_edge"]), ("Other", 0))

    def test_calendar_strict_availability_and_parent(self):
        name = dict(id="hr1-119", kind="hearing", available="2025-01-05", meeting="2025-01-20")
        panels = [dict(name, panel="hsif05"), dict(name, panel="hsif00", kind="markup", available="2025-01-06")]
        notices = [name, dict(name, meeting="2025-01-21", kind="markup"),
                   dict(name, available="2025-01-03", kind="other")]
        row = dict(id=name["id"], intro="2025-01-04", panels="hsif00")
        book = part.Agendas([row], [], notices, panels)
        r = dict(row, checkpoint="2025-01-06", panels=["hsif00"])
        self.assertEqual(part.extended(book, r), {"expanded:named": 1, "expanded:named_hearing": 1,
                         "expanded:panel_days": np.log(2), "expanded:panel_hearing": 1})
        self.assertEqual(part.extended(book, dict(r, checkpoint="2025-01-05")), {})
        self.assertEqual(part.extended(book, dict(r, checkpoint="2025-01-21")), {})
        self.assertEqual(book.gaps["outside_bill_life"], 1)

    def test_older_senate_heading_and_change_section(self):
        body = ("MEETINGS SCHEDULED\nFEBRUARY 10\n       Judiciary\nTo hold hearings on S. 33.\n"
                "       Joint Committee on Taxation\nTo mark up H.R. 72.\n"
                "CANCELLATIONS\n       Judiciary\nTo hold hearings on S. 2.")
        rows = list(senate.entries(body, date(2009, 2, 4)))
        self.assertEqual([(r[1], r[3], r[4]) for r in rows],
                         [("ssju00", "hearing", ["s33-111"]), ("jstx00", "markup", ["hr72-111"])])
        self.assertEqual(coverage.congress("2025-01-02"), 118)
        self.assertEqual(coverage.congress("2025-01-03"), 119)

    def test_no_shared_dates_or_families(self):
        seq = ("early", "past", "static", "test", "rolling", "final")
        families = {k: {k} for k in seq}
        dates = {k: {str(i)} for i, k in enumerate(seq)}
        part.validate(families, dates)
        with self.assertRaisesRegex(ValueError, "Family leakage"):
            part.validate(dict(families, final={"rolling"}), dates)
        with self.assertRaisesRegex(ValueError, "Calendar overlap"):
            part.validate(families, dict(dates, test=dates["static"]))

    def test_fit_mount_allowlist(self):
        for phase, (test, _) in model.PHASES.items():
            files = driver.mounts(phase)
            allowed = {"engine", phase, test}
            if phase == "static":
                allowed.add("baseline")
            self.assertEqual({k.split("/")[0] for k in files}, allowed)
            self.assertEqual(sum(k.endswith(".jsonl") for k in files), 22)

    def test_locks_detect_injection_and_changed_registration(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            (root/"early").mkdir()
            (root/"early/one").write_text("x")
            driver.save(root/"early-lock.json", dict(registration="abc", files=driver.inventory(root/"early")))
            driver.lock("early", "abc", root)
            with self.assertRaises(ValueError):
                driver.lock("early", "xyz", root)
            (root/"early/extra").touch()
            with self.assertRaises(ValueError):
                driver.lock("early", "abc", root)


class ModelTests(unittest.TestCase):
    def test_fit_all_rolling_arms(self):
        train = [dict(fake(i), y=int(i % 7 == 1)) for i in range(1, 41)]
        held = [fake(6, 119), fake(10, 119)]
        with redirect_stdout(StringIO()):
            m, p = model.fit_one("intro", "rolling", train, held, None)
        self.assertEqual(set(p), set(model.ROLLING))
        for name, a in m["arms"].items():
            self.assertLessEqual(a["gradient"], 1.e-7)
            self.assertNotIn("base:constant", a["columns"])
            self.assertNotIn("prior:x", a["columns"])
            self.assertEqual("margin:gap" in a["columns"], name != "rolling")
            self.assertEqual("expanded:direct" in a["columns"], name != "limited")
            self.assertTrue(np.all((p[name] > 0) & (p[name] < 1)))

    def test_rejects_labels_and_overlap(self):
        train = [dict(fake(i), y=i % 2) for i in range(8)]
        with self.assertRaisesRegex(ValueError, "schema"):
            model.fit_one("intro", "rolling", train, [dict(fake(1, 119), y=0)], None)
        with self.assertRaisesRegex(ValueError, "family"):
            model.fit_one("intro", "rolling", train, [dict(fake(1, 119), family=train[0]["family"])], None)

    def test_no_duplicate_tie_effect(self):
        self.assertTrue(model.allowed("margin:senate_tie", "candidate"))
        self.assertFalse(model.allowed("margin:senate_full_tie", "candidate"))

    def test_clip_only_margins(self):
        arm = dict(columns=["margin:gap", "base:x"], low=[0, 0], high=[3, 3], mean=[1, 1], scale=[2, 2])
        x = model.transform([dict(values={"margin:gap": 5, "base:x": 5})], arm)
        np.testing.assert_array_equal(x, [[1., 2.]])

    def test_disjoint_subsets_sparse_and_practical_screen(self):
        rows = []
        for i in range(40):
            row = dict(fake(i, 119), seen=i % 3 == 0, dates=[f"d{i}"], observed=i % 2)
            row.update({name: .4 for name in (*model.STATIC, *model.ROLLING)})
            row["candidate"] = .99 if i % 2 else .01
            rows.append(row)
        a, b = (model.select(rows, k) for k in model.COHORTS[:2])
        self.assertEqual(len(a)+len(b), 40)
        self.assertTrue(model.summarize("intro", "119", rows, 100)["screen"])
        for r in rows:
            r["dates"].append("same")
        report = model.summarize("intro", "119", rows, 100)
        self.assertFalse(report["screen"])
        self.assertEqual(report["effective_blocks"], 1)
        self.assertTrue(model.summarize("intro", "119", rows[:2], 20)["sparse"])
        self.assertIsNone(model.summarize("intro", "119_strict", [], 20)["arms"]["frozen"])
        self.assertEqual(len(model.summarize("intro", "114", rows, 20)["contrasts"]), 8)


class OfflineRoundTrip(unittest.TestCase):
    def test_synthetic_three_locks_and_source_blind_public_replay(self):
        import os
        from unittest.mock import patch
        from scripts import replay_expanded_public as public
        from scripts import expanded_tables as display
        with TemporaryDirectory() as tmp, patch.dict(model.prior.TARGETS, {"intro": ("Start", "Event")}, clear=True):
            with redirect_stdout(StringIO()):
                before = Path.cwd()
                try:
                    os.chdir(tmp)
                    root = Path("run")
                    split = root/"partition"
                    split.mkdir(parents=True)
                    self.exercise(root, split, public, display)
                finally:
                    os.chdir(before)

    def exercise(self, root, split, public, display):
        def write(folder, items):
            target = split/folder
            target.mkdir()
            (target/"intro.jsonl").write_text("".join(model.v1.encode(r)+"\n" for r in items))

        # Prior model with one feature and a fixed slope.
        Path("baseline").mkdir()
        model.v1.write(Path("baseline/intro.json"), dict(stage="intro", version="stage-agenda-v1",
            columns=["x"], scale=[1], mean=[0], train_n=10, train_events=2,
            arms=dict(agenda=dict(extra_columns=[], extra_scale=[], extra_mean=[], coef=[-1., .025], levels=[]))))
        static = [fake(i, c) for c in range(117,120) for i in range(1,5)]
        past = [fake(i, 114) for i in range(1,5)]
        write("test", static)
        write("final", static[-4:])
        write("past", past)
        for phase, c in (("early",113),("static",116),("rolling",118)):
            write(phase, [dict(fake(i,c), y=int(i%3 == 0)) for i in range(1,16)])
            (split/phase).rename(phase)
            test = model.PHASES[phase][0]
            (split/test).rename(test)
            (root/phase).mkdir()
            model.fit(phase, root/phase)
            model.v1.validate(root/phase)
            Path(test).rename(split/test)
        write("truth", [dict(id=r["id"], y=i%2, seen=i%2, dates=[], stage="intro")
                        for i,r in enumerate(static+past)])
        (root/"families.tsv").write_text("family\tpreviously_scored\n3-119\t1\n")
        results = root/"results"
        results.mkdir()
        model.score(root, results)
        summary = driver.read(results/"summary.json")
        strict = driver.read(results/"strict.json")
        self.assertEqual((strict["cases"], strict["bills"]), (1, 1))
        self.assertEqual(summary["fits"], 15)
        self.assertEqual([g["cases"] for g in summary["cohorts"]], [2,2,4,4,4,4])
        rows = [public.convert(r) for r in part.table(results/"intro.tsv")]
        for phase, subset in (("early", rows[12:]),("static",rows[:12]),("rolling",rows[8:12])):
            public.stream(subset, "intro", phase, driver.digest(root/phase/"intro/predictions.jsonl"))
        self.assertIn("first-time", "\n".join(display.comparisons(summary["cohorts"]+[strict])))
