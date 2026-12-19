"""Independent source-screen comparison for the resolving-differences cohort."""
import argparse
from collections import Counter
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
from xml.etree import ElementTree
from zipfile import ZipFile

if __package__:
    from .stage_bulk import ROOT, save_once
else:
    from stage_bulk import ROOT, save_once


HOUSE_PROCEDURE = {"H81000", "H82000", "H82141"}
FAST_FILTER = re.compile(rb"Resolving|>(?:19500|20500|21000|23000)<")


def screen(bill_id, actions):
    """Retain failures of the broad action-type rule for case review."""
    triggers = [a for a in actions if a["type"] == "ResolvingDifferences" or (
        a["source"] == "9" and (a["code"] in {"19500", "20500", "21000", "23000"}
                                or a["text"].startswith("Resolving differences")))]
    if not triggers:
        return None
    house, senate = [min((a["date"] for a in actions if a["source"] == "9"
                          and a["code"] == c), default=None) for c in ("8000", "17000")]
    both = max(house, senate) if house and senate else None
    after = [a for a in triggers if both and a["date"] >= both]
    clean = [a["date"] for a in after if a["code"] not in HOUSE_PROCEDURE]
    stage = min(clean, default=None)
    first = min((a["date"] for a in after), default=None)
    result = ("no dual passage" if not both else "before second only" if not first
              else "procedure only" if not stage else "date changed" if stage != first
              else "retained")
    record = dict(id=bill_id, house=house, senate=senate, before=first, after=stage,
                  result=result)
    if result != "retained":
        record["triggers"] = sorted(triggers, key=lambda a: (a["date"], a["code"]))
    return record


def official(root):
    for item in json.loads((root / "manifest.json").read_text())["archives"]:
        path = root / item["name"]
        if sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f"Wrong archive: {path}")
        with ZipFile(path) as archive:
            for member in archive.namelist():
                raw = archive.read(member)
                if not FAST_FILTER.search(raw):
                    continue
                if b"<!DOCTYPE" in raw or b"<!ENTITY" in raw:
                    raise ValueError("Unexpected XML declaration")
                congress, bill = re.fullmatch(r"BILLSTATUS-(\d+)((?:hr|s)\d+)\.xml", member).groups()
                actions = [dict(code=a.findtext("actionCode", ""),
                                source=a.findtext("sourceSystem/code", ""),
                                date=a.findtext("actionDate"), text=a.findtext("text", ""),
                                type=a.findtext("type", ""))
                           for a in ElementTree.fromstring(raw).findall("bill/actions/item")]
                record = screen(f"{bill}-{congress}", actions)
                if record:
                    yield record


def run(root):
    records = list(official(root))
    counts = Counter(r["result"] for r in records)
    audit = json.loads((root / "early-audit.json").read_text())
    stream = (root / "early.jsonl").read_bytes()
    if sha256(stream).hexdigest() != audit["sha256"]:
        raise ValueError("Wrong supplement")
    early = [screen(r["id"], r["actions"]) for r in map(json.loads, stream.splitlines())]
    mismatches = set(audit["diagnostics"]["reported_action_count_mismatch"])
    early_ids = {r["id"] for r in early}
    comparisons = []
    for completed in (False, True):
        pool = [r for r in records + early if r["after"]
                and not (completed and r["id"].endswith("-119"))]
        pool.sort(key=lambda r: (-date.fromisoformat(r["after"]).toordinal(), r["id"]))
        chosen = [r["id"] for r in pool[:1000]]
        comparisons.append(dict(completed=completed, per_source=Counter(
            "BICAM" if key in early_ids else "GovInfo" for key in chosen),
            selected=chosen, count_mismatch=sorted(mismatches.intersection(chosen))))
    review = dict(official_counts=counts, early_counts=Counter(r["result"] for r in early),
                  cases=[r for r in records + early if r["result"] != "retained"],
                  early_exclusions=audit["excluded"], comparisons=comparisons)
    data = (json.dumps(review, indent=2, sort_keys=True) + "\n").encode()
    save_once(root / "source-review.json", data)
    print(counts, review["early_counts"], sha256(data).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    run(parser.parse_args().root)
