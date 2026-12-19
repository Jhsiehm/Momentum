"""Check the chair join, introduction endpoint and direct standardization from raw XML."""
import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
from fractions import Fraction
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
from xml.etree.ElementTree import fromstring
from zipfile import ZipFile


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def load(path):
    return json.loads(path.read_text())


def audit(out, archives, docs):
    for name, expected in load(out / "checksums.json").items():
        check(sha256((out / name).read_bytes()).hexdigest() == expected, name)
    mapping = load(docs / "2026-12-18-stage-chairs-by-year.json")
    changes = load(docs / "2026-12-18-stage-chair-transitions.json")
    by_day = {}
    for row in changes:
        d = date.fromisoformat(row["start"])
        while d.isoformat() <= row["end"]:
            pair = (d, row["code"])
            check(pair not in by_day, repr(pair))
            by_day[pair] = row["chair"]
            d += timedelta(days=1)
    recorded = load(out / "cases.json")
    summary = load(out / "summary.json")
    totals, strata = defaultdict(Counter), defaultdict(list)
    reasons, controls = Counter(), Counter()
    for c in range(115, 119):
        for prefix, chamber, code in (("hr", "House", "8000"), ("s", "Senate", "17000")):
            with ZipFile(archives / f"BILLSTATUS-{c}-{prefix}.zip") as archive:
                for filename in archive.namelist():
                    b = fromstring(archive.read(filename)).find("./bill")
                    n = b.findtext("number") or b.findtext("billNumber")
                    identity = f"{prefix}{n}-{c}"
                    saved = recorded.pop(identity)
                    d = date.fromisoformat(b.findtext("introducedDate"))
                    names = {e.text for e in b.findall("./sponsors/item//bioguideId")}
                    check(len(names) <= 1, identity + " ambiguous sponsor")
                    bid = next(iter(names), None)
                    refs = set()
                    for panel in b.findall("./committees/item") + b.findall("./committees/billCommittees/item"):
                        if panel.findtext("chamber") != chamber:
                            continue
                        for item in panel.findall("./activities/item"):
                            if (item.findtext("name", "").casefold() in {"referred to", "reported original measure"}
                                    and item.findtext("date", "").startswith(d.isoformat())):
                                refs.add(panel.findtext("systemCode", "").lower())
                    check(bid == saved["sponsor"] and sorted(refs) == saved["referrals"]
                          and d.isoformat() == saved["introduction"], identity + " source")
                    known = {key: by_day.get((d, key), mapping.get(str(d.year), {}).get(key)) for key in refs}
                    if bid and bid in known.values():
                        role = "Yes"
                        reason = "chair with partial coverage" if None in known.values() else "chair"
                    elif not bid:
                        role, reason = "Unknown", "no sponsor ID"
                    elif not refs:
                        role, reason = "Unknown", "no same-date origin referral"
                    elif None in known.values():
                        role = "Unknown"
                        reason = "date exclusion" if any((d, k) in by_day and by_day[d, k] is None
                                                        for k in refs) else "uncovered committee"
                    else:
                        role, reason = "No", "known nonchair"
                    check(saved["chair"] == role, identity + " join")
                    passage = min((date.fromisoformat(a.findtext("actionDate"))
                                   for a in b.findall("./actions/item")
                                   if a.findtext("sourceSystem/code") == "9" and a.findtext("actionCode") == code),
                                  default=None)
                    horizon = d + timedelta(days=90)
                    if b.findtext("title", "").casefold().startswith("reserved for"):
                        result = "reserved number"
                    elif passage and passage <= d:
                        result = "same day" if passage == d else "advanced already"
                    elif horizon >= date({115: 2019, 116: 2021, 117: 2023, 118: 2025}[c], 1, 3):
                        result = "short window"
                    else:
                        result = int(passage is not None and passage <= horizon)
                    check(result == saved["outcomes"]["intro"], identity + " endpoint")
                    controls["checked"] += 1
                    if isinstance(result, int):
                        controls["eligible"] += 1
                        reasons[reason] += 1
                        for period in ("All", str(c)):
                            totals[period, role]["n"] += 1
                            totals[period, role]["events"] += result
                        if role != "Unknown":
                            key = (str(c), chamber, b.findtext("sponsors/item/party") or "Unknown",
                                   "Year 1" if d.year == 1787 + 2*c else "Year 2",
                                   b.findtext("policyArea/name") or "Unassigned")
                            strata[key].append((identity, role, result))
    check(not recorded and controls["checked"] == summary["candidates"], "case coverage")
    rates = [r for r in load(out / "rates.json") if r["stage"] == "intro" and r["variable"] == "chair"]
    check(len(totals) == len(rates) == 15, "rate coverage")
    for row in rates:
        pair = totals[row["period"], row["level"]]
        check(row["events"] == pair["events"] and row["n"] == pair["n"]
              and isclose(row["rate"], pair["events"] / pair["n"]), "chair rate")
    unmatched = []
    for period in ("All", "115", "116", "117", "118"):
        result = summary["matched"][period]
        events, expected, missing, peers = [], [], [], []
        for key, items in strata.items():
            if period != "All" and key[0] != period:
                continue
            chair = [(i, y) for i, role, y in items if role == "Yes"]
            peer = [y for i, role, y in items if role == "No"]
            if not peer:
                missing.extend(i for i, _ in chair)
            elif chair:
                peers.extend(peer)
                for _, y in chair:
                    events.append(y)
                    expected.append(Fraction(sum(peer), len(peer)))
        if period == "All":
            unmatched = sorted(missing)
        for field, value in dict(matched=len(events), hits=sum(events), unmatched=len(missing),
                                 peers=len(peers), peer_hits=sum(peers), peer_expected=sum(expected),
                                 chair_rate=sum(events)/len(events), peer_rate=sum(expected)/len(events),
                                 difference=(sum(events)-sum(expected))/len(events)).items():
            check(isclose(result[field], value, abs_tol=1e-12, rel_tol=0), period + " " + field)
    return dict(controls=controls, reasons=reasons, unmatched=unmatched,
                counts={c + "_" + k: v for (c, k), v in totals.items()}, status="reconciled")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--archives", type=Path, default=Path("data/stage-bulk"))
    parser.add_argument("--docs", type=Path, default=Path("docs/operations/runs"))
    args = parser.parse_args()
    print(json.dumps(audit(args.out, args.archives, args.docs), indent=2, sort_keys=True))
