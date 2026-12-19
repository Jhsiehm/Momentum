"""Retrospective vote history. No ideology estimates, roll-call probabilities or fitted models."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

if __package__:
    from .stage_trends import digest, save
    from .stage_correlates import estimate
else:
    from stage_trends import digest, save
    from stage_correlates import estimate

BASE = Path("data/stage-study")
PLAN = Path("docs/research/STAGE_MEMBER_HISTORY_20261218.md")
VOTES = Path("data/stage-votes")
LABEL = {"1":"Yea", "2":"Paired yea", "3":"Announced yea", "4":"Announced nay",
         "5":"Paired nay", "6":"Nay", "7":"Present", "8":"Present", "9":"Not voting"}
DECISION = re.compile(r"on passage(?: of the bill)?|(?:on )?(?:motion to )?sus?pend (?:the )?rules and pass(?:,? (?:as )?amended)?", re.I)
PARTY = {"100":"D", "200":"R", "328":"I"}


def one_file(name):
    files = list(VOTES.rglob(name))
    if len(files) != 1:
        raise ValueError(("Expected one file", name, files))
    return files[0]


def bill_id(raw, congress):
    ident = re.sub(r"[\s.]", "", raw.lower())
    return f"{ident}-{congress}" if re.fullmatch(r"(?:hr|s)[1-9]\d*", ident) else ""


def party_match(choice, total):
    if choice not in ("1","6"):
        return None
    diff = total["1"] - total["6"] - (1 if choice == "1" else -1)
    return None if diff == 0 else int((diff>0) == (choice=="1"))


def experience(success, attempts):
    if not attempts:
        return "No prior bills"
    if not success:
        return "No prior passage"
    return "Below 10%, positive" if 10*success < attempts else "10% or more"


def voting(agreed, decisions):
    if decisions < 10:
        return "Under 10 comparisons"
    if 10*agreed < 9*decisions:
        return "Below 90%"
    return "90% to under 95%" if 100*agreed < 95*decisions else "95% or more"


def rollgroups(src):
    current, group = None, []
    with src.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            no = row["rollnumber"]
            if no != current:
                if group:
                    yield current, group
                current, group = no, []
            if row["cast_code"] != "0" and row["chamber"] in ("House","Senate"):
                group.append((row["icpsr"].removesuffix(".0"),row["cast_code"]))
        if group:
            yield current, group


def tabrow(out, *row):
    fields = [str(x or "") if x != 0 else "0" for x in row]
    if any("\t" in x or "\n" in x or x.lstrip().startswith(("=","+","-","@")) for x in fields):
        raise ValueError("Unsafe TSV row")
    out.write(("\t".join(fields)+"\n").encode())


def tabfile(archive, filename):
    entry = ZipInfo(filename)
    entry.compress_type = ZIP_DEFLATED
    return archive.open(entry, "w")


def history(out):
    out.mkdir(parents=True, exist_ok=False)
    examples = Path("docs/operations/runs/2026-12-18-stage-examples.json")
    files = [BASE / x for x in ("member-sources/HSall_members.csv", "members.json", "official-votes.json",
                                  "final/bills.json", "assoc/cases.json", "projection3/index.json")]
    files += [examples, PLAN, Path(__file__).resolve().relative_to(Path.cwd())]
    members = json.loads(files[1].read_text())
    links = json.loads(files[2].read_text())["votes"]
    scope = set(json.loads(files[3].read_text()))
    scope.update(x["bill_id"] for x in json.loads(examples.read_text()))
    roster, aliases = {}, {}
    for bio, r in members.items():
        for i in r["icpsr_ids"]:
            if aliases.setdefault(str(i),bio) != bio:
                raise ValueError("Ambiguous ICPSR ID")
    with files[0].open(encoding="utf-8-sig", newline="") as f:
        for m in csv.DictReader(f):
            if m["chamber"] not in ("House", "Senate") or not 106 <= int(m["congress"]) <= 119:
                continue
            k = (m["congress"],m["chamber"],m["icpsr"])
            if k in roster or aliases.get(k[2]) != m["bioguide_id"]:
                raise ValueError(("Member roster mismatch", k))
            roster[k] = m
    totals, by_member = Counter(), defaultdict(Counter)
    periods, matched, gaps, all_votes = defaultdict(Counter), set(), [], []
    vote_records = out / "individual-votes.zip"
    with ZipFile(vote_records, "x") as result:
        for c in range(106,120):
            for ch in ("House","Senate"):
                prefix = ch[0]+str(c)
                rolls, casts = (one_file(prefix+"_"+k+".csv") for k in ("rollcalls","votes"))
                files.extend([rolls, casts])
                with rolls.open(encoding="utf-8-sig", newline="") as f:
                    rows = list(csv.DictReader(f))
                meta = {r["rollnumber"]:r for r in rows}
                if len(meta) != len(rows):
                    raise ValueError("Roll key repeated")
                with tabfile(result, prefix+".tsv") as sheet:
                    tabrow(sheet, "congress","chamber","session","clerk_roll","voteview_roll","date","bill_id",
                           "in_stage_sample","direct_passage","bioguide","icpsr","party","cast","party_agreement")
                    seen = set()
                    for no, group in rollgroups(casts):
                        if no in seen or no not in meta:
                            raise ValueError(("Duplicate or unexpected roll",prefix,no))
                        seen.add(no)
                        r = meta[no]
                        if r["chamber"] != ch or int(r["congress"]) != c or r["date"] > "2026-12-18":
                            raise ValueError("Wrong chamber, Congress or observation date")
                        bill = bill_id(r["bill_number"], c)
                        direct = bool(bill and DECISION.fullmatch(r["vote_question"].strip()))
                        selected = bill in scope
                        key = f"{c}-{ch}-{r['session']}-{r['clerk_rollnumber']}"
                        ref = links.get(key, {}).get(bill)
                        if ref:
                            matched.add((key,bill))
                        flags = ("Same bill and date" if ref and r["date"] in ref["dates"] else
                                 "Date differs" if ref else "Different bill" if key in links else
                                 "Pre-108" if c < 108 else "Voteview only")
                        totals["rolls"] += 1
                        totals["passage_rolls"] += direct
                        totals["sample_rolls"] += selected
                        totals["sample_passage_rolls"] += selected and direct
                        votes, peer, outcomes = {}, defaultdict(Counter), Counter()
                        for i, choice in group:
                            if i in {"99909","99910","99911","99912","99913"}:
                                totals["presidential_rows_excluded"] += 1
                                continue
                            m = roster.get((str(c),ch,i))
                            bio = aliases.get(i)
                            if not m or not bio:
                                gaps.append([prefix, no, i, "Missing member row"])
                                continue
                            if choice not in LABEL or bio in votes:
                                raise ValueError(("Unexpected cast or duplicate voter", prefix, no, i, bio))
                            party_code = m["party_code"].removesuffix(".0")
                            party = PARTY.get(party_code, party_code)
                            votes[bio] = (i,party,choice)
                            peer[party][choice] += 1
                            outcomes[choice] += 1
                        if outcomes["1"] != int(r["yea_count"]) or outcomes["6"] != int(r["nay_count"]):
                            gaps.append([prefix, no, bill, "Roll totals differ", outcomes["1"],outcomes["6"],
                                         r["yea_count"],r["nay_count"]])
                        if selected:
                            totals["match_"+flags] += 1
                        all_votes.append(dict(id=bill, congress=c, chamber=ch, date=r["date"], key=key,
                            session=r["session"], clerk=r["clerk_rollnumber"], number=no, question=r["vote_question"],
                            result=r["vote_result"], selected=selected, direct=direct, match=flags,
                            yeas=outcomes["1"], nays=outcomes["6"], d_yeas=peer["D"]["1"], d_nays=peer["D"]["6"],
                            r_yeas=peer["R"]["1"], r_nays=peer["R"]["6"], url=ref.get("url") if ref else None))
                        for bio,(i,party,choice) in votes.items():
                            agreement = party_match(choice,peer[party]) if direct and party in ("D","R") else None
                            tabrow(sheet,c,ch,r["session"],r["clerk_rollnumber"],no,r["date"],bill,
                                   int(selected),int(direct),bio,i,party,LABEL[choice],agreement)
                            for dest in (by_member[bio], periods[(bio,c,ch)]):
                                dest["records"] += 1
                                dest["sample"] += selected
                                if choice in ("1","6"):
                                    dest["cast"] += 1
                                elif choice == "9":
                                    dest["not_voting"] += 1
                                if direct:
                                    dest["passage"] += 1
                                    dest["yea"] += choice=="1"
                                    dest["nay"] += choice=="6"
                                    if agreement is not None:
                                        dest["compared"] += 1
                                        dest["aligned"] += agreement
                            totals["positions"] += 1
                            totals["sample_positions"] += selected
                            totals["sample_passage_positions"] += selected and direct
                            totals["cast_"+choice] += 1
                if set(meta) != seen:
                    gaps.append([prefix,"Empty rolls",sorted(set(meta)-seen)])
                print(prefix, len(seen), totals["positions"], flush=True)
    missing = [(key,bill) for key,items in links.items() for bill in items
               if bill in scope and (key,bill) not in matched]
    totals["sample_bills"] = len(scope)
    totals["sample_with_rolls"] = len({r["id"] for r in all_votes if r["selected"]})
    totals["sample_with_direct"] = len({r["id"] for r in all_votes if r["selected"] and r["direct"]})
    totals["member_ids"] = len(by_member)
    totals["member_terms"] = len(periods)
    totals["official_only_sample_links"] = len(missing)
    save(out / "rolls.json",all_votes)
    save(out / "member-periods.json",[dict(bio=b, congress=c, chamber=h, **s) for (b,c,h),s in sorted(periods.items())])
    save(out / "member-totals.json", {b:dict(by_member.get(b,{})) for b in members})
    save(out / "exceptions.json",dict(unmatched=missing, discrepancies=gaps))
    compare_prior(files, periods, out)
    save(out / "summary.json",dict(totals=totals, inputs={str(p):digest(p) for p in files},
                                  checksums={p.name:digest(p) for p in sorted(out.iterdir())}))
    print(totals, len(gaps), flush=True)


def compare_prior(files, periods, out):
    previous = defaultdict(Counter)
    index = json.loads((BASE / "projection3/index.json").read_text())
    for name, sig in index["files"].items():
        if not 114 <= int(name.split("-")[1]) <= 117:
            continue
        path = BASE / "projection3" / name
        if digest(path) != sig:
            raise ValueError("Changed passage history")
        with path.open() as f:
            for line in f:
                r = json.loads(line)
                if r["sponsor"] and "reserved number" not in r["flags"]:
                    prior = previous[(r["sponsor"], r["congress"])]
                    prior["bills"] += 1
                    prior["passed"] += bool(r[r["chamber"].lower()])
    for (bio,c,_), stats in periods.items():
        if 114 <= c <= 117:
            previous[(bio,c)].update({k:stats[k] for k in ("aligned","compared")})
    groups = defaultdict(Counter)
    raw = json.loads((BASE / "assoc/cases.json").read_text())
    case_rows = {}
    for key,x in raw.items():
        y = x["outcomes"]["intro"]
        if y not in (0,1):
            continue
        c = int(key.split("-")[1])
        p = previous[(x["sponsor"],c-1)]
        strata = {"Previous sponsor passage":experience(p["passed"],p["bills"]),
                  "Previous party agreement":voting(p["aligned"],p["compared"])}
        case_rows[key] = dict(sponsor=x["sponsor"], prior=c-1, counts=dict(p), groups=strata, event=y)
        for k,v in strata.items():
            for period in (str(c),"All"):
                g = groups[(period,k,v)]
                g["n"] += 1
                g["hits"] += y
    save(out / "prior-cases.json",case_rows)
    save(out / "prior-rates.json",[dict(period=c,measure=k,level=v,**estimate(g["hits"],g["n"]))
                                    for (c,k,v),g in sorted(groups.items())])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    history(p.parse_args().output)
