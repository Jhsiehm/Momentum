"""Fetch or audit Voteview H/S roll calls and member votes for Congresses 106–119."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree

if __package__:
    from .stage_bulk import save_once
else:
    from stage_bulk import save_once


ROOT = Path("data/stage-votes")
MEMBERS = Path("data/stage-study/member-sources/HSall_members.csv")
BASE = "https://voteview.com/static/data/out"
VOTE_COLUMNS = ["congress", "chamber", "rollnumber", "icpsr", "cast_code", "prob"]
CAST_CODES = frozenset("0123456789")
SENATE = "https://www.senate.gov/legislative/LIS"
PEOPLE = Path("data/stage-study/members.json")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def source(root, chamber, congress, kind, offline):
    name = f"{chamber[0]}{congress}_{kind}.csv"
    url = f"{BASE}/{kind}/{name}"
    path, headers = root / name, root / (name + ".headers")
    if not path.exists():
        if offline:
            raise FileNotFoundError(path)
        part = root / (name + ".part")
        if part.exists() or headers.exists():
            raise FileExistsError(f"Incomplete capture for {name}. Use a fresh directory.")
        subprocess.run([
            "curl", "--fail", "--silent", "--show-error", "--retry", "2",
            "--max-time", "150", "--max-filesize", "50000000", "--dump-header",
            str(headers), "--output", str(part), url,
        ], check=True)
        part.rename(path)
    lines = headers.read_text().strip().split("\n\n")[-1].splitlines()
    meta = {line.partition(": ")[0].lower(): line.partition(": ")[2] for line in lines[1:]}
    if lines[0].split()[1] != "200" or int(meta["content-length"]) != path.stat().st_size:
        raise ValueError(f"Bad status or length for {name}")
    receipt = dict(name=name, url=url, sha256=digest(path), response_date=meta["date"],
                   last_modified=meta["last-modified"], bytes=path.stat().st_size)
    return path, receipt


def lookup(members):
    by_term = defaultdict(dict)
    with members.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if not 106 <= int(r["congress"]) <= 119:
                continue
            term = by_term[r["congress"], r["chamber"]]
            if (not r["bioguide_id"] and r["chamber"] != "President") or r["icpsr"] in term:
                raise ValueError(f"Invalid roster key for {r['icpsr']}")
            term[r["icpsr"]] = r["bioguide_id"]
    return by_term


def audit_pair(root, congress, chamber, members, presidents, offline):
    roll_path, roll_source = source(root, chamber, congress, "rollcalls", offline)
    vote_path, vote_source = source(root, chamber, congress, "votes", offline)
    rolls, clerk_keys, dates = {}, set(), []
    with roll_path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            n = row["rollnumber"]
            clerk = (row["session"], row["clerk_rollnumber"])
            if (None in row or row["congress"] != congress or row["chamber"] != chamber
                    or n in rolls or not all(clerk) or clerk in clerk_keys):
                raise ValueError(f"Invalid or duplicate roll {n} / {clerk} in {roll_path}")
            dates.append(date.fromisoformat(row["date"]))
            rolls[n] = row
            clerk_keys.add(clerk)
    if not rolls:
        raise ValueError(f"No rolls in {roll_path}")
    casts, distinct, unmatched = defaultdict(Counter), defaultdict(set), Counter()
    people, excluded, duplicates, decimal_ids = set(), Counter(), [], 0
    with vote_path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        if next(reader) != VOTE_COLUMNS:
            raise ValueError(f"Unexpected header for {vote_path}")
        for c, ch, n, person, code, _ in reader:
            if person.endswith(".0"):
                person = person[:-2]
                decimal_ids += 1
            if (c != congress or ch != chamber or n not in rolls
                    or not person or code not in CAST_CODES):
                raise ValueError(f"Bad vote identity {(c, ch, n, person, code)}")
            if person in presidents:
                excluded[person] += 1
                continue
            if person not in members:
                unmatched[person] += 1
                continue
            if person in distinct[n]:
                duplicates.append([n, person, code])
            distinct[n].add(person)
            casts[n][code] += 1
            people.add(person)
    if set(rolls) != set(casts):
        raise ValueError(f"Missing vote rows for roll(s) in {roll_path}")
    totals, issues = Counter(), []
    for n, row in rolls.items():
        counts = casts[n]
        totals.update(counts)
        actual = [counts["1"], counts["6"]]
        reported = [int(row["yea_count"]), int(row["nay_count"])]
        if actual != reported:
            issues.append(dict(roll=n, clerk=row["clerk_rollnumber"], session=row["session"],
                               date=row["date"], bill=row["bill_number"], reported=reported,
                               actual=actual, question=row["vote_question"]))
    return dict(congress=int(congress), chamber=chamber, rollcalls=roll_source, votes=vote_source,
                n_rolls=len(rolls), n_rows=sum(totals.values()), n_icpsr=len(people),
                decimal_ids=decimal_ids, presidents=excluded, duplicate_member_keys=duplicates,
                missing_from_roster=unmatched, missing_from_votes=sorted(set(members) - people),
                first=min(dates).isoformat(), last=max(dates).isoformat(), casts=totals,
                official_totals_differ=issues)


def compare_delegations(root, members, pairs):
    """Compare two counting bases without deleting genuine member records."""
    delegations = defaultdict(set)
    with members.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["chamber"] == "House" and r["state_abbrev"] in {"DC", "PR", "AS", "GU", "VI", "MP"}:
                delegations[int(r["congress"])].add(r["icpsr"])
    results = []
    for pair in pairs:
        if not pair["official_totals_differ"]:
            continue
        counts = defaultdict(Counter)
        congress = pair["congress"]
        if pair["chamber"] == "House":
            with (root / pair["votes"]["name"]).open(encoding="utf-8-sig", newline="") as f:
                reader = csv.reader(f)
                next(reader)
                for _, _, roll, person, code, _ in reader:
                    if person.removesuffix(".0") in delegations[congress]:
                        counts[roll][code] += 1
        for row in pair["official_totals_differ"]:
            extras = [counts[row["roll"]][code] for code in ("1", "6")]
            residual = [a-b-c for a, b, c in zip(row["actual"], row["reported"], extras)]
            results.append(dict(**row, chamber=pair["chamber"], congress=congress,
                                delegation_yea_nay=extras, residual=residual))
    data = (json.dumps(results, indent=2, sort_keys=True) + "\n").encode()
    save_once(root / "count-comparison.json", data)
    print("Residual differences", sum(any(r["residual"]) for r in results), sha256(data).hexdigest())


def dec18(root, people=PEOPLE, offline=True):
    """Keep the official December 18 cross-check outside the Voteview snapshot."""
    folder = root / "supplement"
    folder.mkdir(exist_ok=True, parents=True)
    sources = {}

    def fetch(url):
        path = folder / url.split("/")[-1]
        headers = path.with_suffix(path.suffix + ".headers")
        if not path.exists():
            if offline or headers.exists():
                raise FileNotFoundError(path)
            subprocess.run(["curl", "--fail", "--silent", "--show-error", "--max-time", "30",
                            "--max-filesize", "5000000", "--dump-header", str(headers),
                            "--output", str(path), url], check=True)
        status = int(headers.read_text().splitlines()[0].split()[1])
        sources[path.name] = dict(status=status, url=url, sha256=digest(path))
        if status == 301 and "roll-call-vote-not-available.htm" in headers.read_text():
            return None
        if status != 200:
            raise ValueError(f"HTTP {status} for {url}")
        raw = path.read_bytes()
        if path.suffix == ".asp":
            return raw
        if b"<!DOCTYPE" in raw or b"<!ENTITY" in raw:
            raise ValueError(f"Unexpected declaration in {url}")
        return ElementTree.fromstring(raw)

    house = fetch("https://clerk.house.gov/evslegacy/2026/index.asp")
    if b"18-Dec" in house or b"rollnumber=380" not in house:
        raise ValueError("House index differs from study snapshot. Recheck the December 18 scope.")
    menu = fetch(f"{SENATE}/roll_call_lists/vote_menu_119_2.xml")
    votes = {int(v.findtext("vote_number")): v for v in menu.findall("votes/vote")
             if v.findtext("vote_date") == "18-Dec"}
    if set(votes) != set(range(317, 329)):
        raise ValueError("Senate listing changed. Use the frozen December 18 snapshot.")
    persons = json.loads(people.read_text())
    lis = {}
    for bio, r in persons.items():
        if r.get("lis"):
            if r["lis"] in lis:
                raise ValueError(f"Ambiguous Senate ID {r['lis']}")
            lis[r["lis"]] = bio
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
    writer.writerow(["date", "chamber", "session", "roll", "bioguide", "lis_id", "member",
                     "party", "state", "vote", "question", "title", "bill_id", "url"])
    results, missing = {}, []
    cast_count = Counter()
    for number, summary in sorted(votes.items()):
        url = f"{SENATE}/roll_call_votes/vote1192/vote_119_2_{number:05d}.xml"
        vote = fetch(url)
        if vote is None:
            missing.append(number)
            continue
        if (vote.findtext("congress") != "119" or vote.findtext("session") != "2"
                or int(vote.findtext("vote_number")) != number
                or not vote.findtext("vote_date").startswith("December 18, 2026,")):
            raise ValueError(f"Unexpected roll identity {number}")
        question = " ".join(vote.findtext("vote_question_text", "").split())
        title = " ".join(vote.findtext("vote_title", "").split())
        bill = re.sub(r"[.\s]", "", vote.findtext("document/document_name", "")).lower()
        bill_id = bill + "-119" if re.fullmatch(r"(?:hr|s)[1-9]\d*", bill) else ""
        seen, counts = set(), Counter()
        for row in vote.findall("members/member"):
            senator = row.findtext("lis_member_id")
            bio = lis[senator]
            choice = row.findtext("vote_cast")
            state = row.findtext("state")
            if (bio in seen or not any(t["chamber"] == "Senate" and t["state"] == state and
                                      t["start"] <= "2026-12-18" < t["end"]
                                      for t in persons[bio]["terms"])):
                raise ValueError(f"Duplicated or inactive senator {bio} for {number}")
            seen.add(bio)
            counts[choice] += 1
            writer.writerow(["2026-12-18", "Senate", 2, number, bio, senator, persons[bio]["name"],
                             row.findtext("party"), state, choice, question, title, bill_id, url])
        if len(seen) != 100 or set(counts) - {"Yea", "Nay", "Present", "Not Voting"}:
            raise ValueError(f"Unexpected membership or cast codes for {number}")
        for code, field in [("Yea", "yeas"), ("Nay", "nays"), ("Present", "present"),
                            ("Not Voting", "absent")]:
            if counts[code] != int(vote.findtext("count/" + field) or 0):
                raise ValueError(f"Count mismatch for {number}")
            if field in ("yeas", "nays") and counts[code] != int(summary.findtext("vote_tally/" + field)):
                raise ValueError(f"Menu mismatch for {number}")
        results[number] = dict(choices=counts, bill_id=bill_id, question=question)
        cast_count.update(counts)
    save_once(folder / "dec18.tsv", stream.getvalue().encode())
    summary = dict(sources=sources, people_sha256=digest(people), results=results, unavailable=missing,
                   counts=cast_count, tsv_sha256=digest(folder / "dec18.tsv"))
    saved = (json.dumps(summary, indent=2, sort_keys=True) + "\n").encode()
    save_once(folder / "dec18.json", saved)
    print("Supplement", cast_count, "unavailable", missing, sha256(saved).hexdigest())


def run(root, members, offline=True):
    root.mkdir(exist_ok=True, parents=True)
    mapping = lookup(members)
    pairs = []
    for c in range(106, 120):
        for chamber in ("House", "Senate"):
            r = audit_pair(root, str(c), chamber, mapping[str(c), chamber],
                           mapping[str(c), "President"], offline)
            pairs.append(r)
            print(c, chamber, r["n_rolls"], r["n_rows"], len(r["official_totals_differ"]),
                  len(r["missing_from_roster"]), len(r["duplicate_member_keys"]), flush=True)
    totals = Counter()
    for r in pairs:
        totals.update(r["casts"])
    report = dict(roster_sha256=digest(members), files=pairs, casts=totals,
                  rolls=sum(r["n_rolls"] for r in pairs), rows=sum(totals.values()),
                  reported_count_disagreements=sum(len(r["official_totals_differ"]) for r in pairs))
    raw = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
    save_once(root / "manifest.json", raw)
    print(report["rolls"], report["rows"], totals, sha256(raw).hexdigest())
    compare_delegations(root, members, pairs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--members", type=Path, default=MEMBERS)
    parser.add_argument("--people", type=Path, default=PEOPLE)
    parser.add_argument("--dec18", action="store_true", help="Separate official XML supplement only")
    parser.add_argument("--download", action="store_true", help="Fetch missing roll and vote files")
    args = parser.parse_args()
    if args.dec18:
        dec18(args.root, args.people, not args.download)
    else:
        run(args.root, args.members, not args.download)
