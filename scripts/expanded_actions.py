"""Extend the dated committee-event archive to Congresses 108–119 without fitting."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import json
import re
import subprocess
import sys

if __package__:
    from . import agenda_actions as previous
else:
    import agenda_actions as previous


CODE = Path("scripts/expanded_actions.py")
OUT = Path("data/expanded-20261219/actions")
PARSER = "5beb0b4b05d7a225205c2409d62efc7f1a8aeaf61e652810b17445bcd010b5ba"
REFERENCE = {
    "events.tsv": "3f2561cbddb46ae05cefc01700648e568ecee9aef9a273c18530533cf872b800",
    "evidence.tsv": "44c0d60f69cce0ecd404b86ca429f68d5413158060e6795974fdd9be5f208769",
    "inventory.tsv": "b1d75adde42e339cf85fc633c41ceb21455034a068817bc7d46a956984325d6d",
}
PARENT_REFERRAL = re.compile(r"\breferred to (?:the )?subcommittee\b|^late referral to subcommittee\b")
OTHER_MEASURE = re.compile(r"\bincorporated into (?:measure )?(?:s\.|h\.\s*r\.)\s*\d+.*\bordered to be reported\b")
JOINT = re.compile(r"^committees on [^.]+\. joint hearings? held\b")
EVIDENCE = {**previous.REASONS, 5: "matched_activity"}
check = previous.require
digest = previous.digest


def parent(code):
    return "jcse00" if (code or "").lower() == "jcse00" else previous.parent(code)


def kinds(category, text, audit):
    """Older templates. Retain the original rules for the exact 114–119 overlap."""
    normalized = " ".join(text.casefold().split())
    if category == "IntroReferral" and JOINT.search(normalized):
        audit["joint_hearing_in_introreferral"] += 1
        return {"hearing"}
    if category != "Committee":
        return set()
    result = set(previous.action_kinds(normalized))
    if "order" in result and OTHER_MEASURE.search(normalized):
        result.remove("order")
        audit["other_measure_order"] += 1
    if "referral" not in result and PARENT_REFERRAL.search(normalized):
        result.add("referral")
        audit["alternate_referral_text"] += 1
    if "held a joint hearing" in normalized:
        result.add("hearing")
        audit["held_joint_hearing"] += 1
    if re.search(r"\bbegan consideration of\b", normalized):
        result.add("consideration")
        audit["began_consideration"] += 1
    return result


def reconcile(events, audit):
    """Use only same-bill and same-day corroboration. Ambiguous orders remain unknown."""
    for d, code, kind in list(events):
        if code != "unknown":
            continue
        if kind == "order":
            markup = {p for (day, p, k), e in events.items()
                      if day == d and p != "unknown" and k == "markup" and e == 3}
            other = {p for day, p, _ in events if day == d and p != "unknown"}
            if len(markup) == 1 and other == markup:
                del events[d, code, kind]
                events.setdefault((d, next(iter(markup)), kind), 4)
                audit["inferred_order"] += 1
        else:
            same = [(day, p, k) for (day, p, k), e in events.items()
                    if day == d and p != "unknown" and k == kind and e & 2]
            if len(same) == 1:
                del events[d, code, kind]
                if events[same[0]] == 2:
                    events[same[0]] = 5
                    audit["matched_activity_"+kind] += 1
                else:
                    audit["redundant_unattributed_"+kind] += 1


def extract(bill, congress, audit):
    if congress >= 114:
        return previous.extract(bill, congress, audit)
    intro, origin = bill.findtext("introducedDate"), bill.findtext("originChamber")
    if intro:
        check(date.fromisoformat(intro).isoformat() == intro, "Invalid introduction")
    end = f"{1789+2*congress}-01-03"
    initial, events = set(), {}

    def add(day, panel, kind, bit):
        audit["raw_"+EVIDENCE[bit]+"_"+kind] += 1
        if not day or not intro:
            audit["missing_date"] += 1
            return
        check(date.fromisoformat(day).isoformat() == day, "Invalid date")
        if day < intro or day >= end:
            audit[("before_intro_" if day < intro else "after_cutoff_")+kind] += 1
            return
        key = day, panel, kind
        events[key] = events.get(key, 0) | bit

    for a in bill.findall("actions/item"):
        matches = kinds(a.findtext("type"), a.findtext("text", ""), audit)
        if matches:
            codes = {parent(t.text) for t in a.findall("committees/item/systemCode")}
            for panel in codes or {"unknown"}:
                for kind in matches:
                    add(a.findtext("actionDate"), panel, kind, 1)
    for body in bill.findall("committees/item") + bill.findall("committees/billCommittees/item"):
        code = parent(body.findtext("systemCode"))
        for unit in [body, *body.findall("subcommittees/item")]:
            sub = unit is not body
            if sub:
                check(parent(unit.findtext("systemCode")) in ("unknown", code), "Parent identity mismatch")
            for a in unit.findall("activities/item"):
                stamp, name = a.findtext("date", ""), a.findtext("name", "").strip().casefold()
                if (not sub and intro and stamp[:10] == intro and body.findtext("chamber") == origin
                        and name in ("referred to", "reported original measure") and code != "unknown"):
                    initial.add(code)
                kind = previous.activity_kind(name, sub)
                if kind:
                    day = previous.local_day(stamp)
                    if day and day != stamp[:10]:
                        audit["eastern_date_shift_"+kind] += 1
                    add(day, code, kind, 2)
    reconcile(events, audit)
    return intro, "|".join(sorted(initial)) or "unknown", events


def inputs():
    check(digest(previous.CODE) == PARSER and digest(previous.MANIFEST) == previous.PIN, "Changed parser or index")
    data = json.loads(previous.MANIFEST.read_bytes())["archives"]
    items = sorted((a for a in data if 108 <= a["congress"] <= 119 and a["bill_type"] in ("hr", "s")),
                   key=lambda a: a["name"])
    check(len(items) == len({(a["congress"], a["bill_type"]) for a in items}) == 24, "Missing archive")
    pins = {str(CODE): digest(CODE), str(previous.CODE): PARSER, str(previous.MANIFEST): previous.PIN}
    for item in items:
        p = previous.BULK/item["name"]
        check(item["name"] == f"BILLSTATUS-{item['congress']}-{item['bill_type']}.zip"
              and digest(p) == item["sha256"], "Archive hash mismatch")
        pins[str(p)] = item["sha256"]
    return pins, items


def archive(item):
    c, k = item["congress"], item["bill_type"]
    if c >= 114:
        return previous.archive(item)
    audit, records, evidence = Counter(), [], []
    with ZipFile(previous.BULK/item["name"]) as z:
        check(len(z.namelist()) == len(set(z.namelist())) == item["bills"], "Archive count mismatch")
        for name in z.namelist():
            raw = z.read(name)
            check(b"<!DOCTYPE" not in raw and b"<!ENTITY" not in raw, "Unexpected XML declaration")
            b = ET.fromstring(raw).find("bill")
            legacy = b.find("billType") is not None
            audit["legacy_identity"] += int(legacy)
            n = b.findtext("billNumber" if legacy else "number")
            check(legacy != (b.find("type") is not None) and b.findtext("congress") == str(c)
                  and b.findtext("billType" if legacy else "type").lower() == k and re.fullmatch("[1-9][0-9]*", n)
                  and name == f"BILLSTATUS-{c}{k}{n}.xml", "Bill identity mismatch")
            bid = f"{k}{n}-{c}"
            intro, panels, events = extract(b, c, audit)
            records.append((bid, intro or "", panels))
            evidence.extend((bid, *key, EVIDENCE[value]) for key, value in events.items())
    return records, evidence, audit


def check_overlap(path):
    h = sha256()
    with path.open("rb") as f:
        h.update(next(f))
        for line in f:
            if int(line.split(b"\t", 1)[0][-3:]) >= 114:
                h.update(line)
    check(h.hexdigest() == REFERENCE[path.name], "Modern records changed in "+path.name)


def build(lock):
    pins, items = inputs()
    check(sha256(json.dumps(pins, sort_keys=True).encode()).hexdigest() == lock, "Input drift")
    audit, per_file, inventory, evidence = Counter(), {}, [], []
    dest = Path("out")
    with ProcessPoolExecutor(4) as pool:
        for item, (bills, details, diagnostics) in zip(items, pool.map(archive, items)):
            inventory.extend(bills)
            evidence.extend(details)
            per_file[item["name"]] = dict(xml=len(bills), diagnostics=diagnostics, **previous.summarize(details))
            audit.update(diagnostics)
    inventory.sort()
    evidence.sort()
    check(len({x[0] for x in inventory}) == len(inventory), "Repeated bill")
    check(len({x[:4] for x in evidence}) == len(evidence), "Repeated event")
    previous.write(dest/"inventory.tsv", ("id", "intro", "panels"), inventory)
    previous.write(dest/"events.tsv", previous.EVENTS, (row[:4] for row in evidence))
    previous.write(dest/"evidence.tsv", (*previous.EVENTS, "source"), evidence)
    for path in dest.glob("*.tsv"):
        check_overlap(path)
    record = dict(version="expanded-actions-v1", image=previous.IMAGE, inputs=pins, lock=lock,
                  cutoff=previous.END, archive=per_file, xml=len(inventory), diagnostics=audit,
                  initial_unknown=sum(x[2] == "unknown" for x in inventory), zone="America/New_York",
                  **previous.summarize(evidence), reproduced_114_119=REFERENCE,
                  hashes={p.name: digest(p) for p in dest.glob("*.tsv")})
    with (dest/"manifest.json").open("x") as f:
        json.dump(record, f, indent=2, sort_keys=True)
        f.write("\n")


def launch():
    pins, _ = inputs()
    lock = sha256(json.dumps(pins, sort_keys=True).encode()).hexdigest()
    args = ["docker", "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges"]
    for p in sorted(pins):
        args += ["--mount", f"type=bind,source={Path(p).resolve(strict=True)},target=/study/{p},readonly"]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT.parent) as tmp:
        folder = Path(tmp)
        subprocess.run(args + ["--mount", f"type=bind,source={folder.resolve()},target=/study/out",
                               previous.IMAGE, "-O", str(CODE), "_inside", lock], check=True)
        meta = json.loads((folder/"manifest.json").read_bytes())
        check(meta["inputs"] == pins and meta["lock"] == lock, "Changed binding")
        check(all(digest(folder/name) == h for name, h in meta["hashes"].items()), "Changed output")
        if OUT.exists():
            check(all(digest(OUT/p.name) == digest(p) for p in folder.iterdir()), "Refusing to replace files")
        else:
            folder.rename(OUT)
        for name in (*meta["hashes"], "manifest.json"):
            print(name, digest(OUT/name))


if __name__ == "__main__":
    if sys.argv[1:2] == ["_inside"]:
        build(sys.argv[2])
    else:
        launch()
