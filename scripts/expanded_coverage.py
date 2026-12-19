"""Inventory committee reach and observed gaps. No outcomes or predictions."""
from collections import defaultdict, Counter
import csv
from hashlib import sha256
import re
import subprocess

from scripts.expanded_extract import ROOT, DOCS, TERMS, save, check
from scripts.expanded_source import PRIOR, table
from engine.expanded_agenda import VERSION

SNAPSHOT = "97261713f5dcd1b846050130cea77eded642268b"
FIELDS = ("introduced", "work_bills", "hearings", "markups", "meetings", "named_bills", "old_named_bills")


def roster():
    """Read top-level THOMAS parents from exactly the two pinned YAML layouts, not child IDs."""
    result, pins = {}, {}
    for suffix in ("historical", "current"):
        name = "committees-"+suffix+".yaml"
        raw = subprocess.check_output(["git", "--git-dir=data/stage-study/chair-history.git", "show", SNAPSHOT+":"+name])
        pins[name] = sha256(raw).hexdigest()
        for item in re.split("(?m)^- type: ", raw.decode())[1:]:
            if suffix == "historical" and not re.search(r"(?m)^  - (11[0-9]|10[89])$", item):
                continue
            code = re.search(r"(?m)^  thomas_id: ([A-Z]{4})$", item)[1].lower()+"00"
            chamber = {"h": "House", "s": "Senate", "j": "Joint"}[code[0]]
            full = re.search(r"(?m)^  name: (.+(?:\n    [^\n]+)*)", item)[1]
            label = re.sub(r"^(?:House|Senate) (?:Committee on )?", "", " ".join(full.split()))
            result[code] = dict(panel=code, chamber=chamber, name=label, roster=suffix)
    return result, pins


def congress(day):
    return (int(day[:4])-1787-int(day[5:] < "01-03"))//2


def build(out):
    parents, pins = roster()
    counts, missing = defaultdict(set), Counter()
    inventory = {r["id"]: r for r in table(ROOT/"actions/inventory.tsv")}

    def add(c, panel, field, value):
        if panel == "unknown":
            missing[field] += 1
            return
        parent = panel[:4].lower()+"00"
        check(parent in parents and c in TERMS, "Unmapped "+parent+" "+str(c))
        counts[c, parent, field].add(value)
        counts["all", parent, field].add(value)

    for bid, r in inventory.items():
        for p in r["panels"].split("|"):
            add(int(bid.split("-")[1]), p, "introduced", bid)
    for r in table(ROOT/"actions/events.tsv"):
        if r["kind"] == "referral":
            continue
        c = int(r["id"].split("-")[1])
        add(c, r["panel"], "work_bills", r["id"])
        if r["kind"] in ("hearing", "markup"):
            add(c, r["panel"], r["kind"]+"s", r["id"])
    for chamber in ("house", "senate"):
        for base, field in ((PRIOR, "old_named_bills"), (ROOT, "named_bills")):
            lookup = defaultdict(set)
            for r in table(base/chamber/"panels.tsv"):
                lookup[r["event"], r["meeting"]].add(r["panel"])
                if base == ROOT:
                    add(congress(r["meeting"]), r["panel"], "meetings", r["meeting"])
            for r in table(base/chamber/"notices.tsv"):
                bid = r["id"]
                if (bid not in inventory or not inventory[bid]["intro"] or
                        not inventory[bid]["intro"] <= r["available"] < r["meeting"] or
                        congress(r["meeting"]) != int(bid.split("-")[1])):
                    missing[field+"_invalid_life"] += 1
                    continue
                panels = lookup[r["event"], r["meeting"]]
                check(bool(panels), "Unlinked event "+r["event"])
                for p in panels:
                    add(congress(r["meeting"]), p, field, bid)
    aggregate = []
    with (out/"committee-coverage.tsv").open("x") as f:
        w = csv.DictWriter(f, ["congress", "chamber", "panel", "name", "roster", *FIELDS],
                           delimiter="\t", lineterminator="\n")
        w.writeheader()
        for c in ["all", *TERMS]:
            for k, parent in sorted(parents.items()):
                new, old = [counts[c, k, g] for g in ("named_bills", "old_named_bills")]
                check(old <= new, "Lost prior names "+k)
                row = dict(parent, **{g: len(counts[c, k, g]) for g in FIELDS})
                w.writerow(dict(row, congress=c))
                if c == "all":
                    aggregate.append(row)
    report = dict(version=VERSION, panels=aggregate, snapshot=SNAPSHOT, pins=pins, unattributed=missing)
    save(out/"committee-coverage.json", report)
    for name in ("House", "Senate", "Joint", "all"):
        subset = [r for r in aggregate if name in ("all", r["chamber"])]
        print(name, len(subset), {g: sum(bool(r[g]) for r in subset) for g in FIELDS})


if __name__ == "__main__":
    build(DOCS)
