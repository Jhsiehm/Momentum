"""Reaggregate locked leave-one-group-out predictions. No fitting or outcome selection."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from math import fsum

if __package__:
    from .stage_policy_atlas import ROOT, check, digest, groups, read, save
else:
    from stage_policy_atlas import ROOT, check, digest, groups, read, save


def index(atlas, results):
    manifest = json.loads((ROOT / "score-hashes.json").read_bytes())
    bills = {r["id"]: r for r in read(atlas / "bills.tsv") if r["status"] == "included"}
    expected = {(r["stage"], r["dimension"], r["parent"], r["category"]): (int(r["n"]), int(r["events"]))
                for r in read(atlas / "windows.tsv") if r["dimension"] != "all"}
    summary = json.loads((ROOT / "summary.json").read_bytes())
    check(digest(ROOT / "summary.json") == manifest["summary.json"], "Summary mismatch")
    for s in summary["stages"]:
        stage = s["id"]
        columns = [a["group"] for a in s["ablation"]]
        path = ROOT / (stage + ".tsv")
        check(digest(path) == manifest[path.name] and len(set(columns)) == 9, "Unexpected study")
        members = defaultdict(lambda: {117: [], 118: []})
        for r in read(path):
            b = bills[r["id"]]
            check(r["family"] == b["family"] and r["congress"] == b["congress"], "Wrong metadata")
            y = int(r["observed"])
            full = (float(r["model"])-y)**2
            delta = [(float(r["without_"+k])-y)**2-full for k in columns]
            entry = (r["family"], y, delta)
            for key in groups(b):
                if key[0] != "all":
                    members[key][int(b["congress"])].append(entry)
        for (dim, parent, cat), periods in sorted(members.items()):
            info = dict(stage=stage, dimension=dim, parent=parent, category=cat)
            n = events = 0
            supported = True
            for c, data in periods.items():
                size = len(data)
                hits = sum(x[1] for x in data)
                families = len({x[0] for x in data})
                info.update({f"n_{c}": size, f"events_{c}": hits, f"families_{c}": families})
                n += size
                events += hits
                if size < 100 or families < 50 or hits < 10 or size-hits < 10:
                    supported = False
            check((n, events) == expected.pop((stage, dim, parent, cat)), "Unmatched window")
            if supported:
                for i, group in enumerate(columns):
                    a, b = [fsum(x[2][i] for x in data)/len(data) for data in periods.values()]
                    direction = "helped both" if min(a, b) > 0 else "hurt both" if max(a, b) < 0 else "mixed or tied"
                    results.append(dict(**info, group=group, delta_117=a, delta_118=b,
                                        delta_equal=(a+b)/2, direction=direction))
            yield dict(**info, supported=int(supported))
    check(not expected, "Missing category")


def run(atlas, out):
    comparisons = []
    save(out / "group-support.tsv", index(atlas, comparisons))
    pairs = {(r["stage"], r["category"]) for r in comparisons if r["dimension"] == "policy"}
    selected = {(r["stage"], r["policy"]) for r in read(atlas / "policy-sensitivity.tsv")
                if r["scope"] == "policy" and r["low"]}
    check(pairs == selected, "Policy eligibility differs")
    save(out / "group-omissions.tsv", comparisons)
    pairs_by_dim = Counter((r["dimension"], r["stage"]) for r in comparisons if r["group"] == "chair")
    print(len(comparisons)//9, "supported groups", len(comparisons), "contrasts", dict(pairs_by_dim))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("atlas", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.atlas, args.out)
