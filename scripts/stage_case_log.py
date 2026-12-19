"""Export derived, bill-keyed stage and opportunity records. No raw actions or text."""
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
import io
import json
from pathlib import Path

if __package__:
    from .stage_bulk import save_once
else:
    from stage_bulk import save_once


RUN = Path("data/stage-study")
OUT = Path("docs/operations/runs/2026-12-18-stage-cases")
STAGES = ("intro", "committee", "floor", "first", "second", "resolve", "house", "senate")
PANELS = ("Latest", "Completed")
FLAGS = ("committee", "calendar", "bipartisan", "event")


def load(root, name):
    path = root / (name + ".json")
    hashes = json.loads((path.parent / "checksums.json").read_text())
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != hashes[path.name]:
        raise ValueError(f"Changed input {path}")
    return json.loads(raw)


def table(path, header, rows):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
    writer.writerow(header)
    count = 0
    for row in rows:
        if len(row) != len(header):
            raise ValueError(f"Wrong number of columns at {path} row {count+2}")
        if any(isinstance(v, str) and ("\t" in v or "\n" in v or "\r" in v or
                                      v.lstrip().startswith(("=", "+", "-", "@"))) for v in row):
            raise ValueError(f"Unsafe cell in {path} at {row[0]}")
        writer.writerow(row)
        count += 1
    data = stream.getvalue().encode()
    save_once(path, data)
    print(path, count, sha256(data).hexdigest())


def check_ranks(memberships, bills):
    order = defaultdict(dict)
    ranked = defaultdict(dict)
    for m in memberships:
        group = (m["panel"], m["stage"])
        key, rank = m["id"], m["rank"]
        if (group in ranked[key] or rank in order[group] or bills[key][group[1]] != m["date"]
                or (group[0] == "Completed" and bills[key]["congress"] == 119)):
            raise ValueError(f"Invalid membership {m}")
        order[group][rank] = (m["date"], key)
        ranked[key][group] = rank
    if set(order) != {(p, s) for p in PANELS for s in STAGES} or set(ranked) != set(bills):
        raise ValueError("Panel or ID coverage mismatch")
    for group, entries in order.items():
        if set(entries) != set(range(1, 1001)):
            raise ValueError(f"Incomplete ranks for {group}")
        rows = [entries[i] for i in range(1, 1001)]
        if any(d < e or (d == e and k >= j) for (d, k), (e, j) in zip(rows, rows[1:])):
            raise ValueError(f"Unordered ranks for {group}")
    return ranked


def write_stages(run, out):
    bills = load(run, "final/bills")
    ranks = check_ranks(load(run, "final/memberships"), bills)
    groups = [(p, s) for p in PANELS for s in STAGES]
    fields = ["id", "source", "chamber", "policy", "focus", "last_stage", "disposition", *STAGES,
              "failed_house", "failed_senate", "veto", "law"]
    header = fields + ["committees", "subcommittees", "flags"]
    header.extend(f"{p.lower()}_{s}_rank" for p, s in groups)
    header.append("url")

    def stages():
        for key, r in sorted(bills.items()):
            if r["id"] != key or (r["focus"] and r["focus"] not in r["subjects"]):
                raise ValueError(f"Bill or topic mismatch for {key}")
            yield ([r.get(k) for k in fields] +
                   [" | ".join(r.get(k) or []) for k in ("committees", "subcommittees", "flags")] +
                   [ranks[key].get(g) for g in groups] + [r["url"]])

    table(out / "stages.tsv", header, stages())
    table(run / "topic-index.tsv", ["id", "policy", "subject", "focus"],
          ((key, r["policy"], term, int(bool(term) and r["focus"] == term))
           for key, r in sorted(bills.items()) for term in r["subjects"] or [None]))


def write_cases(run, out):
    cases = load(run, "assoc/cases")
    domain = load(run, "assoc/summary")
    attention = {}
    for congress in ("117", "118"):
        subset = load(run, f"final/attention-{congress}")
        ids = {r["id"] for r in subset}
        if len(ids) != len(subset) or ids != {k for k in cases if k.endswith("-" + congress)}:
            raise ValueError(f"Incomplete attention join for {congress}")
        attention.update((r["id"], r) for r in subset)
    counts = defaultdict(Counter)
    for key, r in cases.items():
        for stage, outcome in r["outcomes"].items():
            status = "eligible" if outcome in (0, 1) else outcome
            counts[key.split("-")[1], stage][status] += 1
    expected = {(g["period"], g["stage"]): {k: v for k, v in g.items()
                                             if k not in ("period", "stage")}
                for g in domain["dispositions"]}
    if len(cases) != domain["candidates"] or counts != expected:
        raise ValueError("Opportunity dispositions disagree with the saved study")
    fields = ["introduction", "chamber", "sponsor", "party", "alignment", "other_alignment",
              "control", "chair", "session", "month", "quarter", "policy"]
    header = ["id"] + fields + ["referrals"] + [f"{s}_90" for s in STAGES[:6]]
    header.extend(["day30_status", "committee_30", "calendar_30", "bipartisan_30", "passage_window",
                   "congress"])

    def opportunities():
        for key, r in sorted(cases.items()):
            # The final January records are assigned to the ending Congress
            # by ID. Correct only the exported session display.
            next_year = 1789 + 2 * int(key.split("-")[1])
            if f"{next_year}-01-01" <= r["introduction"] <= f"{next_year}-01-03":
                if any(v in (0, 1) for v in r["outcomes"].values()):
                    raise ValueError(f"Session adjustment affects an eligible case: {key}")
                r = {**r, "session": "Year 2"}
            screen = attention.get(key, {})
            result = screen.get("result") or {}
            if (screen.get("status") == "at risk") != bool(result):
                raise ValueError(f"Attention eligibility mismatch {key}")
            values = [None if result.get(k) is None else int(result[k]) for k in FLAGS]
            yield ([key] + [r[k] for k in fields] + [" | ".join(r["referrals"])] +
                   [r["outcomes"][s] for s in STAGES[:6]] + [screen.get("status")] + values +
                   [key.split("-")[1]])

    table(out / "opportunities.tsv", header, opportunities())


def run(root=RUN, output=OUT):
    output.mkdir(exist_ok=True, parents=True)
    write_stages(root, output)
    write_cases(root, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=RUN)
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    run(args.root, args.output)
