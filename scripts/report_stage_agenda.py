"""Reproduce the public agenda diagnostics without training a model or changing a forecast."""
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile

from scripts.agenda_docker import ROOT, PUBLIC, FINE, read, verify, digest
from scripts.stage_priority_errors import check, trace, kind, PROJ, INDEX

EVENTS = {"2021-08-15": ["Afghanistan"], "2022-02-24": ["Russia", "Ukraine"],
          "2023-10-07": ["Israel", "Palestine"], "2025-06-13": ["Iran", "Israel"]}
KEYS = ("id", "stage", "cohort", "checkpoint", "congress", "family", "extended")


def lines(path):
    with path.open() as src:
        for line in src:
            yield json.loads(line)


def table(path):
    with path.open() as src:
        yield from csv.DictReader(src, delimiter="\t", strict=True)


def write(path, rows):
    columns = dict.fromkeys(k for r in rows for k in r)
    with path.open("x") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(columns)
        for r in rows:
            w.writerow([r[k] if r.get(k) is not None else "NA" for k in columns])


def recover(directory):
    """Reconstruct exact locked streams using only published TSVs and compare to the fitted hashes."""
    hashes = read(directory/"fit-hashes.json")
    lock = read(directory/"forecast-lock.json")
    check(digest(directory/"registration.json") == lock["registration"], "Changed registration")
    locked = lock["files"]
    check({str(ROOT/"fit"/k): v for k, v in hashes.items()} |
          {str(ROOT/"fit/hashes.json"): digest(directory/"fit-hashes.json")} == locked, "Changed prediction ledger")
    for name, digest_value in read(directory/"results-hashes.json").items():
        source = directory/name if name == "summary.json" else directory/"cases"/name
        check(digest(source) == digest_value, "Changed score export")
    total = Counter()
    for file, h in hashes.items():
        tag, name = file.split("/")
        if name == "model.json":
            check(digest(directory/"models"/(tag+".json")) == h, "Changed coefficients")
            continue
        check(name == "predictions.jsonl", "Unexpected file")
        arms = read(directory/"models"/(tag+".json"))["arms"]
        stream = sha256()
        data = sorted(table(directory/"cases"/(tag+".tsv")), key=lambda r: int(r["prediction_index"]))
        for i, r in enumerate(data):
            check(i == int(r["prediction_index"]) and r["stage"] == tag, "Broken order")
            item = {k: r[k] for k in KEYS}
            item.update(congress=int(r["congress"]), p={k: float(r[k]) for k in arms})
            stream.update((json.dumps(item, sort_keys=True, ensure_ascii=False, allow_nan=False,
                                      separators=(",", ":"))+"\n").encode())
        check(stream.hexdigest() == h, "Predictions differ from lock")
        total.update(streams=1, cases=len(data), probabilities=len(data)*len(arms))
    check(total == Counter(streams=11, cases=104105, probabilities=1041050), "Wrong dimensions")
    print(dict(total))


def stats(rows):
    n = len(rows)
    y = sum(int(r["observed"]) for r in rows)
    out = dict(n=n, events=y, rate=y/n if n else None)
    for k in ("core", "agenda"):
        out[k+"_mean"] = sum(float(r[k]) for r in rows)/n if n else None
        out[k+"_brier"] = sum((float(r[k])-int(r["observed"]))**2 for r in rows)/n if n else None
        out[k+"_errors"] = sum((float(r[k]) >= .5) != int(r["observed"]) for r in rows)
    out["gain"] = out["core_brier"]-out["agenda_brier"] if n else None
    return out


def sensitivity(rows):
    counts, sums = Counter(), Counter()
    for r in rows:
        key = r["date_block"]
        counts[key] += 1
        sums[key] += (float(r["core"])-int(r["observed"]))**2-(float(r["agenda"])-int(r["observed"]))**2
    n, total = len(rows), sum(sums.values())
    changes = [((total-sums[k])/(n-c), k, c) for k, c in counts.items() if c < n]
    gain, key, size = min(changes, default=(None, None, None))
    return dict(gain=total/n if n else None, min_after_drop=gain, dropped=key, dropped_n=size,
                max_after_drop=max(changes)[0] if changes else None)


def sample(meta, rows):
    for direction in ("miss", "false_alarm"):
        errors = sorted([((float(r["agenda"])-int(r["observed"]))**2, r["id"], r) for r in rows
                         if kind(float(r["agenda"]), int(r["observed"])) == direction], key=lambda x: (-x[0], x[1]))
        result = dict(meta, kind=direction, n=len(rows), errors=len(errors))
        if errors:
            loss, _, record = errors[0]
            result.update({k: record[k] for k in ("id", "checkpoint", "horizon", "observed", "core", "agenda")})
            result.update(status="selected", squared=loss, tied=sum(e[0] == loss for e in errors))
        else:
            result["status"] = "no errors of this kind" if rows else "no cases"
        yield result


def events(rows, terms, tag):
    for day, names in EVENTS.items():
        origin = date.fromisoformat(day)
        countries = {"country / "+name for name in names}
        for phase, start, end in [("before", -150, -91), ("after", 1, 60)]:
            hits = [r for r in rows if countries.intersection(terms[r["id"]])
                    and start <= (date.fromisoformat(r["checkpoint"])-origin).days <= end]
            yield dict(stage=tag, date=day, countries="|".join(names), phase=phase, **stats(hits),
                       ids="|".join(sorted(r["id"] for r in hits)) or "NA")


def publish(out=PUBLIC):
    lock = read(ROOT/"forecast-lock.json")
    check(lock["registration"] == digest(out/"registration.json"), "Registration")
    verify(lock["files"])
    verify(read(out/"registration.json")["inputs"])
    check(digest(PROJ/"index.json") == INDEX, "Projection index")
    for folder in ("partition", "fit", "results"):
        h = ROOT/folder/"hashes.json"
        verify({str(h.parent/k): v for k, v in read(h).items()})
        if not (out/(folder+"-hashes.json")).exists():
            copyfile(h, out/(folder+"-hashes.json"))
        check(digest(h) == digest(out/(folder+"-hashes.json")), "Ledger drift")
    for subdir in ("models", "cases"):
        (out/subdir).mkdir()
    for file in ("forecast-lock.json", "fit-start.json", "results/summary.json"):
        target = out/Path(file).name
        if not target.exists():
            copyfile(ROOT/file, target)
        check(digest(target) == digest(ROOT/file), "Changed public file")
    tags = {r["id"]: set(json.loads(r["terms"])) for r in table(FINE)}
    named, roles = set(), {}
    for role in ("train", "test"):
        with (out/(role+"-features.tsv")).open("x") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            for i, r in enumerate(lines(ROOT/"partition"/(role+".jsonl"))):
                add = {g+":"+k: v for g, vals in r["add"].items() for k, v in vals.items()}
                key = (r["id"], r["stage"])
                if i == 0:
                    columns = sorted(add)
                    w.writerow([*KEYS, *columns])
                check(key not in roles and sorted(add) == columns and len(columns) == 49, "Feature ledger")
                w.writerow([*[r[k] for k in KEYS], *[add[k] for k in columns]])
                roles[key] = role
                if role == "test" and add["advance:named"]:
                    named.add(key)
    selected, dates, groups, shocks, all_named = [], [], [], [], []
    summary = read(out/"summary.json")
    cells = {(c["id"], s["id"]): s for c in summary["cohorts"] for s in c["stages"]}
    for tag in sorted({k[1] for k in cells}):
        copyfile(ROOT/"fit"/tag/"model.json", out/"models"/(tag+".json"))
        dest = out/"cases"/(tag+".tsv")
        copyfile(ROOT/"results"/dest.name, dest)
        data = list(table(dest))
        if tag in ("intro_next", "intro"):
            shocks.extend(events(data, tags, tag))
        for (cohort, target), s in cells.items():
            if target != tag:
                continue
            rows = [r for r in data if r["cohort"] == cohort]
            check(len(rows) == s["n"], "Wrong comparison")
            meta = dict(cohort=cohort, stage=tag, days=14 if cohort.endswith("-short") else 90)
            selected.extend(sample(meta, rows))
            dates.append(dict(meta, **sensitivity(rows)))
            hits = [r for r in rows if (r["id"], tag) in named]
            all_named.extend(hits)
            groups.append(dict(meta, subset="named", **stats(hits)))
            if cohort == "119" and tag in ("intro", "intro_next"):
                batch = {"2026-07-09", "2026-08-27"}
                for day in sorted(batch):
                    groups.append(dict(meta, subset=day, **stats([r for r in rows if r["checkpoint"] == day])))
                groups.append(dict(meta, subset="without both", **stats([r for r in rows if r["checkpoint"] not in batch])))
    check(len(all_named) == len(named) and len(selected) == 66 and len(shocks) == 16, "Diagnostic count")
    write(out/"errors.tsv", trace(selected))
    write(out/"drop-date.tsv", dates)
    write(out/"subsets.tsv", groups)
    write(out/"current-events.tsv", shocks)
    if all_named:
        write(out/"named.tsv", all_named)
    recover(out)


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["verify"]:
        recover(PUBLIC)
    elif len(sys.argv) == 1:
        publish()
    else:
        raise SystemExit("Use no arguments for publication or 'verify' to replay exported probabilities.")
