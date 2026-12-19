"""Draw the fixed label-review sample without reading outcomes or classifier code.

Run from the repository root. The only inputs are the unscored classification
table and the original public BILLSTATUS metadata. Print JSON lines to stdout.
"""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
from xml.etree import ElementTree
from zipfile import ZipFile


PLAN = Path("docs/operations/runs/2026-12-18-policy-atlas/label-review.md")
PLAN_HASH = "b954e0e62dc818e397e5391e0473ac417e4717ead5bf64a6c52a2c81f1f63f45"
INPUT = Path("data/backtest-20261218/taxonomy/classification.tsv")
FIELDS = ("id", "policy", "bill_type", "industry", "sector", "topics", "referrals", "basis")
OTHER = "Other / unclear mechanism"
UNKNOWN = "Unknown"
CHECKS = {
    "missing mechanism": lambda r: r["bill_type"] == UNKNOWN,
    "missing domain": lambda r: r["industry"] == UNKNOWN,
    "other mechanism": lambda r: r["bill_type"] == OTHER,
    "general sector": lambda r: r["sector"].casefold().endswith(" general"),
    "mixed sector": lambda r: r["sector"].casefold().endswith(" mixed"),
}


def rank(ident):
    return sha256(("atlas-review-v1\n" + ident).encode()).hexdigest(), ident


def dimensions(row):
    return {
        (field, row[field], weight)
        for field, weight, skip in (
            ("bill_type", 4, row["bill_type"] in (UNKNOWN, OTHER)),
            ("industry", 2, row["industry"] == UNKNOWN),
            ("sector", 1, row["sector"] == UNKNOWN or CHECKS["general sector"](row)
             or CHECKS["mixed sector"](row)))
        if not skip}


def draw(table):
    if len(table) < 55:
        raise ValueError("Insufficient inventory")
    ranked = sorted(table, key=rank)
    chosen = dict.fromkeys(ranked[:30], "general sample")
    for name, test in CHECKS.items():
        first = next((i for i in ranked if i not in chosen and test(table[i])), None)
        if first:
            chosen[first] = name
    tags = {ident: dimensions(r) for ident, r in table.items()}
    covered = set().union(*(tags[i] for i in chosen))
    while len(chosen) < 55:
        # max keeps the first occurrence, so ties retain hash order.
        ident = max((i for i in ranked if i not in chosen),
                    key=lambda i: sum(k[2] for k in tags[i] - covered))
        covered.update(tags[ident])
        chosen[ident] = "coverage"
    return chosen, covered, set().union(*tags.values())


def xml_metadata(raw):
    root = ElementTree.fromstring(raw).find("bill")
    titles = [node.findtext("title") for node in root.iterfind("titles/item")
              if node.findtext("titleType", "").strip().casefold() == "official title as introduced"]
    topics = sorted({n.text for n in root.iterfind(".//legislativeSubjects/item/name") if n.text})
    return dict(introduced=titles, area=root.findtext("policyArea/name") or UNKNOWN,
                subjects=" | ".join(topics) or UNKNOWN, xml_hash=sha256(raw).hexdigest())


def main():
    plan = PLAN.read_bytes().split(b"\n## Results\n")[0]
    if sha256(plan).hexdigest() != PLAN_HASH:
        raise ValueError("Sampling plan changed")
    table = {}
    with INPUT.open(encoding="utf-8", newline="") as f:
        rows = csv.DictReader(f, delimiter="\t", strict=True)
        if tuple(rows.fieldnames) != FIELDS:
            raise ValueError("Review is restricted to the eight unscored fields")
        for row in rows:
            ident = row["id"]
            if (not re.fullmatch(r"(hr|s)[1-9]\d*-11[5-8]", ident) or ident in table
                    or None in row or not all(row.values())):
                raise ValueError(f"Invalid classification row {ident}")
            table[ident] = row
    chosen, covered, all_tags = draw(table)
    records = {}
    for c in range(115, 119):
        for typ in ("hr", "s"):
            with ZipFile(f"data/stage-bulk/BILLSTATUS-{c}-{typ}.zip") as z:
                for ident, reason in chosen.items():
                    number, congress = ident.split("-")
                    if not (number.startswith(typ) and congress == str(c)):
                        continue
                    info = xml_metadata(z.read(f"BILLSTATUS-{c}{number}.xml"))
                    row = table[ident]
                    records[ident] = dict(id=ident, sample=reason, **info,
                                          type=row["bill_type"], industry=row["industry"],
                                          sector=row["sector"], policy_matches=info["area"] == row["policy"],
                                          topics_match=info["subjects"] == row["topics"])
    print(json.dumps(dict(inventory=len(table), sample=len(chosen), plan=PLAN_HASH,
                          tsv=sha256(INPUT.read_bytes()).hexdigest(),
                          selected=Counter(k[0] for k in covered), available=Counter(k[0] for k in all_tags),
                          strata=Counter(chosen.values())), sort_keys=True))
    for ident in chosen:
        print(json.dumps(records[ident], ensure_ascii=False))


if __name__ == "__main__":
    main()
