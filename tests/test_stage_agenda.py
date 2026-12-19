"""Synthetic cases only. Never use held-out labels in a unit test."""
from datetime import date
from math import log1p
from unittest import TestCase, skipIf

from scripts.agenda_senate import congress, entries

try:
    from engine import stage_agenda as model
    from scripts.agenda_inputs import Agendas
    from tests import test_stage_priority as old
except ModuleNotFoundError as exc:
    if exc.name != "numpy":
        raise
    model = None


class SenateTests(TestCase):
    def test_only_forward_and_dated(self):
        raw = """S. 56
 MEETINGS SCHEDULED
 JANUARY 6
       Committee on Finance
          To mark up S. 100 and H. R. 21. S. Res. 900.
       Select Committee on Intelligence
          Hearing on H.R. 45 and H.R. 45.
       Commission on Security and Cooperation in Europe
          To mark up S. 800.
       Joint Committee on Something
          S. 799.
 JANUARY 7
       Committee on Finance
          Postponed hearing S. 100
 CANCELLATIONS
 JANUARY 8
       Committee on Finance
          To review S. 45
"""
        actual = list(entries(raw, date(2025, 1, 3)))
        self.assertEqual([r[1:5] for r in actual], [
            ("ssfi00", date(2025, 1, 6), "markup", ["hr21-119", "s100-119"]),
            ("slin00", date(2025, 1, 6), "hearing", ["hr45-119"])])
        self.assertFalse(list(entries(raw, date(2025, 1, 6))))
        self.assertFalse(list(entries(raw, date(2024, 12, 29))))
        self.assertFalse(list(entries(raw.replace("MEETINGS SCHEDULED", ""), date(2025, 1, 3))))
        self.assertEqual(congress(date(2025, 1, 2)), 118)


@skipIf(model is None, "NumPy experiment")
class AgendaTests(TestCase):
    def test_visibility(self):
        a, b = "hr11-119", "hr12-119"
        panel = "hsif00"
        inv = [dict(id=s, intro="2025-01-04", panels=panel) for s in (a, b)]
        events = [dict(id=s, panel=panel, day="2025-01-"+d, kind=k)
                  for s, d, k in ((a, "05", "hearing"), (a, "10", "markup"), (a, "11", "order"),
                                  (b, "08", "hearing"), (b, "10", "markup"), (b, "12", "markup"))]
        future = [dict(id=a, panel=panel, available="2025-01-"+t, meeting="2025-01-"+m, kind=k)
                  for t, m, k in (("09", "11", "hearing"), ("10", "16", "markup"), ("08", "25", "other"))]
        data = Agendas(inv, events, future*2, future*2)
        x = data.values(a, "2025-01-10")
        self.assertEqual(x["meetings"]["ordered_today"], 0)
        self.assertEqual(x["meetings"]["hearing_then_markup"], 1)
        self.assertEqual(x["meetings"]["panel_markup_days"], 0)
        self.assertEqual(x["meetings"]["panel_days_90"], log1p(1))
        self.assertEqual(x["batches"]["shared_meeting"], 1)
        self.assertEqual(x["batches"]["same_panel_introduced"], log1p(1))
        self.assertEqual(x["advance"]["panel_days"], log1p(1))
        self.assertEqual(x["advance"]["named_hearing"], 1)
        self.assertEqual(x["advance"]["named_markup"], 0)
        self.assertEqual(x["advance"]["named_other"], 0)
        z = data.values(a, "2025-01-11")
        self.assertEqual(z["advance"]["named_markup"], 1)
        self.assertEqual(z["advance"]["named_hearing"], 0)
        self.assertEqual(z["advance"]["named_other"], 1)
        self.assertEqual(z["meetings"]["ordered_today"], 1)
        self.assertEqual(data.values(b, "2025-01-11")["advance"]["named"], 0)

    def test_date_connections_and_fallback(self):
        rows = [dict(dates=d, checkpoint="a") for d in (["a", "b"], ["c"], ["b", "c"], [], [])]
        self.assertEqual(model.blocks(rows), ["d:a"]*3+["c:a"]*2)

    def test_scores_and_screen(self):
        rows = [dict(id=str(i), observed=i % 2, extended=str(i), date_block=str(i),
                     **{k: (i % 2 if k == "agenda" else .5) for k in model.NAMES}) for i in range(24)]
        meta = dict(stage="intro", train_n=24, train_events=12)
        yes = model.summarize(rows, meta, 31)
        self.assertEqual(yes["contrasts"]["agenda"]["delta"], .25)
        self.assertTrue(yes["agenda_screen"])
        self.assertFalse(model.summarize([], meta, 31)["agenda_screen"])
        self.assertFalse(model.summarize([dict(r, date_block="one") for r in rows], meta, 31)["agenda_screen"])

    def test_excluded_controls_and_no_label(self):
        cases = [dict(old.PriorityTests.case(i), extended=str(i),
                      add={g: {"x": i % 3, "ignore": 1.} for g in model.ARMS["combined"]}) for i in range(28)]
        train = [dict(r, y=i % 2) for i, r in enumerate(cases[:24])]
        held = cases[24:]
        base, previous = model.prior.estimate("short_intro", train, held, None)
        fitted, prob = model.estimate("short_intro", train, held, base)
        self.assertEqual(set(prob), set(model.NAMES))
        self.assertEqual(list(prob["core"]), list(previous["recommended"]))
        self.assertEqual(len(fitted["constant"]), 5)
        self.assertNotIn("margin:x", fitted["arms"]["agenda"]["extra_columns"])
        self.assertIn("margin:x", fitted["arms"]["combined"]["extra_columns"])
        with self.assertRaises(ValueError):
            model.estimate("short_intro", train, [dict(held[0], y=0)], base)
        with self.assertRaises(ValueError):
            model.estimate("short_intro", train, [dict(held[0], extended="0")], base)
