"""Post hoc diagnostic of adverse actions. A coded failure need not be terminal."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree

if __package__:
    from .stage_policy_atlas import ROOT, PROJECT, PERIODS, check, digest, groups, read, save
else:
    from stage_policy_atlas import ROOT, PROJECT, PERIODS, check, digest, groups, read, save


def marked(bills):
    hashes = {}
    for role in ("train", "test"):
        hashes.update(json.loads((ROOT / (role+"-source.json")).read_bytes())["inputs"])
    seen = set()
    for period in PERIODS:
        for kind in ("hr", "s"):
            name = f"BILLSTATUS-{period}-{kind}"
            projection = PROJECT / (name+".jsonl")
            archive = Path("data/stage-bulk") / (name+".zip")
            check(all(digest(p) == hashes[str(p)] for p in [projection, archive]), "Input binding")
            with ZipFile(archive) as z, projection.open() as stream:
                for line in stream:
                    r = json.loads(line)
                    bid = r["id"]
                    check(bid not in seen and bid in bills, "ID mismatch")
                    seen.add(bid)
                    names = ("failed_house", "failed_senate", "veto")
                    if not any(r[k] for k in names):
                        continue
                    b = bills[bid]
                    check(b["status"] == "included" and b["law"] == (r["law"] or ""), "Status mismatch")
                    raw = z.read(f"BILLSTATUS-{period}{bid.split('-')[0]}.xml")
                    actions = ElementTree.fromstring(raw).findall("bill/actions/item")
                    codes = defaultdict(set)
                    for a in actions:
                        if a.findtext("sourceSystem/code") != "9":
                            continue
                        key = {"9000": "failed_house", "18000": "failed_senate",
                               "31000": "veto"}.get(a.findtext("actionCode"))
                        if (a.findtext("text") or "").lower().startswith(("vetoed by", "pocket vetoed")):
                            key = "veto"
                        if key and a.findtext("actionDate"):
                            codes[key].add(a.findtext("actionDate"))
                    check(all(min(codes[k], default=None) == r[k] for k in names), "Marker discrepancy " + bid)
                    indicator = ("became_law" if r["law"] else "veto_without_law" if r["veto"] else
                                 "failed_without_passage" if any(r["failed_"+k] and not r[k] for k in ("house", "senate"))
                                 else "passed_after_failure_no_law")
                    if indicator == "passed_after_failure_no_law":
                        check(any(r["failed_"+k] and r[k] >= r["failed_"+k] for k in ("house", "senate")),
                              "Unable to confirm passage sequence")
                    yield dict(id=bid, policy=b["policy"], bill_type=b["bill_type"],
                               **{k: r[k] or "" for k in (*names, "house", "senate", "law")},
                               record=indicator, actions=r["url"])
    check(seen == bills.keys(), "Incomplete source coverage")


def aggregate(bills, exceptions, rates):
    by_group = defaultdict(Counter)
    seen = set()
    for row in read(exceptions):
        bid = row["id"]
        check(bid in bills and bid not in seen and row["policy"] == bills[bid]["policy"], "Bad marker join")
        seen.add(bid)
        for group in groups(bills[bid]):
            by_group[group][row["record"]] += 1
    for r in read(rates):
        key = tuple(r[k] for k in ("dimension", "parent", "category"))
        c = by_group.pop(key, Counter())
        missing = int(r["n"])-int(r["law_events"])
        unmarked = missing - sum(c.values()) + c["became_law"]
        check(unmarked >= 0, "Bad adverse total")
        yield dict(dimension=key[0], parent=key[1], category=key[2], n=r["n"], no_law=missing,
                   failed_without_passage=c["failed_without_passage"], veto_without_law=c["veto_without_law"],
                   passed_after_failure_no_law=c["passed_after_failure_no_law"], no_law_no_marker=unmarked,
                   marked_but_became_law=c["became_law"])
    check(not by_group, "Unmapped adverse category")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("atlas", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--public", action="store_true")
    args = parser.parse_args()
    records = {b["id"]: b for b in read(args.atlas / "bills.tsv")}
    markers = (args.atlas if args.public else args.out) / "adverse.tsv"
    if not args.public:
        save(markers, marked(records))
    save(args.out/"adverse-groups.tsv", aggregate(records, markers, args.atlas/"rates.tsv"))
    print(Counter(r["record"] for r in read(markers)))
