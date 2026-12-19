"""Build dated retrospective stage records from the December study, without fitting.

Only the explicit x dictionary is a primary predictor input. Family identifiers
are for contamination checks only. Policy is a current annotation supplied for
a separate sensitivity. A missing qualifying event is an observed-record proxy,
never a certified negative. Public action dates are not availability timestamps.
"""
import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata
from xml.etree import ElementTree
from zipfile import ZipFile

if __package__:
    from . import stage_correlates as rates, stage_trends as trends
else:
    import stage_correlates as rates
    import stage_trends as trends


VERSION = "stage-backtest-data-v1"
STUDY = Path("data/stage-study")
PROJECTION = STUDY / "projection3"
PERIODS = STUDY / "voting2/member-periods.json"
ARCHIVES = trends.BULK / "manifest.json"
CHAIRS = rates.RUNS / "2026-12-18-stage-chairs-by-year.json"
CHANGES = rates.RUNS / "2026-12-18-stage-chair-transitions.json"
PINS = {
    PROJECTION / "index.json": "62e18e31972292dc53491e7993103a7c25db873eae0696e4fb610a2c65066dda",
    PERIODS: "47f83dba677834edc30d29fede52738196f3eb9e49723c7324f3722889f54f04",
    ARCHIVES: "8fb76412bbbd68f3f10f3d97a92d291a0b239ec98f3b4d86b5fa1f00895e00ce",
    CHAIRS: "258c17e823d7e901362aab95f81f3b293cdc565b3a50fdf4d04b26d75bbaac89",
    CHANGES: "e1dec8964576ee769bae4213624fde4eb0ba8ff678d46e043e04dca4228bd48d",
    rates.PARTIES: "943ef1bdc3578ef3bbcc7a3c9e53f784248ac6aa7642f7bacf1a4e1dfadf2d30",
}
STAGES = (*rates.TARGET, "day30", "intro_next", "committee_next")
START = {"intro_next": "intro", "committee_next": "committee", "day30": "intro"}
NEXT = {"intro_next": ("committee", "floor", "first"), "committee_next": ("floor", "first")}
REPORT = {"House": "5000", "Senate": "14000"}  # action_context_features_v1.MILESTONES
STOP = frozenset("a an and as at bill by for from in of on or the to with act acts".split())
LINKS = {"identical", "identical bill", "identical measure", "companion", "companion bill",
         "companion measure", "reintroduction", "reintroduced", "reintroduced bill",
         "reintroduced measure", "reintroduction of"}
CONTEXT = ("chamber", "party", "alignment", "other_alignment", "control", "chair",
           "session", "month", "quarter")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fingerprint(title, short=False):
    """Exact normalized title equality is only a proxy for a family relationship."""
    text = unicodedata.normalize("NFKC", title or "").casefold()
    words = re.findall(r"[^\W_]+", re.sub(r"\b(?:19|20)\d{2}\b", " ", text))
    if words[:2] == ["a", "bill"]:
        words = words[2:]
    if words[:1] == ["to"]:
        words = words[1:]
    if not words or (short and len({w for w in words if w not in STOP and not w.isdigit()}) < 3):
        return None
    return sha256(" ".join(words).encode()).hexdigest()


def family_record(r, bill, audit):
    primary, short = [], []
    for item in bill.findall("titles/item"):
        kind = item.findtext("titleType", "").strip().casefold()
        title = item.findtext("title", "").strip()
        if kind == "official title as introduced" and title:
            primary.append(title)
        if re.fullmatch(r"short title(?:s|\(s\))? as introduced", kind) and title:
            short.append(title)
    short_hash = next((h for h in map(lambda t: fingerprint(t, True), short) if h), None)
    family = next((h for h in map(fingerprint, primary) if h), None)
    if not family:
        audit["no_official_introduced_title"] += 1
        family = short_hash or fingerprint(r.get("title"))
    if not family or "reserved number" in r["flags"]:
        family = "id:" + r["id"]
        short_hash = None
        audit["identity_only_family"] += 1
    links = set()
    for item in bill.findall("relatedBills/item"):
        roles = {" ".join((n.text or "").casefold().split())
                 for n in item.findall("relationshipDetails/item/type")}
        if not roles.intersection(LINKS):
            continue
        kind = (item.findtext("type") or item.findtext("billType") or "").lower().replace(".", "")
        number = item.findtext("number") or item.findtext("billNumber") or ""
        congress = item.findtext("congress", "")
        if kind not in ("hr", "s") or not all(re.fullmatch("[1-9][0-9]*", i)
                                              for i in (number, congress)):
            audit["unusable_family_link"] += 1
            continue
        key = f"{kind}{number}-{congress}"
        if key != r["id"]:
            links.add(key)
    audit["short_fingerprint"] += int(bool(short_hash))
    audit["explicit_relationships"] += len(links)
    return dict(id=r["id"], family=family, short_family=short_hash, related=sorted(links))


def window(r, stage):
    """Return disposition, checkpoint, horizon and observed event indicator."""
    require(stage in STAGES, f"Unknown stage {stage}")
    start = r.get(START.get(stage, stage))
    if start and stage == "day30":
        start = (date.fromisoformat(start) + timedelta(days=30)).isoformat()
    horizon = (date.fromisoformat(start) + timedelta(days=90)).isoformat() if start else None
    if "reserved number" in r["flags"]:
        return "reserved number", start, horizon, None
    if not r.get("intro"):
        return "missing introduction", start, horizon, None
    if not start:
        return "stage absent", None, None, None
    if start < r["intro"]:
        return "before introduction", start, horizon, None
    if stage in rates.TARGET:
        status, y = rates.opportunity(r, stage)
        return status, start, horizon, y
    end = f"{1789 + 2 * r['congress']}-01-03"
    if stage == "day30":
        event = r[r["chamber"].lower()]
        if horizon >= end:
            return "incomplete window", start, horizon, None
        if event in (start, horizon):
            return "date boundary", start, horizon, None
        if event and event < start:
            return "early passage", start, horizon, None
    else:
        event = min((r[k] for k in NEXT[stage] if r[k]), default=None)
        if event and event <= start:
            return "same day" if event == start else "advanced already", start, horizon, None
        if horizon >= end:
            return "short window", start, horizon, None
    return "eligible", start, horizon, int(bool(event and event <= horizon))


def parse_dated(bill, intro, chamber, audit):
    """Keep only event dates, report flags and cosponsor service intervals."""
    actions, sponsors = [], []
    for a in bill.findall("actions/item"):
        day = a.findtext("actionDate")
        if not day or not intro or day < intro:
            audit["undated_or_pre_intro_actions"] += 1
            continue
        orig_report = (a.findtext("sourceSystem/code") == "9"
                       and a.findtext("actionCode") == REPORT[chamber])
        actions.append((date.fromisoformat(day), orig_report))
    if bill.find("cosponsors") is None:
        audit["no_cosponsor_container"] += 1
    for c in bill.findall("cosponsors/item"):
        day = c.findtext("sponsorshipDate")
        withdrawn = c.findtext("sponsorshipWithdrawnDate")
        bio = c.findtext("bioguideId") or c.findtext("identifiers/bioguideId")
        if not day or not bio or not intro or day < intro:
            audit["unusable_cosponsor_rows"] += 1
            continue
        sponsors.append((date.fromisoformat(day), date.fromisoformat(withdrawn) if withdrawn else None,
                         bio, c.findtext("party")))
    return actions, sponsors


def features(r, stage, checkpoint, dated, context, previous):
    """Allowlist only introduction attributes, historical counts and events by cutoff."""
    cut, intro = date.fromisoformat(checkpoint), date.fromisoformat(r["intro"])
    require(cut >= intro, "Checkpoint precedes introduction")
    actions, sponsors = dated
    observed = [(d, rep) for d, rep in actions if intro <= d <= cut]
    days = {d for d, _ in observed}
    active = {bio: party for start, end, bio, party in sponsors
              if intro <= start <= cut and (end is None or end > cut)}
    other = {"D": "R", "R": "D"}.get(context["party"])
    opposition = sum(p == other for p in active.values()) if other else None
    # This chronology is clipped before choosing a prior date. Same-day
    # preceding milestones represent a zero-day interval.
    order = tuple(rates.TARGET)
    prior = order[:order.index(START.get(stage, stage))] if stage != "day30" else order
    prior_dates = [r[k] for k in prior if r.get(k) and r["intro"] <= r[k] <= checkpoint]
    x = {k: context[k] for k in CONTEXT}
    x.update(referrals=sorted(set(r.get("referrals") or ())),
             age_days=(cut - intro).days, days_left=(date(1789 + 2*r["congress"], 1, 3) - cut).days,
             cosponsors=len(active), opposition=opposition,
             bipartisan=int(opposition > 0) if other else None, actions=len(observed),
             action_days=len(days), actions_30=sum((cut - d).days < 30 for d, _ in observed),
             recency=(cut - max(days)).days if days else None,
             reported=int(any(rep for _, rep in observed)),
             previous_interval=(cut - date.fromisoformat(max(prior_dates))).days if prior_dates else None)
    for key in ("committee", "calendar", "floor"):
        x[key] = int(bool(r.get(key) and r["intro"] <= r[key] <= checkpoint))
    prior_counts = previous.get((r.get("sponsor"), r["congress"] - 1), {})
    for key in ("bills", "passed", "compared", "aligned"):
        x["prior_" + key] = prior_counts.get(key, 0)
    return x


def history(prior_rows, periods, wanted):
    previous = defaultdict(Counter)
    for r in prior_rows:
        c, sponsor = r["congress"], r["sponsor"]
        if c in wanted and sponsor and "reserved number" not in r["flags"]:
            record = previous[sponsor, c]
            record["bills"] += 1
            record["passed"] += int(bool(r[r["chamber"].lower()]))
    for p in periods:
        if p["congress"] in wanted:
            record = previous[p["bio"], p["congress"]]
            for key in ("aligned", "compared"):
                record[key] += p.get(key, 0)
    return previous


def read_projection(path, c, kind):
    seen = set()
    with path.open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            require(r["congress"] == c and re.fullmatch(rf"{kind}[1-9]\d*-{c}", r["id"])
                    and r["id"] not in seen, f"Bad projection ID {r['id']}")
            seen.add(r["id"])
            yield r


def source_bill(z, r):
    key, congress = r["id"].split("-")
    raw = z.read(f"BILLSTATUS-{congress}{key}.xml")
    require(sha256(raw).hexdigest() == r["sha256"], f"XML hash mismatch {r['id']}")
    require(b"<!DOCTYPE" not in raw and b"<!ENTITY" not in raw, "Unexpected XML declaration")
    bill = ElementTree.fromstring(raw).find("bill")
    require(bill is not None and bill.findtext("introducedDate") == r["intro"],
            f"XML introduction mismatch {r['id']}")
    return bill


def record(stream, payload):
    stream.write(json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")


def build(out, congresses):
    chosen = sorted(set(congresses))
    require(chosen and len(chosen) == len(congresses) and set(chosen) <= set(range(115, 119)),
            "Choose distinct Congresses from 115 through 118")
    wanted = {c - 1 for c in chosen}
    inputs = {}

    def verify(path, pin):
        actual = trends.digest(path)
        require(actual == pin, f"Changed input {path}")
        inputs[str(path)] = actual
        return path

    for path, pin in PINS.items():
        verify(path, pin)
    index = json.loads((PROJECTION / "index.json").read_text())
    require(index["inputs"] == PINS[ARCHIVES], "Projection refers to a different archive manifest")
    inventory = {(r["congress"], r["bill_type"]): r
                 for r in json.loads(ARCHIVES.read_text())["archives"]}
    files, zips = {}, {}
    for c in sorted(set(chosen) | wanted):
        for kind in ("hr", "s"):
            name = f"BILLSTATUS-{c}-{kind}.jsonl"
            files[c, kind] = verify(PROJECTION / name, index["files"][name])
            if c in chosen:
                item = inventory[c, kind]
                zips[c, kind] = verify(trends.BULK / item["name"], item["sha256"])
    priors = history((r for (c, k), p in files.items() if c in wanted
                      for r in read_projection(p, c, k)), json.loads(PERIODS.read_text()), wanted)
    parties, chairs, changes = [json.loads(p.read_text()) for p in (rates.PARTIES, CHAIRS, CHANGES)]
    out.mkdir(exist_ok=False, parents=True)
    diagnostics, counts = Counter(), defaultdict(Counter)
    outputs = [out / name for name in ("rows.jsonl", "dispositions.jsonl", "families.jsonl")]
    with outputs[0].open("x") as rows, outputs[1].open("x") as audit, outputs[2].open("x") as families:
        for (c, kind), archive in zips.items():
            n = 0
            with ZipFile(archive) as z:
                for r in read_projection(files[c, kind], c, kind):
                    n += 1
                    bill = source_bill(z, r)
                    family = family_record(r, bill, diagnostics)
                    record(families, family)
                    dated = parse_dated(bill, r["intro"], r["chamber"], diagnostics)
                    context = rates.covariates(r, parties, chairs, changes) if r["intro"] else {}
                    for stage in STAGES:
                        status, day, end, y = window(r, stage)
                        counts[f"{c}/{kind}/{stage}"][status] += 1
                        case = dict(id=r["id"], congress=c, stage=stage, checkpoint=day, horizon=end)
                        record(audit, dict(**case, status=status))
                        if status == "eligible":
                            require(y in (0, 1), "Eligible row has no indicator")
                            x = features(r, stage, day, dated, context, priors)
                            record(rows, dict(**case, y=y, family=family["family"], x=x,
                                              sponsor=r.get("sponsor"), policy=r.get("policy") or None))
                require(n == inventory[c, kind]["bills"] == len(z.namelist()),
                        f"Projection inventory mismatch {c} {kind}")
            diagnostics["inventory"] += n
            print(f"Processed {c} {kind} ({n} bills)", flush=True)
    manifest = dict(version=VERSION, congresses=chosen, stages=STAGES, inputs=inputs,
                    code={p.name: trends.digest(p) for p in map(Path, (__file__, rates.__file__, trends.__file__))},
                    diagnostics=dict(diagnostics), counts=dict(counts),
                    hashes={p.name: trends.digest(p) for p in outputs},
                    features="Only x. Policy for current-rendition sensitivity only. Families for blocking only.",
                    evidence="Retrospective observed dates, no historical availability or negative certification.",
                    fits=0, predictions=0, release_eligible=False)
    trends.save(out / "manifest.json", manifest)
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--congress", type=int, nargs="+", required=True)
    args = parser.parse_args()
    build(args.out, args.congress)
