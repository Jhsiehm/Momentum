"""Build advance posting ledgers from cached House committee meeting XML only.

Neither hearing outcomes, action histories nor eventual bill passage are inputs.
All dates are the calendar days printed in the House source.
"""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
import io
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from .agenda_house_capture import (
    OUT, Cache, clerk_index, dates, digest, index, meeting, pack, save,
)

FIELDS = ["available", "meeting", "kind", "event"]
EVENT = ["event", "congress", "meeting", "kind", "panel", "indexed", "status", "first",
         "revisions", "available", "reason", "bill_docs"]
BILL = ["event", "ordinal", "id", "basis", "first", "revisions", "removed", "available", "reason"]
DIRECT = r"(H\s*\.?\s*R\.?|S\.?)\s*([1-9]\d{0,5})"


def stamp(text):
    if not text or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?", text):
        raise ValueError("undated")
    return datetime.fromisoformat(text)


def publications(element, first, changes, releases):
    """Every edit must have its own confirmed public release, even if later superseded."""
    added, initial = element.get(first), element.get("publish-date")
    if first == "create-date":
        initial = element.get("orig-publish-date")
    history = [(added, initial)]+[(e.get("date"), e.get("publish-date")) for e in changes]
    for edited, published in history:
        if stamp(edited) > stamp(published) or published not in releases:
            raise ValueError("unconfirmed_release")
    return max(stamp(p) for _, p in history)


def revisions(changes):
    return json.dumps([[e.get("date"), e.get("publish-date")] for e in changes], separators=(",", ":"))


def identify(doc, congress):
    """Use the bill field. Accept bare numbers only with a matching, leading bill citation."""
    legis = (doc.findtext("legis-num") or "").strip()
    filename = (doc.findtext("filename-metadata/legis-num") or "").strip()
    description = (doc.findtext("description") or "").strip()
    description = re.sub(r"^(?:\(\d{1,3}\)|\d{1,3}[.)])\s*", "", description)
    head = re.match(DIRECT+r"(?=\s|[,.:;()\-–—]|$)", description, re.I)
    match = re.fullmatch(DIRECT, legis, re.I)
    basis = "number"
    if not match:
        if not head or legis != head[2]:
            return "", "no_direct_number"
        match, basis = head, "number_and_description"

    def parts(m):
        return "hr" if m[1][0].lower() == "h" else "s", m[2]

    kind, num = parts(match)
    if head and parts(head) != (kind, num):
        return "", "description_conflict"
    if filename and filename != num:
        other = re.fullmatch(DIRECT, filename, re.I)
        if not other or parts(other) != (kind, num):
            return "", "document_conflict"
    return f"{kind}{num}-{congress}", basis


def meeting_kind(root, details):
    title = details.findtext("meeting-title") or ""
    if root.get("meeting-type") == "HMKP" or re.search(r"\bmark[ -]?up\b", title, re.I):
        return "markup"
    if root.get("meeting-type") == "HHRG" or re.search(r"\bhearing\b", title, re.I):
        return "hearing"
    return "other"


def record(raw, event, indexed):
    """Return one meeting record and an audit row per bill/resolution document."""
    row = dict.fromkeys(EVENT, "")
    indexed = tuple(map(str, indexed)) if isinstance(indexed, tuple) else (str(indexed),)
    row.update(event=event, indexed=" | ".join(indexed))
    if not raw or b"<committee-meeting " not in raw:
        row["reason"] = "missing_xml"
        return row, []
    if b"<!ENTITY" in raw or b"\x00" in raw:
        raise ValueError("Unexpected XML")
    root = ET.fromstring(raw)
    if (root.tag != "committee-meeting" or not re.fullmatch(
            r"[A-Z]{4}"+re.escape(event), root.get("meeting-id", ""))):
        raise ValueError(f"Meeting ID mismatch {event}")
    details = root.find("meeting-details")
    if details is None:
        raise ValueError(f"Meeting has no details {event}")
    changes = details.findall(".//update-date")
    bodies = sorted({"hs"+e.get("id").lower() for e in details.findall(".//committee-name")
                     if re.fullmatch(r"IF[0-9]{2}", e.get("id", ""))})
    docs = root.findall("meeting-documents/meeting-document[@type='BR']")
    congress = int(root.get("congress-num"))
    releases = {e.get("date") for e in root.findall("publish-dates/publish-date")}
    row.update(congress=congress, meeting=details.findtext("meeting-date/calendar-date") or "",
               kind=meeting_kind(root, details), panel=" | ".join(bodies),
               status=root.findtext("current-status") or "", first=root.get("orig-publish-date"),
               revisions=revisions(changes), bill_docs=len(docs))
    try:
        if root.get("meeting-id") != root.get("meeting-type", "")+event:
            raise ValueError("type_conflict")
        if not bodies:
            raise ValueError("missing_panel")
        if not row["meeting"] or row["meeting"] not in indexed:
            raise ValueError("date_mismatch")
        day = date.fromisoformat(row["meeting"])
        start = date(2017+2*(congress-115), 1, 3)
        if not (115 <= congress <= 119 and start <= day < date(start.year+2, 1, 3)):
            raise ValueError("congress_boundary")
        when = publications(root, "create-date", changes, releases)
        # With no item history for rescheduling, only the last published snapshot
        # can establish the currently displayed date.
        if row["status"] == "R" and not any(stamp(e.get("publish-date")) >
                                            stamp(row["first"]) for e in changes):
            when = max(when, max(map(stamp, releases)), stamp(root.get("update-date")))
        row["available"] = str(when.date())
        if when.date() < start or when.date() >= day:
            raise ValueError("outside_advance_window")
        row["reason"] = "eligible"
    except ValueError as exc:
        row["reason"] = str(exc)
    ledger = []
    for i, doc in enumerate(docs, 1):
        changes = doc.findall(".//update-date")
        key, basis = identify(doc, congress)
        item = dict(event=event, ordinal=i, id=key, basis=basis, first=doc.get("publish-date"),
                    revisions=revisions(changes), removed=doc.get("remove-date", ""), available="")
        try:
            if not key:
                raise ValueError(basis)
            if row["reason"] != "eligible":
                raise ValueError("no_advance_meeting")
            known = max(when, publications(doc, "add-date", changes, releases))
            item["available"] = str(known.date())
            if known.date() >= day:
                raise ValueError("outside_advance_window")
            item["reason"] = "eligible"
        except ValueError as exc:
            item["reason"] = str(exc)
        ledger.append(item)
    return row, ledger


def export(fields, rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fields, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def registers(events, documents):
    panels = []
    notices = {}
    for e in events:
        if e["reason"] != "eligible":
            continue
        base = {f: e[f] for f in FIELDS}
        for panel in e["panel"].split(" | "):
            panels.append(dict(base, panel=panel))
        for d in documents[e["event"]]:
            if d["reason"] != "eligible":
                continue
            key = d["id"], e["event"]
            if key not in notices or notices[key]["available"] > d["available"]:
                notices[key] = dict(base, id=d["id"], available=d["available"])
    return (sorted(panels, key=lambda r: (r["panel"], r["available"], r["event"])),
            sorted(notices.values(), key=lambda r: (r["id"], r["available"], r["event"])))


def tally(rows, field):
    return dict(Counter(x[field] for x in rows))


def build(out):
    cache = Cache(out)
    records = index(cache)
    discovered = clerk_index(cache, records)
    events, documents = [], defaultdict(list)
    for key, d in sorted(discovered.items()):
        event, docs = record(meeting(cache, key), key, d)
        events.append(event)
        documents[key].extend(docs)
    panels, notices = registers(events, documents)
    docs = [doc for group in documents.values() for doc in group]
    outputs = {"events.tsv": export(EVENT, events), "documents.tsv": export(BILL, docs),
               "panels.tsv": export(["panel"]+FIELDS, panels),
               "notices.tsv": export(["id"]+FIELDS, notices), "sources.json": pack(cache.sources)}
    groups = {}
    for c in range(115, 120):
        ids = {e["event"] for e in events if e["congress"] == c}
        nr = [r for r in notices if r["event"] in ids]
        pr = [r for r in panels if r["event"] in ids]
        groups[str(c)] = dict(events=len(ids), panels=len(pr), notices=len(nr),
                              bills=len({r["id"] for r in nr}), bill_kinds=tally(nr, "kind"),
                              panel_kinds=tally(pr, "kind"))
    manifest = dict(version="ec-advance-v1", entries=len(records), selected_days=len(dates(records)),
                    dates_without_event=sorted(str(d) for d in set(dates(records))
                                               -{d for days in discovered.values() for d in days}),
                    discovered=len(events), published_panel_events=len(panels),
                    bill_events=len(notices), distinct_bills=len({r["id"] for r in notices}),
                    event_reasons=tally(events, "reason"), document_reasons=tally(docs, "reason"),
                    document_count=len(docs), by_congress=groups, source_count=len(cache.sources),
                    http_status=tally(cache.sources.values(), "status"),
                    files={name: digest(data) for name, data in outputs.items()})
    manifest["hashes"] = manifest["files"]
    outputs["manifest.json"] = pack(manifest)
    for name, data in outputs.items():
        save(out/name, data)
    print(pack(manifest).decode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    build(parser.parse_args().out)
