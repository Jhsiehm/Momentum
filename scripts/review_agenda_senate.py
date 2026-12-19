"""Outcome-free independent trace of committee notices to congressional issue metadata and text."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime, timedelta
import gzip
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from xml.etree import ElementTree

SOURCES = Path("data/agenda-20261219/senate")
BILLS = Path("data/priority-20261219/source/inventory.tsv")
CODES = {
    "ssaf00": "Agriculture, Nutrition, and Forestry", "ssap00": "Appropriations",
    "ssas00": "Armed Services", "ssbk00": "Banking, Housing, and Urban Affairs",
    "ssbu00": "the Budget", "sscm00": "Commerce, Science, and Transportation",
    "sseg00": "Energy and Natural Resources", "ssev00": "Environment and Public Works",
    "ssfi00": "Finance", "ssfr00": "Foreign Relations", "sshr00": "Health, Education, Labor, and Pensions",
    "ssga00": "Homeland Security and Governmental Affairs", "ssju00": "the Judiciary",
    "ssra00": "Rules and Administration", "sssb00": "Small Business and Entrepreneurship",
    "ssva00": "Veterans' Affairs", "slia00": "Indian Affairs", "slin00": "Intelligence", "spag00": "Aging",
}
PANELS = {("Select " if k=="slin00" else "Special " if k=="spag00" else "")
          + "Committee on " + v: k for k, v in CODES.items()}
STRATA = ("hearing", "markup", "other")


def check(ok, what):
    if not ok:
        raise ValueError(what)


def digest(raw):
    return sha256(raw).hexdigest()


def table(path):
    with path.open() as f:
        yield from csv.DictReader(f, delimiter="\t", strict=True)


def term(day):
    return next(c for c in range(115, 120) if date(1787+2*c, 1, 3) <= day < date(1789+2*c, 1, 3))


class Text(HTMLParser):
    def __init__(self, raw):
        super().__init__()
        self.body = []
        self.feed(raw.decode("utf-8", "replace"))
        self.close()

    def handle_data(self, data):
        self.body.append(data)


def document(archive, rec):
    raw = gzip.decompress((archive/(rec["key"]+".gz")).read_bytes())
    check(digest(raw) == rec["sha256"] and len(raw) == rec["bytes"], "Wrong raw bytes")
    return raw


def scan(raw, issue):
    # Index independently by the hash of each complete entry's whitespace-
    # normalized body. No lookup based on the producer's chosen event ordinal.
    lines = "".join(Text(raw).body).splitlines()
    headers = [i for i, s in enumerate(lines) if s.strip() == "MEETINGS SCHEDULED"]
    if len(headers) != 1:
        return {}, 0
    header = headers[0]
    days, starts, other, pos = {}, {}, set(), 0
    endings = {len(lines)}
    for i in range(header+1, len(lines)):
        s = lines[i].strip()
        if not s:
            continue
        if s.startswith(("CHANGES", "CANCEL", "POSTPONEMENT", "RESCHEDUL", "MEETINGS CANCEL")):
            endings.add(i)
            break
        if re.fullmatch(r"[A-Z]{3,9} +[0-9]{1,2}(?:, *[0-9]{4})?", s):
            try:
                d = datetime.strptime(s if "," in s else s+", "+str(issue.year), "%B %d, %Y").date()
                if d.month == 1 and issue.month == 12 and "," not in s:
                    d = d.replace(year=d.year+1)
                days[i] = d
                endings.add(i)
            except ValueError:
                pass
        indent = len(lines[i])-len(lines[i].lstrip())
        if 5 <= indent <= 8 and s in PANELS:
            pos += 1
            starts[i] = (PANELS[s], pos)
            endings.add(i)
        elif 5 <= indent <= 8 and s.startswith(("Commission on ", "Joint Economic Committee", "Joint Committee on ", "Joint Select Committee on ",
                                               "United States Senate Caucus ", "Conferees")):
            other.add(i)
            endings.add(i)
    result = defaultdict(list)
    for i, (code, number) in starts.items():
        end = min(j for j in endings if j > i)
        previous = [j for j in days if j < i]
        if not previous:
            continue
        body = " ".join(" ".join(lines[i+1:end]).split())
        meeting = days[max(previous)]
        result[digest(body.encode())].append((i, end, code, number, meeting, body))
    return result, len(other)


def trace(entry, located, meta, article, available, inventory):
    event = entry["event"]
    index = int(event.split("#")[1])
    items = located.get(entry["text_sha256"], ())
    exact = [x for x in items if x[3] == index]
    check(len(exact) == 1, f"Cannot locate entry in raw document {event}")
    begin, end, panel, _, meeting, body = exact[0]
    issue = date.fromisoformat(entry["issue"])
    congress = term(issue)
    check(term(meeting) == congress and 0 < (meeting-issue).days <= 60 and available < meeting,
          f"Invalid date interval {event}")
    check([str(available), str(meeting), panel] == [entry[k] for k in ("available", "meeting", "panel")],
          f"Committee or day mismatch {event}")
    words = re.sub(r"[^a-z0-9]+", " ", body.lower()).split()
    kind = "other"
    if "hearing" in words or "hearings" in words:
        kind = "hearing"
    if "markup" in words or " mark up " in " "+" ".join(words)+" ":
        kind = "markup"
    check(kind == entry["kind"], f"Type mismatch {event}")
    def references(text):
        out = set()
        for match in re.finditer(r"(?<![.\w])(S|H\. *R)\. *([0-9]+)\b", text, re.I):
            chamber = "s" if match.group(1).lower() == "s" else "hr"
            out.add(chamber+match.group(2)+"-"+str(congress))
        return out

    ids = references(body)
    parts = re.split(r"\bfollowed by\b", body, maxsplit=1, flags=re.I)
    mixed = (kind == "hearing" and len(parts) == 2 and body.lower().startswith("business meeting")
             and not re.search(r"\bhearings?\b", parts[0], re.I) and
             bool(re.search(r"\bhearings?\b", parts[1], re.I)))
    before = (references(parts[0]) & inventory) if mixed else set()
    after = (references(parts[1]) & inventory) if mixed else set()
    retained = sorted(ids.intersection(inventory))
    check(("|".join(retained) or "NA") == entry["bills"], f"Bill list mismatch {event}")
    return dict(event=event, rank_sha256=digest(event.encode()), issue=str(issue), available=str(available),
                meeting=str(meeting), congress=congress, panel=panel, kind=kind, ids=retained,
                mixed_agenda=mixed, business_only=sorted(before-after), hearing_only=sorted(after-before),
                both_parts=sorted(before & after), outside_inventory=sorted(ids-set(retained)),
                normalized_text_sha256=entry["text_sha256"],
                lines=[begin+1, end], article=article["url"], article_sha256=article["sha256"],
                package=meta["url"], package_sha256=meta["sha256"])


def capture(src):
    meta = json.loads((src/"sources.json").read_bytes())
    evidence, by_term, daily = {}, defaultdict(Counter), {}
    for rec in meta:
        key = rec["key"].rsplit(".", 1)[0]
        check(key not in evidence and rec == json.loads((src/"raw"/(key+".json")).read_bytes()), "Metadata")
        evidence[key] = rec
    expected = set()
    first, last = date(2017, 1, 3), date(2026, 11, 25)
    for offset in range((last-first).days+1):
        d = first+timedelta(days=offset)
        if d.weekday() not in (0, 2):
            continue
        key, c = str(d), term(d)
        expected.add(key)
        rec = evidence[key]
        data = document(src/"raw", rec)
        count = by_term[c]
        count["scheduled_issue_checks"] += 1
        count["http_"+str(rec["http"])] += 1
        check(rec["url"] == f"https://www.govinfo.gov/metadata/pkg/CREC-{d}/mods.xml", "Issue URL")
        if rec["http"] == 302:
            head = (src/"raw"/(rec["key"]+".headers")).read_text(errors="replace").lower()
            count["error_redirects"] += int("location: https://www.govinfo.gov/error" in head)
        if rec["http"] != 200 or rec["code"]:
            continue
        package = ElementTree.fromstring(data)
        created = package.findtext("./{*}recordInfo/{*}recordCreationDate")
        check(package.findtext("./{*}originInfo/{*}dateIssued") == key and created, "Unexpected MODS dates "+key)
        created = date.fromisoformat(created[:10])
        hits = [x.attrib["ID"][3:] for x in package.findall("./{*}relatedItem")
                if x.get("type") == "constituent" and
                x.findtext("./{*}titleInfo/{*}title", "").strip().upper() == "SENATE COMMITTEE MEETINGS"]
        count["no_matching_article"] += int(not hits)
        for article in hits:
            expected.add(article)
            check(article.startswith("CREC-"+key+"-") and article not in daily, "Article linkage")
            daily[article] = (rec, evidence[article], d, max(created, d+timedelta(days=1)))
            count["articles"] += 1
            count["creation_after_30_days"] += int((created-d).days > 30)
            count["creation_after_7_days"] += int((created-d).days > 7)
    check(expected == set(evidence), "Orphaned or missing capture")
    return daily, by_term


def review(src, inventory_path):
    manifest = json.loads((src/"manifest.json").read_bytes())
    for filename, expected_hash in manifest["hashes"].items():
        check(digest((src/filename).read_bytes()) == expected_hash, "Export changed "+filename)
    inventory = {r["id"] for r in table(inventory_path)}
    named, panels, groups, candidates = Counter(), Counter(), defaultdict(list), defaultdict(list)
    for r in table(src/"entries.tsv"):
        key = r["event"].split("#")[0]
        groups[key].append(r)
        fields = r["available"], r["meeting"], r["kind"], r["event"]
        panels[(r["panel"], *fields)] += 1
        if r["bills"] == "NA":
            continue
        c = term(date.fromisoformat(r["issue"]))
        candidates[c, r["kind"]].append(r["event"])
        for i in r["bills"].split("|"):
            named[(i, *fields)] += 1
    for name, expected in (("notices", named), ("panels", panels)):
        actual = Counter(tuple(r.values()) for r in table(src/(name+".tsv")))
        check(actual == expected and all(n == 1 for n in actual.values()), "Export join "+name)
    counts, chosen = {}, set()
    for c in range(115, 120):
        for kind in STRATA:
            pool = candidates[c, kind]
            check(len(set(pool)) == len(pool), "Repeated named event")
            counts[str(c)+"/"+kind] = len(pool)
            chosen.update(sorted(pool, key=lambda s: digest(s.encode()))[:2])
    daily, by_term = capture(src)
    selected, errors, sample_issues = [], [], Counter()
    mixed = []
    for key, (meta, article, issue, available) in daily.items():
        check(article["url"] == f"https://www.govinfo.gov/content/pkg/CREC-{issue}/html/{key}.htm", "Article URL")
        raw = document(src/"raw", article)
        check(article["http"] == 200 and not article["code"], "Article access")
        located, excluded = scan(raw, issue)
        count = by_term[term(issue)]
        count["no_schedule_header"] += int(b"MEETINGS SCHEDULED" not in raw)
        count["other_body_boundaries"] += excluded
        for r in groups.pop(key, []):
            check(str(issue) == r["issue"], "Article day mismatch")
            count["panels"] += 1
            count["named_events"] += int(r["bills"] != "NA")
            try:
                result = trace(r, located, meta, article, available, inventory)
            except ValueError as ex:
                errors.append(str(ex))
                if r["event"] in chosen:
                    sample_issues[r["event"]] += 1
                continue
            if result["mixed_agenda"] and result["ids"]:
                mixed.append({k: result[k] for k in ("event", "meeting", "panel", "business_only",
                                                      "hearing_only", "both_parts")})
            if r["event"] in chosen:
                selected.append(result)
    check(not groups and len(selected)+len(sample_issues) == len(chosen), "Missing sample")
    n = len(panels)
    check(manifest["rows"] == n and manifest["named"] == len(named), "Counts")
    return dict(method="two smallest SHA-256(event UTF-8) per Congress and notice kind, named events only",
                inputs={"inventory": digest(inventory_path.read_bytes()), "manifest": digest((src/"manifest.json").read_bytes()),
                        **manifest["hashes"]}, script_sha256=digest(Path(__file__).read_bytes()),
                panel_entries=n, named_pairs=len(named), distinct_named_bills=len({v[0] for v in named}),
                article_dates=by_term, pools=counts, requested=30, sampled=len(chosen), sample_errors=sample_issues,
                sample=sorted(selected, key=lambda r: (r["congress"], r["kind"], r["rank_sha256"])),
                mixed_named_hearing_events=mixed, all_entry_errors=errors, predictive_test=False, fits=0)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, default=SOURCES)
    cli.add_argument("--inventory", type=Path, default=BILLS)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    report = review(args.source, args.inventory)
    with args.output.open("x") as f:
        json.dump(report, f, allow_nan=False, indent=2, sort_keys=True)
        f.write("\n")
    print(report["panel_entries"], report["sampled"], len(report["sample_errors"]),
          len(report["all_entry_errors"]), report["all_entry_errors"][:5])
