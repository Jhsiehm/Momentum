"""Recheck the public per-case losses, alerts and body register without private runtime inputs."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from math import fsum, isclose, isfinite
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as f:
        h = sha256()
        for part in iter(lambda: f.read(1 << 20), b""):
            h.update(part)
    return h.hexdigest()


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        table = csv.DictReader(f, delimiter="\t", strict=True)
        for row in table:
            require(None not in row and None not in row.values(), str(path))
            yield row


def validate(folder):
    csv.field_size_limit(1 << 20)
    read = lambda name: json.loads((folder/name).read_bytes())
    scores = read("score-hashes.json")
    seal = read("forecast-lock.json")
    review = read("review.json")
    check = read("category-review.json")
    require(digest(folder/"registration.json") == seal["registration"] ==
            "2f7727e0cf082b3760018a1e40e8a43a09226d45918e94c7bb229fa316689f6e", "Registration")
    require(digest(folder/"forecast-lock.json") == check["inputs"]["forecast-lock.json"] ==
            "c9efd4c4d4d3c1ba5b62fe3a3eb3c8814c5690bdd4bbdffa81b43ce1ffd49f43", "Forecast lock")
    require(digest(folder/"summary.json") == review["summary_sha256"] ==
            "f84697782da739ecb494f730060c5dc8fe9fd82ec1a47c42553d0752e53f3e81", "Summary")
    require(digest(folder/"category-scores.tsv") == check["inputs"]["category-scores.tsv"], "Categories")
    for record in (scores, read("mention-manifest.json")["hashes"]):
        for name, checksum in record.items():
            require(digest(folder/name) == checksum, "Digest "+name)
    for name in ("inventory.tsv", "fine.tsv", "prior119.txt"):
        require(digest(folder/name) == read("partition-hashes.json")[name], "Partition "+name)
    summary = read("summary.json")
    groups = {g["id"]: {s["id"]: s for s in g["stages"]} for g in summary["cohorts"]}
    n = 0
    for stage in groups["fresh"]:
        pins = [v for k, v in seal["files"].items() if k.endswith("/"+stage+"/model.json")]
        require(pins == [digest(folder/"models"/(stage+".json"))], "Coefficients "+stage)
        cases = list(rows(folder/(stage+".tsv")))
        require(len({r["id"] for r in cases}) == len(cases), "Duplicate score")
        n += len(cases)
        for cohort, table in groups.items():
            s = table[stage]
            selected = [r for r in cases if (r["congress"] == "119") == (cohort != "historical")
                        and (cohort != "unlisted" or r["unlisted"] == "1")]
            y = [int(r["observed"]) for r in selected]
            require(len(y) == s["n"] and sum(y) == s["events"] and set(y) <= {0, 1}, "Outcomes")
            require(len({r["family"] for r in selected}) == s["families"], "Families")
            for arm in ("current", "hierarchy", "type_only", "specific"):
                if not y:
                    require(s[arm] is None, "Empty target")
                    continue
                p = [float(r[arm]) for r in selected]
                require(all(isfinite(v) and 0 <= v <= 1 for v in p), "Probabilities")
                sq = fsum((v-t)**2 for v, t in zip(p, y))
                cm = Counter(("t" if (v >= .5) == bool(t) else "f")+("p" if v >= .5 else "n")
                             for v, t in zip(p, y))
                m = s[arm]
                require(all(cm[k] == m[k] for k in ("fp", "fn", "tp", "tn")), "Threshold errors")
                for key, value in (("brier", sq/len(p)), ("expected", fsum(p)),
                                   ("accuracy", (cm["tp"]+cm["tn"])/len(p))):
                    require(isclose(value, m[key], abs_tol=1e-12, rel_tol=1e-12), key)
            for arm, key, contrast in (("hierarchy", "practical_screen", "practical"),
                                       ("specific", "specific_screen", "specific_practical")):
                passed = (min(sum(y), len(y)-sum(y)) >= 10 and s["draws"] >= 9000
                          and s["current"]["brier"] > 0 and s[arm]["brier"] <= .98*s["current"]["brier"]
                          and s[arm]["log_loss"] <= s["current"]["log_loss"] and s["intervals"][contrast][1] < 0)
                require(passed == s[key], "Screen")
    require(n == 96994 and 4*n == review["probabilities"], "Evaluation count")
    meta = {r["id"]: (int(r["versions"]), int(r["introduced_versions"])) for r in rows(folder/"mentions.tsv")}
    docs, intro = Counter(), Counter()
    ids = set()
    for r in rows(folder/"body-versions.tsv"):
        k = r["id"], r["version"], r["session"]
        require(k not in ids and k[0] in meta, "Body identity")
        ids.add(k)
        docs[k[0]] += 1
        intro[k[0]] += int(k[1] in ("is", "ih"))
    require(len(ids) == 91262 and len(meta) == 74254 and len(docs) == 73862 and
            all((docs[k], intro[k]) == v for k, v in meta.items()), "Version coverage")
    print(f"Reconciled {4*n:,} held-out probabilities, {len(meta):,} metadata records and {len(ids):,} versions.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    validate(cli.parse_args().folder)
