"""Dated Senate schedules from Monday/Wednesday editions of the Congressional Record."""
from collections import Counter
import csv
from datetime import date, timedelta
import gzip
from hashlib import sha256
from html import unescape
import json
import re
from pathlib import Path

from scripts.agenda_senate_capture import ARCHIVE, BASE, HOST, days

PANELS = {"Agriculture, Nutrition, and Forestry": "ssaf00", "Appropriations": "ssap00",
          "Armed Services": "ssas00", "Banking, Housing, and Urban Affairs": "ssbk00",
          "Commerce, Science, and Transportation": "sscm00", "Energy and Natural Resources": "sseg00",
          "Environment and Public Works": "ssev00", "Finance": "ssfi00", "Foreign Relations": "ssfr00",
          "Health, Education, Labor, and Pensions": "sshr00", "Homeland Security and Governmental Affairs": "ssga00",
          "Indian Affairs": "slia00", "the Judiciary": "ssju00", "Rules and Administration": "ssra00",
          "Small Business and Entrepreneurship": "sssb00", "Veterans' Affairs": "ssva00",
          "the Budget": "ssbu00", "Intelligence": "slin00", "Aging": "spag00"}
MONTHS = "JANUARY FEBRUARY MARCH APRIL MAY JUNE JULY AUGUST SEPTEMBER OCTOBER NOVEMBER DECEMBER".split()
DAY = re.compile(r"^("+("|".join(MONTHS))+r")\s+(\d{1,2})(?:,\s*(\d{4}))?$")
PANEL = re.compile(r"^ {5,8}(?:(?:Special|Select) )?Committee on (.*)$")
BILL = re.compile(r"(?<![\w.])(H\.\s*R\.|S\.)\s*([1-9]\d{0,4})\b(?!\.\d)", re.I)
CHANGE = re.compile(r"^(?:POSTPONEMENTS?|CANCELL?ATIONS?|RESCHEDUL\w*|CHANGES?|MEETINGS CANCEL\w*)\b")
SHA = lambda data: sha256(data).hexdigest()


def congress(d):
    return (d.year-1789-int(d.month == 1 and d.day < 3))//2+1


def entries(text, issue):
    """Each article stands alone. Stop before changes or postponed matters."""
    scheduled = re.split(r"(?m)^[ \t]*MEETINGS SCHEDULED[ \t]*$", text)
    if len(scheduled) != 2:
        return
    meeting, panel, parts, index = None, None, [], 0

    def emit():
        if panel and meeting and parts:
            sentence = " ".join(" ".join(parts).split())
            if re.search(r"\b(?:postponed|cancelled|canceled|rescheduled)\b", sentence, re.I):
                return
            kind = "markup" if re.search(r"\bmark[ -]?up\b", sentence, re.I) else (
                "hearing" if re.search(r"\bhearings?\b", sentence, re.I) else "other")
            ids = sorted({("hr" if k.upper().startswith("H") else "s")+n+"-"+str(congress(issue))
                          for k, n in BILL.findall(sentence)})
            yield index, panel, meeting, kind, ids, SHA(sentence.encode())

    for line in scheduled[1].splitlines()+["CANCELLATIONS"]:
        raw = line.strip()
        match, parent = DAY.fullmatch(raw), PANEL.fullmatch(line.rstrip())
        heading = (line.startswith("       ") and line[7:8].isupper() and
                   ("Committee" in raw or raw.startswith(("Commission on ", "United States Senate Caucus ", "Conferees"))))
        if CHANGE.match(raw) or match or parent or heading:
            yield from emit()
            panel, parts = None, []
            if CHANGE.match(raw):
                break
            if match:
                month, day, year = match.groups()
                m = MONTHS.index(month)+1
                yr = int(year or issue.year+int(issue.month == 12 and m == 1))
                try:
                    candidate = date(yr, m, int(day))
                except ValueError:
                    meeting = None
                    continue
                meeting = candidate if 0 < (candidate-issue).days <= 60 and congress(candidate) == congress(issue) else None
            if parent:
                panel = PANELS.get(parent.group(1))
                index += 1
        elif panel and raw:
            parts.append(raw)


def load(key):
    meta = json.loads((ARCHIVE/(key+".json")).read_bytes())
    data = gzip.decompress((ARCHIVE/(meta["key"]+".gz")).read_bytes())
    if SHA(data) != meta["sha256"]:
        raise ValueError("Content changed "+key)
    return meta, data


def table(dest, keys, records):
    with dest.open("x") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(keys.split())
        w.writerows(records)


def build():
    stats, articles, notices, sources, panels = Counter(), [], [], [], []
    inventory = {}
    with Path("data/priority-20261219/source/inventory.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            inventory[r["id"]] = True
    for day in days():
        issue = date.fromisoformat(day)
        meta, xml = load(day)
        sources.append(meta)
        stats["issue_http_"+str(meta["http"])] += 1
        if meta["code"] or meta["http"] != 200:
            continue
        created = re.search(rb'<recordCreationDate[^>]*>(\d{4}-\d\d-\d\d)', xml)
        if not created or not re.search(rb'<dateIssued[^>]*>'+day.encode()+b'</dateIssued>', xml):
            stats["metadata_gap"] += 1
            continue
        available = max(issue+timedelta(days=1), date.fromisoformat(created.group(1).decode()))
        hits = re.findall(rb'<relatedItem type="constituent" ID="id-([^"]+)"[^>]*>\s*<titleInfo>\s*'
                          rb'<title>\s*SENATE COMMITTEE MEETINGS\s*</title>', xml, re.I)
        stats["unlocated"] += int(not hits)
        for ident in hits:
            key = ident.decode()
            item, raw = load(key)
            sources.append(item)
            stats["article_http_"+str(item["http"])] += 1
            if item["code"] or item["http"] != 200:
                continue
            text = unescape(re.sub(r"<[^>]+>", "", raw.decode("utf-8", "replace")))
            if "SENATE COMMITTEE MEETINGS" not in text:
                stats["unrecognized"] += 1
                continue
            stats["no_schedule_header"] += int("MEETINGS SCHEDULED" not in text)
            for i, panel, meet, kind, ids, proof in entries(text, issue):
                if meet <= available:
                    stats["no_lead"] += 1
                    continue
                event = key+"#"+str(i)
                panels.append((panel, available, meet, kind, event))
                clean = [v for v in ids if v in inventory]
                stats["id_not_in_inventory"] += len(ids)-len(clean)
                notices.extend((v, available, meet, kind, event) for v in clean)
                articles.append((event, day, available, meet, panel, kind, "|".join(clean) or "NA", proof))
    table(BASE/"panels.tsv", "panel available meeting kind event", panels)
    table(BASE/"notices.tsv", "id available meeting kind event", notices)
    table(BASE/"entries.tsv", "event issue available meeting panel kind bills text_sha256", articles)
    with (BASE/"sources.json").open("x") as f:
        json.dump(sources, f, indent=1, sort_keys=True)
        f.write("\n")
    report = dict(counts=stats, rows=len(articles), named=len(notices), distinct_bills=len({r[0] for r in notices}),
                  kinds=Counter(r[3] for r in notices), by_congress=Counter(r[0][-3:] for r in notices),
                  hashes={p: SHA((BASE/p).read_bytes()) for p in ("sources.json", "panels.tsv", "entries.tsv", "notices.tsv")})
    with (BASE/"manifest.json").open("x") as f:
        json.dump(report, f, indent=2, sort_keys=True)
        f.write("\n")
    print(report)


if __name__ == "__main__":
    build()
