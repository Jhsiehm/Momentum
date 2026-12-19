"""Prepare dated GovInfo committee events in an isolated container. No outcomes or fits."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date, datetime
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from zoneinfo import ZoneInfo
import csv
import json
import re
import subprocess
import sys


IMAGE = "sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515"
CODE = Path("scripts/agenda_actions.py")
BULK = Path("data/stage-bulk")
MANIFEST = BULK / "manifest.json"
PIN = "8fb76412bbbd68f3f10f3d97a92d291a0b239ec98f3b4d86b5fa1f00895e00ce"
OUT = Path("data/agenda-20261219/actions")
END = "2026-12-18"
EAST = ZoneInfo("America/New_York")
PANEL = re.compile(r"(?:[hs]s[a-z]{2}|hlig|slia|slin|spag|scnc)[0-9]{2}")
HEARD = re.compile(r"\bhearings? (?:was |were )?held\b|\bheld (?:a |an |public )?hearings?\b")
MARK = re.compile(r"\bmark[ -]?up (?:session )?(?:was )?held\b|\bmarked up\b")
CONSIDER = re.compile(r"\bconsideration (?:and mark[ -]?up (?:session )?)?(?:was )?held\b")
ORDER = re.compile(r"\bordered (?:the (?:bill|measure) )?(?:to be )?reported\b")
SUB = re.compile(r"^(?:re-)?referred to (?:the )?subcommitte(?:e|es)?\b")
KINDS = ("hearing", "markup", "consideration", "order", "referral")
EVENTS = ("id", "day", "panel", "kind")
REASONS = {1: "action", 2: "activity", 3: "both", 4: "same_day_order"}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def parent(code):
    lower = (code or "").lower()
    return lower[:4] + "00" if PANEL.fullmatch(lower) else "unknown"


def local_day(stamp):
    if not stamp:
        return None
    if len(stamp) == 10:
        return date.fromisoformat(stamp).isoformat()
    value = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    require(value.tzinfo is not None, "Unzoned activity time")
    return value.astimezone(EAST).date().isoformat()


def action_kinds(text):
    txt = " ".join(text.casefold().split())
    if HEARD.search(txt):
        yield "hearing"
    if MARK.search(txt):
        yield "markup"
    if CONSIDER.search(txt):
        yield "consideration"
    if ORDER.search(txt) and not re.search(r"\b(?:failed|defeated|withdrawn|not ordered)\b", txt):
        yield "order"
    if SUB.search(txt):
        yield "referral"


def activity_kind(name, sub):
    if sub and name == "referred to":
        return "referral"
    if name in ("hearings by", "hearings by (full committee)", "hearings by (subcommittee)"):
        return "hearing"
    if name == "markup by":
        return "markup"
    return None


def extract(b, c, audit):
    intro = b.findtext("introducedDate")
    if intro:
        require(date.fromisoformat(intro).isoformat() == intro, "Invalid introduction date")
    origin = b.findtext("originChamber")
    initial, events = set(), {}
    last = min(END, f"{1789 + 2*c}-01-02")

    def add(day, panel, kind, source):
        audit[f"raw_{REASONS[source]}_{kind}"] += 1
        if not day or not intro:
            audit["missing_date"] += 1
            return
        require(date.fromisoformat(day).isoformat() == day, "Invalid committee date")
        if day < intro or day > last:
            audit[("before_intro_" if day < intro else "after_cutoff_")+kind] += 1
            return
        key = day, panel, kind
        events[key] = events.get(key, 0) | source

    for a in b.findall("actions/item"):
        if a.findtext("type") != "Committee":
            continue
        kinds = tuple(action_kinds(a.findtext("text", "")))
        if not kinds:
            continue
        codes = {parent(v.text) for v in a.findall("committees/item/systemCode")}
        for panel in codes or {"unknown"}:
            for kind in kinds:
                add(a.findtext("actionDate"), panel, kind, 1)
    parents = b.findall("committees/item") + b.findall("committees/billCommittees/item")
    for p in parents:
        panel = parent(p.findtext("systemCode"))
        for unit in [p, *p.findall("subcommittees/item")]:
            sub = unit is not p
            if sub:
                require(parent(unit.findtext("systemCode")) in (panel, "unknown"), "Subcommittee mismatch")
            for a in unit.findall("activities/item"):
                stamp = a.findtext("date", "")
                name = a.findtext("name", "").strip().casefold()
                # Retain v1's published date-prefix definition for the ancillary initial-panel index.
                if (intro and stamp[:10] == intro and not sub and p.findtext("chamber") == origin
                        and name in ("referred to", "reported original measure") and panel != "unknown"):
                    initial.add(panel)
                kind = activity_kind(name, sub)
                if kind:
                    day = local_day(stamp)
                    if day and stamp[:10] != day:
                        audit["eastern_date_shift_"+kind] += 1
                    add(day, panel, kind, 2)
    # Never use a future report or the undated list of committees to label an unattributed order.
    for day, panel, kind in list(events):
        if panel != "unknown" or kind != "order":
            continue
        markup = {p for (d, p, k), evidence in events.items()
                  if day == d and p != "unknown" and k == "markup" and evidence == 3}
        other = {p for d, p, _ in events if day == d and p != "unknown"}
        if len(markup) == 1 and other == markup:
            del events[day, panel, kind]
            events.setdefault((day, next(iter(markup)), kind), 4)
            audit["inferred_order"] += 1
    return intro, "|".join(sorted(initial)) or "unknown", events


def inputs():
    require(digest(MANIFEST) == PIN, "Changed archive manifest")
    manifest = json.loads(MANIFEST.read_bytes())
    items = [a for a in manifest["archives"] if a["congress"] in range(114, 120)
             and a["bill_type"] in ("hr", "s")]
    require(len(items) == len({(a["congress"], a["bill_type"]) for a in items}) == 12, "Incomplete inventory")
    pins = {str(MANIFEST): PIN, str(CODE): digest(CODE)}
    for item in items:
        file = BULK / item["name"]
        require(file.name == f"BILLSTATUS-{item['congress']}-{item['bill_type']}.zip"
                and digest(file) == item["sha256"], "Archive mismatch")
        pins[str(file)] = item["sha256"]
    return pins, sorted(items, key=lambda x: x["name"])


def archive(item):
    c, kind = item["congress"], item["bill_type"]
    audit, records, evidence = Counter(), [], []
    with ZipFile(BULK / item["name"]) as z:
        require(len(z.namelist()) == len(set(z.namelist())) == item["bills"], "Bill count drift")
        for name in z.namelist():
            raw = z.read(name)
            require(b"<!DOCTYPE" not in raw and b"<!ENTITY" not in raw, "Unexpected declaration")
            b = ET.fromstring(raw).find("bill")
            n = b.findtext("number") or b.findtext("billNumber")
            require(b.findtext("congress") == str(c) and (b.findtext("type") or b.findtext("billType")).lower()
                    == kind and n and re.fullmatch("[1-9][0-9]*", n) and name == f"BILLSTATUS-{c}{kind}{n}.xml",
                    "Archive member does not match bill")
            bid = f"{kind}{n}-{c}"
            intro, panels, events = extract(b, c, audit)
            records.append((bid, intro or "", panels))
            for key, flag in events.items():
                evidence.append((bid, *key, REASONS[flag]))
    return records, evidence, audit


def write(path, header, rows):
    with path.open("x", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def summarize(evidence):
    return dict(by_kind=Counter(r[3] for r in evidence), unique_bills=len({r[0] for r in evidence}),
                by_source=Counter(r[3]+"/"+r[4] for r in evidence), events=len(evidence),
                by_chamber=Counter(r[3]+"/"+r[2][0] for r in evidence),
                unknown=sum(r[2] == "unknown" for r in evidence),
                bill_panel_days=len({r[:3] for r in evidence}))


def build(lock):
    pins, items = inputs()
    require(sha256(json.dumps(pins, sort_keys=True).encode()).hexdigest() == lock, "Changed source")
    dest, bills, evidence, audit, by_archive = Path("out"), [], [], Counter(), {}
    with ProcessPoolExecutor(3) as pool:
        for item, (b, e, a) in zip(items, pool.map(archive, items)):
            by_archive[item["name"]] = dict(xml=len(b), diagnostics=a, **summarize(e))
            bills.extend(b)
            evidence.extend(e)
            audit.update(a)
    bills.sort()
    evidence.sort()
    require(len({b[0] for b in bills}) == len(bills) and len({r[:4] for r in evidence}) == len(evidence),
            "Duplicate bill or event")
    write(dest/"events.tsv", EVENTS, (r[:4] for r in evidence))
    write(dest/"evidence.tsv", (*EVENTS, "source"), evidence)
    write(dest/"inventory.tsv", ("id", "intro", "panels"), bills)
    manifest = dict(version="agenda-actions-v1", inputs=pins, image=IMAGE, lock=lock, cutoff=END,
                    zone="America/New_York", xml=len(bills), archive=by_archive, diagnostics=audit,
                    initial_unknown=sum(b[2] == "unknown" for b in bills), **summarize(evidence),
                    hashes={f.name: digest(f) for f in dest.glob("*.tsv")})
    with (dest/"manifest.json").open("x") as f:
        json.dump(manifest, f, sort_keys=True, indent=2)
        f.write("\n")


def launch():
    pins, _ = inputs()
    lock = sha256(json.dumps(pins, sort_keys=True).encode()).hexdigest()
    command = ["docker", "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
               "--security-opt", "no-new-privileges"]
    for p in sorted(pins):
        command += ["--mount", f"type=bind,source={Path(p).resolve(strict=True)},target=/study/{p},readonly"]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT.parent) as tmp:
        folder = Path(tmp)
        subprocess.run(command + ["--mount", f"type=bind,source={folder.resolve()},target=/study/out",
                                  IMAGE, "-O", str(CODE), "_inside", lock], check=True)
        manifest = json.loads((folder/"manifest.json").read_bytes())
        require(manifest["inputs"] == pins and manifest["lock"] == lock, "Input drift")
        require(all(digest(folder/f) == h for f, h in manifest["hashes"].items()), "Output drift")
        if OUT.exists():
            require(all((OUT/p.name).read_bytes() == p.read_bytes() for p in folder.iterdir()),
                    "Refusing to overwrite changed files")
        else:
            folder.rename(OUT)
        for name in (*manifest["hashes"], "manifest.json"):
            print(name, digest(OUT/name))


if __name__ == "__main__":
    if sys.argv[1:2] == ["_inside"]:
        build(sys.argv[2])
    else:
        launch()
