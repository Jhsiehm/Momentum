"""Reconstruct a service-first roster and crosswalk to Voteview, Congresses 106–119.

Use pinned congress-legislators files from a bare Git clone and a frozen
Voteview CSV. No vote, sponsorship, trait or ideology filtering or imputation.
"""
import argparse
from collections import defaultdict, Counter
import csv
from datetime import date
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import subprocess
from urllib.request import urlopen


ROOT = Path("data/stage-study")
PIN = "869220c8d07fd1edbe61c100219e636d08aa97a8"
HASHES = {
    "legislators-current.yaml": "8663fa3c8d80e72ea75ab9d1deb281c0cbdacb2e1ed97586bd6bf45daf5a7aee",
    "legislators-historical.yaml": "b6ef36e1dae80227010a6844c53493fa4f66422c22a183fec9eadc2082ffb0f8",
    "HSall_members.csv": "5feec3d07233bc0bee8f93795bbdddfbc7f9d7875a110d0fd009741953883dd1",
}
VOTEVIEW = "https://voteview.com/static/data/out/members/HSall_members.csv"
FIRST = "1999-01-03"
CUTOFF = "2026-12-18"
TERRITORIES = {"DC", "PR", "AS", "GU", "MP", "VI"}


def require(value, message):
    if not value:
        raise ValueError(message)


def verify(data, key):
    require(sha256(data).hexdigest() == HASHES[key], "Source changed: " + key)
    return data


def write_once(path, raw):
    if path.exists():
        require(path.read_bytes() == raw, "Use a new destination for changed output: " + str(path))
    else:
        with path.open("xb") as dest:
            dest.write(raw)
    return sha256(raw).hexdigest()


def export(path, data):
    raw = (json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()
    return write_once(path, raw)


def people(repo, source):
    raw = subprocess.check_output(["git", "--git-dir", str(repo), "show", PIN + ":" + source])
    verify(raw, source)
    # System Ruby/Psych supplies a safe YAML reader without an application dependency.
    parsed = subprocess.check_output(["ruby", "-ryaml", "-rjson", "-e",
                                      "print JSON.generate(YAML.safe_load(STDIN.read))"], input=raw)
    return json.loads(parsed)


def terms_of(person):
    result = []
    for item in person["terms"]:
        start, end = item["start"], item["end"]
        if end <= FIRST or start > CUTOFF:
            continue
        require(date.fromisoformat(start) < date.fromisoformat(end), "Invalid service dates")
        chamber = {"sen": "Senate", "rep": "House"}[item["type"]]
        district = item.get("district")
        require((chamber == "House") == isinstance(district, int), "Unexpected district")
        result.append(dict(chamber=chamber, start=start, end=end, party=item["party"],
                           state=item["state"], district=district, caucus=item.get("caucus"),
                           party_affiliations=item.get("party_affiliations", []),
                           delegate_or_commissioner=item["state"] in TERRITORIES,
                           how=item.get("how"), end_type=item.get("end-type")))
    return sorted(result, key=lambda t: t["start"])


def service(terms):
    """Record continuity flags without interpolating gaps or changing source terms."""
    observations = []
    for previous, new in zip(terms, terms[1:]):
        separation = (date.fromisoformat(new["start"]) - date.fromisoformat(previous["end"])).days
        require(separation >= 0, "Overlapping terms")
        if separation > 7 or previous["chamber"] != new["chamber"]:
            observations.append(dict(previous_end=previous["end"], next_start=new["start"],
                                     prior_chamber=previous["chamber"], next_chamber=new["chamber"],
                                     boundary_days=separation))
    return observations


def load_members(repo):
    records = {}
    for source in ("legislators-current.yaml", "legislators-historical.yaml"):
        for person in people(repo, source):
            terms = terms_of(person)
            if not terms:
                continue
            bio = person["id"]["bioguide"]
            require(re.fullmatch("[A-Z][0-9]{6}", bio) and bio not in records, "Duplicate or invalid ID " + bio)
            parts = person["name"]
            name = parts.get("official_full") or " ".join(
                parts[k] for k in ("first", "middle", "last", "suffix") if parts.get(k))
            records[bio] = dict(name=name, terms=terms, source_icpsr=person["id"].get("icpsr"),
                                service_changes=service(terms), lis=person["id"].get("lis"),
                                govtrack=person["id"].get("govtrack"))
    return records


def overlap(term, congress):
    # A term spanning two Congresses contributes to both, once per chamber.
    return (term["start"] < f"{1789 + 2 * congress}-01-03"
            and term["end"] > f"{1787 + 2 * congress}-01-03")


def crosswalk(members, raw):
    roster = {(c, t["chamber"], bio) for bio, person in members.items()
              for t in person["terms"] for c in range(106, 120) if overlap(t, c)}
    appearance = defaultdict(set)
    codebook, alias_set, keys = {}, defaultdict(set), set()
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        c, chamber = int(row["congress"]), row["chamber"]
        if not 106 <= c <= 119 or chamber not in ("House", "Senate"):
            continue
        bio, icpsr = row["bioguide_id"], int(row["icpsr"])
        require(bio in members and icpsr > 0, "Unknown vote data identity " + bio)
        require(codebook.setdefault(icpsr, bio) == bio, "Conflicting ICPSR assignment")
        require((c, chamber, icpsr) not in keys, "Duplicate Voteview key")
        keys.add((c, chamber, icpsr))
        appearance[c, chamber, bio].add(icpsr)
        alias_set[bio].add(icpsr)
    mismatches = {}
    for bio, person in members.items():
        ids = sorted(alias_set[bio])
        native = person["source_icpsr"]
        if native and native not in ids:
            mismatches[bio] = dict(roster=native, voteview=ids)
        # A single display identifier is a convenience only. Use all aliases for votes.
        person["icpsr_ids"] = ids
        person["icpsr"] = native if native in ids else ids[0] if len(ids) == 1 else None
    panel = [dict(congress=c, chamber=chamber, bioguide=bio, icpsr_ids=sorted(appearance.get(key, [])))
             for key in sorted(roster) for c, chamber, bio in [key]]
    counts = Counter((c, chamber) for c, chamber, _ in roster)
    audit = dict(input_hashes=HASHES, source_commit=PIN, start=FIRST, cutoff=CUTOFF,
                 people=len(members), terms=sum(len(m["terms"]) for m in members.values()),
                 voteview_rows=len(keys), voteview_people=len(alias_set) - sum(not v for v in alias_set.values()),
                 voteview_ids=len(codebook), roster_keys=len(roster), voteview_keys=len(appearance),
                 appearances={f"{c}-{ch}": n for (c, ch), n in sorted(counts.items())},
                 roster_only=sorted(roster - set(appearance)), voteview_only=sorted(set(appearance) - roster),
                 multi_id={b: sorted(v) for b, v in alias_set.items() if len(v) > 1},
                 missing_voteview_ids=sorted(b for b, v in alias_set.items() if not v),
                 source_disagreement=mismatches,
                 both_chambers=sorted(b for b, m in members.items() if len({t["chamber"] for t in m["terms"]}) > 1),
                 interrupted=sorted(b for b, m in members.items()
                                    if any(x["boundary_days"] > 7 for x in m["service_changes"])),
                 split_party_terms=sorted((b, t["start"]) for b, m in members.items()
                                          for t in m["terms"] if t["party_affiliations"]))
    return panel, audit


def build(repo, source, out, download=False):
    if download and not source.exists():
        source.parent.mkdir(parents=True, exist_ok=True)
        with urlopen(VOTEVIEW, timeout=45) as response:
            data = response.read(20_000_001)
        write_once(source, verify(data, source.name))
    raw = verify(source.read_bytes(), "HSall_members.csv")
    members = load_members(repo)
    panel, audit = crosswalk(members, raw)
    out.mkdir(parents=True, exist_ok=True)
    audit["members_sha256"] = export(out / "members.json", members)
    audit["member_panel_sha256"] = export(out / "member-panel.json", panel)
    digest = export(out / "member-audit.json", audit)
    print(json.dumps(dict(people=len(members), panel=len(panel), audit_sha256=digest)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=ROOT / "chair-history.git")
    parser.add_argument("--source", type=Path, default=ROOT / "member-sources/HSall_members.csv")
    parser.add_argument("--out", type=Path, default=ROOT)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    build(args.repository, args.source, args.out, args.download)
