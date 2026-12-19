"""Build the 106th–119th daily organizational seat panel, without bill data.

Use chamber leadership history for control, not a majority inferred from seats.
Membership changes are end-of-day proxies. See the dated control receipt for
source disagreements, retrospective coverage and the definition of vacant.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import date, datetime, timedelta
from html import unescape
import json
from pathlib import Path
import re

if __package__:
    from . import agenda_context as prior
else:
    import agenda_context as prior

FIRST, LAST = "1999-01-03", "2026-12-10"
ROOT = Path("data/expanded-20261219")
SOURCES = ROOT / "control-sources"
OLD = Path("data/agenda-20261219")
PARTY = Path("data/stage-study/party-sources")
OLD_DAYS = OLD / "context/seat-days.jsonl"
OLD_PIN = "4a101d89533c6599f024d5358a637e2a005b78b6af2054204181df09b5c46dc0"
check, digest = prior.check, prior.digest
# Bulk terms recorded at the opening session instead of the regular term
# boundary. Ed Case was elected in a *special* election on January 4, 2003.
OPENINGS = {d: d[:4] + "-01-03" for d in (
    "1999-01-06", "2003-01-07", "2005-01-04", "2007-01-04",
    "2009-01-06", "2011-01-05", "2015-01-06")}
STARTS = {
    **prior.STARTS,
    ("C001055", "2003-01-07"): "2003-01-07",  # Case
    ("C001058", "2004-02-17"): "2004-02-24",  # Chandler
    ("T000465", "2007-10-16"): "2007-10-18",  # Tsongas
    ("F000454", "2008-03-08"): "2008-03-11",  # Foster
    ("S001175", "2008-04-08"): "2008-04-10",  # Speier
    ("Q000023", "2009-04-07"): "2009-04-21",  # Quigley
    ("G000559", "2009-11-03"): "2009-11-05",  # Garamendi
    ("O000169", "2009-11-03"): "2009-11-06",  # Owens
    ("D000611", "2010-05-22"): "2010-05-25",  # Djou
    ("G000560", "2010-06-08"): "2010-06-14",  # Graves
    ("A000369", "2011-09-13"): "2011-09-15",  # Amodei
    ("T000471", "2011-09-13"): "2011-09-15",  # Turner
    ("B001279", "2012-06-12"): "2012-06-19",  # Barber
    ("K000385", "2013-04-09"): "2013-04-11",  # Kelly
    ("S001195", "2013-06-04"): "2013-06-05",  # Smith
    ("M001192", "2013-11-16"): "2013-11-21",  # McAllister
    ("J000296", "2014-03-11"): "2014-03-13",  # Jolly
    ("C001102", "2014-06-24"): "2014-06-25",  # Clawson
    ("C001040", "1999-11-02"): "1999-11-04",  # Chafee
    ("M001141", "2000-07-24"): "2000-07-27",  # Miller
    ("C001056", "2003-01-07"): "2003-01-07",  # Cornyn, oath after adjournment
    ("M001153", "2003-01-07"): "2003-01-07",  # Lisa Murkowski, same
    ("W000437", "2007-12-31"): "2008-01-22",  # Wicker
    ("C001099", "2013-02-06"): "2013-02-07",  # Cowan
}
ENDS = {
    **prior.ENDS,
    ("G000365", "2002-11-29"): "2002-11-30",  # Gramm
    ("M001085", "2002-12-19"): "2002-12-02",  # Frank Murkowski
    ("G000561", "2010-11-14"): "2010-11-15",  # Goodwin
    ("M000249", "2005-01-03"): "2005-01-01",  # Matsui
    ("W000314", "2010-01-04"): "2010-01-03",  # Wexler
    ("A000014", "2010-03-01"): "2010-02-28",  # Abercrombie
    ("D000168", "2010-03-22"): "2010-03-21",  # Deal
    ("W000413", "2016-09-07"): "2016-09-06",  # Whitfield
    ("H001082", "2026-11-30"): "2026-11-27",  # Hern
    ("G000585", "2027-01-03"): "2026-12-03",  # Gomez
}
LEADERSHIP = {
    "house": {FIRST: "R", "2007-01-03": "D", "2011-01-03": "R",
              "2019-01-03": "D", "2023-01-03": "R"},
    "senate": {FIRST: "R", "2001-01-03": "D", "2001-01-20": "R",
               "2001-06-06": "D", "2003-01-03": "R", "2007-01-03": "D",
               "2015-01-03": "R", "2021-01-20": "D", "2025-01-03": "R"},
}
# Written separately from leadership and member counts. Official party labels,
# not caucuses. Unfilled = 100 - (party D + party R + independent).
SENATE_CHECKS = {
    "1999-01-06": (45,55,0), "2000-01-24": (45,55,0), "2000-07-27": (46,54,0),
    "2001-01-03": (50,50,0), "2001-01-20": (50,50,0), "2001-06-06": (50,49,1),
    "2002-01-23": (50,49,1), "2002-11-12": (49,49,2), "2003-01-07": (48,51,1),
    "2004-01-20": (48,51,1), "2005-01-04": (44,55,1), "2006-01-03": (44,55,1),
    "2007-01-04": (49,49,2), "2008-01-03": (49,49,2),
    "2009-01-06": (56,41,2), "2009-04-30": (57,40,2), "2009-07-07": (58,40,2),
    "2010-01-05": (58,40,2), "2010-02-04": (57,41,2), "2010-11-29": (56,42,2),
    "2011-01-05": (51,47,2), "2012-01-03": (51,47,2), "2013-01-03": (53,45,2),
    "2013-06-10": (52,46,2), "2013-10-31": (53,45,2), "2014-01-03": (53,45,2),
    "2015-01-06": (44,54,2), "2016-01-04": (44,54,2), "2017-01-03": (46,52,2),
    "2018-01-03": (47,51,2), "2019-01-03": (45,53,2), "2020-01-03": (45,53,2),
    "2020-12-02": (46,52,2), "2021-01-03": (46,51,2), "2021-01-20": (48,50,2),
    "2022-01-03": (48,50,2), "2023-01-03": (48,49,3), "2024-01-03": (48,49,3),
    "2024-05-31": (47,49,4), "2025-01-03": (45,53,2), "2026-01-03": (45,53,2),
}


def control(chamber, day):
    check(FIRST <= day <= LAST, "Outside control history")
    schedule = LEADERSHIP[chamber]
    return schedule[max(d for d in schedule if d <= day)]


def aligned(bio, term, day):
    if bio == "S000606" and "1999-07-13" <= day < "1999-11-01":
        return "I", "U"  # Smith, no verified independent conference assignment
    party, side = prior.affiliation(bio, term, max(day, term["start"]))
    if bio == "G000280" and party == "I":
        side = "R"  # Goode
    return party, side


def effective_terms(members):
    terms, used = [], set()
    for bio, member in members.items():
        for t in member["terms"]:
            if t["delegate_or_commissioner"] or t["end"] <= FIRST or t["start"] > LAST:
                continue
            if (bio, t["start"]) == ("C001056", "2002-11-30"):
                # His unexpired appointment ended before he took the oath.
                used.add((bio, t["start"]))
                continue
            a, b = (bio, t["start"]), (bio, t["end"])
            start = STARTS.get(a, OPENINGS.get(t["start"], t["start"]))
            end = ENDS.get(b, t["end"])
            if a in STARTS:
                used.add(a)
            if b in ENDS:
                used.add(b)
            check(start < end, f"Empty term {bio}")
            terms.append((bio, t, start, end))
    check(used == set(STARTS) | set(ENDS) | {("C001056", "2002-11-30")}, "Unused override")
    return terms


def census(terms, day):
    counts = {"house": Counter(), "senate": Counter()}
    seats, persons = Counter(), set()
    for bio, t, start, end in terms:
        if not start <= day < end:
            continue
        chamber = t["chamber"].lower()
        key = chamber, t["state"], t["district"] if chamber == "house" else None
        seats[key] += 1
        check(bio not in persons and seats[key] <= (1 if chamber == "house" else 2),
              f"Conflicting service {day} {bio} {key}")
        persons.add(bio)
        party, side = aligned(bio, t, day)
        counts[chamber]["party_" + party] += 1
        counts[chamber][side] += 1
    result = {}
    for chamber, total in (("house", 435), ("senate", 100)):
        ct = counts[chamber]
        d, r, u = (ct[k] for k in "DRU")
        occupied = d + r + u
        check(occupied <= total and occupied == sum(ct["party_" + k] for k in "DRIL"),
              f"Seat accounting {day} {chamber}")
        fields = dict(d=d, r=r, control=control(chamber, day), party_d=ct["party_D"],
                      party_r=ct["party_R"], independent=ct["party_I"], libertarian=ct["party_L"],
                      unattached=u, vacant=total-occupied, tie=int(d == r),
                      full_tie=int(d == r and d + r == total))
        result.update({chamber + "_" + k: v for k, v in fields.items()})
    return result


def calendar(terms):
    changes = {FIRST, "1999-07-13", "1999-11-01", "2020-01-07", "2026-03-18", "2026-04-15"}
    changes.update(d for entries in LEADERSHIP.values() for d in entries)
    for _, t, start, end in terms:
        changes.update([start, end])
        changes.update(a["start"] for a in t.get("party_affiliations", []))
    rows = {}
    d = date.fromisoformat(FIRST)
    while d.isoformat() <= LAST:
        key = d.isoformat()
        if key in changes:
            row = census(terms, key)
        rows[key] = row
        d += timedelta(days=1)
    return rows


def html_text(file):
    return " ".join(unescape(re.sub("<[^>]*>", " ", file.read_text(encoding="utf-8"))).split())


def check_anchors(days):
    # Read the House historian's election returns including members who
    # didn't ultimately take office. Compare without forcing agreement.
    house = html_text(PARTY / "house.html")
    checks = {"house_election": [], "senate_session": []}

    def anchor(label, chamber, day, official):
        actual = [days[day][chamber+"_"+k] for k in ("party_d", "party_r", "independent")]
        checks[label].append({"day": day, "official": list(official), "computed": actual,
                              "match": list(official) == actual})

    for c in range(106,120):
        row = re.search(rf"{c}th \(\d{{4}}[–-]\d{{4}}\) 435 (?:[56] )?(\d{{3}}) (\d{{3}}) "
                        r"(?:Independent \((\d)\)|0)", house)
        check(row, f"House election anchor {c}")
        anchor("house_election", "house", f"{1787+2*c}-01-03",
               tuple(int(x or 0) for x in row.groups()))
    for day, official in SENATE_CHECKS.items():
        anchor("senate_session", "senate", day, official)
    return checks


def check_history(terms):
    # Date multiplicities, not name string matching. Omit dates outside the
    # term, nonvoting Puerto Rico, and Grimm, who was never sworn in.
    result = {}
    for which, ix, pattern in (("starts", 2, r"oath of [Oo]ffice on "),
                               ("ends", 3, r"(?:resigned|died|expelled).{0,55}?")):
        computed, reported = Counter(), Counter()
        for c in range(106,120):
            low, high = f"{1787+2*c}-01-03", f"{1789+2*c}-01-03"
            path = (SOURCES / f"house-{c}.html" if c < 115 else OLD / "context-sources" /
                    ("house-history-119.html" if c == 119 else f"house-{c}.html"))
            page = html_text(path).split("1st Session", 1)[1]
            for part in re.findall(pattern+r"([A-Za-z]+ \d+, \d{4})", page):
                key = str(datetime.strptime(part, "%B %d, %Y").date())
                if low < key < high and key <= LAST and not (
                        ix == 3 and key in ("2015-01-05", "2025-01-01")):
                    reported[key] += 1
            computed.update(t[ix] for t in terms if t[1]["chamber"] == "House"
                            and low < t[ix] < high and t[ix] <= LAST)
        result[which] = dict(computed=sum(computed.values()), reported=sum(reported.values()),
                             shared=sum((computed & reported).values()),
                             computed_only=dict(computed-reported), reported_only=dict(reported-computed))
    return result


def check_senators(terms, members):
    """Surname and nearby recorded date, excluding same-person continuations."""
    new = html_text(OLD / "context-sources/senate.html") + " " + html_text(SOURCES / "senate-appointments.html")
    starts = {(b, s) for b, t, s, d in terms if t["chamber"] == "Senate"}
    ends = {(b, d) for b, t, s, d in terms if t["chamber"] == "Senate"}
    result = {}
    for kind, boundaries in (("starts", starts - ends), ("ends", ends - starts)):
        checks = []
        for bio, t, start, end in terms:
            when = start if kind == "starts" else end
            if t["chamber"] != "Senate" or not FIRST < when <= LAST or when[5:] == "01-03":
                continue
            if (bio, when) not in boundaries:
                continue
            text = new if kind == "starts" else html_text(SOURCES / ("senate-" + t["state"] + ".html"))
            d = date.fromisoformat(when)
            month = d.strftime("%B")
            prefixes = {month, month[:3], month[:3] + "."}
            if month == "September":
                prefixes.add("Sept.")
            dates = [f"{m} {d.day}, {d.year}" for m in prefixes]
            name = members[bio]["name"].replace(" III", "").replace(" Jr.", "").strip().split()[-1].strip(",")
            ok = any(name.casefold() in text[max(0, hit.start()-85):hit.start()].casefold()
                     for stamp in dates for hit in re.finditer(re.escape(stamp), text))
            checks.append(dict(day=when, bioguide=bio, state=t["state"], match=ok))
        result[kind] = sorted(checks, key=lambda row: (row["day"], row["bioguide"]))
    return result


def check_previous(days):
    check(digest(OLD_DAYS) == OLD_PIN, "Prior seat panel digest")
    fields = dict(caucus_d="d", caucus_r="r", dem="party_d", rep="party_r")
    seen, differences = set(), []
    for line in OLD_DAYS.read_bytes().splitlines():
        old = json.loads(line)
        key = old.pop("day")
        check(key not in seen, "Duplicate prior date")
        seen.add(key)
        for chamber, values in old.items():
            for old_name, value in values.items():
                k = chamber.lower() + "_" + fields.get(old_name, old_name)
                if value != days[key][k]:
                    differences.append([key, k, value, days[key][k]])
    check(seen == {day for day in days if prior.FIRST <= day <= prior.CUTOFF}, "Prior coverage")
    return {"days": len(seen), "differences": differences}


def run(output):
    check(digest(prior.MEMBERS) == prior.PINS[prior.MEMBERS], "Service roster digest")
    members = json.loads(prior.MEMBERS.read_bytes())
    terms = effective_terms(members)
    days = calendar(terms)
    sources = [prior.MEMBERS, OLD_DAYS, PARTY / "house.html", PARTY / "senate.html",
               PARTY / "control.html", OLD / "context-sources/senate.html",
               *sorted((OLD / "context-sources").glob("house*.html")),
               *sorted(SOURCES.glob("*.html")), SOURCES / "senate-list.pdf"]
    checks = check_anchors(days)
    checks["house_history"] = check_history(terms)
    checks["senate_history"] = check_senators(terms, members)
    checks["prior_overlap"] = check_previous(days)
    manifest = dict(first=FIRST, last=LAST, days=len(days), service_intervals=len(terms),
                    checks=checks, inputs={str(p): digest(p) for p in sources},
                    code={Path(p).name: digest(Path(p)) for p in (__file__, prior.__file__)},
                    congresses={})
    for c in range(106,120):
        data = [r for day,r in days.items() if f"{1787+2*c}-01-03" <= day < f"{1789+2*c}-01-03"]
        summary = {"days": len(data)}
        for ch in ("house", "senate"):
            diff = [r[ch+"_d"] - r[ch+"_r"] for r in data]
            summary[ch] = dict(min_abs_gap=min(map(abs,diff)), max_abs_gap=max(map(abs,diff)),
                               ties=diff.count(0), full_ties=sum(r[ch+"_full_tie"] for r in data),
                               vacancy_days=sum(r[ch+"_vacant"] > 0 for r in data),
                               opposing_plurality=sum(n != 0 and ("D" if n > 0 else "R") != r[ch+"_control"]
                                                      for n, r in zip(diff, data)))
        manifest["congresses"][str(c)] = summary
    output.mkdir(exist_ok=False, parents=True)
    with (output / "days.tsv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["day", *days[FIRST]], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for day,row in days.items():
            writer.writerow(dict(day=day, **row))
    manifest["days_sha256"] = digest(output / "days.tsv")
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    print(json.dumps({"days": len(days), "sha256": manifest["days_sha256"], "last_day": days[LAST]}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "control")
    run(parser.parse_args().output)
