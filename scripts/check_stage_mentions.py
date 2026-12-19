"""Audit the five-country, six-action descriptive slice from public registers only."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path


PARENT = Path("docs/operations/runs")
ROOT = PARENT/"2026-12-19-stage-hierarchy"
ATLAS = PARENT/"2026-12-18-policy-atlas/bills.tsv"
MANIFEST = "a958ed21dff634f960e097b081ea6275240f11dd6b00fb1e61065936d8b2b249"
COUNTRIES = ("China", "Taiwan", "Ukraine", "Russia", "Iran")
ACTIONS = ("Spending / Appropriations", "Spending / Making appropriations",
           "Spending / Authorization of appropriations", "Economic restrictions / Sanctions",
           "Trade / Export bans", "Trade / Export controls and licensing")
META = ("introduced", "later_titles", "subjects", "summaries")
CHANNELS = (*META, "introduced_body", "any_body", "any_source")
SEP = " / "
FOCUS = {"country / "+c for c in COUNTRIES} | {"action / "+a for a in ACTIONS}
PAIRS = {"pair / "+c+SEP+a: ("country / "+c, "action / "+a) for c in COUNTRIES for a in ACTIONS}
FOCUS.update(PAIRS)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def table(path):
    csv.field_size_limit(2**22)  # Two long omnibus summary registers exceed the default.
    with path.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t", strict=True)


def split(value):
    return set() if value == "-" else set(value.split(" | "))


def audit():
    meta = ROOT/"mention-manifest.json"
    check(digest(meta) == MANIFEST, "Changed mention manifest")
    pins = json.loads(meta.read_bytes())
    inputs = {**pins["hashes"], ATLAS.name: pins["inputs"][str(ATLAS)]}
    for name, signature in inputs.items():
        check(digest(ATLAS if name == ATLAS.name else ROOT/name) == signature, name)
    history = {b["id"]: b for b in table(ATLAS)}
    check(len(history) == 56626, "Duplicate or missing historical bill")
    docs, identities = defaultdict(list), set()
    for v in table(ROOT/"body-versions.tsv"):
        key = v["id"], v["version"], v["session"]
        check(key not in identities, key)
        identities.add(key)
        docs[key[0]].append((key[1] in ("ih", "is"), *(split(v[k]) for k in ("countries", "actions", "areas"))))
    versions, covered = len(identities), len(docs)
    hits, exposure, stats = defaultdict(set), Counter(), Counter()
    seen, eras = set(), {"historic": set(), "ongoing": set()}
    for row in table(ROOT/"mentions.tsv"):
        bid, code = row["id"], row["congress"]
        check(bid not in seen and bid.endswith("-"+code), bid)
        seen.add(bid)
        if code != "119":
            check(all(history[bid][k] == row[k] for k in ("congress", "chamber", "status")), bid)
        bodies = docs.pop(bid, [])
        intro = sum(d[0] for d in bodies)
        check((len(bodies), intro) == (int(row["versions"]), int(row["introduced_versions"])), bid)
        for i, col in enumerate(("countries", "actions", "areas"), start=1):
            check(set().union(*(v[i] for v in bodies)) == split(row[col+"_any_body"]), (bid, col))
        if row["status"] in ("reserved", "excluded"):
            exposure["reserved"] += 1
            continue
        era = "ongoing" if code == "119" else "historic"
        eras[era].add(bid)
        exposure[era] += 1
        exposure[era+"_xml"] += bool(bodies)
        exposure[era+"_intro_xml"] += bool(intro)
        labels = {k: split(row[k]) for k in META}
        labels.update(any_body=set(), introduced_body=set())
        for original, places, actions, areas in bodies:
            # Create pairs inside each (bill, version, session) only.
            terms = {"country / "+p for p in places} | {"action / "+a for a in actions} | {"area / "+a for a in areas}
            terms.update("pair / "+c+SEP+a for c in places.intersection(COUNTRIES) for a in actions.intersection(ACTIONS))
            stats["duplicate_body_hits_removed"] += len(FOCUS & terms & labels["any_body"])
            labels["any_body"].update(terms)
            if original:
                labels["introduced_body"].update(terms)
        labels["any_source"] = set().union(*labels.values())
        stats["duplicate_source_hits_removed"] += sum(len(labels[k] & FOCUS) for k in (*META, "any_body")) - len(labels["any_source"] & FOCUS)
        for channel, group in labels.items():
            exposure[era+"_"+channel+"_hit"] += bool(group)
            for term in group & FOCUS:
                if term in PAIRS:
                    check(all(t in group for t in PAIRS[term]), (channel, bid, term))
                hits[channel, term].add(bid)
    check(not docs and len(seen) == 74254 and dict(exposure) == pins["counts"], "Inventory/coverage mismatch")
    historical, current = eras.values()
    events = [historical, {i for i in historical if history[i]["stop"] != "no_movement"}]
    events.extend({i for i in historical if history[i][k]} for k in ("first", "second", "law"))
    rates = {}
    for r in table(ROOT/"mention-rates.tsv"):
        term = r["group"]+SEP+r["level"]
        k = r["channel"], term
        if term in FOCUS:
            check(k not in rates, k)
            rates[k] = r
    index = {}
    for channel in CHANNELS:
        index[channel] = {}
        for term in sorted(FOCUS):
            ids = hits[channel, term]
            counts = [len(ids & pool) for pool in events]
            n = counts[0]
            values = [*counts, *(v/n if n else None for v in counts[1:]), len(ids & current)]
            published = rates.pop((channel, term), None)
            check(bool(ids) == bool(published), ("Missing or extra row", channel, term))
            if published:
                raw = [published[k] for k in COLUMNS]
                check([None if x == "NA" else float(x) for x in raw] == values, (channel, term))
            stats["rows_reconciled" if published else "zero_both_absent"] += 1
            stats["ongoing_only"] += bool(ids) and not n
            index[channel][term] = values
        # Marginal co-occurrence alone would count these additional bill/pair memberships.
        stats["excluded_unpaired_"+channel] = sum(len((hits[channel, c] & hits[channel, a])-hits[channel, pair])
                                                  for pair, (c, a) in PAIRS.items())
    check(not rates, "Unknown channel")
    return dict(status="reconciled", inputs=inputs, manifest_sha256=MANIFEST, script_sha256=digest(Path(__file__)),
                versions=versions, bills_with_versions=covered, inventory=len(seen), coverage=exposure, checks=stats,
                columns=COLUMNS, rows=index, cells=len(FOCUS)*len(CHANNELS), fits=0,
                interpretation="One count per eligible bill, channel and label. Metadata uses saved same-field pair "
                "tags. Physical pairs require the same bill, version and session. Unions preserve those pairs. "
                "Null rates mean no historical observations. Both denominators zero means no published row. "
                "Rates cover 115–118 only. The 119th has counts only. No classifier rerun or semantic review. "
                "An absent match does not establish the topic was absent, especially with missing text. "
                "The public register does not expose individual source strings underlying metadata pair tags.")


COLUMNS = ("bills_115_118", "moved", "first", "second", "law",
           "movement_rate", "first_rate", "second_rate", "law_rate", "bills_119")


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, allow_nan=False, sort_keys=True))
