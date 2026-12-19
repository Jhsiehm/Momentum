"""Extend the frozen Senate Committee Meetings archive. Reuse the original 115–119 capture."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path
import re
import threading
import time

from scripts import agenda_senate_capture as original

BASE = Path("data/expanded-20261219/senate")
ARCHIVE = BASE/"raw"
PRIOR = original.ARCHIVE
FIRST = date(2003, 1, 3)
LAST = date(2026, 12, 9)
HIT = re.compile(rb'<relatedItem type="constituent" ID="id-([^"]+)"[^>]*>\s*<titleInfo>\s*'
                 rb'<title>\s*SENATE COMMITTEE MEETINGS\s*</title>', re.I)
LOCK = threading.Lock()
next_request = 0.


def days():
    d = FIRST
    while d <= LAST:
        if d.weekday() in (0, 2):
            yield d.isoformat()
        d += timedelta(days=1)


def fetch(name, url):
    global next_request
    if not (ARCHIVE/(name+".json")).exists():
        with LOCK:
            time.sleep(max(0., next_request-time.monotonic()))
            next_request = time.monotonic()+.19
    return original.fetch(name, url)


def collect(day):
    pkg = "CREC-"+day
    xml, meta = fetch(day, original.HOST+"metadata/pkg/"+pkg+"/mods.xml")
    counts = Counter({"issue_"+str(meta["http"]): 1})
    for name in HIT.findall(xml):
        key = name.decode("ascii")
        if not re.fullmatch(pkg+r"-pt\d+-Pg[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", key):
            raise ValueError(key)
        _, report = fetch(key, original.HOST+"content/pkg/"+pkg+"/html/"+key+".htm")
        counts["article_"+str(report["http"])] += 1
    return counts


def capture():
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    old = set(original.days())
    original.ARCHIVE = ARCHIVE
    todo = [day for day in days() if day not in old]
    print(len(todo), "new dates", len(old), "previous dates", flush=True)
    stats = Counter()
    with ThreadPoolExecutor(max_workers=3) as executor:
        for i, counts in enumerate(executor.map(collect, reversed(todo)), 1):
            stats.update(counts)
            if i % 50 == 0 or i == len(todo):
                print(i, todo[-i], stats, flush=True)


if __name__ == "__main__":
    capture()
