"""Checked GovInfo XML extraction for the whole-committee and historical-control comparison."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from scripts import stage_backtest_data as data, stage_taxonomy as taxonomy, stage_priority_features as pf
from scripts.stage_backtest_docker import run, stamps, save, verify

ROOT = Path("data/expanded-20261219")
DOCS = Path("docs/operations/runs/2026-12-19-expanded-agenda")
IMAGE = pf.IMAGE
CODE = [Path("scripts/"+k+".py") for k in ("expanded_extract", "stage_backtest_data", "stage_taxonomy",
        "stage_correlates", "stage_trends", "stage_priority_features", "stage_backtest_docker")]
TERMS = range(108, 120)
check = data.require


def read(path):
    return json.loads(path.read_bytes())


def pins():
    verify({str(p): h for p, h in data.PINS.items()})
    index, arch = read(data.PROJECTION/"index.json"), read(data.ARCHIVES)
    check(index["inputs"] == data.PINS[data.ARCHIVES], "Wrong projection vintage")
    files = {str(data.PROJECTION/f): h for f, h in index["files"].items() if f.endswith(".jsonl")}
    files.update({str(data.trends.BULK/r["name"]): r["sha256"] for r in arch["archives"]
                  if r["congress"] in TERMS and r["bill_type"] in ("hr", "s")})
    check(len(files) == 48, "Missing projection or archive")
    files.update(stamps([*CODE, data.PROJECTION/"index.json", data.ARCHIVES]))
    verify(files)
    return files


def one(c):
    audit = Counter()
    with (Path("out")/f"{c}.jsonl").open("x") as stream:
        for kind in ("hr", "s"):
            root = f"BILLSTATUS-{c}-{kind}"
            with ZipFile(data.trends.BULK/(root+".zip")) as z:
                pending = set(z.namelist())
                check(len(pending) == len(z.namelist()), "Duplicate archive member")
                for r in data.read_projection(data.PROJECTION/(root+".jsonl"), c, kind):
                    key = f"BILLSTATUS-{c}{r['id'].split('-')[0]}.xml"
                    pending.remove(key)
                    raw = z.read(key)
                    check(sha256(raw).hexdigest() == r["sha256"] and b"<!DOCTYPE" not in raw and
                          b"<!ENTITY" not in raw, "Changed XML")
                    b = ElementTree.fromstring(raw).find("bill")
                    check(b.findtext("introducedDate") == r["intro"], "Changed introduction")
                    link = data.family_record(r, b, audit)
                    titles = {taxonomy.normalized(t.findtext("title", "")) for t in b.findall("titles/item")
                              if t.findtext("titleType", "").strip().lower() == "official title as introduced"}
                    titles.discard("")
                    title = next(iter(titles), "") if len(titles) <= 1 else None
                    days, members = data.parse_dated(b, r["intro"], r["chamber"], audit)
                    r = {k: r[k] for k in ("id", "congress", "chamber", "intro", "committee", "floor", "first",
                                          "second", "resolve", "house", "senate", "calendar", "law", "flags",
                                          "referrals", "sponsor", "party", "policy")}
                    r["policy"] = (r["policy"] or "").strip() or "Unknown"
                    r["bill_type"] = taxonomy.mechanism(title)[1]
                    bill = pf.parse(raw, key, c, kind, audit)
                    if bill and bill.title:
                        bill = bill._replace(title=bill.title.hex())
                    data.record(stream, dict(row=r, link=link, bill=bill,
                        days=[(d.isoformat(), f) for d, f in days],
                        members=[(d.isoformat(), w.isoformat() if w else None, bio, p) for d, w, bio, p in members]))
                    audit[kind] += 1
                check(not pending, "Missing projection records")
    return c, audit


def inside():
    stats = {}
    with ProcessPoolExecutor(max_workers=3) as pool:
        for c, counts in pool.map(one, TERMS):
            stats[c] = counts
            print(c, counts["hr"], counts["s"], flush=True)
    check(sum(x["hr"]+x["s"] for x in stats.values()) == 144388, "Wrong universe")
    save(Path("out/counts.json"), stats)


def launch():
    files = pins()
    out = ROOT/"extracted"
    out.mkdir()
    run(IMAGE, ROOT, "extract", ["-m", "scripts.expanded_extract", "inside"],
        {p: Path(p) for p in files}, {"out": out})
    verify(files)
    save(out/"manifest.json", dict(inputs=files, outputs=stamps(sorted(out.iterdir())), image=IMAGE))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["inside"]:
        inside()
    elif not sys.argv[1:]:
        launch()
    else:
        raise SystemExit("No arguments expected")
