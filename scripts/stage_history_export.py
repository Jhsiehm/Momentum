"""Prepare public derived results and local, filterable vote and sponsorship files."""
import argparse
import csv
import io
import json
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import shutil

if __package__:
    from .stage_voting_history import tabfile, BASE, digest, save
else:
    from stage_voting_history import tabfile, BASE, digest, save

RUNS = Path("docs/operations/runs")
PUBLIC = RUNS / "2026-12-18-stage-cases"
OUT = Path("data/outputs/momentum-20261218")


def load(p):
    return json.loads(p.read_text())


def save_bytes(p, raw):
    if p.exists():
        if p.read_bytes() != raw:
            raise ValueError(f"Changed bytes at {p}")
    else:
        with p.open("xb") as dest:
            dest.write(raw)


def tsv(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, list(rows[0]), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        if any(isinstance(x, str) and x.lstrip().startswith(("=", "+", "-", "@")) for x in row.values()):
            raise ValueError(("Unsafe value", row))
        writer.writerow(row)
    return buf.getvalue().encode()


def export(work):
    OUT.mkdir(parents=True, exist_ok=True)
    result = load(work / "summary.json")
    for name, sig in result["checksums"].items():
        if digest(work / name) != sig:
            raise ValueError(name)
    selected = {x["bill_id"] for x in load(RUNS / "2026-12-18-stage-examples.json")}
    rolls = load(work / "rolls.json")
    lookup = {(r["congress"], r["chamber"], r["number"]): r for r in rolls}
    if len(lookup) != len(rolls):
        raise ValueError("Duplicate roll keys")
    cases = []
    casts = work / "individual-votes.zip"
    with ZipFile(casts) as z:
        for prefix in ("H119","S119"):
            with z.open(prefix+".tsv") as f:
                for r in csv.DictReader(io.TextIOWrapper(f), delimiter="\t"):
                    if r["bill_id"] in selected:
                        vote = lookup[119, r["chamber"], r["voteview_roll"]]
                        if r["bill_id"] != vote["id"] or r["date"] != vote["date"]:
                            raise ValueError("Example roll mismatch")
                        cases.append([r[k] for k in ("bill_id","chamber","date","clerk_roll","voteview_roll",
                                      "bioguide","party","cast","party_agreement")])
    save(work / "example-casts.json", cases)
    prior = load(work / "prior-cases.json")
    flat = []
    for key, x in prior.items():
        p = Counter(x["counts"])
        flat.append(dict(id=key,sponsor=x["sponsor"],previous_congress=x["prior"],introduced=p["bills"],
                         passed=p["passed"],peer_votes=p["compared"],agreed=p["aligned"],
                         prior_passage=x["groups"]["Previous sponsor passage"],
                         agreement=x["groups"]["Previous party agreement"],intro_90=x["event"]))
    if len(flat) != 53182 or sum(r["intro_90"] for r in flat) != 1436:
        raise ValueError("Unexpected member denominator")
    save_bytes(PUBLIC / "prior-history.tsv", tsv(flat))
    for folder, files in (("assoc",("rates","strata","analogs")), ("final", ("groups",))):
        for name in files:
            p = BASE / folder / (name+".json")
            if digest(p) != load(p.parent / "checksums.json")[p.name]:
                raise ValueError(p)
            if name in ("strata", "analogs"):
                save_bytes(PUBLIC / p.name, p.read_bytes())
            else:
                save_bytes(PUBLIC / (name+".tsv"), tsv(load(p)))
    save_bytes(PUBLIC / "prior-rates.tsv", tsv(load(work / "prior-rates.json")))
    findings = load(BASE / "final/findings.json")
    law = BASE / "PLAW-119publ120.htm"
    if digest(law) != "3e159c684aed940cecf56a82c462416aff8dbc6ccec5c53826f7b7e218135833":
        raise ValueError("Changed law evidence")
    f = findings["full"]["119"]
    if f["enacted"] != 142 or "hr766-119" in load(BASE / "final/bills.json"):
        raise ValueError("Recheck source correction")
    f["enacted"] -= 1
    f["disposition"]["Law"] -= 1
    f["disposition"]["Open"] += 1
    findings["review_correction"] = dict(id="hr766-119", actual_vehicle="s766-119",
        note="Removed duplicate law assertion from 119 inventory only. Original summary kept locally.",
        law_sha256=digest(law), original=digest(BASE / "final/findings.json"))
    save(PUBLIC / "findings-reviewed.json", findings)
    save(PUBLIC / "vote-exceptions.json",load(work / "exceptions.json"))
    save(PUBLIC / "vote-summary.json",result)
    linked = [dict(r, direct=int(r["direct"]), selected=int(r["selected"])) for r in rolls]
    history = OUT / "Vote-and-bill-indexes.zip"
    if not history.exists():
        with ZipFile(history, "x") as z:
            with tabfile(z, "rolls.tsv") as f:
                f.write(tsv(linked))
            for p in (BASE / "topic-index.tsv", BASE / "sponsors/roles.tsv", PUBLIC / "prior-history.tsv",
                      PUBLIC / "stages.tsv", PUBLIC / "opportunities.tsv", BASE / "members.json",
                      BASE / "member-panel.json", work / "exceptions.json", BASE / "official-votes.json"):
                with tabfile(z, p.name) as dest, p.open("rb") as src:
                    shutil.copyfileobj(src,dest)
    with ZipFile(history) as z:
        if z.testzip() or z.read("rolls.tsv") != tsv(linked):
            raise ValueError("Index integrity")
        for p in (BASE / "topic-index.tsv", BASE / "sponsors/roles.tsv", PUBLIC / "prior-history.tsv",
                  PUBLIC / "stages.tsv", PUBLIC / "opportunities.tsv", BASE / "members.json",
                  BASE / "member-panel.json", work / "exceptions.json", BASE / "official-votes.json"):
            if z.read(p.name) != p.read_bytes():
                raise ValueError("Changed index "+p.name)
    dest = OUT / "Individual-votes.zip"
    if not dest.exists():
        with casts.open("rb") as src, dest.open("xb") as f:
            shutil.copyfileobj(src, f)
    if digest(dest) != digest(casts):
        raise ValueError("Vote archive integrity")
    with ZipFile(dest) as z:
        if z.testzip() or len(z.namelist()) != 28:
            raise ValueError("Incomplete archive")
    print(len(cases), "example member records", len({x[0] for x in cases}), "examples with recorded votes")
    print({p.name:digest(p) for p in (history,dest)})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    export(p.parse_args().run)
