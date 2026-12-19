"""Independent roster, individual archive and prior-rate replay without runner imports."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
import json
from math import isclose
from pathlib import Path
import re
from statistics import NormalDist
from zipfile import ZipFile


BASE = Path("data/stage-study")
SOURCES = Path("data/stage-votes")
CHOICES = ("Absent from chamber", "Yea", "Paired yea", "Announced yea", "Announced nay",
           "Paired nay", "Nay", "Present", "Present", "Not voting")


def load(path):
    return json.loads(path.read_bytes())


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def vote_meta(row, congress):
    code = "".join(row["bill_number"].lower().replace(".", "").split())
    if not re.fullmatch("(hr|s)[1-9][0-9]*", code):
        return "", False
    # On this snapshot every question containing 'pass' after filtering to
    # H.R./S. bills is direct passage, suspension or a presidential veto override.
    question = row["vote_question"].lower()
    direct = ("pass" in question and "president" not in question)
    return f"{code}-{congress}", direct


def verify_period(args):
    out, c, chamber, cohort = args
    prefix = chamber[0] + str(c)
    roster, presidential = {}, set()
    with (BASE / "member-sources/HSall_members.csv").open() as f:
        for r in csv.DictReader(f):
            if r["chamber"] == "President" and 106 <= int(r["congress"]) <= 119:
                presidential.add(r["icpsr"])
            elif int(r["congress"]) == c and r["chamber"] == chamber:
                party = {100: "D", 200: "R", 328: "I"}[int(float(r["party_code"]))]
                require(r["icpsr"] not in roster, "Repeated member alias")
                roster[r["icpsr"]] = (r["bioguide_id"], party)
    with (SOURCES / (prefix + "_rollcalls.csv")).open() as f:
        rolls = {row["rollnumber"]: row for row in csv.DictReader(f)}
    stats, audit = defaultdict(Counter), Counter()
    problems, outcomes = [], {}
    with ZipFile(out / "individual-votes.zip") as z, z.open(prefix + ".tsv") as saved, (
            SOURCES / (prefix + "_votes.csv")).open() as f:
        require(len(next(saved).split(b"\t")) == 14, "Archive header")
        raw = csv.reader(f)
        require(next(raw)[:5] == ["congress", "chamber", "rollnumber", "icpsr", "cast_code"], prefix)
        for number, records in groupby(raw, lambda r: r[2]):
            require(number not in outcomes, "Non-contiguous roll")
            metadata = rolls[number]
            bill, direct = vote_meta(metadata, c)
            selected = bill in cohort
            peers = Counter()
            accepted = []
            for row in records:
                audit["raw"] += 1
                member_id, dot, decimal = row[3].partition(".")
                require(member_id.isdigit() and (not dot or decimal == "0"), row[3])
                if dot:
                    audit["decimal_ids"] += 1
                cast = int(row[4])
                if not cast:
                    audit["not_member"] += 1
                    continue
                if row[1] == "President" or member_id in presidential:
                    audit["presidential"] += 1
                    continue
                require((int(row[0]), row[1]) == (c, chamber), "Mixed input period")
                if member_id not in roster:
                    audit["unmatched"] += 1
                    problems.append([prefix, number, member_id])
                    continue
                bio, party = roster[member_id]
                peers[party, cast] += 1
                accepted.append((bio, party, member_id, cast))
            require(len({r[0] for r in accepted}) == len(accepted), "Repeated member on one vote")
            outcomes[number] = (bill, direct, sum(peers[p, 1] for p in "DRI"),
                                sum(peers[p, 6] for p in "DRI"), metadata)
            for bio, party, member_id, cast in accepted:
                metric = stats[bio]
                metric["records"] += 1
                metric["sample"] += selected
                metric["cast"] += cast in (1, 6)
                metric["not_voting"] += cast == 9
                metric["passage"] += direct
                metric["yea"] += direct and cast == 1
                metric["nay"] += direct and cast == 6
                agreement = ""
                if direct and cast in (1, 6) and party in ("D", "R"):
                    same = peers[party, cast] - 1
                    other = peers[party, 7 - cast]
                    if same != other:
                        agreement = "1" if same > other else "0"
                        metric["compared"] += 1
                        metric["aligned"] += int(agreement)
                expected = (str(c), chamber, metadata["session"], metadata["clerk_rollnumber"],
                            number, metadata["date"], bill, "1" if selected else "0", "1" if direct else "0",
                            bio, member_id, party, CHOICES[cast], agreement)
                require(next(saved) == ("\t".join(expected) + "\n").encode(), (prefix, number, bio))
                audit["verified"] += 1
        require(not saved.read(1), "Extra archive row")
    require(set(rolls) == set(outcomes), "Missing rolls")
    return c, chamber, stats, audit, problems, outcomes


def compare_prior(out, periods):
    by_sponsor = defaultdict(Counter)
    for c in range(114, 118):
        for kind, origin in (("hr", "house"), ("s", "senate")):
            path = BASE / "projection3" / f"BILLSTATUS-{c}-{kind}.jsonl"
            with path.open() as f:
                for line in f:
                    r = json.loads(line)
                    if r["sponsor"] and "reserved number" not in r["flags"]:
                        dest = by_sponsor[r["sponsor"], c]
                        dest["bills"] += 1
                        dest["passed"] += r[origin] is not None
    for (bio, c, _), counts in periods.items():
        for k in ("aligned", "compared"):
            by_sponsor[bio, c][k] += counts[k]
    saved = load(out / "prior-cases.json")
    group_counts = defaultdict(list)
    for bill, row in load(BASE / "assoc/cases.json").items():
        y = row["outcomes"]["intro"]
        if not isinstance(y, int):
            continue
        c = int(bill.split("-")[1])
        counts = by_sponsor[row["sponsor"], c - 1]
        entry = saved.pop(bill)
        require(entry["event"] == y and entry["sponsor"] == row["sponsor"]
                and entry["prior"] == c-1, bill)
        require(all(counts[k] == entry["counts"].get(k, 0)
                    for k in ("bills", "passed", "aligned", "compared")), bill)
        xp = Fraction(counts["passed"], counts["bills"]) if counts["bills"] else None
        aligned = Fraction(counts["aligned"], counts["compared"]) if counts["compared"] >= 10 else None
        labels = {
            "Previous sponsor passage": ("No prior bills" if xp is None else "No prior passage" if xp == 0
                                         else "Below 10%, positive" if xp < Fraction(1, 10) else "10% or more"),
            "Previous party agreement": ("Under 10 comparisons" if aligned is None else "Below 90%"
                                         if aligned < Fraction(9, 10) else "90% to under 95%"
                                         if aligned < Fraction(19, 20) else "95% or more"),
        }
        require(entry["groups"] == labels, "Category mismatch " + bill)
        for measure, group in labels.items():
            for period in (str(c), "All"):
                group_counts[period, measure, group].append(y)
    require(not saved, "Extra prior cases")
    rows = load(out / "prior-rates.json")
    for row in rows:
        obs = group_counts.pop((row["period"], row["measure"], row["level"]))
        require(row["n"] == len(obs) and row["events"] == sum(obs)
                and isclose(row["rate"], sum(obs)/len(obs)), str(row))
        require(0 <= row["low"] < row["rate"] < row["high"] <= 1, "Interval order")
        # Solve the score equation at each reported endpoint.
        for p in (row["low"], row["high"]):
            require(isclose(len(obs) * (sum(obs)/len(obs) - p)**2,
                            NormalDist().inv_cdf(.975)**2 * p * (1-p)), "Interval")
    require(not group_counts, "Unreported strata")
    return len(rows)


def check_links(out, results, cohort):
    official = load(BASE / "official-votes.json")["votes"]
    pending = {(key, bill) for key in official for bill in official[key] if bill in cohort}
    selected, passage, seen, errors = Counter(), Counter(), set(), []
    for row in load(out / "rolls.json"):
        c, ch, no = row["congress"], row["chamber"], row["number"]
        bill, direct, yes, noes, meta = results.pop((c, ch, no))
        key = "-".join((str(c), ch, meta["session"], meta["clerk_rollnumber"]))
        require(key not in seen and key == row["key"], key)
        seen.add(key)
        require((bill, direct, yes, noes, meta["date"], bill in cohort)
                == (row["id"], row["direct"], row["yeas"], row["nays"],
                    row["date"], row["selected"]), key)
        if (int(meta["yea_count"]), int(meta["nay_count"])) != (yes, noes):
            errors.append([ch[0] + str(c), no, bill, "Roll totals differ", yes, noes,
                           meta["yea_count"], meta["nay_count"]])
        ref = official.get(key, {}).get(bill)
        if ref:
            pending.discard((key, bill))
            flag = "Same bill and date" if meta["date"] in ref["dates"] else "Date differs"
        elif key in official:
            flag = "Different bill"
        else:
            flag = "Pre-108" if c < 108 else "Voteview only"
        require(flag == row["match"] and row["url"] == (ref["url"] if ref else None), key)
        if bill in cohort:
            selected[flag] += 1
            if direct:
                passage[flag] += 1
    require(not results, "Missing roll outputs")
    saved = load(out / "exceptions.json")
    require(set(map(tuple, saved["unmatched"])) == pending, "Unmatched official links")
    require(sorted(errors) == sorted(saved["discrepancies"]), "Roll discrepancies")
    return dict(selected=selected, direct=passage, unresolved_official=len(pending),
                total_discrepancies=len(errors))


def review(out):
    summary = load(out / "summary.json")
    for name, expected in summary["checksums"].items():
        require(sha256((out / name).read_bytes()).hexdigest() == expected, name)
    for name, expected in summary["inputs"].items():
        require(sha256(Path(name).read_bytes()).hexdigest() == expected, name)
    for name, expected in load(BASE / "projection3/index.json")["files"].items():
        if 114 <= int(name.split("-")[1]) <= 117:
            require(sha256((BASE / "projection3" / name).read_bytes()).hexdigest() == expected, name)
    examples = load(Path("docs/operations/runs/2026-12-18-stage-examples.json"))
    cohort = set(load(BASE / "final/bills.json")) | {x["bill_id"] for x in examples}
    args = [(out, c, chamber, cohort) for c in range(106, 120) for chamber in ("House", "Senate")]
    periods, person, audit, missing, results = {}, defaultdict(Counter), Counter(), [], {}
    with ProcessPoolExecutor(4) as pool:
        for c, chamber, stats, counts, problems, outcomes in pool.map(verify_period, args):
            audit.update(counts)
            missing.extend(problems)
            for bio, group in stats.items():
                periods[bio, c, chamber] = group
                person[bio].update(group)
            for number, record in outcomes.items():
                results[c, chamber, number] = record
    def matches(counts, row):
        return all(counts[k] == row.get(k, 0) for k in ("records", "sample", "cast", "not_voting",
                                                        "passage", "yea", "nay", "compared", "aligned"))
    roll_count = len(results)
    links = check_links(out, results, cohort)
    saved = load(out / "member-periods.json")
    require(len(saved) == len(periods) == len({(r["bio"], r["congress"], r["chamber"]) for r in saved}),
            "Member-period coverage")
    for row in saved:
        key = row["bio"], row["congress"], row["chamber"]
        require(key in periods and matches(periods[key], row), key)
    totals = load(out / "member-totals.json")
    require(set(totals) == set(load(BASE / "members.json")), "Roster coverage")
    for bio, row in totals.items():
        require(matches(person[bio], row), bio)
    return dict(status="reconciled", counts=audit, member_periods=len(periods), roster=len(totals), links=links,
                rolls=roll_count, unmatched=missing, prior_groups=compare_prior(out, periods),
                prior_cases=len(load(out / "prior-cases.json")),
                summary_sha256=sha256((out / "summary.json").read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    print(json.dumps(review(args.out), indent=2, sort_keys=True))
