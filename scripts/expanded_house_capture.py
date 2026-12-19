"""Retrieve all-panel House meeting indexes and dated official meeting XML.

Only public calendar forms are used. One shared request clock, replayable local
cache, small number of workers for the public calendar's variable latency.
"""
import argparse
import calendar
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
import html
import json
from pathlib import Path
import re
import subprocess
import threading
import time
from urllib.parse import urlencode

from .agenda_house_capture import CLERK, digest, save, pack

OUT = Path("data/expanded-20261219/house")
PRIOR = Path("data/agenda-20261219/house/raw")
STOP = date(2026, 12, 19)
MONTH = CLERK+"ByMonth.aspx"
STATIC = "https://docs.house.gov/meetings/"
LOCATOR = re.compile(r"(?:HHRG|HMKP|HMTG)-11\d-[A-Z]{2}\d{2}-\d{8}")
START_YEAR = 2009
PREFIX = "ctl00$MainContent$"


def month_form(initial, year, month):
    fields = {k: html.unescape(v) for k, v in re.findall(
        r'<input type="hidden" name="([^"]+)" id="[^"]+" value="([^"]*)"', initial.decode("utf-8-sig"))}
    fields.update({PREFIX+"DropDownListMonth": calendar.month_name[month],
                   PREFIX+"DropDownListYear": str(year), "__EVENTTARGET": PREFIX+"DropDownListMonth"})
    return urlencode(fields).encode()


def month_rows(raw, year, month):
    source = raw.decode("utf-8-sig")
    cells = {}
    for block in re.findall(r'<td class="calendarRow[^"]*".*?</td>', source, re.S):
        day = re.search(r"ByDay\.aspx\?DayID=(\d{8})", block)
        if not day:
            continue
        day = datetime.strptime(day[1], "%m%d%Y").date()
        if (day.year, day.month) == (year, month):
            cells[day] = set(re.findall(r'ByEvent\.aspx\?EventID=(\d+)', block, re.I))
    if len(cells) != calendar.monthrange(year, month)[1]:
        raise ValueError(f"Bad index {year}-{month}")
    return cells


class Sources:
    def __init__(self, out, download=False, prior=PRIOR, spacing=.33):
        self.out = out
        self.raw = out / "raw"
        self.raw.mkdir(exist_ok=True, parents=True)
        self.prior = prior
        self.download = download
        self.mutex = threading.Lock()
        self.spacing = spacing
        self.stop = threading.Event()
        self.next_at = 0
        self.index = {}

    def get(self, key, url, form=None):
        if not (url.startswith(CLERK) or re.fullmatch(
                re.escape(STATIC)+r"[A-Z]{2}/[A-Z]{2}\d{2}/\d{8}/\d{6}/"+LOCATOR.pattern+r"\.xml", url)):
            raise ValueError("Unexpected public House URL")
        meta = self.raw/(key+".json")
        if (not meta.exists() and self.prior and key.startswith(("day-", "event-", "detail-"))
                and (self.prior/(key+".json")).exists()):
            for suffix in (".body", ".json"):
                save(self.raw/(key+suffix), (self.prior/(key+suffix)).read_bytes())
        if self.stop.is_set():
            raise RuntimeError("Stopped capture")
        body = self.raw/(key+".body")
        method = "POST" if form else "GET"
        if not meta.exists():
            if not self.download:
                raise FileNotFoundError(key)
            for attempt in range(4):
                with self.mutex:
                    time.sleep(max(0, self.next_at-time.monotonic()))
                    if self.stop.is_set():
                        raise RuntimeError("Stopped capture")
                    self.next_at = time.monotonic()+self.spacing
                cmd = ["curl", "-sS", "--connect-timeout", "10", "--max-time", "30",
                       "--max-filesize", "8000000", "-w", "%{http_code}\n%header{date}"]
                if form:
                    cmd.extend(["--data-binary", "@-"])
                result = subprocess.run([*cmd, "--output", str(body)+".part", url],
                                        input=form, capture_output=True)
                status, _, stamp = result.stdout.decode().partition("\n")
                if status in ("403", "429"):
                    self.stop.set()
                    raise ValueError(f"Access refused at {key}, stopping")
                if not result.returncode and status in ("200", "404"):
                    break
                with self.mutex:
                    self.next_at = time.monotonic()+4*(attempt+1)
            if result.returncode or status not in ("200", "404"):
                raise ValueError((key, status, result.returncode))
            part = Path(str(body)+".part")
            raw = part.read_bytes()
            save(body, raw)
            part.unlink()
            save(meta, pack(dict(key=key, method=method, url=url, status=int(status),
                                 sha256=digest(raw), retrieved=stamp, attempts=attempt+1)))
        info = json.loads(meta.read_bytes())
        raw = body.read_bytes()
        if (info["key"], info["method"], info["url"], info["sha256"]) != (key, method, url, digest(raw)):
            raise ValueError(f"Cache mismatch {key}")
        self.index[key] = info
        return raw if info["status"] == 200 else b""


def parallel(work, args, name):
    rows = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i, result in enumerate(pool.map(work, args), 1):
            rows.append(result)
            if i % 40 == 0 or i == len(args):
                print(name, i, "of", len(args), flush=True)
    return rows


def months(source):
    initial = source.get("month-base", MONTH)
    def work(ym):
        y, m = ym
        return month_rows(source.get(f"month-{y}-{m:02}", MONTH, month_form(initial, y, m)), y, m)
    args = [(y, m) for y in range(STOP.year, START_YEAR-1, -1) for m in range(12, 0, -1)]
    entries = {d: ids for table in parallel(work, args, "Month") for d, ids in table.items() if d <= STOP and ids}
    print("Nonempty dates", len(entries), dict(Counter(day.year for day in entries)), flush=True)
    return entries


def day_rows(raw, day):
    text = raw.decode("utf-8-sig")
    expected = day.strftime("%A, %B ")+str(day.day)+day.strftime(", %Y")
    if f'id="LabelPageTitle">{expected}</span>' not in text:
        raise ValueError(f"Wrong House calendar day {day}")
    rows = {}
    for row in re.findall(r"<tr[^>]*>(.+?)</tr>", text, re.I|re.S):
        m = re.search(r'ByEvent\.aspx\?EventID=(\d+)"\s+title="([^"]*)"', row, re.I)
        if m:
            rows[m[1]] = html.unescape(m[2])
    if set(rows) != set(re.findall(r'ByEvent\.aspx\?EventID=(\d+)', text, re.I)):
        raise ValueError(f"Unparsed House calendar entries on {day}")
    return rows


def days(source, entries):
    def work(day):
        url = CLERK+"ByDay.aspx?DayID="+day.strftime("%m%d%Y")
        return day, day_rows(source.get("day-"+str(day), url), day)
    return dict(parallel(work, sorted(entries, reverse=True), "Day"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--stop", choices=("months", "days"), default="days")
    args = parser.parse_args()
    source = Sources(args.out, args.download)
    selected = months(source)
    if args.stop != "months":
        rows = days(source, selected)
        print("Daily listings", sum(map(len, rows.values())))
