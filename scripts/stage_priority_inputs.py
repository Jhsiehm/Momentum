"""Strict point-in-time join of feature groups, House postings and fixed calendar."""
from collections import defaultdict, Counter
import csv
from datetime import date, timedelta
import json
from math import sin, cos, tau, isfinite
from pathlib import Path
import shutil

from engine import stage_backtest as v1


def calendar(day, horizon):
    """Lame duck is a time proxy, with no assumption about actual sitting days."""
    year = day.year + day.year % 2
    first = date(year, 11, 2)
    election = first + timedelta(days=(1-first.weekday()) % 7)
    end = day + timedelta(days=horizon)
    fiscal = date(day.year, 9, 30)
    angle = tau*(day.timetuple().tm_yday - 1)/365.2425
    return dict(annual_sin=sin(angle), annual_cos=cos(angle), election_year=int(day.year == year),
                august=int(day.month == 8), december=int(day.month == 12),
                fiscal_month=int(0 <= (fiscal-day).days < 30),
                fiscal_in_window=int(day < fiscal <= end),
                pre_election=int(0 <= (election-day).days < 60),
                post_election=int(day > election),
                post_election_share=max(0, (end-max(day, election)).days)/horizon,
                term_end_120=int((date(year+1, 1, 3)-day).days <= 120))


def notices(row, day, items):
    intro = day - timedelta(days=row["x"]["age_days"])
    current = day - timedelta(days=day.weekday())
    seen = [(posted, week) for posted, week in items if intro <= posted < day]
    return dict(posted=int(bool(seen)), recent_post=int(any((day-d).days <= 14 for d, _ in seen)),
                current_week=int(any(w == current for _, w in seen)),
                next_week=int(any(w == current+timedelta(days=7) for _, w in seen)))


def join(source, features, floor, out):
    out.mkdir()
    weeklies = defaultdict(list)
    with floor.open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            week = date.fromisoformat(row["week"])
            v1.require(week.weekday() == 0, "Wrong meeting week")
            weeklies[row["id"]].append((date.fromisoformat(row["available"]), week))
    fields = json.loads((features/"manifest.json").read_bytes())["groups"]
    expected = sorted((g, k) for g, keys in fields.items() for k in keys)
    packed = {}
    for row in v1.lines(features/"rows.jsonl"):
        key = row.pop("id"), row.pop("stage"), row.pop("checkpoint")
        v1.require(key not in packed and sorted((g, k) for g in row for k in row[g]) == expected,
                   "Duplicate or incomplete feature key")
        vals = tuple(row[g][k] for g, k in expected)
        v1.require(all(type(v) in (float, int) and isfinite(v) for v in vals), "Invalid feature")
        packed[key] = vals
    totals = defaultdict(Counter)
    for role in ("train", "test"):
        name = role+".jsonl"
        with (out/name).open("x") as f:
            for r in v1.lines(source/name):
                key = r["id"], r["stage"], r["checkpoint"]
                day = date.fromisoformat(key[2])
                blocks = defaultdict(dict)
                for (group, k), v in zip(expected, packed.pop(key)):
                    blocks[group][k] = v
                blocks["notices"] = notices(r, day, weeklies.get(key[0], ()))
                blocks["season"] = calendar(day, (date.fromisoformat(r["horizon"])-day).days)
                totals[r.get("cohort", role)+"/"+key[1]].update(
                    {"n": 1, **{g+":"+k: int(v != 0) for g, d in blocks.items() for k, v in d.items()}})
                f.write(v1.encode(dict(r, blocks=blocks))+"\n")
    v1.require(not packed, "Unmatched feature records")
    shutil.copyfile(source/"truth.jsonl", out/"truth.jsonl")
    v1.write(out/"coverage.json", totals)
    v1.freeze(out)


if __name__ == "__main__":
    join(Path("source"), Path("features"), Path("house.tsv"), Path("output/partition"))
