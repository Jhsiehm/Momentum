"""Check weekly-v2 from public derived records, without training or local runtime files."""
from collections import defaultdict
from datetime import date, timedelta
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import argparse
import csv
import json

if __package__:
    from . import review_expanded_weekly as audit
else:
    import review_expanded_weekly as audit


DOCS = Path("docs/operations/runs/2026-12-19-expanded-agenda")
digest, read, rows, check = audit.digest, audit.read, audit.rows, audit.expect


def export_stops(root=DOCS):
    """One-time post-score publication of terminal days. Only this option uses the pinned projections."""
    audit.files()
    roster, short, long = audit.population()
    out = root/"weekly-stops.tsv"
    with out.open("x") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("id", "stop"))
        for k, (_, _, stop, end, _, _) in sorted(roster.items()):
            if stop <= end and (k in short or k in long or k[-3:] in audit.TERMS):
                writer.writerow((k, stop.isoformat()))
    return dict(file=str(out), sha256=digest(out))


def population(root):
    graph = {r["id"]: r for r in rows(root/"inputs/source-families.tsv")}
    stops = {}
    for r in rows(root/"weekly-stops.tsv"):
        check(r["id"] not in stops, "Duplicate terminal day")
        stops[r["id"]] = date.fromisoformat(r["stop"])
    training, evaluation = set(), set()
    choices = {115: defaultdict(list), 108: defaultdict(list)}
    roster = {}
    for row in rows(root/"inputs/source-weekly.tsv"):
        k, c = row["id"], int(row["congress"])
        check(k not in roster and k.endswith("-"+str(c)), "Duplicate or incorrect Congress")
        check(all(graph[k][a] == row[a] for a in ("family", "role", "previously_scored")), "Family mapping")
        family = row["family"]
        if c <= 116:
            check(row["role"] == "train", "Training role")
            training.add(family)
            for first, pairs in choices.items():
                if c >= first:
                    pairs[family].append(k)
        else:
            check(row["role"] == "test", "Evaluation role")
            evaluation.add(family)
        end = min(audit.FINAL, date(1789+2*c, 1, 2))
        intro = date.fromisoformat(row["intro"])
        if k in stops:
            check(intro < stops[k] <= end, "Invalid terminal day")
        roster[k] = (family, intro, stops.get(k, date.max), end, "hr" if k.startswith("hr") else "s",
                     row["previously_scored"])
    check(not training.intersection(evaluation), "Shared training families")
    short, long = ({min(pair) for pair in choices[year].values()} for year in (115, 108))
    active = {k for k in roster if k[-3:] in audit.TERMS} | short | long
    check(stops.keys() <= active, "Extraneous terminal record")
    return roster, short, long, len(stops)


def restored_preparation(root, pinned):
    """Reconstruct label dates and unlabelled features without writing either file to disk."""
    fields = ("id", "family", "previously_scored", "sunday", "weeks", "origin", "prior", "age_band",
              "old_mask", "mask")
    features = sha256(("\t".join(fields)+"\n").encode())
    labels = sha256(b"id\tpositive_sundays\n")
    for k, runs in groupby(rows(root/"weekly-cases.tsv"), key=lambda r: r["id"]):
        dates = []
        for row in runs:
            features.update(("\t".join(row[key] for key in fields)+"\n").encode())
            if row["positive_offsets"] != "NA":
                start = date.fromisoformat(row["sunday"])
                dates.extend((start+timedelta(weeks=int(n))).isoformat() for n in row["positive_offsets"].split("|"))
        labels.update((k+"\t"+("|".join(dates) or "NA")+"\n").encode())
    for filename, restored in (("features.tsv", features), ("labels.tsv", labels)):
        check(restored.hexdigest() == pinned[str(audit.STUDY/"source"/filename)], "Restored "+filename)


def seals(root):
    main = root/"registration.json"
    registered = root/"weekly-registration.json"
    lock = root/"weekly-forecast-lock.json"
    score = root/"weekly-score-hashes.json"
    r, f, s, t = map(read, (registered, lock, score, root/"weekly-trace-hashes.json"))
    check(f["main"] == digest(main) and f["weekly"] == digest(registered) ==
          read(main)["inputs"][str(audit.STUDY/"registration.json")], "Registration binding")
    check(s["forecast_lock"] == digest(lock) and t["score_lock"] == digest(score), "Forecast and score locks")
    sources = [(audit.ROOT/"source"/(name+".tsv"), root/"inputs"/("source-"+name+".tsv"))
               for name in ("weekly", "families")]
    for archive, public in [(audit.ROOT, root), (audit.ARCHIVE, audit.ARCHIVE)]:
        sources.extend((archive/body/"notices.tsv", public/body/"notices.tsv") for body in ("house", "senate"))
    sources.append((audit.ROOT/"actions/events.tsv", root/"actions/events.tsv"))
    for path, public in sources:
        check(digest(public) == r["inputs"][str(path)], "Changed input "+str(public))
    for original, sha in {**r["prepared"], **f["fitted"], **s["scores"], **t["trace"]}.items():
        name = Path(original).name
        if name in ("features.tsv", "labels.tsv"):
            continue
        public = audit.ARCHIVE/name if name == "weekly-model.tsv" else root/("weekly-"+name)
        check(digest(public) == sha, "Changed table "+name)
    restored_preparation(root, r["prepared"])
    return f["forecasts"][str(audit.STUDY/"predictions/forecasts.tsv")]


def replay(root=DOCS):
    expected = seals(root)
    roster, short, long, terminal = population(root)
    inputs = audit.inputs(root)
    train = audit.check_training(roster, short, long, inputs, public=root)
    report = read(root/"weekly-summary.json")
    errors = list(rows(root/"weekly-errors.tsv"))
    values = audit.check_predictions(roster, inputs, report, errors, audit.forecasts(root, expected))
    independent = read(root/"weekly-independent.json")
    result = dict(roster=len(roster), representatives={"short": len(short), "long": len(long)},
                  training_bill_weeks=train, **values)
    check(all(independent[k] == v for k, v in result.items()), "Mismatch with archived offline replay")
    return dict(version="expanded-weekly-v2", **result, terminal_records=terminal,
                terminal_sha256=digest(root/"weekly-stops.tsv"), forecast_sha256=expected, mismatches=0, fits=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export-stops", action="store_true", help="Publish terminal dates after the private replay")
    args = parser.parse_args()
    print(json.dumps(export_stops() if args.export_stops else replay(), sort_keys=True, indent=2))
