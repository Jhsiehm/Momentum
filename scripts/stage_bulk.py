"""Acquire or verify the public GovInfo H.R. and S. archives for the stage study.

Run from the repository root. Never replace captured source bytes. A fresh
download may differ from the study snapshot because GovInfo revises records.
"""
import argparse
import hashlib
import json
import re
import subprocess
import zipfile
from pathlib import Path


ROOT = Path("data/stage-bulk")
BASE = "https://www.govinfo.gov/bulkdata/BILLSTATUS"


def save_once(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Existing evidence differs: {path}")
    else:
        with path.open("xb") as stream:
            stream.write(data)


def archive(root, congress, kind, offline):
    name = f"BILLSTATUS-{congress}-{kind}.zip"
    url = f"{BASE}/{congress}/{kind}/{name}"
    path = root / name
    headers = root / (name + ".headers")
    if not path.exists():
        if offline:
            raise FileNotFoundError(path)
        part = root / (name + ".part")
        if part.exists() or headers.exists():
            raise FileExistsError("Incomplete capture. Use a fresh directory.")
        subprocess.run([
            "curl", "--fail", "--silent", "--show-error", "--retry", "2",
            "--max-time", "150", "--max-filesize", "100000000",
            "--dump-header", str(headers), "--output", str(part), url,
        ], check=True)
        part.rename(path)
    response = headers.read_text().strip().split("\n\n")[-1].splitlines()
    if response[0].split()[1] != "200":
        raise ValueError(f"Unexpected HTTP status for {name}")
    meta = dict(line.lower().split(": ", 1) for line in response[1:] if ": " in line)
    if (meta.get("content-type") != "application/zip" or
            int(meta["content-length"]) != path.stat().st_size):
        raise ValueError(f"Bad content type or length for {name}")
    with zipfile.ZipFile(path) as source:
        entries = source.namelist()
        pattern = re.compile(rf"BILLSTATUS-{congress}{kind}([1-9]\d*)\.xml")
        if (not entries or len(entries) != len(set(entries))
                or not all(pattern.fullmatch(item) for item in entries)):
            raise ValueError(f"Empty, duplicate or unexpected ZIP member in {name}")
        if source.testzip() is not None:
            raise ValueError(f"CRC failure for {name}")
        ids = {int(pattern.fullmatch(item)[1]) for item in entries}
    return {
        "name": name, "url": url, "congress": congress, "bill_type": kind,
        "response_date": meta["date"], "last_modified": meta["last-modified"],
        "bytes": path.stat().st_size, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "bills": len(entries), "largest_number": max(ids),
        "numbering_gaps": sorted(set(range(1, max(ids) + 1)) - ids),
    }


def run(root=ROOT, offline=True):
    root.mkdir(exist_ok=True, parents=True)
    archives = [archive(root, c, kind, offline) for c in range(119, 107, -1)
                for kind in ("hr", "s")]
    receipt = {
        "source": BASE, "archives": archives,
        "total_bills": sum(item["bills"] for item in archives),
        "total_bytes": sum(item["bytes"] for item in archives),
        "verification": "Unique member names by congress/type and CRC, HTTP length and ZIP type. "
                        "Numbering gaps do not establish missing bills. No as-of certification.",
    }
    data = (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode()
    save_once(root / "manifest.json", data)
    print(f"{len(archives)} archives, {receipt['total_bills']} bills, "
          f"{receipt['total_bytes']} bytes. Manifest SHA-256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--download", action="store_true", help="Acquire missing archives")
    args = parser.parse_args()
    run(args.root, offline=not args.download)
