"""Dated membership and election context for frozen priority queries. No fit or outcomes.

The context receipt documents every dated roster override. Primary rows encode
only elapsed U.S. House primary dates in the sponsor's state, never candidacy.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import re

QUERY = Path("data/priority-20261219/source/queries.jsonl")
MEMBERS = Path("data/stage-study/members.json")
PROJECTION = MEMBERS.parent / "projection3"
OUTPUT = Path("data/agenda-20261219/context")
FIRST = "2017-01-03"
CUTOFF = "2026-11-26"
PINS = {
    QUERY: "9c18b5bf9d73b8d27aa9491381f9d079516d9fa51b78dbfa4c68021ccb96afaf",
    MEMBERS: "98e46745929f8337897172ea228657bbe02272d456d517c89903ea4ccbab1f7d",
    PROJECTION / "index.json": "62e18e31972292dc53491e7993103a7c25db873eae0696e4fb610a2c65066dda",
}
GROUPS = {
    "margin": ("house_gap", "senate_gap", "house_sponsor_edge", "senate_sponsor_edge",
               "house_vacancies", "senate_vacancies", "house_unattached", "senate_tie",
               "sponsor_unattached", "sponsor_controls_both"),
    "election": ("midterm_year", "general_in_window", "midterm_in_window", "pre_midterm_90",
                 "post_midterm", "primary_covered", "state_primary_0_30", "state_primary_31_90"),
}
# Date sources and conflicts are recorded in the context receipt. Only these
# specific member-boundaries are adjusted. Never fill a generic service gap.
STARTS = {
    ("B001306", "2018-09-05"): "2018-09-04",  # Balderson
    ("C001128", "2022-06-07"): "2022-06-14",  # Conway
    ("A000380", "2023-11-07"): "2023-11-13",  # Amo
    ("M001228", "2023-11-21"): "2023-11-28",  # Maloy
    ("S001201", "2024-02-13"): "2024-02-28",  # Suozzi
    ("R000619", "2024-06-11"): "2024-06-25",  # Rulli
    ("M001229", "2024-09-18"): "2024-09-23",  # McIver
    ("L000605", "2024-11-05"): "2024-11-12",  # Lee Carter
    ("W000829", "2024-11-05"): "2024-11-12",  # Wied
}
ENDS = {
    ("C001092", "2019-10-01"): "2019-09-30",  # Collins
    ("N000181", "2022-01-03"): "2022-01-01",  # Nunes
    ("B001270", "2023-01-03"): "2022-12-09",  # Bass
    ("V000137", "2025-01-09"): "2025-01-10",  # Vance
    ("T000489", "2025-03-04"): "2025-03-05",  # Turner
    ("G000590", "2025-07-21"): "2025-07-20",  # Green
    ("S001157", "2026-04-21"): "2026-04-22",  # Scott
    # Successive terms held by the same sitting appointed senator. The
    # roster uses an inclusive final day on these four special-term splits.
    ("S001203", "2018-11-06"): "2018-11-07",
    ("H001079", "2018-11-27"): "2018-11-28",
    ("P000145", "2022-12-21"): "2022-12-22",
    ("M001244", "2026-11-03"): "2026-11-04",
}
# FEC Congressional Primary Dates, cross-checked against the separate FEC
# reporting calendar. Only regular House primary dates, no filing deadlines,
# runoffs, presidential or Senate-only dates. Each line aligns with STATES.
STATES = ("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY ME MD MA MI MN MS MO "
          "MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY").split()
PRIMARY_MMDD = {
    2018: ("0605 0821 0828 0522 0605 0626 0814 0906 0619 0828 0522 0811 0515 0320 0508 0605 0807 0522 0612 0626 0904 0807 0814 0605 0807 "
           "0605 0515 0612 0911 0605 0605 0626 0508 0612 0508 0626 0515 0515 0912 0612 0605 0802 0306 0626 0814 0612 0807 0508 0814 0821"),
    2020: ("0303 0818 0804 0303 0303 0630 0811 0915 0602 0818 0609 0808 0602 0317 0602 0602 0804 0623 0714 0602 0901 0804 0811 0310 0804 "
           "0602 0512 0609 0908 0707 0602 0623 0303 0609 0428 0630 0519 0602 0908 0609 0602 0806 0303 0630 0811 0623 0804 0609 0811 0818"),
    2022: ("0524 0816 0802 0524 0607 0628 0809 0913 0621 0823 0524 0813 0517 0628 0503 0607 0802 0517 0614 0719 0906 0802 0809 0607 0802 "
           "0607 0510 0614 0913 0607 0607 0823 0517 0614 0503 0628 0517 0517 0913 0614 0607 0804 0301 0628 0809 0621 0802 0510 0809 0816"),
    2024: ("0305 0820 0730 0305 0305 0625 0813 0910 0604 0820 0521 0810 0521 0319 0507 0604 0806 0521 0611 0514 0903 0806 0813 0312 0806 "
           "0604 0514 0611 0910 0604 0604 0625 0305 0611 0319 0618 0521 0423 0910 0611 0604 0801 0305 0625 0813 0618 0806 0514 0813 0820"),
    2026: ("0519,0811 0818 0721 0303 0602 0630 0811 0915 0616 0818 0519 0808 0519 0317 0505 0602 0804 0519 0609 0623 0901 0804 0811 0310 0804 "
           "0602 0512 0609 0908 0602 0602 0623 0303 0609 0505 0616 0519 0519 0909 0609 0602 0806 0303 0623 0811 0804 0804 0512 0811 0818"),
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as data:
        h = sha256()
        for chunk in iter(lambda: data.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def encoded(row):
    return (json.dumps(row, separators=(",", ":"), sort_keys=True, allow_nan=False) + "\n").encode()


def primaries():
    calendar = {}
    for year, row in PRIMARY_MMDD.items():
        entries = row.split()
        check(len(entries) == len(set(STATES)) == len(STATES) == 50, "State key coverage")
        for state, entry in zip(STATES, entries):
            days = tuple(date(year, int(v[:2]), int(v[2:])) for v in entry.split(","))
            check(days == tuple(sorted(set(days))) and all(3 <= d.month <= 9 for d in days), "Primary date")
            calendar[year, state] = days
    return calendar


PRIMARY = primaries()


def general(year):
    # First Tuesday strictly after the first Monday in November.
    second = date(year, 11, 2)
    return second + timedelta(days=(1 - second.weekday()) % 7)


def election(day, horizon, state):
    cycle = day.year + day.year % 2
    remaining = (general(cycle) - day).days
    mid = cycle % 4 == 2
    elapsed = [d for d in PRIMARY.get((day.year, state), ()) if d <= day]
    since = (day - max(elapsed)).days if elapsed else None
    return dict(midterm_year=int(day.year % 4 == 2), general_in_window=int(0 < remaining <= horizon),
                midterm_in_window=int(mid and 0 < remaining <= horizon),
                pre_midterm_90=int(mid and 0 <= remaining <= 90), post_midterm=int(mid and remaining < 0),
                primary_covered=int(state in STATES),
                state_primary_0_30=int(since is not None and since <= 30),
                state_primary_31_90=int(since is not None and 31 <= since <= 90))


def affiliation(bio, term, when):
    # Last segment begun by the day wins, including shared Manchin boundary.
    # Do not backfill the end-of-term party/caucus into an earlier segment.
    shifts = term.get("party_affiliations", [])
    if shifts:
        eligible = [s for s in shifts if s["start"] <= when <= s["end"]]
        check(eligible, "Uncovered party segment " + bio)
        segment = max(eligible, key=lambda s: s["start"])
    else:
        segment = term
    party = segment["party"]
    if bio == "V000133" and "2019-12-19" <= when < "2020-01-07":
        party = "Democrat"  # Official House change, later than public announcement.
    check(party in ("Democrat", "Republican", "Independent", "Libertarian"), "Unknown party")
    side = party if party in ("Democrat", "Republican") else segment.get("caucus")
    if bio == "K000401" and "2026-03-18" <= when < "2026-04-15":
        side = None  # Formal resignation through Republican reassignments.
    check(side in ("Democrat", "Republican", None), "Unknown caucus")
    return party[0], side[0] if side else "U"


def controller(chamber, dem, rep, when):
    if dem != rep:
        return "D" if dem > rep else "R"
    if chamber == "House":
        return "U"
    # Only observed tie control is Harris. Explicit terms prevent extrapolation.
    check(FIRST <= when <= CUTOFF, "VP out of range")
    return "D" if when < "2017-01-20" or "2021-01-20" <= when < "2025-01-20" else "R"


def census(terms, when):
    seats = {"House": Counter(), "Senate": Counter()}
    occupied, active = Counter(), set()
    for bio, term, start, end in terms:
        if not start <= when < end:
            continue
        chamber = term["chamber"]
        key = (chamber, term["state"], term["district"])
        occupied[key] += 1
        check(bio not in active and occupied[key] <= (1 if chamber == "House" else 2),
              f"Overlapping seat {key} on {when}")
        active.add(bio)
        party, side = affiliation(bio, term, when)
        seats[chamber]["party_" + party] += 1
        seats[chamber]["caucus_" + side] += 1
    result = {}
    for chamber, n in (("House", 435), ("Senate", 100)):
        rec = seats[chamber]
        d, r, u = (rec["caucus_" + k] for k in "DRU")
        check(d + r + u <= n and (chamber == "House" or not u), "Seat accounting")
        result[chamber] = dict(dem=rec["party_D"], rep=rec["party_R"], independent=rec["party_I"],
                               libertarian=rec["party_L"], caucus_d=d, caucus_r=r, unattached=u,
                               vacant=n-d-r-u, control=controller(chamber, d, r, when))
    return result


def seat_calendar(members):
    terms = []
    changes = {FIRST, "2017-01-20", "2020-01-07", "2021-01-20", "2025-01-20", "2026-03-18", "2026-04-15"}
    used = set()
    for bio, person in members.items():
        for t in person["terms"]:
            if t["delegate_or_commissioner"] or t["end"] <= FIRST or t["start"] > CUTOFF:
                continue
            opening, closing = (bio, t["start"]), (bio, t["end"])
            start, end = STARTS.get(opening, t["start"]), ENDS.get(closing, t["end"])
            if opening in STARTS:
                used.add(opening)
            if closing in ENDS:
                used.add(closing)
            check(start < end, "Empty term")
            terms.append((bio, t, start, end))
            changes.update((start, end))
            changes.update(a["start"] for a in t["party_affiliations"])
    check(used == set(STARTS) | set(ENDS), "Unused boundary override")
    days = {}
    day = date.fromisoformat(FIRST)
    while day.isoformat() <= CUTOFF:
        key = day.isoformat()
        if key in changes:
            snapshot = census(terms, key)
        days[key] = snapshot
        day += timedelta(days=1)
    return days


def margin(seats, side):
    h, s = seats["House"], seats["Senate"]
    house, senate = (c["caucus_d"] - c["caucus_r"] for c in (h, s))
    direction = {"D": 1, "R": -1, "U": 0}[side]
    return dict(house_gap=abs(house), senate_gap=abs(senate), house_sponsor_edge=direction*house,
                senate_sponsor_edge=direction*senate, house_vacancies=h["vacant"],
                senate_vacancies=s["vacant"], house_unattached=h["unattached"],
                senate_tie=int(senate == 0), sponsor_unattached=int(side == "U"),
                sponsor_controls_both=int(side != "U" and side == h["control"] == s["control"]))


def sponsors(pins):
    # Narrow the frozen projections to ID, sponsor and introduction only. No
    # deserialization of outcome-bearing fields or accesses to truth/results.
    index = json.loads((PROJECTION / "index.json").read_bytes())["files"]
    result = {}
    for c in range(115, 120):
        for kind in ("hr", "s"):
            path = PROJECTION / f"BILLSTATUS-{c}-{kind}.jsonl"
            pins[path] = index[path.name]
            check(digest(path) == pins[path], "Changed projection")
            with path.open("rb") as records:
                for line in records:
                    fields = dict(re.findall(rb'"(id|sponsor|intro)": "([a-zA-Z0-9-]+)"', line))
                    ident = fields[b"id"].decode()
                    check(ident.startswith(kind) and ident.endswith(f"-{c}") and ident not in result, "Bill key")
                    result[ident] = (fields.get(b"sponsor", b"").decode(), fields.get(b"intro", b"").decode())
    return result


def create(out):
    pins = PINS.copy()
    for path, pin in pins.items():
        check(digest(path) == pin, f"Input changed: {path}")
    members = json.loads(MEMBERS.read_bytes())
    seat_days, bills = seat_calendar(members), sponsors(pins)
    seen, sponsor_keys, counts, omitted, totals = set(), {}, defaultdict(Counter), Counter(), Counter()
    out.mkdir(parents=True, exist_ok=False)
    with (out / "seat-days.jsonl").open("xb") as f:
        for day, seats in seat_days.items():
            f.write(encoded(dict(day=day, **seats)))
    with QUERY.open("rb") as q, (out / "rows.jsonl").open("xb") as dest:
        for record in q:
            row = json.loads(record)
            check(set(row) == {"id", "stage", "checkpoint", "congress", "x"}, "Unexpected query")
            ident, stage, checkpoint = key = tuple(row[k] for k in ("id", "stage", "checkpoint"))
            check(key not in seen and checkpoint in seat_days, "Duplicate or invalid checkpoint")
            seen.add(key)
            day = date.fromisoformat(checkpoint)
            x = row["x"]
            bio, intro = bills[ident]
            check(intro == (day - timedelta(days=x["age_days"])).isoformat(), "Introduction drift")
            if ident not in sponsor_keys:
                matching = [t for t in members[bio]["terms"] if t["chamber"] == x["chamber"]
                            and t["start"] <= intro < t["end"]]
                check(len(matching) == 1, f"Sponsor term {ident}")
                t = matching[0]
                sponsor_keys[ident] = t["state"], affiliation(bio, t, intro)[1]
            state, side = sponsor_keys[ident]
            days = 14 if stage in ("short_intro", "short_committee") else 90
            m, e = margin(seat_days[checkpoint], side), election(day, days, state)
            check(tuple(m) == GROUPS["margin"] and tuple(e) == GROUPS["election"], "Schema drift")
            dest.write(encoded(dict(id=ident, stage=stage, checkpoint=checkpoint, margin=m, election=e)))
            counts[row["congress"]].update(dict(rows=1, **e, senate_tie=m["senate_tie"],
                                               sponsor_unattached=m["sponsor_unattached"]))
            if not e["primary_covered"]:
                omitted[state] += 1
            totals[stage] += 1
    check(len(seen) == 151673 and len(sponsor_keys) == 43867, "Coverage drift")
    manifest = dict(version="stage-agenda-context-v1", script_sha256=digest(Path(__file__)),
                    inputs={str(p): v for p, v in pins.items()}, rows=len(seen), bills=len(sponsor_keys),
                    seat_days=len(seat_days), groups=GROUPS, by_congress=counts, stages=totals,
                    primary_uncovered=omitted, primary_dates={f"{year}-{state}": [d.isoformat() for d in days]
                                                             for (year, state), days in PRIMARY.items()},
                    outputs={name: digest(out / name) for name in ("rows.jsonl", "seat-days.jsonl")})
    with (out / "manifest.json").open("x") as f:
        json.dump(manifest, f, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({k: v for k, v in manifest.items() if k not in ("primary_dates", "inputs")}, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    create(parser.parse_args().output)
