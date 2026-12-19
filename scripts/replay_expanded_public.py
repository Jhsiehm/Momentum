"""Offline replay of the public stage evidence. No local data directory or refitting needed."""
from collections import defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path

from scripts import review_expanded_agenda as audit

DOCS = Path("docs/operations/runs/2026-12-19-expanded-agenda")
check, digest = audit.check, audit.old.file_hash


def read(path):
    return json.loads(path.read_bytes())


def convert(r):
    d = dict(r)
    for k in ("congress", "observed", "seen"):
        d[k] = int(r[k])
    d["dates"] = [] if r["meeting_dates"] == "NA" else r["meeting_dates"].split("|")
    d["p"] = {k: float(r[k]) for k in audit.STATIC+audit.ROLLING if r[k] != "NA"}
    return d


def stream(rows, tag, phase, expected):
    keys = audit.PHASES[phase][1]
    position = "rolling_index" if phase == "rolling" else "static_index"
    sig = sha256()
    for index, row in enumerate(sorted(rows, key=lambda r: int(r[position]))):
        check(index == int(row[position]), "Changed prediction order")
        item = dict(id=row["id"], stage=tag, p={k: row["p"][k] for k in keys})
        sig.update((json.dumps(item, ensure_ascii=False, allow_nan=False, sort_keys=True,
                               separators=(",", ":"))+"\n").encode())
    check(sig.hexdigest() == expected, "Forecast bytes differ from lock")


def replay(root=DOCS):
    reg = digest(root/"registration.json")
    lock = read(root/"score-lock.json")
    check(lock["registration"] == reg, "Changed registration")
    for k, sig in lock["files"].items():
        name = Path(k).name
        path = root/"cases"/name if name.endswith(".tsv") else root/name
        if name == "hashes.json":
            path = root/"score-hashes.json"
        check(digest(path) == sig, "Published score mismatch "+name)
    groups, lookup = audit.summary_cells(root/"summary.json")
    ledger = root/"inputs/source-families.tsv"
    check(digest(ledger) == read(root/"registration.json")["inputs"]["data/expanded-20261219/source/families.tsv"],
          "Family ledger differs from the registered input")
    family = {r["id"]: r for r in audit.old.table(ledger)}
    history = {r["family"] for r in family.values() if r["previously_scored"] == "1"}
    locks = {}
    for phase in audit.PHASES:
        stored = read(root/(phase+"-lock.json"))
        check(stored["registration"] == reg, "Changed forecast registration")
        locks[phase] = {"/".join(Path(k).parts[-2:]): v for k, v in stored["files"].items()}
    n, pairs, maximum = 0, 0, 0.
    counts, ids = defaultdict(int), defaultdict(set)
    for tag in audit.TAGS:
        with (root/"cases"/(tag+".tsv")).open() as f:
            rows = [convert(r) for r in csv.DictReader(f, delimiter="\t")]
        for r in rows:
            original = family[r["id"]]
            check(r["family"] == original["family"] and r["seen"] == int(original["previously_scored"]),
                  "Changed exposure")
        n += len(rows)
        for phase in audit.PHASES:
            terms = {"early": [114], "static": [117,118,119], "rolling": [119]}[phase]
            test = [r for r in rows if r["congress"] in terms]
            stream(test, tag, phase, locks[phase][tag+"/predictions.jsonl"])
            check(digest(root/"models"/phase/(tag+".json")) == locks[phase][tag+"/model.json"],
                  "Coefficient hash mismatch")
        for report in groups:
            k = report["id"]
            sample = ([r for r in audit.subset(rows, "119_unscored") if r["family"] not in history]
                      if k == "119_strict" else audit.subset(rows, k))
            if k != "119_strict":
                column = "subset_block" if "_" in k else "date_block"
                check(audit.legacy.components(sample) == [r[column] for r in sample], "Calendar mismatch")
            cell = audit.summary_cell(lookup[k,tag], sample, k)
            counts[k] += len(sample)
            ids[k].update(r["id"] for r in sample)
            pairs += cell["comparisons"]
            maximum = max(maximum, cell["max_interval_error"])
        print(tag, len(rows), flush=True)
    for group in groups:
        k = group["id"]
        check((counts[k],len(ids[k])) == (group["cases"],group["bills"]), "Changed cohort totals")
    return dict(version=audit.VERSION, streams=3*len(audit.TAGS), windows=n,
                paired_comparisons=pairs, max_interval_error=maximum, fits=0)


if __name__ == "__main__":
    print(json.dumps(replay(), sort_keys=True))
