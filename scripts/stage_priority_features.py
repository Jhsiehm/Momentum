"""Build four dated feature groups, with no fit, scoring or evaluation labels."""
from __future__ import annotations
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from typing import NamedTuple
from datetime import date
from hashlib import sha256
from math import fsum, isfinite, log1p
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile
import json
import re
import subprocess
import unicodedata


VERSION = "stage-priority-features-v1"
IMAGE = "sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515"
ROOT = Path("data/priority-20261219")
QUERY, ROLES, OUT = ROOT/"source/queries.jsonl", ROOT/"leadership.json", ROOT/"features"
QUERY_HASH = "9c18b5bf9d73b8d27aa9491381f9d079516d9fa51b78dbfa4c68021ccb96afaf"
BULK = Path("data/stage-bulk")
ARCHIVES = BULK/"manifest.json"
BULK_HASH = "8fb76412bbbd68f3f10f3d97a92d291a0b239ec98f3b4d86b5fa1f00895e00ce"
SOURCE = Path("scripts/stage_priority_features.py")
ROSTER_COMMIT = "869220c8d07fd1edbe61c100219e636d08aa97a8"
ROSTER_FILES = {
    "legislators-current.yaml": "8663fa3c8d80e72ea75ab9d1deb281c0cbdacb2e1ed97586bd6bf45daf5a7aee",
    "legislators-historical.yaml": "b6ef36e1dae80227010a6844c53493fa4f66422c22a183fec9eadc2082ffb0f8",
}
ROLE_HASH = "36d652dc7dd135541c8ce21a0b424c97aca48e7ac9c0532b045ce10ca605d3a7"
CUTOFF = "2026-11-26"
STAGES = ("intro", "committee", "floor", "first", "second", "resolve", "day30",
          "intro_next", "committee_next", "short_intro", "short_committee")
GROUPS = {
    "priority": ("sponsor_leader", "leader_cosponsor", "low_number", "bipartisan_launch",
                 "opposition_share", "major_party_balance", "companion_present", "companion_active",
                 "companion_passed"),
    "schedule": ("heard", "marked_up", "ordered_report", "recent_report", "recent_calendar",
                 "recent_committee", "rule_or_suspension", "cloture_or_proceed", "action_burst",
                 "days_since_committee_log", "days_since_calendar_log", "recent_hearing",
                 "days_since_hearing_log"),
    "coalition": ("recent_join_log", "post_intro_share", "withdrawal_share", "prior_coverage",
                  "prior_passage_mean", "prior_passage_max", "prior_cross_party_mean",
                  "prior_reach_mean", "prior_selectivity_mean", "recurring_backer_share"),
    "reciprocity": ("prior_forward", "prior_reverse", "prior_mutual_share", "rolling_forward",
                    "rolling_reverse", "rolling_mutual_share", "reverse_before_join",
                    "reverse_within_90", "repeat_exchange_share"),
}
RULES = {
    "priority": "Dated major leadership roles at checkpoint, number 1–20, active coalition parties, "
                "opposite-chamber exact official introduced title with at least five distinct substantive words. "
                "Titles and counterpart activity must be dated by checkpoint. No related-bill fields.",
    "schedule": "Dated bill actions only through the checkpoint. Recent means 0–14 days inclusive. "
                "Burst counts distinct non-introduction action days 0–6 days ago. Recency is log(1+days) "
                "or zero without a corresponding event. No future notices or undated schedules.",
    "coalition": "Active includes joins by checkpoint without withdrawal by that day. Prior same-chamber "
                 "member history uses the immediately preceding Congress. First join counts once per bill. "
                 "Passage uses only prior sponsoring records and LOC origin passage before the Congress ended.",
    "reciprocity": "Forward is a present backer joining the sponsor's other bills. Reverse is the opposite. "
                   "Previous Congress and strictly earlier current-Congress days, never focal bill. "
                   "Rates divide by the corresponding sponsor's bills. Recent reverse must precede the active "
                   "backer's join by 1–90 days. Historical ties measure participation, never a bargain or intent.",
    "missing": "Empty means, unknown roles, unavailable history and zero-denominator rates become numeric zero. "
               "History coverage and source counts provide context. Current renditions may contain corrections.",
}
LEADERS = re.compile(r"(?:House|Senate) (?:Majority|Minority) (?:Leader|Whip)|Speaker of the House")
IDENT = re.compile(r"(hr|s)([1-9][0-9]*)-(11[4-9])")
PARTY = {"D": "R", "R": "D"}
STOP = set("a an and as at bill by for from in of on or the to with act acts other purposes".split())
WORK = re.compile(r"hearings?\b|mark[ -]?up|consideration and|considered|ordered (?:the (?:bill|measure) )?"
                  r"to be reported|\breported\b|filed (?:written |supplemental )?report|forwarded by", re.I)
FLOOR = re.compile(r"^(?:considered\b|debate\b|the (?:house|senate) proceeded to (?:the )?consideration"
                   r"|(?:motion to proceed|cloture)\b|on (?:motion to suspend|passage)|passed (?:house|senate)\b"
                   r"|.{0,90} moved to suspend the rules and pass)", re.I)
HEARING = re.compile(r"\bhearings? (?:was |were )?held\b|\bheld (?:a |an |public )?hearings?\b", re.I)
MARKUP = re.compile(r"\bmark[ -]?up\b.*\bheld\b|\bmarked up\b", re.I)
ORDER = re.compile(r"\bordered (?:the (?:bill|measure) )?(?:to be )?reported\b", re.I)
PROCEED = re.compile(r"\b(?:cloture|motion to proceed)\b", re.I)


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write(path, value):
    raw = (json.dumps(value, allow_nan=False, indent=2, sort_keys=True) + "\n").encode()
    if path.exists():
        require(path.read_bytes() == raw, f"Refusing to replace {path}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(raw)


def day(value):
    return date.fromisoformat(value).toordinal()


def roles():
    """Narrow the two pinned member files to dated leadership intervals on the host."""
    result = []
    for name, pin in ROSTER_FILES.items():
        raw = subprocess.check_output(["git", "--git-dir=data/stage-study/chair-history.git",
                                       "show", ROSTER_COMMIT+":"+name])
        require(sha256(raw).hexdigest() == pin, "Changed roster")
        persons = json.loads(subprocess.check_output(
            ["ruby", "-ryaml", "-rjson", "-e", "print JSON.generate(YAML.safe_load(STDIN.read))"],
            input=raw))
        for member in persons:
            for r in member.get("leadership_roles", []):
                if not LEADERS.fullmatch(r["title"]) or r.get("end", "9999") <= "2017-01-03":
                    continue
                require("end" in r or r["start"] >= "2025-01-03", "Unbounded earlier role")
                end = r.get("end", "2027-01-03")
                require(day(r["start"]) < day(end), "Empty leadership interval")
                chamber = {"house": "hr", "senate": "s"}[r["chamber"]]
                result.append(dict(id=member["id"]["bioguide"], role=r["title"], kind=chamber,
                                   start=r["start"], end=end, open_end="end" not in r))
    write(ROLES, dict(commit=ROSTER_COMMIT, sources=ROSTER_FILES,
                      intervals=sorted(result, key=lambda r: (r["kind"], r["start"], r["role"], r["id"]))))
    print(len(result), digest(ROLES))
    require(digest(ROLES) == ROLE_HASH, "Role inventory changed")


def ratio(n, d):
    return n / d if d else 0.


def title_key(value):
    """No short, later or undated generic title fallback. Preserve numbers and years."""
    words = re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", value or "").casefold())
    if words[:2] == ["a", "bill"]:
        words = words[2:]
    if len({w for w in words if w not in STOP and not w.isnumeric()}) < 5:
        return None
    return sha256(" ".join(words).encode()).digest()


class Bill(NamedTuple):
    ident: str
    kind: str
    number: int
    intro: int
    sponsor: str
    party: str
    title: bytes | None
    backers: dict
    events: dict


def signals(kind, code, source, action, text):
    """Event-specific flags. No reliance on current status or the latest action field."""
    if action != "IntroReferral":
        yield "activity"
    if action == "Committee":
        if HEARING.search(text):
            yield "hearing"
        if MARKUP.search(text):
            yield "markup"
        if ORDER.search(text):
            yield "ordered"
        if WORK.search(text) and not re.search(r"discharged|^referred ", text, re.I):
            yield "committee"
            yield "movement"
    if action == "Calendars" and text.lower().startswith("placed on"):
        yield "calendar"
    if source == "9" and code in ("5000", "14000"):
        yield "report"
    if source == "9" and code == ("8000" if kind == "hr" else "17000"):
        yield "origin"
    if (source == "9" and code in ("8000", "17000", "9000", "18000")) or (
            action == "Floor" and (code in ("H30000", "H30300", "H37100", "H37300") or FLOOR.search(text))):
        yield "movement"
    if action == "Floor" and code in ("H1L210", "H1L220", "H30000", "H30300"):
        yield "rule"
    if action == "Floor" and PROCEED.search(text):
        yield "proceed"


def bio(item):
    return item.findtext("bioguideId") or item.findtext("identifiers/bioguideId") or ""


def parse(raw, name, c, kind, audit):
    require(b"<!DOCTYPE" not in raw and b"<!ENTITY" not in raw, "Unexpected XML declaration")
    b = ElementTree.fromstring(raw).find("bill")
    number = int(b.findtext("number") or b.findtext("billNumber"))
    require(b.findtext("congress") == str(c) and (b.findtext("type") or b.findtext("billType")).lower() == kind
            and name == f"BILLSTATUS-{c}{kind}{number}.xml", "Mismatched bill")
    ident = f"{kind}{number}-{c}"
    start = b.findtext("introducedDate")
    if not start:
        audit["no_introduction"] += 1
        return None
    intro = day(start)
    if start > CUTOFF:
        audit["after_cutoff"] += 1
        return None
    official = [t.findtext("title") or "" for t in b.findall("titles/item")
                if t.findtext("titleType", "").strip().lower() == "official title as introduced"]
    if any(t.casefold().strip().startswith("reserved for") for t in official):
        audit["reserved_number"] += 1
        return None
    sponsor = b.find("sponsors/item")
    if sponsor is None or not bio(sponsor):
        audit["no_sponsor_id"] += 1
        return None
    lead, party = bio(sponsor), sponsor.findtext("party", "")
    titles = {title_key(t) for t in official}
    title = next(iter(titles)) if len(titles) == 1 else None
    audit["title_unavailable"] += int(not title)
    backers = defaultdict(list)
    for m in b.findall("cosponsors/item"):
        key, entry = bio(m), m.findtext("sponsorshipDate")
        if not key or key == lead or not entry or entry > CUTOFF or day(entry) < intro:
            audit["excluded_joins"] += 1
            continue
        leave = m.findtext("sponsorshipWithdrawnDate")
        join, end = day(entry), day(leave) if leave else None
        if end is not None and end < join:
            audit["invalid_withdrawals"] += 1
            continue
        backers[key].append((join, end, m.findtext("party", "")))
    events = defaultdict(set)
    for a in b.findall("actions/item"):
        when = a.findtext("actionDate")
        if not when or when < start or when > CUTOFF:
            audit["excluded_actions"] += 1
            continue
        d = day(when)
        for sig in signals(kind, a.findtext("actionCode", ""), a.findtext("sourceSystem/code", ""),
                           a.findtext("type", ""), a.findtext("text", "") or ""):
            events[sig].add(d)
    return Bill(ident, kind, number, intro, lead, party, title, dict(backers),
                {k: sorted(v) for k, v in events.items()})


class Graph:
    """One chamber and Congress. Index first join per person/bill, including later withdrawals."""

    def __init__(self, bills, end):
        self.sponsored, self.edges = defaultdict(list), defaultdict(list)
        self.passed, self.given, self.cross = Counter(), Counter(), Counter()
        self.backers, self.size = defaultdict(set), 0
        for b in bills:
            if b.intro >= end:
                continue
            self.size += 1
            self.sponsored[b.sponsor].append(b.intro)
            self.passed[b.sponsor] += int(any(d < end for d in b.events.get("origin", ())))
            for member, joins in b.backers.items():
                d, _, party = min(joins, key=lambda j: j[0])
                if d >= end:
                    continue
                self.edges[b.sponsor, member].append(d)
                self.backers[b.sponsor].add(member)
                self.given[member] += 1
                self.cross[member] += int(bool(b.party in PARTY and party == PARTY[b.party]))
        for seq in (self.sponsored, self.edges):
            for values in seq.values():
                values.sort()

    def count(self, sponsor):
        return len(self.sponsored.get(sponsor, ()))

    def earlier(self, key, cut):
        return bisect_left(self.edges.get(key, ()), cut)


def schedule(bill, cut):
    def age(key):
        dates = bill.events.get(key, ())
        i = bisect_left(dates, cut + 1)
        return cut - dates[i-1] if i else None

    def recent(key):
        days = age(key)
        return int(days is not None and days <= 14)

    def elapsed(key):
        return log1p(age(key) or 0)

    days = bill.events.get("activity", ())
    return dict(heard=int(age("hearing") is not None), marked_up=int(age("markup") is not None),
                ordered_report=int(age("ordered") is not None), recent_report=recent("report"),
                recent_calendar=recent("calendar"), recent_committee=recent("committee"),
                rule_or_suspension=int(age("rule") is not None), cloture_or_proceed=int(age("proceed") is not None),
                action_burst=bisect_left(days, cut+1)-bisect_left(days, cut-6),
                days_since_committee_log=elapsed("committee"), days_since_calendar_log=elapsed("calendar"),
                recent_hearing=recent("hearing"), days_since_hearing_log=elapsed("hearing"))


def priority(bill, cut, active, leaders, titles):
    # The title index belongs only to this Congress. Later matches are invisible.
    other = "hr" if bill.kind == "s" else "s"
    peers = [p for p in titles.get((other, bill.title), ()) if p.intro <= cut] if bill.title else []
    parties = Counter([bill.party, *(p for _, p in active.values())])
    opposition = PARTY.get(bill.party)
    launch = any(d == bill.intro and p == opposition for d, p in active.values())
    leaders_now = {bio for bio, start, end in leaders if start <= cut < end}
    return dict(sponsor_leader=int(bill.sponsor in leaders_now),
                leader_cosponsor=int(not leaders_now.isdisjoint(active)),
                low_number=int(bill.number <= 20), bipartisan_launch=int(bool(opposition and launch)),
                opposition_share=ratio(parties[opposition], len(active)) if opposition else 0.,
                major_party_balance=ratio(2*min(parties["D"], parties["R"]), parties["D"]+parties["R"]),
                companion_present=int(bool(peers)),
                companion_active=int(any(d <= cut for p in peers for d in p.events.get("movement", ()))),
                companion_passed=int(any(d <= cut for p in peers for d in p.events.get("origin", ()))))


def network(bill, cut, active, departed, prior, current):
    """Never use full-term current statistics. Current edge and opportunity counts end yesterday."""
    n = len(active)
    sponsor = bill.sponsor
    recent = sum(cut-14 <= d for d, _ in active.values())
    formed = sum(d > bill.intro for d, _ in active.values())
    stats, ties = defaultdict(list), defaultdict(list)
    prior_n = prior.count(sponsor)
    other_bills = bisect_left(current.sponsored.get(sponsor, ()), cut) - int(bill.intro < cut)
    for member in sorted(active):
        d, _ = active[member]
        own = prior.count(member)
        if own or prior.given[member]:
            stats["known"].append(1)
            stats["pass"].append(ratio(prior.passed[member], own))
            stats["cross"].append(ratio(prior.cross[member], prior.given[member]))
            stats["reach"].append(log1p(len(prior.backers.get(member, ()))))
            if prior.given[member]:
                stats["select"].append(1-ratio(prior.given[member], prior.size-own))
        forward, reverse = (sponsor, member), (member, sponsor)
        pf, pr = len(prior.edges.get(forward, ())), len(prior.edges.get(reverse, ()))
        # A withdrawn and rejoined backer still contributes just one focal-bill edge.
        focal = int(any(j[0] < cut for j in bill.backers[member]))
        cf, cr = current.earlier(forward, cut)-focal, current.earlier(reverse, cut)
        opportunities = bisect_left(current.sponsored.get(member, ()), cut)
        require(0 <= cf <= other_bills and 0 <= cr <= opportunities, "Invalid directional opportunities")
        stats["repeat"].append(int(pf + cf >= 1))
        ties["prior_forward"].append(ratio(pf, prior_n))
        ties["prior_reverse"].append(ratio(pr, own))
        ties["prior_mutual_share"].append(int(pf > 0 and pr > 0))
        ties["rolling_forward"].append(ratio(cf, other_bills))
        ties["rolling_reverse"].append(ratio(cr, opportunities))
        ties["rolling_mutual_share"].append(int(cf > 0 and cr > 0))
        # Strictly earlier than the focal join, even at a later checkpoint.
        before = [seq[i-1] for seq in (prior.edges.get(reverse, ()), current.edges.get(reverse, ()))
                  if (i := bisect_left(seq, d))]
        ties["reverse_before_join"].append(int(bool(before)))
        ties["reverse_within_90"].append(int(bool(before) and d-max(before) <= 90))
        ties["repeat_exchange_share"].append(int(pf+cf >= 2 and pr+cr >= 2))

    def mean(seq):
        return ratio(fsum(seq), len(seq))

    coalition = dict(recent_join_log=log1p(recent), post_intro_share=ratio(formed, n),
                     withdrawal_share=ratio(departed, n+departed), prior_coverage=ratio(len(stats["known"]), n),
                     prior_passage_mean=mean(stats["pass"]), prior_passage_max=max(stats["pass"], default=0.),
                     prior_cross_party_mean=mean(stats["cross"]), prior_reach_mean=mean(stats["reach"]),
                     prior_selectivity_mean=mean(stats["select"]), recurring_backer_share=mean(stats["repeat"]))
    return coalition, {k: mean(ties[k]) for k in GROUPS["reciprocity"]}


def active_at(bill, cut):
    active, departed = {}, 0
    for member, joins in bill.backers.items():
        live = [(d, p) for d, end, p in joins if d <= cut and (end is None or end > cut)]
        if live:
            active[member] = max(live)
        elif any(d <= cut for d, _, _ in joins):
            departed += 1
    return active, departed


def features(bill, cut, prior, current, leaders, titles):
    require(bill.intro <= cut, "Checkpoint before introduction")
    active, departed = active_at(bill, cut)
    coalition, reciprocity = network(bill, cut, active, departed, prior, current)
    values = dict(priority=priority(bill, cut, active, leaders, titles), schedule=schedule(bill, cut),
                  coalition=coalition, reciprocity=reciprocity)
    for group, keys in GROUPS.items():
        require(tuple(values[group]) == keys and all(isfinite(x) for x in values[group].values()),
                "Invalid feature schema " + group)
    return values, len(active)


def inputs():
    require(digest(ARCHIVES) == BULK_HASH and digest(ROLES) == ROLE_HASH, "Source pin mismatch")
    require(digest(QUERY) == QUERY_HASH, "Query source changed")
    items = {(r["congress"], r["bill_type"]): r for r in json.loads(ARCHIVES.read_bytes())["archives"]
             if 114 <= r["congress"] <= 119 and r["bill_type"] in ("hr", "s")}
    require(len(items) == 12, "Missing archive")
    pins = {ARCHIVES: BULK_HASH, ROLES: ROLE_HASH, QUERY: digest(QUERY), SOURCE: digest(SOURCE)}
    for (c, kind), item in items.items():
        require(item["name"] == f"BILLSTATUS-{c}-{kind}.zip", "Wrong archive")
        file = BULK/item["name"]
        require(digest(file) == item["sha256"], "Changed archive " + item["name"])
        pins[file] = item["sha256"]
    return {str(p): h for p, h in pins.items()}, items


def read_queries(stream):
    queries, seen = defaultdict(list), set()
    for line in stream:
        r = json.loads(line)
        require(set(r) == {"id", "stage", "checkpoint", "congress", "x"}, "Unexpected query keys")
        ident, stage, when, congress = (r[k] for k in ("id", "stage", "checkpoint", "congress"))
        match = IDENT.fullmatch(ident)
        require(match and int(match[3]) == congress and 115 <= congress <= 119 and stage in STAGES
                and (ident, stage) not in seen and isinstance(r["x"], dict), "Invalid query identity")
        require(f"{1787+2*congress}-01-03" <= when < f"{1789+2*congress}-01-03" and when <= CUTOFF
                and date.fromisoformat(when).isoformat() == when, "Invalid query date")
        seen.add((ident, stage))
        queries[ident].append((stage, when, r["x"].get("cosponsors")))
    require(seen, "No queries")
    return queries, len(seen)


def archive_bills(c, kind, item, audit):
    result = {}
    with ZipFile(BULK/item["name"]) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) == item["bills"], "Archive inventory mismatch")
        for name in names:
            b = parse(z.read(name), name, c, kind, audit)
            if b is not None:
                require(b.ident not in result, "Duplicate ID")
                result[b.ident] = b
    return result


def extract(lock):
    pins, items = inputs()
    require(sha256(json.dumps(pins, sort_keys=True).encode()).hexdigest() == lock, "Changed extraction inputs")
    with QUERY.open() as f:
        queries, count = read_queries(f)
    require(not any(OUT.iterdir()), "Destination not empty")
    leaders = defaultdict(list)
    for r in json.loads(ROLES.read_bytes())["intervals"]:
        leaders[r["kind"]].append((r["id"], day(r["start"]), day(r["end"])))
    previous, audit, inventory = {}, Counter(), {}
    groups, totals = defaultdict(Counter), Counter()
    dest = OUT/"rows.jsonl"
    with dest.open("x") as stream:
        for c in range(114, 120):
            titles, chamber = defaultdict(list), {}
            for kind in ("hr", "s"):
                bills = chamber[kind] = archive_bills(c, kind, items[c, kind], audit)
                inventory[f"{c}/{kind}"] = dict(xml=items[c, kind]["bills"], indexed=len(bills))
                for b in bills.values():
                    if b.title:
                        titles[b.kind, b.title].append(b)
                print(f"Indexed {c} {kind}, {len(bills)} records", flush=True)
            for kind in ("hr", "s"):
                current = Graph(chamber[kind].values(), day(f"{1789+2*c}-01-03"))
                for ident, b in chamber[kind].items():
                    cache = {}
                    for stage, when, active in sorted(queries.pop(ident, [])):
                        if when not in cache:
                            cache[when] = features(b, day(when), previous[kind], current, leaders[kind], titles)
                        values, size = cache[when]
                        if active is not None:
                            audit["active_crosschecks"] += 1
                            require(active == size, f"Cosponsor count discrepancy {ident} {when}")
                        row = dict(id=ident, stage=stage, checkpoint=when, **values)
                        stream.write(json.dumps(row, separators=(",", ":"), sort_keys=True, allow_nan=False)+"\n")
                        totals[f"{c}/{stage}"] += 1
                        for group, features_ in values.items():
                            for key, value in features_.items():
                                groups[group][key] += int(value != 0)
                previous[kind] = current
    require(not queries and sum(totals.values()) == count, "Missing requested bill " + str(next(iter(queries), "")))
    receipt = dict(version=VERSION, image=IMAGE, cutoff=CUTOFF, inputs=pins, input_lock=lock, code=pins[str(SOURCE)],
                   rules=RULES, groups=GROUPS, inventory=inventory, diagnostics=audit, nonzero=groups,
                   rows=count, by_congress_stage=totals, hashes={dest.name: digest(dest)}, roles=ROSTER_FILES,
                   fits=0, predictions=0, release_eligible=False)
    write(OUT/"manifest.json", receipt)
    print("Wrote", count, "rows", receipt["hashes"], flush=True)


def verify():
    pins, _ = inputs()
    manifest = json.loads((OUT/"manifest.json").read_bytes())
    require(manifest["inputs"] == pins and manifest["hashes"]["rows.jsonl"] == digest(OUT/"rows.jsonl"),
            "Input or output drift")
    with QUERY.open() as f:
        queries, size = read_queries(f)
    keys = {(ident, s, d) for ident, rows in queries.items() for s, d, _ in rows}
    require(size == manifest["rows"] == len(keys), "Count mismatch")
    with (OUT/"rows.jsonl").open() as f:
        for line in f:
            row = json.loads(line)
            keys.remove((row.pop("id"), row.pop("stage"), row.pop("checkpoint")))
            require(row.keys() == GROUPS.keys(), "Unexpected group")
            for group, names in GROUPS.items():
                require(set(row[group]) == set(names) and all(type(v) in (int, float) and isfinite(v)
                                                            for v in row[group].values()), "Bad feature record")
    require(not keys, "Incomplete feature output")
    print("Verified", size, "rows", digest(OUT/"manifest.json"))


def launch():
    pins, _ = inputs()
    lock = sha256(json.dumps(pins, sort_keys=True).encode()).hexdigest()
    command = ["docker", "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
               "--security-opt", "no-new-privileges"]
    for p in sorted(pins):
        command += ["--mount", f"type=bind,source={Path(p).resolve(strict=True)},target=/study/{p},readonly"]
    OUT.mkdir(parents=True, exist_ok=False)
    command += ["--mount", f"type=bind,source={OUT.resolve()},target=/study/{OUT}",
                IMAGE, str(SOURCE), "_inside", "--lock", lock]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("step", choices=("roles", "build", "verify", "_inside"))
    cli.add_argument("--lock")
    args = cli.parse_args()
    if args.step == "roles":
        roles()
    elif args.step == "build":
        launch()
    elif args.step == "verify":
        verify()
    else:
        extract(args.lock)
