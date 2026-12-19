"""Capture Senate Committee Meetings announcements in Monday and Wednesday Congressional Records."""
from collections import Counter
from datetime import date, datetime, timedelta, timezone
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time

BASE = Path("data/agenda-20261219/senate")
ARCHIVE = BASE/"raw"
HOST = "https://www.govinfo.gov/"
LAST = date(2026, 11, 25)
NEXT = 0.


def days():
    day = date(2017, 1, 3)
    while day <= LAST:
        if day.weekday() in (0, 2):
            yield day.isoformat()
        day += timedelta(days=1)


def fetch(key, url):
    global NEXT
    target = ARCHIVE/(key+".json")
    if not target.exists():
        for attempt in range(3):
            time.sleep(max(0., NEXT-time.monotonic()))
            NEXT = time.monotonic()+.32
            item = key+"."+str(attempt)
            raw, headers = ARCHIVE/(item+".body"), ARCHIVE/(item+".headers")
            proc = subprocess.run(["curl", "-sS", "--compressed", "--connect-timeout", "8", "--max-time", "30",
                                   "-D", str(headers), "-o", str(raw), "-w", "%{http_code}", url],
                                  stdout=subprocess.PIPE, text=True)
            content = raw.read_bytes() if raw.exists() else b""
            status = int(proc.stdout or 0)
            meta = dict(url=url, http=status, code=proc.returncode, attempt=attempt+1,
                        sha256=hashlib.sha256(content).hexdigest(), bytes=len(content),
                        captured=datetime.now(timezone.utc).isoformat(), key=item)
            (ARCHIVE/(item+".gz")).write_bytes(gzip.compress(content, mtime=0))
            if raw.exists():
                raw.unlink()
            if not proc.returncode and status in (200, 301, 302, 404):
                break
            time.sleep(2**(attempt+1))
        with target.open("x") as f:
            json.dump(meta, f, sort_keys=True)
    meta = json.loads(target.read_bytes())
    content = gzip.decompress((ARCHIVE/(meta["key"]+".gz")).read_bytes())
    if url != meta["url"] or hashlib.sha256(content).hexdigest() != meta["sha256"]:
        raise ValueError("Source drift "+key)
    return content, meta


def capture():
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    counts = Counter()
    for i, day in enumerate(days(), 1):
        issue = "CREC-"+day
        xml, meta = fetch(day, HOST+"metadata/pkg/"+issue+"/mods.xml")
        counts[str(meta["http"])] += 1
        hits = re.findall(rb'<relatedItem type="constituent" ID="id-([^"]+)"[^>]*>\s*<titleInfo>\s*'
                          rb'<title>\s*SENATE COMMITTEE MEETINGS\s*</title>', xml, re.I)
        for raw in hits:
            ident = raw.decode("ascii")
            if not re.fullmatch(issue+r"-pt\d+-PgE\d+(?:-\d+)?", ident):
                raise ValueError(ident)
            _, receipt = fetch(ident, HOST+"content/pkg/"+issue+"/html/"+ident+".htm")
            counts["article_"+str(receipt["http"])] += 1
        if i % 50 == 0:
            print(day, i, counts, flush=True)
    print(i, counts, flush=True)


if __name__ == "__main__":
    capture()
