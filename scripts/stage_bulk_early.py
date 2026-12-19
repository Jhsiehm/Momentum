"""Build the historical resolving-differences supplement, with no model use."""
import argparse
import csv
import hashlib
import io
import json
import re
import struct
import subprocess
import zipfile
import zlib
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

if __package__:
    from .stage_bulk import ROOT, save_once
else:
    from stage_bulk import ROOT, save_once


# Pinned public central directories. Acquire only the listed ZIP entries.
SOURCES = (
    ("bills", "tail", 1936532215, '"0bf8a3965f82c68676ec5b1859c1cd74-58"',
     "8fa40bc106615a3243e505e6d44d8bd4a02119c957412880175ff71166d68a49",
     ("bills_actions.csv", "bills.csv", "bills_subjects.csv")),
    ("committees", "committee-tail", 17839435, '"212643cf5cf58c8490750f9e25b1fc54"',
     "03a86783f978971302c6d45f0d0b3a12755ce7d2aa3dae5bf0913b3cc0436df4",
     ("committees.csv", "committees_history.csv", "committees_bills.csv")),
)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def capture(root, name, url, size, etag, start, stop, offline):
    """Read a half-open byte range. Reject any full-object response."""
    path = root / (name + ".bin")
    headers = root / (name + ".headers")
    if not path.exists():
        if offline:
            raise FileNotFoundError(path)
        part = root / (name + ".part")
        if part.exists() or headers.exists():
            raise FileExistsError(f"Incomplete capture of {name}. Use a fresh directory.")
        subprocess.run([
            "curl", "--fail", "--silent", "--show-error", "--max-time", "180",
            "--max-filesize", str(stop - start), "--dump-header", str(headers),
            "--range", f"{start}-{stop-1}", "--header", f"If-Match: {etag}",
            "--output", str(part), url,
        ], check=True)
        part.rename(path)
    lines = headers.read_text().strip().splitlines()
    meta = {line.partition(": ")[0].lower(): line.partition(": ")[2] for line in lines[1:]}
    expected = f"bytes {start}-{stop-1}/{size}"
    if (lines[0].split()[1] != "206" or meta.get("content-range") != expected
            or meta.get("etag") != etag or int(meta["content-length"]) != stop-start
            or path.stat().st_size != stop-start):
        raise ValueError(f"Invalid range/identity for {name}")
    raw = path.read_bytes()
    return raw, dict(url=url, name=name, range=expected, etag=etag, sha256=digest(raw),
                     response_date=meta["date"], version=meta["x-amz-version-id"])


def acquire(root, offline):
    root.mkdir(exist_ok=True, parents=True)
    receipts = []
    for category, key, size, etag, pin, names in SOURCES:
        url = f"https://downloads.bicam.net/{category}/bicam_{category}.zip"
        offset = size - 65536
        tail, receipt = capture(root, key, url, size, etag, offset, size, offline)
        if digest(tail) != pin:
            raise ValueError(f"{category} central directory changed")
        receipts.append(receipt)
        with zipfile.ZipFile(io.BytesIO(tail)) as source:
            if len(set(source.namelist())) != len(source.namelist()):
                raise ValueError("Duplicate directory entries")
            offsets = [i.header_offset + offset for i in source.infolist()]
            for name in names:
                entry = source.getinfo(name)
                start = entry.header_offset + offset
                stop = min(n for n in offsets if n > start)
                if (entry.compress_type != 8 or entry.flag_bits & 1 or not 0 <= start < stop
                        or stop-start > 100_000_000 or entry.file_size > 350_000_000):
                    raise ValueError(f"Unexpected ZIP metadata for {name}")
                raw, info = capture(root, name, url, size, etag, start, stop, offline)
                header = struct.unpack("<IHHHHHIIIHH", raw[:30])
                nlen, elen = header[-2:]
                if (header[0] != 0x04034B50 or header[2:4] != (entry.flag_bits, 8)
                        or raw[30:30+nlen].decode() != name or info["version"] != receipt["version"]):
                    raise ValueError(f"Header or source identity mismatch for {name}")
                pos = 30 + nlen + elen
                decoder = zlib.decompressobj(-15)
                data = decoder.decompress(raw[pos:pos+entry.compress_size], entry.file_size + 1)
                if (not decoder.eof or decoder.unused_data or decoder.unconsumed_tail
                        or len(data) != entry.file_size or zlib.crc32(data) != entry.CRC):
                    raise ValueError(f"Length or CRC mismatch for {name}")
                save_once(root / name, data)
                info.update(decoded_sha256=digest(data), decoded_bytes=len(data))
                receipts.append(info)
                print(name, info["decoded_sha256"], flush=True)
                del raw, data
    save_once(root / "manifest.json", (json.dumps(receipts, indent=2, sort_keys=True) + "\n").encode())


IN_SCOPE = re.compile(r"(hr|s)([1-9]\d*)-(106|107)")
RESOLUTION = {"19500", "20500", "21000", "23000"}


def records(directory, name):
    # Some BICAM actions have a bare CR in an unquoted text field. Preserve
    # physical LF record boundaries and quoted multiline fields.
    with (directory / (name + ".csv")).open(newline="\n", encoding="utf-8-sig") as stream:
        reader = csv.reader(line.replace("\r", " ") for line in stream)
        header = next(reader)
        for row in reader:
            if len(row) != len(header):
                raise ValueError(f"Unexpected column count at {name}:{reader.line_num}")
            yield row


def resolving(action):
    return action["type"] == "ResolvingDifferences" or (
        action["source"] == "9" and (action["code"] in RESOLUTION
                                      or action["text"].startswith("Resolving differences")))


def actions_by_bill(directory):
    result = defaultdict(list)
    for _, key, code, day, text, kind, _, source, _, _ in records(directory, "bills_actions"):
        if IN_SCOPE.fullmatch(key):
            result[key].append(dict(date=date.fromisoformat(day).isoformat(),
                                    type=kind, code=code.removesuffix(".0"),
                                    source=source.removesuffix(".0"), text=text))
    return result


def committees(directory, rows):
    names = {}
    for code, name, chamber, sub, *_ in records(directory, "committees"):
        names[code] = (name, chamber, sub)
    history = defaultdict(list)
    for code, _, loc, start, end, *_ in records(directory, "committees_history"):
        if loc:
            history[code].append((start[:10], end[:10], loc))
    lookup = defaultdict(dict)
    for code, key, _, stamp, _ in records(directory, "committees_bills"):
        if key in rows:
            day = stamp[:10] or rows[key]["intro"]
            lookup[key][code] = min(day, lookup[key].get(code, day))
    fallback, unresolved = Counter(), Counter()
    for key, entry in rows.items():
        assignments = sorted(lookup[key].items(), key=lambda it: (it[1], it[0]))
        for code, day in assignments:
            label, chamber, sub = names.get(code, ("", "", ""))
            if chamber in ("", "missing"):
                chamber = {"h": "house", "s": "senate", "j": "joint"}.get(code[:1], "")
            dated = [loc for start, end, loc in history[code]
                     if start <= day and (not end or end >= day)]
            if len(set(dated)) == 1:
                label = dated[0] + (" Subcommittee" if sub == "True" else " Committee")
            elif label and label != "MISSING":
                fallback[code] += 1
            else:
                unresolved[code] += 1
                label = f"Unresolved committee ({code})"
            field = "subcommittees" if sub == "True" else "committees"
            entry[field].append(f"{chamber.title()} {label}".strip())
    return dict(committee_fallback=dict(fallback), committee_unresolved=dict(unresolved))


def build(directory):
    actions = actions_by_bill(directory)
    eligible, excluded, dates = {}, {}, {}
    counts = Counter()
    diagnostics = defaultdict(list)
    for key, history in actions.items():
        resolution = sorted(a["date"] for a in history if resolving(a))
        if not resolution:
            continue
        loc = [a for a in history if a["source"] == "9"]
        missing = sorted({"8000", "17000"} - {a["code"] for a in loc})
        if missing:
            excluded[key] = dict(missing=missing, triggers=[a for a in history if resolving(a)])
            continue
        second = max(min(a["date"] for a in loc if a["code"] == code)
                     for code in ("8000", "17000"))
        if resolution[0] < second:
            diagnostics["trigger_before_second"].append(key)
        laws = sorted({a["date"] for a in loc if a["code"] in ("36000", "41000")})
        if len(laws) > 1:
            diagnostics["multiple_law_dates"].append(key)
        dates[key] = next((d for d in resolution if d >= second), resolution[0])
        if dates[key] < second:
            diagnostics["no_trigger_after_second"].append(key)
        eligible[key] = dict(id=key, committees=[], subcommittees=[], subjects=[], law=laws[0] if laws else None,
                             actions=sorted(history, key=lambda a: a["date"], reverse=True))
    for row in records(directory, "bills"):
        key, kind, number, congress, title = row[:5]
        if not IN_SCOPE.fullmatch(key):
            continue
        if key != f"{kind}{number}-{congress.removesuffix('.0')}":
            raise ValueError(f"Bill identity mismatch {key}")
        counts["bills"] += 1
        if key not in actions:
            diagnostics["no_actions"].append(key)
        if not row[15]:
            diagnostics["missing_reported_action_count"].append(key)
        elif len(actions.get(key, [])) != int(float(row[15])):
            diagnostics["reported_action_count_mismatch"].append(key)
        if key not in eligible:
            continue
        entry = eligible[key]
        if "intro" in entry:
            raise ValueError(f"Duplicate bill {key}")
        entry.update(intro=date.fromisoformat(row[8]).isoformat(), title=title, policy=row[13])
        if bool(entry["law"]) != (row[10] == "True"):
            diagnostics["law_flag_mismatch"].append(key)
    for key, subject, _ in records(directory, "bills_subjects"):
        if key in eligible and subject:
            eligible[key]["subjects"].append(subject)
    committee_audit = committees(directory, eligible)
    for key, entry in eligible.items():
        entry["subjects"] = sorted(set(entry["subjects"]))
        for field in ("title", "policy", "subjects", "committees"):
            if not entry[field]:
                diagnostics["no_" + field].append(key)
        if not entry["intro"] <= dates[key]:
            raise ValueError(f"Resolution before introduction {key}")
    ordered = sorted(eligible, key=lambda k: (-date.fromisoformat(dates[k]).toordinal(), k))
    stream = b"".join((json.dumps(eligible[k], sort_keys=True) + "\n").encode() for k in ordered)
    summary = dict(counts=counts, eligible=len(eligible), excluded=excluded,
                   by_congress=Counter(key.split("-")[1] for key in eligible),
                   min_date=min(dates.values()), max_date=max(dates.values()),
                   action_rows=sum(map(len, actions.values())), action_ids=len(actions),
                   sha256=digest(stream), diagnostics={k: sorted(v) for k, v in diagnostics.items()},
                   **committee_audit)
    return stream, summary


def run(root, offline):
    directory = root / "bicam"
    acquire(directory, offline)
    stream, summary = build(directory)
    save_once(root / "early.jsonl", stream)
    save_once(root / "early-audit.json", (json.dumps(summary, indent=2, sort_keys=True) + "\n").encode())
    print(summary["eligible"], "eligible.", summary["sha256"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    run(args.root, not args.download)
