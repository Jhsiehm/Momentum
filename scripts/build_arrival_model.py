"""Estimate the first-observation research table from locked, closed terms."""
from collections import Counter
from datetime import date, timedelta
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from engine.arrival_model import AGES, REMAINING, TARGETS, VERSION, cell, endpoints, last_day

MANIFEST = Path("docs/operations/runs/2026-12-19-expanded-agenda/inputs/extracted-manifest.json")
HASH = "da7be4f352a337715114ef41c40cb818e87f97b812cb2840762e650c6c5095ec"


def rows():
    raw = MANIFEST.read_bytes()
    if sha256(raw).hexdigest() != HASH:
        raise ValueError("Extraction manifest changed")
    checks = json.loads(raw)["outputs"]
    for congress in range(108, 119):
        path = Path(f"data/expanded-20261219/extracted/{congress}.jsonl")
        content = path.read_bytes()
        if sha256(content).hexdigest() != checks[str(path)]:
            raise ValueError(f"Historical input changed: {path}")
        for line in content.splitlines():
            row = json.loads(line)["row"]
            if row["congress"] != congress:
                raise ValueError("Wrong Congress")
            yield row


def build(source):
    n, y, counts, seen = Counter(), Counter(), Counter(), set()
    for r in source:
        if r["id"] in seen or r["congress"] not in range(108, 119):
            raise ValueError("Duplicate or invalid Congress")
        seen.add(r["id"])
        if not r["intro"] or set(r["flags"]).intersection({
                "reserved number", "action before introduction", "passage order",
                "law lacks dual passage", "law metadata only", "undated or future action"}):
            counts["excluded_flags_or_no_intro"] += 1
            continue
        intro, end = date.fromisoformat(r["intro"]), last_day(r["congress"])
        if not date(end.year - 2, 1, 3) <= intro < end:
            counts["excluded_no_window"] += 1
            continue
        chamber = "hr" if r["id"].startswith("hr") else "s"
        counts[f'{r["congress"]}/{chamber}'] += 1
        outcomes = endpoints(r)
        for age in AGES:
            day = intro + timedelta(days=age)
            left = (end - day).days
            if left <= 0:
                break
            for target, window in TARGETS.items():
                stop = outcomes["passage_90" if target == "passage_90" else "advance_90"]
                if stop and stop <= day.isoformat():
                    continue
                hit = outcomes[target]
                label = int(bool(hit and hit <= min(end, day + timedelta(days=window)).isoformat()))
                for key in (target, (target, chamber, age), cell(target, chamber, age, left)):
                    n[key] += 1
                    y[key] += label
    cells = {}
    for t, k, a, d in product(TARGETS, ("hr", "s"), AGES, REMAINING):
        parent, key = (t, k, a), cell(t, k, a, d)
        pooled = (y[t] + 0.5) / (n[t] + 1)
        prior = (y[parent] + 20 * pooled) / (n[parent] + 20)
        cells[key] = {"n": n[key], "y": y[key], "p": (y[key] + 20 * prior) / (n[key] + 20)}
    return {"version": VERSION, "input_manifest": HASH, "bills": len(seen),
            "counts": counts, "cells": cells,
            "exposures": {k: {"n": n[k], "y": y[k]} for k in TARGETS}}


if __name__ == "__main__":
    print(json.dumps(build(rows()), indent=2, sort_keys=True))
