from unittest import TestCase

from scripts.report_stage_agenda import events, sample, sensitivity, stats


class ReportingTests(TestCase):
    def test_pre_horizon_and_identifiers(self):
        rows = [dict(id=str(i), checkpoint=d, core="0.2", agenda="0.1", observed="0")
                for i, d in enumerate(("2021-05-16", "2021-05-17", "2021-08-15", "2021-08-16"))]
        tags = {r["id"]: {"country / Afghanistan"} for r in rows}
        before, after, *rest = list(events(rows, tags, "intro"))
        self.assertEqual(before["ids"], "0")
        self.assertEqual(after["ids"], "3")
        self.assertTrue(all(r["n"] == 0 for r in rest))

    def test_selection_tie_and_cluster(self):
        rows = [dict(id=k, date_block=k, checkpoint="2025-01-01", horizon="2025-04-01",
                     core=".1", agenda=".9", observed="0") for k in ("b", "a")]
        missing, reviewed = sample({}, rows)
        self.assertEqual((missing["status"], reviewed["tied"], reviewed["id"]), ("no errors of this kind", 2, "a"))
        rows.append(dict(rows[0], id="c", observed="1"))
        self.assertAlmostEqual(sensitivity(rows)["min_after_drop"], -.8)
        self.assertAlmostEqual(stats(rows)["gain"], -.8/3)
        self.assertIsNone(stats([])["gain"])
