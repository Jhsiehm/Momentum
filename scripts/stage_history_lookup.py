"""Filter public member and bill history from the two local study archives."""
import argparse
import csv
import io
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile


def rows(archive, name):
    with archive.open(name) as stream, io.TextIOWrapper(stream, encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f,delimiter="\t")


def lookup(root, member=None, bill=None, congress=None):
    """Emit distinct role episodes and recorded choices. Results end with the Voteview snapshot."""
    if not member and not bill:
        raise ValueError("Provide a Bioguide ID or canonical bill ID")
    if bill:
        m = re.fullmatch(r"(?:hr|s)[1-9]\d*-(\d{3})",bill)
        if not m or congress and int(m[1]) != congress:
            raise ValueError("Bill and Congress must agree, e.g. hr7008-119")
        congress = int(m[1])
    if congress and not 106 <= congress <= 119:
        raise ValueError("Congress must be between 106 and 119")
    with ZipFile(root / "Vote-and-bill-indexes.zip") as idx, ZipFile(root / "Individual-votes.zip") as votes:
        people = json.loads(idx.read("members.json"))
        if member and member not in people:
            raise ValueError("No service record for that member")
        for r in rows(idx,"roles.tsv"):
            if (bill and r["id"] != bill) or (member and r["bioguide"] != member):
                continue
            c = int(r["id"].split("-")[1])
            if congress and congress != c:
                continue
            yield [c,r["date"],r["id"],r["bioguide"],r["name"],r["party"],r["role"],
                   "House" if r["id"].startswith("hr") else "Senate","","","","",r["withdrawn"],r["bill_url"]]
        index = {(r["congress"],r["chamber"],r["number"]):r for r in rows(idx,"rolls.tsv")
                 if not bill or r["id"] == bill}
        for name in sorted(votes.namelist()):
            if congress and name[1:4] != str(congress):
                continue
            for r in rows(votes,name):
                if (bill and r["bill_id"] != bill) or (member and r["bioguide"] != member):
                    continue
                q = index[r["congress"],r["chamber"],r["voteview_roll"]]
                if q["id"] != r["bill_id"] or q["date"] != r["date"]:
                    raise ValueError("Changed roll identity")
                yield [r["congress"],r["date"],q["id"],r["bioguide"],people[r["bioguide"]]["name"],
                       r["party"],"Direct passage" if q["direct"] == "1" else "Other question",
                       r["chamber"],q["session"],q["clerk"],q["question"],r["cast"],"",q["url"]]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("data/outputs/momentum-20261218"))
    parser.add_argument("--member", type=str.upper, help="Bioguide identifier, e.g. S001213")
    parser.add_argument("--bill", type=str.lower, help="Bill ID, e.g. hr7008-119")
    parser.add_argument("--congress", type=int)
    args = parser.parse_args()
    out = csv.writer(sys.stdout,delimiter="\t",lineterminator="\n")
    out.writerow("congress date bill_id bioguide name party role chamber session clerk_roll question choice withdrawal url".split())
    out.writerows(lookup(args.root, args.member, args.bill, args.congress))
