"""Build a separate forward cohort, preserving the original v1 split byte-for-byte on disk."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import shutil

from engine.stage_backtest import STAGES, encode, freeze, lines, require, write


def components(records):
    """Extend v1's title/link union to a fifth Congress, including non-inventory links."""
    parent, inventory = {}, set()

    def find(k):
        parent.setdefault(k, k)
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    for row in records:
        bid = row["id"]
        require(bid not in inventory and re.fullmatch(r"(hr|s)[1-9]\d*-11[5-9]", bid), "Invalid ID")
        inventory.add(bid)
        keys = ["key:"+row[k] for k in ("family", "short_family") if row.get(k)]
        for link in keys+row["related"]:
            a, b = sorted((find(bid), find(link)))
            parent[b] = a
    return {k: find(k) for k in inventory}


def table(path):
    with path.open() as f:
        yield from csv.DictReader(f, delimiter="\t")


def prepare(out):
    out.mkdir(exist_ok=False)
    hist, src = Path("v1"), Path("source119")
    roots = [hist/"source"/role for role in ("train", "test")] + [src]
    families = components(r for root in roots for r in lines(root/"families.jsonl"))
    old = {f for k, f in families.items() if not k.endswith("-119")}
    fresh = {k: f for k, f in families.items() if k.endswith("-119")}
    require(len(families) == 74254 and len(fresh) == 17628, "Unexpected inventory")
    prior = {r["id"] for r in table(Path("stages.tsv"))}
    prior.update(r["bill_id"] for r in json.loads(Path("examples.json").read_bytes()))
    prior = {k for k in prior if k.endswith("-119")}
    require(len(prior) == 2828 and prior <= fresh.keys(), "Previous lists changed")
    flagged = {fresh[k] for k in prior}
    (out/"prior119.txt").write_text("".join(k+"\n" for k in sorted(prior)))
    shutil.copyfile("fine.tsv", out/"fine.tsv")
    terms = {r["id"]: json.loads(r["terms"]) for r in table(out/"fine.tsv")}
    atlas = {r["id"]: (r["policy"], r["bill_type"]) for r in table(Path("bills.tsv"))}
    require(terms.keys() == families.keys() and atlas.keys() == families.keys()-fresh.keys(), "Metadata gaps")
    counts, members = defaultdict(Counter), defaultdict(set)
    rows = defaultdict(dict)
    for r in lines(src/"dispositions.jsonl"):
        k, tag, status = r["id"], r["stage"], r["status"]
        require(tag in STAGES and tag not in rows[k], "Invalid disposition")
        if status == "eligible":
            status = "family overlap" if fresh[k] in old else "test"
        rows[k][tag] = status
        counts[tag][status] += 1
    require(rows.keys() == fresh.keys(), "Missing bills")
    with (out/"inventory.tsv").open("x") as dest:
        w = csv.writer(dest, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "family", "prior_family", "listed_family", *STAGES])
        for k, family in sorted(fresh.items()):
            w.writerow([k, family, int(family in old), int(family in flagged), *[rows[k][s] for s in STAGES]])
    previous = hist/"partition"
    shutil.copyfile(previous/"truth.jsonl", out/"truth.jsonl")
    for role in ("train", "test"):
        with (out/(role+".jsonl")).open("x") as dest:
            for r in lines(previous/(role+".jsonl")):
                k = r["id"]
                policy, kind = atlas[k]
                require(policy == (r["policy"] or "Unknown"), "Policy mismatch")
                r.update(policy=policy, bill_type=kind, fine=terms[k])
                if role == "test":
                    r["unlisted"] = False
                dest.write(encode(r)+"\n")
                members[role].add(k)
                counts[r["stage"]]["v1_"+role] += 1
    seen = set()
    with (out/"test.jsonl").open("a") as test, (out/"truth.jsonl").open("a") as truth:
        for r in lines(src/"rows.jsonl"):
            k, tag = r["id"], r["stage"]
            status = rows[k][tag]
            require((k, tag) not in seen and status in ("test", "family overlap"), "Invalid eligible record")
            seen.add((k, tag))
            if status != "test":
                continue
            item = {key: r[key] for key in ("stage", "id", "congress", "checkpoint", "horizon",
                                           "policy", "bill_type", "x")}
            item.update(family=fresh[k], fine=terms[k], unlisted=fresh[k] not in flagged)
            test.write(encode(item)+"\n")
            truth.write(encode(dict(id=k, stage=tag, y=r["y"]))+"\n")
            members["fresh"].add(k)
            if item["unlisted"]:
                counts[tag]["unlisted"] += 1
                members["unlisted"].add(k)
    require(len(seen) == sum(c["test"]+c["family overlap"] for c in counts.values()), "Missing cases")
    groups = {role: {families[k] for k in ids} for role, ids in members.items()}
    require(not groups["fresh"] & old, "Earlier family reached test")
    write(out/"counts.json", dict(stages=counts, bills={k: len(v) for k, v in members.items()},
          historical_bridges=sorted(groups["train"] & groups["test"]),
          prior_list_ids=len(prior), overlapping_inventory=sum(f in old for f in fresh.values()),
          fresh_inventory=len(fresh), fresh_inventory_families=len(set(fresh.values())-old)))
    freeze(out)


if __name__ == "__main__":
    prepare(Path("output/partition"))
