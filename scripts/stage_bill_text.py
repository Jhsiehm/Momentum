"""Capture and verify GovInfo Congressional Bills XML in 20 session-level ZIPs.

Only --download uses the network. Existing captures are checked in place and never
replaced. Fresh public archive bytes can differ from this retrospective snapshot.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile

BASE = "https://www.govinfo.gov/bulkdata/BILLS"
ROOT = Path("data/hierarchy-20261219/text")
GROUPS = tuple(product(range(115, 120), (1, 2), ("hr", "s")))
MEMBER = re.compile(r"BILLS-(11[5-9])(hr|s)([1-9]\d*)([a-z][a-z0-9]*)\.xml")


def require(value, message):
    if not value:
        raise ValueError(message)


def frozen(path, data):
    if path.exists():
        require(path.read_bytes() == data, f"Existing evidence differs at {path}")
    else:
        with path.open("xb") as stream:
            stream.write(data)


def digest(path):
    with path.open("rb") as stream:
        h = sha256()
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def member_key(name):
    match = MEMBER.fullmatch(name)
    require(match, f"Unexpected member {name}")
    c, k, n, version = match.groups()
    return f"{k}{n}-{c}", version


def archive(group, root, download):
    congress, session, kind = group
    name = f"BILLS-{congress}-{session}-{kind}.zip"
    url = f"{BASE}/{congress}/{session}/{kind}/{name}"
    path = root / name
    headers = root / (name + ".headers")
    if not path.exists():
        if not download:
            raise FileNotFoundError(path)
        part = root / (name + ".part")
        require(not part.exists() and not headers.exists(), f"Inspect unfinished capture {part}")
        subprocess.run(["curl", "--fail", "--silent", "--show-error", "--retry", "2",
                        "--max-time", "240", "--max-filesize", "150000000",
                        "--dump-header", str(headers), "--output", str(part), url], check=True)
        part.rename(path)
    response = headers.read_text().strip().split("\n\n")[-1].splitlines()
    meta = {k.lower(): v.strip() for k, v in (line.split(":", 1) for line in response[1:] if ":" in line)}
    require(response[0].split()[1] == "200" and meta["content-type"] == "application/zip"
            and int(meta["content-length"]) == path.stat().st_size, f"HTTP mismatch for {name}")
    with ZipFile(path) as source:
        names = source.namelist()
        require(names and len(set(names)) == len(names), f"Empty or repeated member in {name}")
        keys = [member_key(entry) for entry in names]
        require(all(bid.startswith(kind) and bid.endswith(f"-{congress}") for bid, _ in keys),
                f"Member from another Congress or bill type in {name}")
        expanded = sum(i.file_size for i in source.infolist())
        require(expanded < 2_000_000_000, f"Unusually large archive {name}")
        require(source.testzip() is None, f"ZIP member checksum failure {name}")
    rec = dict(name=name, congress=congress, session=session, bill_type=kind, url=url,
               bytes=path.stat().st_size, expanded_bytes=expanded, response_date=meta["date"],
               last_modified=meta["last-modified"], sha256=digest(path), documents=len(names),
               versions=Counter(v for _, v in keys))
    print(name, rec["documents"], "documents", flush=True)
    return rec, keys


def build(root=ROOT, download=False):
    root.mkdir(exist_ok=True, parents=True)
    # Two workers total, even if all files are absent.
    with ThreadPoolExecutor(max_workers=2) as pool:
        captures = list(pool.map(lambda group: archive(group, root, download), GROUPS))
    members = Counter(key for _, keys in captures for key in keys)
    manifest = dict(source=BASE, archives=[r for r, _ in captures],
                    compressed_bytes=sum(r["bytes"] for r, _ in captures),
                    expanded_bytes=sum(r["expanded_bytes"] for r, _ in captures),
                    documents=sum(members.values()), distinct_versions=len(members),
                    bills=len({bid for bid, v in members}),
                    introduced_bills=len({bid for bid, v in members if v in ("ih", "is")}),
                    repeated_keys=sorted([list(k) for k, v in members.items() if v > 1]))
    frozen(root / "manifest.json", (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode())
    print({k: v for k, v in manifest.items() if k not in ("archives", "repeated_keys")})
    print("Repeated keys", len(manifest["repeated_keys"]), "manifest SHA-256", digest(root / "manifest.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--download", action="store_true", help="Download missing official ZIPs")
    args = parser.parse_args()
    build(args.root, args.download)
