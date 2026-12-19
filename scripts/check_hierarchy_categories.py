"""Independent SQLite check of grouped results against per-bill metadata and locked forecasts."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
import math
from pathlib import Path
import sqlite3
from statistics import NormalDist


METHODS = ("current", "hierarchy", "type_only", "specific")
DELTAS = [(1, 0), (2, 0), (1, 2), (3, 0), (3, 1)]
Z = NormalDist().inv_cdf(.975)


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def lines(path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def tag(word):
    kind, value = word.split(" / ", 1)
    return ("country_action" if kind == "pair" else kind), value


def review(root, result, metadata):
    data = sqlite3.connect(":memory:")
    data.executescript("""
        pragma temp_store=memory;
        create table feature(id text, dim text, label text, primary key(id,dim,label)) without rowid;
        create table bill(id text primary key, policy text, kind text);
        create table cases(id text, stage text, period text, family text, y int, p0 real, p1 real,
                           p2 real, p3 real, primary key(id,stage)) without rowid;
    """)
    data.executemany("insert into feature values(?,?,?)",
                     ((r["id"], *tag(t)) for r in lines(metadata) for t in r["introduced"]))
    data.executemany("insert into cases values(?,?,'training',?,?,null,null,null,null)",
                     ((r["id"], r["stage"], r["family"], r["y"]) for r in lines(root/"partition/train.jsonl")))
    for source in ("train", "test"):
        data.executemany("insert or ignore into bill values(?,?,?)",
                         ((r["id"], r["policy"], r["bill_type"]) for r in lines(root/f"partition/{source}.jsonl")))
    data.executescript("""
        insert into feature select id,'all','All bills' from bill;
        insert into feature select id,'policy',policy from bill;
        insert into feature select id,'type',kind from bill;
        insert into feature select id,'policy_type',policy||' | '||kind from bill;
        insert into feature select id,'policy_type_action',policy||' | '||kind||' | '||label
             from bill join feature using(id) where dim='action';
    """)
    keys = set(data.execute("select distinct dim,label from feature"))
    for place in ("Iran", "Ukraine", "Taiwan", "Russia", "China"):
        for label in ("Trade / Export controls and licensing", "Trade / Export bans", "Spending / Appropriations",
                      "Spending / Making appropriations", "Spending / Authorization of appropriations"):
            keys.add(("country_action", place+" / "+label))
    truth = {(r["stage"], r["id"]): r["y"] for r in lines(root/"partition/truth.jsonl")}
    total = len(truth)
    coefficients = {}
    stages = set()
    for path in sorted((root/"fit").glob("*/predictions.jsonl")):
        stage = path.parent.name
        stages.add(stage)
        arm = json.loads((path.parent/"model.json").read_bytes())["arms"]["specific"]
        for term, weight in zip(reversed(arm["levels"]), reversed(arm["coef"])):
            if term[0] == "detail":
                dim, label = tag(term[1])
            elif term[0] == "cell":
                dim, label = "policy_type", term[1]+" | "+term[2]
            else:
                dim, label = term
            coefficients[stage, dim, label] = weight
        data.executemany("insert into cases values(?,?,?,?,?,?,?,?,?)", (
            (r["id"], stage, "fresh" if r["congress"] == 119 else "historical", r["family"],
             truth.pop((stage, r["id"])), *(r["p"][key] for key in METHODS)) for r in lines(path)))
    require(not truth and len(stages) == 9, "Incomplete forecast input")
    means = ", ".join(f"avg((p{i}-y)*(p{i}-y)), avg((p{i}>=0.5)=y)" for i in range(4))
    index = {(stage, period, dim, label): vals for stage, period, dim, label, *vals in data.execute(f"""
        select stage, period, dim, label, count(*), sum(y), count(distinct family), {means}
        from cases join feature using(id) group by stage,period,dim,label
    """)}
    expected = {(s, c, *k) for s in stages for c in ("fresh", "historical") for k in keys}
    maxima, stats = {}, Counter()
    with result.open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            stage, cohort, dim, level = (row[k] for k in ("stage", "cohort", "group", "level"))
            k = stage, cohort, dim, level
            expected.remove(k)
            train = index.get((stage, "training", dim, level), (0, 0))
            n, events, families, *scores = index.get(k, (0, 0, 0))
            stats["rows"] += 1
            stats["nonempty"] += int(n > 0)
            stats["sparse"] += int(min(events, n-events) < 10)
            stats["eligible"] += int(n >= 100 and families >= 50 and 10 <= events <= n-10)
            values = dict(train_n=train[0], train_events=train[1], n=n, events=events, families=families,
                          sparse=int(events < 10 or n-events < 10),
                          supported=int(n >= 100 and families >= 50 and 10 <= events <= n-10),
                          specific_offset=coefficients.get((stage, dim, level)))
            if n:
                rate, z = events/n, Z
                center = (rate+z*z/(2*n))/(1+z*z/n)
                radius = z*math.sqrt(rate*(1-rate)/n + z*z/(4*n*n))/(1+z*z/n)
                values.update(rate=rate, wilson_low=center-radius, wilson_high=center+radius)
                for i, arm in enumerate(METHODS):
                    values[arm+"_brier"], values[arm+"_accuracy"] = scores[i*2:i*2+2]
                for i, j in DELTAS:
                    values[METHODS[i]+"_minus_"+METHODS[j]] = scores[2*i]-scores[2*j]
            for field, actual in row.items():
                if field in ("stage", "cohort", "group", "level"):
                    continue
                reference = values.get(field)
                if reference is None:
                    require(actual == "NA", (k, field, actual, "NA"))
                else:
                    error = abs(float(actual)-reference)
                    require(error <= 6e-12, (k, field, actual, reference))
                    maxima[field] = max(maxima.get(field, 0.), error)
    require(not expected, "Missing categories")
    data.close()
    return dict(status="reconciled", reviewer_fits=0, levels=len(keys), stages=len(stages), forecasts=total,
                counts=stats, max_error_by_field=maxima, tolerance=6e-12, decimal_significant_figures=12,
                inputs={p.name: sha256(p.read_bytes()).hexdigest() for p in
                        (Path(__file__), result, metadata, root/"forecast-lock.json", root/"registration.json")},
                scope="Raw frozen forecasts and labels with introduced-term metadata, grouped by SQL. "
                      "No independent semantic review, statistical inference or certification.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("scores", type=Path)
    parser.add_argument("metadata", type=Path)
    args = parser.parse_args()
    print(json.dumps(review(args.run, args.scores, args.metadata), sort_keys=True, indent=2, allow_nan=False))
