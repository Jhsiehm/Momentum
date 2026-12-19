"""Cached, paced acquisition of public House Energy and Commerce agenda sources.

Download the panel's original calendar index, look up meeting IDs in the Clerk's
public day calendar and use each meeting's XML download. No bill outcomes read.
"""
import argparse
from collections import Counter
from datetime import date, datetime
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess
import time
from urllib.parse import urlencode

OUT = Path("data/agenda-20261219/house")
EC = "https://energycommerce.house.gov/calendar/default.aspx?Page="
CLERK = "https://docs.house.gov/Committee/Calendar/"
START, STOP = date(2017, 1, 3), date(2026, 12, 19)
DAY = "%B %d, %Y"
QUALIFY = re.compile(r"mark[ -]?up|legislati|\bbills?\b|\b(?:h\.?\s*r|s)\.?\s*\d|business meeting", re.I)


def pack(obj):
    return (json.dumps(obj, indent=2, sort_keys=True) + "\n").encode()


def save(path, raw):
    if path.exists():
        if raw != path.read_bytes():
            raise ValueError(f"Different cached evidence at {path}")
    else:
        with path.open("xb") as stream:
            stream.write(raw)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class Cache:
    def __init__(self, out, download=False):
        self.raw = out / "raw"
        self.download = download
        self.raw.mkdir(exist_ok=True, parents=True)
        self.next_request = 0
        self.sources = {}

    def get(self, key, url, form=None):
        if not url.startswith((EC, CLERK)):
            raise ValueError("Unexpected host")
        meta = self.raw / (key + ".json")
        body = self.raw / (key + ".body")
        method = "POST" if form else "GET"
        if not meta.exists():
            if not self.download:
                raise FileNotFoundError(key)
            for attempt in range(3):
                time.sleep(max(0, self.next_request-time.monotonic()))
                self.next_request = time.monotonic()+.5
                cmd = ["curl", "-sS", "--connect-timeout", "10", "--max-time", "30",
                       "--max-filesize", "8000000", "-w", "%{http_code}\n%header{date}"]
                if form:
                    cmd.extend(["--data-binary", "@-"])
                result = subprocess.run([*cmd, "--output", str(body)+".part", url],
                                        input=form, capture_output=True)
                status, _, stamp = result.stdout.decode().partition("\n")
                if status in ("403", "429"):
                    raise ValueError(f"Access refused at {key}, stopping")
                if not result.returncode and status in ("200", "404"):
                    break
                self.next_request = time.monotonic()+4*(attempt+1)
            if result.returncode or status not in ("200", "404"):
                raise ValueError((key, status, result.returncode))
            raw = Path(str(body)+".part").read_bytes()
            save(body, raw)
            Path(str(body)+".part").unlink()
            save(meta, pack(dict(key=key, method=method, url=url, status=int(status),
                                 sha256=digest(raw), retrieved=stamp, attempts=attempt+1)))
        info = json.loads(meta.read_bytes())
        raw = body.read_bytes()
        if (info["key"], info["method"], info["url"], info["sha256"]) != (key, method, url, digest(raw)):
            raise ValueError(f"Cache mismatch {key}")
        self.sources[key] = info
        return raw if info["status"] == 200 else b""


def calendar(raw):
    text = raw.decode("utf-8-sig")
    pattern = (r'EventSingle\.aspx\?EventID=(\d+)">(.+?)</a></h2>.*?'
               r'class="caldate"><span[^>]*></span>\s*([A-Za-z]+ \d+, \d{4})</span>')
    data = [(datetime.strptime(d, DAY).date(), key, html.unescape(title))
            for key, title, d in re.findall(pattern, text, flags=re.I|re.S)]
    if not data or len(data) != text.count('class="caldate"'):
        raise ValueError("Unexpected Energy and Commerce calendar layout")
    return data


def index(cache):
    records = []
    for page in range(1, 121):
        rows = calendar(cache.get(f"list-{page:03}", EC+str(page)))
        records.extend((d, key, title) for d, key, title in rows if START <= d <= STOP)
        if not page % 10:
            print("Calendar page", page, rows[-1][0], flush=True)
        if max(d for d, _, _ in rows) < START:
            return records
    raise ValueError("Expected end of calendar")


def day_events(raw, day):
    text = raw.decode("utf-8-sig")
    expected = day.strftime("%A, %B ")+str(day.day)+day.strftime(", %Y")
    if f'id="LabelPageTitle">{expected}</span>' not in text:
        raise ValueError(f"Wrong House calendar day {day}")
    for row in re.findall(r"<tr[^>]*>(.+?)</tr>", text, re.I|re.S):
        match = re.search(r'ByEvent\.aspx\?EventID=(\d+)"\s+title="([^"]*)"', row, re.I)
        if match and re.search("Committee on Energy (?:and|&amp;) Commerce", row, re.I):
            yield match[1], html.unescape(match[2])


def dates(records):
    return sorted({d for d, _, title in records if QUALIFY.search(title)}, reverse=True)


def clerk_index(cache, records):
    events = {}
    for n, day in enumerate(dates(records), 1):
        raw = cache.get("day-"+str(day), CLERK+"ByDay.aspx?DayID="+day.strftime("%m%d%Y"))
        for key, _ in day_events(raw, day):
            events.setdefault(key, set()).add(day)
        if not n % 20:
            print("Day index", n, day, len(events), flush=True)
    return {key: tuple(sorted(days)) for key, days in events.items()}


def form_for(raw):
    text = raw.decode("utf-8-sig")
    if "MainContent_LinkButtonDownloadMtgXML" not in text:
        return
    fields = {k: html.unescape(v) for k, v in re.findall(
        r'<input type="hidden" name="([^"]+)" id="[^"]+" value="([^"]*)"', text)}
    fields["__EVENTTARGET"] = "ctl00$MainContent$LinkButtonDownloadMtgXML"
    return urlencode(fields).encode()


def meeting(cache, key):
    url = CLERK+"ByEvent.aspx?EventID="+key
    form = form_for(cache.get("detail-"+key, url))
    return cache.get("event-"+key, url, form) if form else b""


def crawl(cache, stop):
    records = index(cache)
    print("Calendar entries", len(records), "selected dates", len(dates(records)), flush=True)
    if stop == "index":
        return
    events = clerk_index(cache, records)
    print("Meetings", len(events), flush=True)
    if stop == "days":
        return
    for n, key in enumerate(events, 1):
        meeting(cache, key)
        if not n % 20:
            print("XML", n, key, flush=True)
    print("HTTP status", dict(Counter(x["status"] for x in cache.sources.values())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--out", default=OUT, type=Path)
    parser.add_argument("--stop", choices=("index", "days", "events"), default="events")
    opts = parser.parse_args()
    crawl(Cache(opts.out, opts.download), opts.stop)
