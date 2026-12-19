"""Bill and member ledgers for the selected stage panels and current examples.

One row per source role episode. Never turn a cosponsor count into a vote or
a committee assignment. Earlier BICAM links have no cosponsorship timestamps.
"""
import argparse
from collections import defaultdict, Counter
import csv
from datetime import date
from hashlib import sha256
import io
import json
from pathlib import Path
from xml.etree.ElementTree import fromstring
from zipfile import ZipFile

from scripts import stage_bulk_early
from scripts.stage_bulk import save_once

ROOT = Path("data/stage-study")
EXAMPLES = Path("docs/operations/runs/2026-12-18-stage-examples.json")
HASHES = {
    "bills.json": "9627b65105b6c7844439e212e70008fa87b56650a9328d61004cd78f94d0e29f",
    EXAMPLES.name: "727a841936adcef75c0425e577cbacdf8fca16a5bc69b00c0e5da6b7cf1590f9",
    "bills_sponsors.csv": "c8d0443e940d728e1e063003d2ca98424530101eae6529f7b5576a4313dfd298",
    "bills_cosponsors.csv": "365c8340a1a1eceae8ddf0d41f86d5718fbad728f3fca9b9949160edd619fb41",
}
COLUMNS = ("id", "bioguide", "name", "role", "date", "party", "original", "withdrawn",
           "source", "date_basis", "party_basis", "bill_url", "member_url")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def link(bio):
    return f"https://bioguide.congress.gov/search/bio/{bio}"


def read(path):
    require(digest(path) == HASHES[path.name], path)
    return json.loads(path.read_bytes())


def get_early(root, online):
    """Replay the same ZIP identity checks used for the original supplement."""
    pinned = stage_bulk_early.SOURCES
    try:
        stage_bulk_early.SOURCES = ((*pinned[0][:-1], ("bills_sponsors.csv", "bills_cosponsors.csv")),)
        stage_bulk_early.acquire(root, offline=not online)
    finally:
        stage_bulk_early.SOURCES = pinned


def early_party(member, chamber, congress, intro):
    # For undated cosponsors require one unambiguous party during this Congress.
    # Membership dates do not supply joining dates.
    start = f"{1787 + 2 * congress}-01-03"
    stop = f"{1789 + 2 * congress}-01-03"
    parties = set()
    for term in member["terms"]:
        if term["chamber"] != chamber:
            continue
        for part in term["party_affiliations"] or [term]:
            if ((intro and part["start"] <= intro < part["end"]) or
                    (not intro and part["start"] < stop and part["end"] > start)):
                parties.add(part["party"])
    if len(parties) != 1:
        return None
    label = parties.pop()
    return {"Democrat": "D", "Republican": "R", "Independent": "I"}.get(label, label)


def memberships(base, out, selected, roster):
    for role in ("Sponsor", "Cosponsor"):
        path = out / "bicam" / f"bills_{role.lower()}s.csv"
        require(digest(path) == HASHES[path.name], path)
        with path.open(newline="") as f:
            reader = csv.reader(f)
            require(next(reader) == ["bill_id", "bioguide_id"], "Unexpected role columns")
            for uid, bio in reader:
                if uid not in selected or selected[uid]["congress"] >= 108:
                    continue
                bill = selected[uid]
                when = bill["intro"] if role == "Sponsor" else None
                party = early_party(roster[bio], bill["chamber"], bill["congress"], when)
                yield uid, bio, role, when, party, None, None, "BICAM"
    for c in range(108, 120):
        for k in ("hr", "s"):
            with ZipFile(base / f"BILLSTATUS-{c}-{k}.zip") as z:
                for uid, row in selected.items():
                    if row["congress"] != c or not uid.startswith(k):
                        continue
                    raw = z.read(f"BILLSTATUS-{c}{uid.split('-')[0]}.xml")
                    require(sha256(raw).hexdigest() == row["sha256"], uid)
                    b = fromstring(raw).find("bill")
                    require(b.findtext("introducedDate") == row["intro"], uid)
                    for role in ("Sponsor", "Cosponsor"):
                        for member in b.findall(role.lower() + "s/item"):
                            bio = member.findtext("bioguideId") or member.findtext("identifiers/bioguideId")
                            party = member.findtext("party")
                            when, original, left = row["intro"], None, None
                            if role == "Cosponsor":
                                when = member.findtext("sponsorshipDate")
                                left = member.findtext("sponsorshipWithdrawnDate")
                                original = {"True": True, "False": False}[member.findtext("isOriginalCosponsor")]
                                require(when and row["intro"] <= when <= "2026-12-18", uid)
                                if left:
                                    require(when <= left <= "2026-12-18", uid)
                                    date.fromisoformat(left)
                            yield uid, bio, role, when, party, original, left, "GovInfo"


def summarize(rows, key):
    sponsored, cosponsored, original, withdrawn, active, undated = (set() for _ in range(6))
    dates = []
    for r in rows:
        which = r[key]
        if r["date"]:
            dates.append(r["date"])
        if r["role"] == "Sponsor":
            sponsored.add(which)
        else:
            cosponsored.add(which)
            if not r["date"]:
                undated.add(which)
            if r["original"]:
                original.add(which)
            if r["withdrawn"]:
                withdrawn.add(which)
            elif r["source"] == "GovInfo":
                active.add(which)
    return dict(sponsored=len(sponsored), cosponsored=len(cosponsored), original=len(original),
                withdrawn=len(withdrawn), active=len(active), undated_cosponsored=len(undated),
                bills=len(sponsored | cosponsored), first_date=min(dates, default=None),
                last_date=max(dates, default=None))


def run(root, archives, out, online):
    out.mkdir(exist_ok=True, parents=True)
    get_early(out / "bicam", online)
    roster = json.loads((root / "members.json").read_bytes())
    selected = read(root / "final/bills.json")
    panels = set(selected)
    for x in read(EXAMPLES):
        selected.setdefault(x["bill_id"], dict(congress=119, intro=x["introduced"], title=x["title"],
                            chamber="House" if x["bill_id"].startswith("hr") else "Senate",
                            sha256=x["xml_sha256"], url=x["actions_url"]))
    require(len(panels) == 7278 and len(selected) == 7284, "Selection changed")
    by_bill, by_member = defaultdict(list), defaultdict(list)
    counts = Counter()
    for uid, bio, role, when, party, orig, left, source in memberships(archives, out, selected, roster):
        require(bio in roster, (uid, bio))
        if when:
            date.fromisoformat(when)
        url = selected[uid]["url"].removesuffix("/all-actions")
        basis = ("Bill introduction" if role == "Sponsor" else
                 "Reported join" if when else "Unavailable")
        party_basis = ("Bill record" if source == "GovInfo" else "Unknown" if not party else
                       "Roster at introduction" if role == "Sponsor" else "Single roster party in Congress")
        record = dict(id=uid, bioguide=bio, name=roster[bio]["name"], role=role, date=when,
                      party=party, original=orig, withdrawn=left, source=source, date_basis=basis,
                      party_basis=party_basis, bill_url=url, member_url=link(bio))
        by_bill[uid].append(record)
        by_member[bio].append(record)
        counts[f"{source} {role}"] += 1
        if not party:
            counts[f"{source} {role} unknown party"] += 1
        if left:
            counts["withdrawal episodes"] += 1
        if orig:
            counts["original episodes"] += 1

    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    bill_rows, member_rows, repeat = [], [], {}
    for uid in sorted(selected):
        row, roles = selected[uid], by_bill[uid]
        sponsor, = [r for r in roles if r["role"] == "Sponsor"]
        cosponsors = [r for r in roles if r["role"] == "Cosponsor"]
        dates = [r["date"] for r in cosponsors if r["date"]]
        counts["no cosponsor records"] += int(not cosponsors)
        detail = summarize(roles, "bioguide")
        for bio, total in Counter(r["bioguide"] for r in cosponsors).items():
            if total > 1:
                repeat[uid + "/" + bio] = [(r["date"], r["withdrawn"])
                                           for r in cosponsors if r["bioguide"] == bio]
        attrs = {k: detail[k] if row["congress"] >= 108 else None
                 for k in ("original", "withdrawn", "active")}
        bill_rows.append(dict(id=uid, congress=row["congress"], title=row["title"],
                              introduced=row["intro"], chamber=row["chamber"], sponsor=sponsor["name"],
                              sponsor_id=sponsor["bioguide"], party=sponsor["party"],
                              cosponsors=detail["cosponsored"], **attrs, first_join=min(dates, default=None),
                              last_join=max(dates, default=None), url=sponsor["bill_url"],
                              source=sponsor["source"], panel=uid in panels))
        writer.writerow(sponsor)
        writer.writerows(sorted(cosponsors, key=lambda x: (x["date"] or "", x["bioguide"])))
    for bio in sorted(roster):
        roles = by_member[bio]
        member_rows.append(dict(bioguide=bio, name=roster[bio]["name"],
                                **summarize(roles, "id"), url=link(bio),
                                possible_party=", ".join(sorted({r["party"] for r in roles if r["party"]}))))
    require(sum(r["cosponsors"] for r in bill_rows) == sum(r["cosponsored"] for r in member_rows),
            "Member and bill counts disagree")
    audit = dict(bills=len(bill_rows), counts=dict(counts), members=len(member_rows),
                 members_with_roles=sum(bool(links) for links in by_member.values()),
                 distinct_cosponsor_pairs=sum(r["cosponsors"] for r in bill_rows),
                 rejoining=repeat, examples_only=sorted(selected.keys() - panels), inputs=HASHES,
                 roster=digest(root / "members.json"), bicam=digest(out / "bicam/manifest.json"))
    # Independently reported totals are checks only. Preserve divergent links.
    expected = {r["id"]: r["cosponsors"] for r in bill_rows if r["source"] == "BICAM"}
    discrepancies = {}
    for cols in stage_bulk_early.records(archives / "bicam", "bills"):
        if cols[0] not in expected:
            continue
        observed = expected.pop(cols[0])
        reported = int(float(cols[18])) if cols[18] else None
        if observed != reported:
            discrepancies[cols[0]] = dict(reported=reported, linked=observed)
    require(not expected, "Missing earlier bill metadata")
    check = dict(compared=223, discrepancies=discrepancies,
                 source=digest(archives / "bicam/bills.csv"))
    save_once(out / "count-review.json", (json.dumps(check, sort_keys=True, indent=2) + "\n").encode())
    save_once(out / "roles.tsv", stream.getvalue().encode())
    for name, data in (("bills", bill_rows), ("members", member_rows), ("audit", audit)):
        save_once(out / f"{name}.json", (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--archives", type=Path, default=Path("data/stage-bulk"))
    parser.add_argument("--out", type=Path, default=ROOT / "sponsors")
    parser.add_argument("--acquire", action="store_true", help="Download missing pinned BICAM ranges")
    args = parser.parse_args()
    run(args.root, args.archives, args.out, args.acquire)
