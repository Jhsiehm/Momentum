"""Opt-in local first-observation research queue. No writes to certified forecasts."""
import argparse
import csv
from datetime import date, datetime, timedelta
import gzip
import http.client
import io
import json
import logging
from pathlib import Path
import re
import sqlite3
import threading
import urllib.request
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

from .arrival_model import VERSION, forecast, last_day
from .forecast_ledger import (_NoRedirect, _billstatus_identity, bill_identity, canonical,
                              instant, now as utc_now, require, sha256)
from scripts.stage_trends import FLOOR, WORK

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "docs/operations/runs"
MODEL = RUNS / "2026-12-19-committee-recall/arrival-model.json"
MODEL_HASH = "b4e500240eff8137f57c3b62bf4e6abf04322f51262243bd6e74ebe28d3a6110"
BASE = RUNS / "2026-12-19-expanded-agenda/actions/inventory.tsv"
BASE_HASH = "3f2f9e385be0d0518cc6930072b8352b31494a3cfde972533b16d831064a39d5"
DB = ROOT / "data/bill-freeze/v1.sqlite"
ET_ZONE = ZoneInfo("America/New_York")
HOST = "https://www.govinfo.gov/bulkdata"
HOURS = 4
LIMIT = 32_000_000


def implementation():
    paths = ("engine/arrival_model.py", "engine/bill_freeze.py", "engine/forecast_ledger.py",
             "scripts/stage_trends.py")
    return {p: sha256((ROOT / p).read_bytes()) for p in paths}


def local_day(stamp):
    return instant(stamp).astimezone(ET_ZONE).date()


def terms(stamp):
    now = instant(stamp).astimezone(ET_ZONE)
    c = (now.year - 1787) // 2
    start = datetime(1787 + 2*c, 1, 3, 12, tzinfo=ET_ZONE)
    if now < start:
        return [c - 1]
    return [c, c - 1] if c > 119 and now < start + timedelta(days=90) else [c]


def inventory_url(c, k):
    return f"{HOST}/xml/BILLSTATUS/{c}/{k}"


def bill_url(key):
    k, n, c = bill_identity(key)
    return f"{HOST}/BILLSTATUS/{c}/{k}/BILLSTATUS-{c}{k}{n}.xml"


def download(url):
    opener = urllib.request.build_opener(_NoRedirect())
    request = urllib.request.Request(url, headers={"User-Agent": "Momentum/1.0 (public bill research)"})
    with opener.open(request, timeout=45) as response:
        require(response.status == 200 and response.url == url, "Unexpected GovInfo response")
        raw = response.read(LIMIT + 1)
        length = response.headers.get("Content-Length")
        require(0 < len(raw) <= LIMIT and (length is None or int(length) == len(raw)),
                "Empty, incomplete or oversized source")
        return raw


def directory(raw, c, k):
    page = raw.decode("utf8")
    require("</tbody>" in page and page.rstrip().endswith("</html>"), "Truncated directory")
    names = re.findall(r'<tr\s+data-name="([^"]+)"', page)
    archive = f"BILLSTATUS-{c}-{k}.zip"
    require(names.count(archive) == 1, "No unique archive link")
    names.remove(archive)
    links = re.findall(fr'href="/bulkdata/xml/BILLSTATUS/{c}/{k}/([^"]+\.xml)"', page)
    require(sorted(names) == sorted(links) and len(names) == len(set(names)),
            "Incomplete or duplicate directory")
    result = set()
    for name in names:
        match = re.fullmatch(fr"BILLSTATUS-{c}{k}([1-9][0-9]*)\.xml", name)
        require(match, "Directory identity mismatch")
        result.add(f"{k}{match[1]}-{c}")
    return result


def observed(raw, key, issued):
    require(b"\0" not in raw, "Unsupported XML encoding")
    valid, error = _billstatus_identity(raw, key)
    require(valid, error)
    root = ET.fromstring(raw)
    for node in root.iter():
        node.tag = node.tag.rsplit("}", 1)[-1]
    b = root.find("bill")
    kind, _, c = bill_identity(key)
    day = local_day(issued)
    for name in ("introducedDate", "originChamber", "latestAction", "latestAction/actionDate"):
        require(len(b.findall(name)) == 1, "Missing or ambiguous bill metadata")
    require(len(b.findall("updateDate")) <= 1, "Ambiguous source timestamp")
    intro = date.fromisoformat(b.findtext("introducedDate") or "")
    require(date(1787 + 2*c, 1, 3) <= intro <= min(day, last_day(c) + timedelta(days=1)),
            "Invalid introduction date")
    require(not (b.findtext("title") or "").lower().startswith("reserved for"), "Reserved number")
    require(b.findtext("originChamber") == ("House" if kind == "hr" else "Senate"),
            "Wrong chamber")
    updated = b.findtext("updateDate")
    if updated:
        require(instant(updated) <= instant(issued), "Future source")
    items = b.findall("actions/item")
    require(items and len(b.findall("actions")) == 1, "Missing action history")
    declared = b.findall("actions/count")
    require(not declared or (len(declared) == 1 and declared[0].text == str(len(items))),
            "Action count mismatch")
    dates = {field: [] for field in ("committee", "floor", "house", "senate", "law")}
    history = set()
    for a in items:
        d = a.findtext("actionDate")
        require(len(a.findall("actionDate")) == 1 and intro <= date.fromisoformat(d) <= day,
                "Out-of-window action")
        history.add(d)
        t, code, txt = a.findtext("type"), a.findtext("actionCode"), a.findtext("text") or ""
        require(t and txt and all(len(a.findall(field)) <= 1 for field in
                                  ("type", "text", "actionCode", "sourceSystem/code")), "Incomplete action")
        if a.findtext("sourceSystem/code") == "9" and code in ("8000", "17000", "9000", "18000"):
            dates["floor"].append(d)
            if code in ("8000", "17000"):
                dates["house" if code == "8000" else "senate"].append(d)
        if t == "Committee" and WORK.search(txt) and not re.search(r"discharged|^referred ", txt, re.I):
            dates["committee"].append(d)
        if t == "Floor" and (code in ("H30000", "H30300", "H37100", "H37300") or FLOOR.search(txt)):
            dates["floor"].append(d)
        if t == "BecameLaw" or re.match(r"^(?:Became (?:Public|Private) Law|Signed by President)", txt, re.I):
            dates["law"].append(d)
    require(b.findtext("latestAction/actionDate") == max(history), "Latest action missing from history")
    row = {field: min(values, default=None) for field, values in dates.items()}
    row["first"] = min(dates["house"] + dates["senate"], default=None)
    require(not row["first"] or row["first"] == row["house" if kind == "hr" else "senate"],
            "Passage order mismatch")
    require(not b.findall("laws/item") or row["law"], "Law metadata without action")
    return dict(row, intro=intro.isoformat(), id=key, congress=c)


def receipt(raw, key, issued, activated, model):
    row = observed(raw, key, issued)
    result = forecast(row, local_day(issued), model)
    classification = ("blocked" if not result["cells"] else
                      "prospective" if row["intro"] > local_day(activated).isoformat() else "catchup")
    return dict(result, id=key, intro=row["intro"], classification=classification,
                issued_at=issued, model=MODEL_HASH, source=sha256(raw), url=bill_url(key),
                observed=row, release_eligible=False)


def inputs():
    raw, table = BASE.read_bytes(), MODEL.read_bytes()
    require(sha256(raw) == BASE_HASH and sha256(table) == MODEL_HASH, "Changed freeze inputs")
    baseline = {r["id"] for r in csv.DictReader(io.StringIO(raw.decode()), delimiter="\t")
                if r["id"].endswith("-119")}
    require(len(baseline) == 17628, "Wrong initial census")
    return baseline, json.loads(table)


SCHEMA = """
CREATE TABLE IF NOT EXISTS sources (digest TEXT PRIMARY KEY, raw BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS events (
  seq INTEGER PRIMARY KEY, kind TEXT NOT NULL, at TEXT NOT NULL, subject TEXT NOT NULL,
  payload BLOB NOT NULL, source TEXT REFERENCES sources(digest), seal TEXT UNIQUE NOT NULL);
CREATE UNIQUE INDEX IF NOT EXISTS disposition ON events(subject) WHERE kind='issue';
CREATE TRIGGER IF NOT EXISTS no_event_replacement BEFORE INSERT ON events
WHEN EXISTS (SELECT 1 FROM events WHERE seq=NEW.seq OR seal=NEW.seal)
  OR (NEW.kind='issue' AND EXISTS (
       SELECT 1 FROM events WHERE kind='issue' AND subject=NEW.subject))
BEGIN SELECT RAISE(ABORT,'duplicate event or forecast'); END;
CREATE TRIGGER IF NOT EXISTS no_source_replacement BEFORE INSERT ON sources
WHEN EXISTS (SELECT 1 FROM sources WHERE digest=NEW.digest AND raw!=NEW.raw)
BEGIN SELECT RAISE(ABORT,'changed stored source'); END;
""" + "".join(
    f"""CREATE TRIGGER IF NOT EXISTS immutable_{table}_{op} BEFORE {op} ON {table}
         BEGIN SELECT RAISE(ABORT,'immutable research evidence'); END;"""
    for table in ("sources", "events") for op in ("DELETE", "UPDATE"))


def blank():
    return dict(version=VERSION, enabled=False, activated_at=None, last_scan=None,
                interval_hours=HOURS, integrity="uninitialized", release_eligible=False,
                baseline=0, discovered=0, frozen=0, prospective=0, catchup=0, pending=0,
                blocked=0, last_error=None, recent=[])


class Journal:
    """Each directory and each disposition commits independently for crash recovery."""

    def __init__(self, db, deep=False):
        self.db = db
        self.baseline, self.model = inputs()
        self.state = blank()
        self.pending = set()
        self.known = set(self.baseline)
        self.head, self.seq, self.at = "", 0, ""
        for seq, kind, stamp, key, body, digest, seal in db.execute(
                "SELECT * FROM events ORDER BY seq"):
            require(seq == self.seq + 1 and stamp >= self.at, "Invalid sequence or time")
            event = json.loads(body)
            require(self.sign(kind, stamp, key, event, digest) == seal, "Changed event")
            if deep and digest:
                raw = gzip.decompress(db.execute("SELECT raw FROM sources WHERE digest=?",
                                                 (digest,)).fetchone()[0])
                require(sha256(raw) == digest, "Changed source")
                if kind == "issue":
                    expected = receipt(raw, key, stamp, self.state["activated_at"], self.model)
                    require(expected == event, "Forecast replay mismatch")
                elif kind == "inventory":
                    require(event == self.inventory(raw, event["congress"], event["kind"]),
                            "Census replay mismatch")
            self.apply(kind, stamp, key, event, seal)

        if deep and self.seq:
            require(self.registered == implementation(), "Capture implementation changed")

    def sign(self, kind, stamp, key, event, digest):
        return sha256(canonical([self.head, self.seq + 1, kind, stamp, key, event, digest]))

    def inventory(self, raw, c, k):
        ids = directory(raw, c, k)
        prior = {key for key in self.known if key.startswith(k) and key.endswith(f"-{c}")}
        require(prior <= ids, "Previously observed IDs missing")
        return dict(congress=c, kind=k, n=len(ids), new=sorted(ids - self.known),
                    url=inventory_url(c, k))

    def apply(self, kind, stamp, key, event, seal):
        s = self.state
        if kind == "activate":
            require(not self.seq and event["model"] == MODEL_HASH and event["baseline"] == BASE_HASH
                    and event["version"] == VERSION, "Invalid activation")
            self.registered = event["implementation"]
            s.update(enabled=True, activated_at=stamp, baseline=len(self.baseline), integrity="verified")
        elif kind in ("enable", "disable"):
            s["enabled"] = kind == "enable"
        elif kind == "inventory":
            require(not self.known.intersection(event["new"]), "Duplicate discovery")
            self.pending.update(event["new"])
            self.known.update(event["new"])
            s["discovered"] += len(event["new"])
        elif kind == "issue":
            require(key in self.pending and event["id"] == key and event["issued_at"] == stamp,
                    "Unenrolled or repeated issue")
            self.pending.remove(key)
            label = event["classification"]
            s[label] += 1
            s["frozen"] += int(label != "blocked")
            s["recent"] = [{k: event[k] for k in ("id", "intro", "classification", "issued_at",
                                                   "probabilities", "reason")}] + s["recent"][:19]
        elif kind == "scan":
            s.update(last_scan=stamp, last_error=event["error"])
        elif kind == "failure":
            s["last_error"] = event["error"]
        else:
            raise ValueError("Unknown event")
        s["pending"] = len(self.pending)
        self.head, self.seq, self.at = seal, self.seq + 1, stamp

    def add(self, kind, key, event, raw=None, stamp=None):
        stamp = stamp or utc_now()
        require(stamp >= self.at, "Clock moved backwards")
        digest = sha256(raw) if raw is not None else None
        seal = self.sign(kind, stamp, key, event, digest)
        with self.db:
            if raw is not None:
                stored = self.db.execute("SELECT raw FROM sources WHERE digest=?", (digest,)).fetchone()
                if stored is None:
                    self.db.execute("INSERT INTO sources VALUES (?,?)",
                                    (digest, gzip.compress(raw, compresslevel=3, mtime=0)))
                else:
                    require(gzip.decompress(stored[0]) == raw, "Stored bytes differ")
            self.db.execute("INSERT INTO events VALUES (?,?,?,?,?,?,?)",
                            (self.seq + 1, kind, stamp, key, canonical(event), digest, seal))
        self.apply(kind, stamp, key, event, seal)

    def scan(self, fetch):
        require(self.registered == implementation(), "Capture implementation changed. Review before issuing.")
        errors = []

        def failed(key, exc, raw):
            detail = f"{key} • {type(exc).__name__}"
            if isinstance(exc, ValueError):
                detail += " • invalid source or incomplete coverage"
            errors.append(detail)
            self.add("failure", key, {"error": detail}, raw)

        for c in terms(utc_now()):
            for k in ("hr", "s"):
                raw = None
                try:
                    raw = fetch(inventory_url(c, k))
                    event = self.inventory(raw, c, k)
                except (OSError, ValueError, TimeoutError, EOFError, http.client.HTTPException) as exc:
                    failed(f"{c}/{k}", exc, raw)
                    continue
                self.add("inventory", f"{c}/{k}", event, raw)
        for key in sorted(self.pending):
            raw = None
            try:
                raw = fetch(bill_url(key))
                stamp = utc_now()
                event = receipt(raw, key, stamp, self.state["activated_at"], self.model)
            except (OSError, ValueError, TypeError, LookupError, ET.ParseError, OverflowError,
                    http.client.HTTPException) as exc:
                failed(key, exc, raw)
                continue
            self.add("issue", key, event, raw, stamp)
        self.add("scan", "", {"failures": len(errors),
                              "error": f"{len(errors)} failed • {errors[0]}" if errors else None})


def inspect(path, deep=False):
    if not path.exists():
        return blank()
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        db.execute("BEGIN")
        journal = Journal(db, deep)
        require(journal.seq > 0, "Empty ledger")
        require(journal.registered == implementation(), "Capture implementation changed")
        return dict(journal.state, head=journal.head, events=journal.seq)
    finally:
        db.close()


def status():
    try:
        return inspect(DB)
    except Exception:
        logging.exception("Cannot verify research ledger")
        return dict(blank(), integrity="failed", last_error="Research ledger verification failed")


def operate(command, path=None, fetch=download):
    path = path or DB
    if command in ("status", "verify"):
        return inspect(path, deep=command == "verify")
    require(command in ("enable", "disable", "due", "scan"), "Unknown operation")
    if command != "enable" and not path.exists():
        return blank()
    import fcntl
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with path.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        db = sqlite3.connect(path)
        try:
            db.execute("PRAGMA recursive_triggers = ON")
            db.execute("PRAGMA foreign_keys = ON")
            db.executescript(SCHEMA)
            j = Journal(db)
            s = j.state
            if not j.seq:
                require(command == "enable", "No activation")
                j.add("activate", "", dict(model=MODEL_HASH, baseline=BASE_HASH, version=VERSION,
                                            implementation=implementation()))
            elif command in ("enable", "disable") and s["enabled"] != (command == "enable"):
                j.add(command, "", {})
            due = not s["last_scan"] or instant(utc_now()) - instant(s["last_scan"]) >= timedelta(hours=HOURS)
            if s["enabled"] and (command in ("enable", "scan") or due):
                j.scan(fetch)
            return dict(s, head=j.head, events=j.seq)
        finally:
            db.close()


def start_scheduler():
    """No opt-in means no database creation, background traffic or forecast."""
    stop = threading.Event()

    def loop():
        while not stop.is_set():
            try:
                if DB.exists():
                    operate("due")
            except Exception:
                logging.exception("New-bill scan failed")
            stop.wait(300)

    threading.Thread(target=loop, name="bill-freeze-v1", daemon=True).start()
    return stop


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("status", "enable", "disable", "scan", "due", "verify"))
    result = operate(parser.parse_args().command)
    print(json.dumps(result, indent=2, sort_keys=True))
    if result["last_error"]:
        raise SystemExit(1)
