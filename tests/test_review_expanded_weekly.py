"""No study records. Reconstruct a toy archive across all twelve terms, then corrupt one label."""
from contextlib import redirect_stdout
from datetime import date, timedelta
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import unittest

from scripts import expanded_weekly as w
from scripts import review_expanded_weekly as replay
from scripts import replay_weekly_public as public


def emit(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as f:
        w.writer(f, header.split()).writerows(rows)


class WeeklyIndependentReplay(unittest.TestCase):
    def test_synthetic_end_to_end_and_wrong_label(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            study, archive, proj = root/"weekly", root/"v1", root/"projections"
            source, events = root/"source/weekly.tsv", root/"actions/events.tsv"
            graph = source.parent/"families.tsv"
            outputs = [study/a for a in ("source", "model", "predictions", "results", "trace")]
            for p in [proj, *outputs]:
                p.mkdir(parents=True)
            legacy = [archive/h/"notices.tsv" for h in ("house", "senate")]
            new = [root/h/"notices.tsv" for h in ("house", "senate")]
            frozen = archive/"weekly-model.tsv"
            roster, families, work, hearings, added = [], [], [], [], []
            for c in range(108, 120):
                role = "train" if c <= 116 else "test"
                start = date(1787+2*c, 1, 10)
                while start.weekday() != 3:
                    start += timedelta(days=1)
                for k in ("hr", "s"):
                    with (proj/f"BILLSTATUS-{c}-{k}.jsonl").open("x") as f:
                        for i in range(1, 5):
                            bid = f"{k}{i}-{c}"
                            fam = "shared" if k == "hr" and c <= 116 and i == 1 else bid
                            seen = int(i == 3)
                            floor = start+timedelta(days=1 if i == 4 else 19)
                            record = dict(id=bid, intro=str(start), flags=[], committee=None, first=None, floor=str(floor))
                            f.write(json.dumps(record)+"\n")
                            roster.append((bid, c, start, fam, role, seen))
                            families.append((bid, fam, role, seen, 0))
                            if i in (1, 2):
                                meeting = start+timedelta(days=7)
                                if i == 2:
                                    work.append((bid, start+timedelta(days=2), "unknown", "referral"))
                                if i == 1 or c in (117, 119):
                                    work.append((bid, meeting, "ssju00", "hearing"))
                                kind = "hearing" if i == 1 else "markup"
                                (hearings if i == 1 else added).append((bid, start, meeting, kind, "E"+bid))
                            if i == 3:
                                work.append((bid, floor, "ssva00", "order"))
            emit(source, "id congress intro family role previously_scored", roster)
            emit(graph, "id family role previously_scored previously_listed", families)
            emit(events, "id day panel kind", work)
            for path, data in zip([*legacy, *new], [hearings, [], hearings, added]):
                emit(path, "id available meeting kind event", data)
            emit(frozen, "origin prior age_band mask base enhanced",
                 [(*base, k, .1, .1 if not k else .2) for base in w.v1.BASES for k in range(8)])
            with patch.multiple(w, PREP=outputs[0], FIT=outputs[1], PRED=outputs[2], SCORED=outputs[3],
                                SOURCE=source, GRAPH=graph, EVENTS=events, FROZEN=frozen, LEGACY=legacy,
                                NOTICES=new), patch.object(w.v1, "PROJ", proj):
                w.prepare(outputs[0], graph_count=len(families), candidate_count=len(roster))
                w.fit(outputs[1])
                w.predict(outputs[2])
                w.score(outputs[3])
                w.trace(outputs[4])
            with patch.multiple(replay, ROOT=root, STUDY=study, ARCHIVE=archive, PROJ=proj), \
                    patch.object(replay, "files", return_value=[]), patch.object(replay, "prior_overlap", return_value={}):
                out = StringIO()
                with redirect_stdout(out):
                    replay.review()
                result = json.loads(out.getvalue())
                self.assertEqual(result["layers"], 52)
                self.assertEqual(result["evaluation_bill_weeks"], {"117": 18, "118": 18, "119": 18, "119_unscored": 12})
                self.assertEqual(result["representatives"], {"short": 15, "long": 64})
                self.assertEqual(result["mismatches"], 0)
                # Reconstruct the forecast byte stream and both training counts using public-only files.
                (root/"inputs").mkdir()
                for path in (source, graph):
                    (root/"inputs"/("source-"+path.name)).write_bytes(path.read_bytes())
                for folder in (outputs[0], outputs[1], outputs[3], outputs[4]):
                    for path in folder.iterdir():
                        if path.name not in ("features.tsv", "labels.tsv"):
                            (root/("weekly-"+path.name)).write_bytes(path.read_bytes())
                w.save(root/"weekly-independent.json", result)
                public.export_stops(root)
                reg = root/"weekly-registration.json"
                w.save(reg, dict(inputs=w.hashes([source, graph, events, *legacy, *new]),
                                 prepared=w.hashes(outputs[0].iterdir())))
                main = root/"registration.json"
                w.save(main, dict(inputs={str(study/"registration.json"): w.digest(reg)}))
                lock = root/"weekly-forecast-lock.json"
                w.save(lock, dict(fitted=w.hashes([frozen, outputs[1]/"model.tsv"]), weekly=w.digest(reg),
                                  main=w.digest(main), forecasts=w.hashes(outputs[2].iterdir())))
                score = root/"weekly-score-hashes.json"
                w.save(score, dict(forecast_lock=w.digest(lock), scores=w.hashes(outputs[3].iterdir())))
                w.save(root/"weekly-trace-hashes.json", dict(score_lock=w.digest(score),
                                                             trace=w.hashes(outputs[4].iterdir())))
                published = public.replay(root)
                self.assertEqual(published["fits"], 0)
                self.assertEqual(published["forecast_sha256"], w.digest(outputs[2]/"forecasts.tsv"))
                with self.assertRaisesRegex(ValueError, "Restored forecast digest"):
                    list(replay.forecasts(root, "invalid"))
                stop_path = root/"weekly-stops.tsv"
                stop_path.write_text(stop_path.read_text().splitlines()[0]+"\n")
                with self.assertRaisesRegex(ValueError, "Training weeks"):
                    public.replay(root)
                cases = outputs[3]/"cases.tsv"
                lines = cases.read_text().splitlines()
                fields = lines[1].split("\t")
                fields[-1] = "0" if fields[-1] == "NA" else "NA"
                lines[1] = "\t".join(fields)
                cases.write_text("\n".join(lines)+"\n")
                with self.assertRaisesRegex(ValueError, "Checkpoint"):
                    replay.review()


if __name__ == "__main__":
    unittest.main()
