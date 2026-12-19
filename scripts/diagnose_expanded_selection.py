"""Post-score selection audit for 119. No model, ranking, new forecasts or screen changes."""
from collections import Counter, defaultdict
from pathlib import Path
import csv

from scripts import expanded_source as source
from scripts.expanded_extract import DOCS, ROOT, check
from scripts.stage_backtest_docker import digest


def stratum(row, seen):
    if row["role"] != "test":
        return row["role"]
    if row["previously_scored"] == "1":
        return "repeat"
    return "related_first_time" if row["family"] in seen else "strict_first_time"


def audit(dest):
    ledger = DOCS/"inputs/source-families.tsv"
    registration = source.read(DOCS/"registration.json")
    check(digest(ledger) == registration["inputs"][str(ROOT/"source/families.tsv")], "Family drift")
    expected = source.read(DOCS/"inputs/extracted-manifest.json")["outputs"]
    path = ROOT/"extracted/119.jsonl"
    check(digest(path) == expected[str(path)], "Changed normalized evidence")
    graph = {r["id"]: r for r in source.table(ledger)}
    seen = {r["family"] for r in graph.values() if r["previously_scored"] == "1"}
    ids = {k for k in graph if k.endswith("-119")}
    check(len(ids) == 17628, "Wrong universe")
    def held(tag):
        file = DOCS/"cases"/(tag+".tsv")
        check(digest(file) == source.read(DOCS/"score-hashes.json")[file.name], "Changed case file")
        return {r["id"]: int(r["observed"]) for r in source.table(file) if r["congress"] == "119"}
    scored = {tag: held(tag) for tag in source.TARGETS}
    counts = defaultdict(Counter)
    for entry in source.members(119):
        r = entry["row"]
        bid = r["id"]
        ids.remove(bid)
        group = stratum(graph[bid], seen)
        for tag in source.TARGETS:
            c = counts[tag,group]
            c["inventory"] += 1
            why, _, _, y = source.risk(r, tag)
            if why != "eligible":
                continue
            c["eligible"] += 1
            c["events"] += y
            if bid in scored[tag]:
                check(graph[bid]["role"] == "test" and scored[tag].pop(bid) == y, "Label mismatch")
                c["scored"] += 1
                c["scored_events"] += y
            elif graph[bid]["role"] == "test":
                check(not entry["bill"], "Unexpected exclusion")
    check(not ids and not any(scored.values()), "Missing case")
    with dest.open("x") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        fields = ["inventory", "eligible", "events", "scored", "scored_events"]
        w.writerow(["stage", "selection", *fields])
        for key, values in sorted(counts.items()):
            w.writerow([*key, *[values[k] for k in fields]])
    print(len(counts), "strata", digest(dest))


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    audit(cli.parse_args().output)
