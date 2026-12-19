"""Outcome-free raw-source replay for expanded Senate notice evidence, 108th–119th.

The sole project dependency is the earlier independent audit's public vocabulary,
HTML text reader, byte validation and TSV helper. No extraction or model imports.
"""
from calendar import month_name
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date, datetime, timedelta
from pathlib import Path
from xml.etree import ElementTree
import argparse
import json
import re

if __package__:
    from . import review_agenda_senate as prior
else:
    import review_agenda_senate as prior


CHECKER = Path("scripts/review_agenda_senate.py")
BASE = Path("data/expanded-20261219/senate")
OLD = Path("data/agenda-20261219/senate/raw")
LEGACY = Path("docs/operations/runs/2026-12-19-stage-agenda/senate")
INVENTORY = BASE.parent/"actions/inventory.tsv"
check, table, sha = prior.check, prior.table, prior.digest
START, END = date(2003, 1, 3), date(2026, 12, 9)
ONE = timedelta(days=1)
BODIES = {
    **prior.PANELS, **{v: k for k, v in prior.CODES.items()},
    "Budget": "ssbu00", "Judiciary": "ssju00", "Ethics": "slet00", "Governmental Affairs": "ssga00",
    "Joint Economic Committee": "jsec00", "Joint Committee on the Library": "jslc00",
    "Joint Committee on Printing": "jspr00", "Joint Committee on Taxation": "jstx00",
    "Commission on Security and Cooperation in Europe": "jcse00",
    "United States Senate Caucus on International Narcotics": "scnc00",
}
MONTHS = {m.upper() for m in month_name if m}
ANCHOR = re.compile(r"^(?:(?:Special |Select )?Committee on |Conferees|Commission on |Joint |United States Senate Caucus )")
PUNCTUATED = re.compile(r"(?<![.\w])(S|H\.\s*R)\.\s*([1-9]\d{0,4})\b(?!\.\d)", re.I)
LOOSE = re.compile(r"(?<![.\w])(S|H\.?\s*R)\.?\s*([1-9]\d{0,4})\b(?!\.\d)", re.I)


def term(d):
    return next(c for c in range(108, 121) if date(1787+2*c, 1, 3) <= d < date(1789+2*c, 1, 3))


def rank(event):
    return sha(("expanded-senate-check-v1\t"+event).encode())


def raw_dir(d):
    return OLD if date(2017, 1, 3) <= d <= date(2026, 11, 25) else BASE/"raw"


def read_metadata(rec):
    key = rec["key"].rsplit(".", 1)[0]
    day = date.fromisoformat(key)
    src = raw_dir(day)
    check(rec["url"] == f"https://www.govinfo.gov/metadata/pkg/CREC-{day}/mods.xml", "Package locator")
    check(rec == json.loads((src/(key+".json")).read_bytes()), "Metadata drift "+key)
    body = prior.document(src, rec)
    if rec["http"] == 302:
        header = (src/(rec["key"]+".headers")).read_text(errors="replace").lower()
        return day, None, [], "location: https://www.govinfo.gov/error" in header
    check(rec["http"] == 200 and not rec["code"], "Issue access "+key)
    package = ElementTree.fromstring(body)
    check(package.findtext("./{*}originInfo/{*}dateIssued") == key, "Wrong issue day")
    created = date.fromisoformat(package.findtext("./{*}recordInfo/{*}recordCreationDate")[:10])
    names = [x.attrib["ID"][3:] for x in package.findall("./{*}relatedItem")
             if x.get("type") == "constituent" and
             x.findtext("./{*}titleInfo/{*}title", "").strip().upper() == "SENATE COMMITTEE MEETINGS"]
    return day, created, names, False


def heading_day(header, issue):
    """Use the calendar for the issue year. Handle December notices for January explicitly."""
    try:
        if "," in header:
            return datetime.strptime(header, "%B %d, %Y").date()
        year = issue.year + int(issue.month == 12 and header.startswith("JANUARY "))
        return datetime.strptime(header+" "+str(year), "%B %d %Y").date()
    except ValueError:
        return None


def section(lines, issue, counts):
    """Identify spans by independent heading positions, then normalize text inside each span."""
    headers = [i for i, s in enumerate(lines) if s.strip() == "MEETINGS SCHEDULED"]
    if len(headers) != 1:
        counts["no_header"] += 1
        return
    start, stop = headers[0]+1, len(lines)
    days, nodes, borders = {}, {}, {stop}
    for i in range(start, stop):
        line = lines[i]
        text = line.strip()
        if text.startswith(("CANCELLATION", "CANCELATION", "POSTPONEMENT", "CHANGE", "RESCHEDUL",
                            "MEETINGS CANCEL")):
            borders.add(i)
            break
        if text.partition(" ")[0] in MONTHS and re.fullmatch(r"[A-Z]{3,9} +[0-9]{1,2}(?:, *[0-9]{4})?", text):
            days[i] = heading_day(text, issue)
            borders.add(i)
        elif 5 <= len(line)-len(line.lstrip()) <= 8:
            if text in BODIES:
                borders.add(i)
                nodes[i] = (BODIES[text], len(nodes)+1)
            elif ANCHOR.match(text):
                borders.add(i)
                counts["other_body_boundaries"] += 1
    for i, (panel, ordinal) in nodes.items():
        previous = [p for p in days if p < i]
        if not previous or not days[max(previous)]:
            counts["missing_date"] += 1
            continue
        end = min(j for j in borders if j > i)
        d = days[max(previous)]
        body = " ".join(" ".join(lines[i+1:end]).split())
        if not body or re.search(r"\b(?:cancell?ed|postponed|rescheduled)\b", body, re.I):
            counts["empty_or_withdrawn"] += 1
            continue
        if not 0 < (d-issue).days <= 60 or term(issue) != term(d):
            counts["outside_window"] += 1
            continue
        yield i+1, end, ordinal, d, panel, body


def references(text, c, pattern=PUNCTUATED):
    return {("s" if m[1].upper() == "S" else "hr")+m[2]+"-"+str(c) for m in pattern.finditer(text)}


def mixed_parts(text, c, inventory):
    parts = re.split(r"\bfollowed by\b", text, flags=re.I, maxsplit=1)
    if len(parts) != 2 or not parts[0].lower().startswith("business meeting"):
        return None
    if re.search(r"\bhearings?\b", parts[0], re.I) or not re.search(r"\bhearings?\b", parts[1], re.I):
        return None
    a, b = [references(s, c) & inventory for s in parts]
    return dict(business_only=sorted(a-b), hearing_only=sorted(b-a), both_parts=sorted(a & b))


def agenda_kind(body):
    words = " "+" ".join(re.sub(r"[^a-z0-9]+", " ", body.lower()).split())+" "
    if " markup " in words or " mark up " in words:
        return "markup"
    return "hearing" if " hearing " in words or " hearings " in words else "other"


def review():
    manifest = json.loads((BASE/"manifest.json").read_bytes())
    for key, h in manifest["hashes"].items():
        check(sha((BASE/key).read_bytes()) == h, "Changed export "+key)
    check(sha(INVENTORY.read_bytes()) == manifest["inventory"], "Inventory digest")
    inventory = {r["id"] for r in table(INVENTORY)}
    intro = {r["id"]: r["intro"] for r in table(INVENTORY)}
    panels, links = Counter(), Counter()
    events, groups, pools = {}, defaultdict(list), defaultdict(list)
    by_c = defaultdict(Counter)
    for r in table(BASE/"entries.tsv"):
        key = r["event"]
        check(key not in events, "Duplicate event")
        events[key] = r
        groups[key.split("#")[0]].append(r)
        fields = r["available"], r["meeting"], r["kind"], key
        panels[(r["panel"], *fields)] += 1
        c = term(date.fromisoformat(r["issue"]))
        b = by_c[c]
        b["panels"] += 1
        b["v2_panels"] += int("#v2-" in key)
        if r["bills"] == "NA":
            continue
        pools[c, r["kind"]].append(key)
        b["named_events"] += 1
        b["v2_named_events"] += int("#v2-" in key)
        for ident in r["bills"].split("|"):
            links[(ident, *fields)] += 1
            b["links"] += 1
            b["v2_links"] += int("#v2-" in key)
            b["before_intro"] += int(r["available"] < intro[ident])
            b["short_lead_links"] += int((date.fromisoformat(r["meeting"])-date.fromisoformat(r["available"])).days < 2)
    check(manifest["rows"] == len(events) and manifest["named"] == len(links), "Manifest totals")
    for name, expected in (("panels", panels), ("notices", links)):
        actual = Counter(tuple(r.values()) for r in table(BASE/(name+".tsv")))
        check(actual == expected and set(actual.values()) == {1}, "Crosswalk "+name)
        before = {tuple(r.values()) for r in table(LEGACY/(name+".tsv"))}
        check(before.issubset(actual), "Prior archive "+name)
    legacy = {r["event"]: r for r in table(LEGACY/"entries.tsv")}
    check(all(events[k] == v for k, v in legacy.items()), "Legacy IDs")
    chosen, counts = set(), {}
    for c in range(108, 120):
        for kind in ("hearing", "markup", "other"):
            candidates = sorted(pools[c, kind], key=rank)
            chosen.update(candidates[:2])
            counts[str(c)+"/"+kind] = len(candidates)
    evidence = json.loads((BASE/"sources.json").read_bytes())
    meta = {r["key"].rsplit(".", 1)[0]: r for r in evidence}
    check(len(meta) == len(evidence), "Repeated capture keys")
    days = [START+timedelta(days=t) for t in range((END-START).days+1)]
    issues = [meta[str(d)] for d in days if d.weekday() in (0, 2)]
    expected = set()
    selected, errors, missed, weak, mixed, suppressed, shortfalls = [], [], [], [], [], {}, []
    with ProcessPoolExecutor(max_workers=3) as pool:
        for issue, created, articles, redirected in pool.map(read_metadata, issues, chunksize=4):
            expected.add(str(issue))
            c = term(issue)
            b = by_c[c]
            b["issues"] += 1
            if created is None:
                b["redirects"] += 1
                b["error_redirects"] += int(redirected)
                continue
            b["success"] += 1
            b["no_article"] += int(not articles)
            available = max(issue+ONE, created)
            for key in articles:
                expected.add(key)
                article = meta[key]
                src = raw_dir(issue)
                check(article == json.loads((src/(key+".json")).read_bytes()), "Article metadata "+key)
                check(article["url"] == f"https://www.govinfo.gov/content/pkg/CREC-{issue}/html/{key}.htm" and
                      article["http"] == 200 and not article["code"], "Bad article "+key)
                body = prior.document(src, article)
                b["articles"] += 1
                b["lag_over_30_days"] += int((created-issue).days > 30)
                b["lag_over_7_days"] += int((created-issue).days > 7)
                lines = "".join(prior.Text(body).body).splitlines()
                located = defaultdict(list)
                for line1, line2, seq, meeting, panel, text in section(lines, issue, b):
                    proof = sha(text.encode())
                    kind = agenda_kind(text)
                    ids = references(text, c)
                    keep = sorted(ids & inventory)
                    loc = dict(issue=str(issue), created=str(created), available=str(available), meeting=str(meeting),
                               congress=c, panel=panel, kind=kind, ids=keep, lines=[line1, line2],
                               normalized_text_sha256=proof, article=article["url"], article_sha256=article["sha256"],
                               package=meta[str(issue)]["url"], package_sha256=meta[str(issue)]["sha256"])
                    if meeting <= available:
                        b["no_lead"] += 1
                        b["no_lead_citations"] += len(ids)
                        if keep:
                            token = rank(f"{key}@{line1}")
                            if c not in suppressed or token < suppressed[c]["rank_sha256"]:
                                suppressed[c] = dict(loc, rank_sha256=token)
                        continue
                    extra = (references(text, c, LOOSE) & inventory)-ids
                    if extra:
                        weak.append(dict(article=key, lines=[line1, line2], potential_ids=sorted(extra)))
                    located[(proof, panel, str(meeting))].append((loc, seq, text))
                for item in groups.pop(key, []):
                    event = item["event"]
                    match = (item["text_sha256"], item["panel"], item["meeting"])
                    if not located[match]:
                        errors.append(dict(event=event, reason="absent or mismatched text, panel or day"))
                        continue
                    loc, seq, text = located[match].pop(0)
                    diffs = [k for k in ("issue", "available", "kind") if loc[k] != item[k]]
                    if ("|".join(loc["ids"]) or "NA") != item["bills"]:
                        diffs.append("bills")
                    if event not in legacy and event != f"{key}#v2-{seq}":
                        diffs.append("new event ordinal")
                    if diffs:
                        errors.append(dict(event=event, reason=diffs, raw=loc))
                    parts = mixed_parts(text, c, inventory) if loc["ids"] and loc["kind"] == "hearing" else None
                    if parts:
                        mixed.append(dict(event=event, **parts))
                    if event in chosen:
                        selected.append(dict(loc, event=event, rank_sha256=rank(event), mixed_agenda=parts,
                                             matched=not bool(diffs)))
                for remainder in located.values():
                    missed.extend(r[0] for r in remainder)
    check(set(meta) == expected and not groups, "Unaccounted issue or article")
    for name, n in counts.items():
        if n < 2:
            shortfalls.append({"stratum": name, "unavailable": 2-n})
    discrepancies = []
    for c, stats in by_c.items():
        recorded = manifest["counts"][str(c)]
        for a, b in (("panels", "meetings"), ("links", "named"), ("issues", "attempts"),
                     ("no_lead", "no_lead"), ("no_lead_citations", "names_without_lead")):
            if stats[a] != recorded.get(b, 0):
                discrepancies.append(dict(congress=c, item=a, observed=stats[a], reported=recorded.get(b, 0)))
    return dict(method="Two lowest SHA256('expanded-senate-check-v1' + tab + event) by Congress and named kind. "
                       "One negative control per Congress by the same key using article@one-based-heading-line.",
                inputs={**manifest["hashes"], "manifest": sha((BASE/"manifest.json").read_bytes()),
                        "inventory": manifest["inventory"], "audit_helpers": sha(CHECKER.read_bytes())},
                script_sha256=sha(Path(__file__).read_bytes()), groups=by_c, total=dict(sum(by_c.values(), Counter())),
                distinct_bills=len({r[0] for r in links}), distinct_bill_meeting_days=len({(r[0], r[2]) for r in links}),
                pools=counts, requested=72, sampled=len(chosen), missing_slots=shortfalls,
                sample=sorted(selected, key=lambda r: (r["congress"], r["kind"], r["rank_sha256"])),
                unmatched_selected=sorted(chosen-{s["event"] for s in selected}), no_lead_controls=suppressed,
                candidate_count_differences=discrepancies, mixed_entries=mixed, all_entry_errors=errors,
                unmatched_raw_entries=missed, loose_citation_candidates=weak, predictive_test=False, fits=0)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    result = review()
    with args.output.open("x") as out:
        json.dump(result, out, allow_nan=False, indent=2, sort_keys=True)
        out.write("\n")
    print(result["total"], len(result["sample"]), len(result["all_entry_errors"]),
          len(result["unmatched_raw_entries"]), result["candidate_count_differences"])
