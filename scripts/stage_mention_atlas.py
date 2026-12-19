"""Build public mention registers and historical rates without reading any model forecasts."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from scripts import stage_taxonomy as tax
from scripts.stage_geography import _PLACES

OLD = Path("docs/operations/runs/2026-12-18-policy-atlas/bills.tsv")
ROOT = Path("data/hierarchy-20261219")
OUT = ROOT/"mention-atlas"
GROUPS = {name: (r, s) for r, s, name in _PLACES.values()}
METADATA = ("introduced", "later_titles", "subjects", "summaries")
NA = "NA"
check = tax.require


def digest(p):
    h = sha256()
    with p.open("rb") as f:
        for part in iter(lambda: f.read(1048576), b""):
            h.update(part)
    return h.hexdigest()


def records(p):
    with p.open() as f:
        for line in f:
            yield json.loads(line)


def inventory():
    with OLD.open() as f:
        for r in csv.DictReader(f, delimiter="\t", strict=True):
            yield r
    index = json.loads(tax.checked(tax.PROJECTION/"index.json", tax.INDEX_HASH))
    archives = json.loads(tax.checked(tax.BULK/"manifest.json", tax.MANIFEST_HASH))
    for a in archives["archives"]:
        if a["congress"] != 119:
            continue
        source = tax.BULK/a["name"]
        path = tax.PROJECTION/(source.stem+".jsonl")
        check(digest(source) == a["sha256"] and digest(path) == index["files"][path.name], "119 source drift")
        with ZipFile(source) as z:
            for r in records(path):
                raw = z.read("BILLSTATUS-119"+r["id"].split("-")[0]+".xml")
                reserved = "reserved number" in r["flags"]
                info = tax.classify(tax.introduced(raw, r), r["policy"], r["subjects"], r["referrals"], reserved)
                yield dict(id=r["id"], congress="119", chamber=r["chamber"],
                           status="reserved" if reserved else "open cohort", **info)


def body_terms(row):
    terms = set()
    for c in row["countries"]:
        region, sub = GROUPS[c]
        terms.update(("country / "+c, "region / "+region, f"subregion / {region} / {sub}"))
        # All pairs refer to one physical version and session. They can be in separate sections.
        terms.update(f"pair / {c} / {a}" for a in row["concepts"])
    terms.update("area / "+area for area in row["areas"])
    terms.update("action / "+a for a in row["concepts"])
    terms.update("issue / "+a.split(" / ")[0] for a in row["concepts"])
    return terms


def channels(meta, bodies):
    groups = {k: set(meta[k]) for k in METADATA}
    groups["introduced_body"] = set()
    groups["any_body"] = set()
    for r in bodies:
        terms = body_terms(r)
        groups["any_body"].update(terms)
        if r["version"] in ("ih", "is"):
            groups["introduced_body"].update(terms)
    groups["any_source"] = set().union(*groups.values())
    return groups


def export_set(terms):
    return " | ".join(sorted(terms)) or "-"


def tally(dest, terms, bill):
    historical = bill["congress"] != "119"
    for term in terms:
        a = dest[term]
        if historical:
            a["historic"] += 1
            a["moved"] += int(bool(bill["committee"] or bill["floor"] or bill["first"]))
            for k in ("first", "second", "law"):
                a[k] += int(bool(bill[k]))
        else:
            a["ongoing"] += 1


def build(out):
    out.mkdir(exist_ok=True)
    check(not any(out.iterdir()), "Destination not empty")
    meta, bodies = ROOT/"detail", ROOT/"text-scan"
    m = json.loads((meta/"manifest.json").read_bytes())
    b = json.loads((bodies/"manifest.json").read_bytes())
    check(m["geography"] == b["geography_rules"] and m["script"] == b["concept_rules"], "Different matchers")
    check(digest(Path("scripts/stage_geography.py")) == m["geography"], "Changed crosswalk")
    inputs = {OLD: "053d4e2148f1349ec216c37987a47508c3a5ef9eb4868e7e9f321395d62e2a47",
              meta/"metadata.jsonl": m["hashes"]["metadata.jsonl"], bodies/"mentions.jsonl": b["sha256"]}
    check(all(digest(p) == sig for p, sig in inputs.items()), "Changed registers")
    tags = {r["id"]: r for r in records(meta/"metadata.jsonl")}
    docs = defaultdict(list)
    keys = set()
    with (out/"body-versions.tsv").open("x") as dest:
        tab = csv.writer(dest, delimiter="\t", lineterminator="\n")
        tab.writerow(["id", "version", "session", "characters", "countries", "areas", "actions", "xml_sha256"])
        for r in records(bodies/"mentions.jsonl"):
            key = (r["id"], r["version"], r["session"])
            check(key not in keys and r["id"] in tags, "Version identity")
            keys.add(key)
            docs[r["id"]].append(r)
            tab.writerow([*key, r["characters"], *[export_set(r[k]) for k in ("countries", "areas", "concepts")],
                          r["sha256"]])
    check(len(keys) == 91262 and len(docs) == 73862 and len(tags) == 74254, "Version inventory")
    counts = defaultdict(lambda: defaultdict(Counter))
    overview = Counter()
    with (out/"mentions.tsv").open("x") as dest:
        tab = csv.writer(dest, delimiter="\t", lineterminator="\n")
        tab.writerow(["id", "congress", "chamber", "status", "policy", "bill_type", "industry", "sector",
                      "versions", "introduced_versions", *METADATA, "countries_any_body", "actions_any_body",
                      "areas_any_body"])
        for bill in inventory():
            k = bill["id"]
            meta_row, versions = tags.pop(k), docs.pop(k, [])
            groups = channels(meta_row, versions)
            introduced = sum(r["version"] in ("ih", "is") for r in versions)
            tab.writerow([k, *[bill[x] for x in ("congress", "chamber", "status", "policy", "bill_type",
                                                  "industry", "sector")], len(versions), introduced,
                          *[export_set(groups[field]) for field in METADATA],
                          *[export_set({x for r in versions for x in r[key]})
                            for key in ("countries", "concepts", "areas")]])
            if bill["status"] not in ("included", "open cohort"):
                overview["reserved"] += 1
                continue
            era = "ongoing" if bill["congress"] == "119" else "historic"
            overview[era] += 1
            overview[era+"_xml"] += int(bool(versions))
            overview[era+"_intro_xml"] += int(bool(introduced))
            for name, terms in groups.items():
                tally(counts[name], terms, bill)
                overview[era+"_"+name+"_hit"] += int(bool(terms))
    check(not tags and not docs and overview["historic"] == 56606 and overview["ongoing"] == 17623,
          "Status register mismatch")
    with (out/"mention-rates.tsv").open("x") as dest:
        tab = csv.writer(dest, delimiter="\t", lineterminator="\n")
        tab.writerow(["channel", "group", "level", "bills_115_118", "moved", "first", "second", "law",
                      "movement_rate", "first_rate", "second_rate", "law_rate", "bills_119"])
        for name, data in sorted(counts.items()):
            for term, events in sorted(data.items()):
                n = events["historic"]
                hits = [events[k] for k in ("moved", "first", "second", "law")]
                tab.writerow([name, *term.split(" / ", 1), n, *hits,
                              *[v/n if n else NA for v in hits], events["ongoing"]])
    summary = dict(version="stage-mentions-v1", counts=overview, terms={k: len(v) for k, v in counts.items()},
                   inputs={str(k): v for k, v in inputs.items()}, script=digest(Path(__file__)),
                   hashes={p.name: digest(p) for p in out.iterdir()})
    (out/"manifest.json").write_text(json.dumps(summary, sort_keys=True, indent=2)+"\n")
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    build(OUT)
