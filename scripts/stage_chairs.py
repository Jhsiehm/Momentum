"""Reconstruct standing-committee chair proxies, 115th–118th Congresses.

Read pinned roster history in a bare git clone. No bill or vote data enter.
Apply inclusive date exceptions before using any calendar-year lookup.
"""
import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


ROOT = Path("data/stage-study")
HOUSE = "HSAG HSAP HSAS HSBA HSBU HSED HSFA HSGO HSHA HSHM HSIF HSII HSJU HSPW HSRU HSSM HSSO HSSY HSVR HSWM".split()
SENATE = "SSAF SSAP SSAS SSBK SSBU SSCM SSEG SSEV SSFI SSFR SSGA SSHR SSJU SSRA SSSB SSVA".split()
# Last change to the membership file on or before June 30, 23:59:59 UTC.
PINS = {
    2017: "d1a52b5050862afa237a5279dca23cc4b8bb3c42",
    2018: "fcf7859d6613b147e3ad2944c7bf417ebfa15a75",
    2019: "2579cea09991d24a121ae6a5c5ad613077f3945f",
    2020: "d254b1a7f847a4e6387d2f25a6323c1cd31129be",
    2021: "0d87f6bb8f3afffb23fa34d8dd6d0487ad535571",
    2022: "bde6163b1328b372bf7fde15e6ba8c3eb2c0e95b",
    2023: "98e8dceb1a11f11efec77b616e6bc344d38e2233",
    2024: "c22da268b57fe3a392a142674b78c5e7a21acb49",
}
MEMBERS = "committee-membership-current.yaml"


def roster(repository, year, pin):
    def git(*args):
        return subprocess.check_output(["git", "--git-dir", str(repository), *args])
    raw = git("show", pin + ":" + MEMBERS)
    stamp = git("show", "-s", "--format=%cI", pin).decode().strip()
    if not f"{year}-01-01" <= stamp[:10] <= f"{year}-06-30":
        raise ValueError("Snapshot outside expected period")
    # Narrow reader for the fixed historic exports, never arbitrary YAML.
    blocks = re.split(r"^([A-Z0-9]+): *$", raw.decode(), flags=re.M)
    if len(set(blocks[1::2])) != len(blocks[1::2]):
        raise ValueError("Duplicate committee key")
    sections = dict(zip(blocks[1::2], blocks[2::2]))
    chairs = {}
    for code in HOUSE + SENATE:
        records = re.split(r"^- name: ", sections[code], flags=re.M)[1:]
        leaders = [r for r in records if re.search(r"^  title: Chair(?:man|woman)?$", r, re.M)]
        if len(leaders) != 1:
            raise ValueError(f"Unexpected chair count for {year} {code}")
        ids = re.findall(r"^  bioguide: ([A-Z][0-9]{6})$", leaders[0], re.M)
        if len(ids) != 1:
            raise ValueError(f"Missing or duplicate ID for {year} {code}")
        chairs[code.lower() + "00"] = ids[0]
    if len(set(chairs.values())) != 36:
        raise ValueError("Repeated chair needs review")
    return chairs, dict(commit=pin, date=stamp, sha256=sha256(raw).hexdigest())


def exceptions(years):
    """Dates and formal election evidence are documented in the receipt."""
    result = []

    def add(code, start, end, chair=None):
        if start > end or (chair and not re.fullmatch(r"[A-Z]\d{6}", chair)):
            raise ValueError("Invalid exception")
        date.fromisoformat(start)
        date.fromisoformat(end)
        result.append(dict(code=code.lower() + "00", start=start, end=end, chair=chair))

    # Exclude appointment dates themselves because day-only events have no ordering.
    for year, house, senate in [(2017, "01-03", "01-05"), (2019, "01-04", "01-16"),
                                (2021, "01-04", "02-03"), (2023, "01-10", "02-02")]:
        for code in HOUSE + SENATE:
            end = house if code in HOUSE else senate
            if year == 2019:
                if code in {"HSAP", "HSBU", "HSIF", "HSBA", "HSRU", "HSWM"}:
                    end = "01-03"
                if code in {"HSSO", "HSHA"}:
                    end = "01-09"
            if year == 2021:
                end = {"HSHA": "01-11", "HSSO": "01-12", "HSRU": "01-12"}.get(code, end)
            if year == 2023:
                end = {"HSHA": "01-25", "HSSO": "02-01"}.get(code, end)
            add(code, f"{year}-01-03", f"{year}-{end}")
    # January 1–2 may belong to the preceding Congress. Do not borrow a new roster.
    for year in (2019, 2021, 2023, 2025):
        for code in HOUSE + SENATE:
            add(code, f"{year}-01-01", f"{year}-01-02")
    add("HSGO", "2017-06-13", "2017-06-13")
    add("HSGO", "2017-06-14", "2017-12-31", years[2018]["hsgo00"])
    add("HSBU", "2018-01-01", "2018-01-11")
    add("SSAP", "2018-01-01", "2018-03-31", years[2017]["ssap00"])
    add("SSAP", "2018-04-01", "2018-04-10")
    add("SSRA", "2018-01-01", "2018-04-09", years[2017]["ssra00"])
    add("SSRA", "2018-04-10", "2018-04-10")
    add("SSAS", "2018-08-25", "2018-09-06")
    add("SSAS", "2018-09-07", "2018-12-31", "I000024")
    add("HSGO", "2019-10-17", "2019-11-21")
    add("HSGO", "2019-11-22", "2019-12-31", years[2020]["hsgo00"])
    add("SSVA", "2019-12-31", "2020-01-07")
    add("HSSO", "2022-09-30", "2022-10-05")
    add("HSSO", "2022-10-06", "2022-12-31", "W000826")
    add("SSFR", "2023-09-22", "2023-09-27")
    add("SSSB", "2023-09-27", "2023-09-27")
    for code in ("SSFR", "SSSB"):
        add(code, "2023-09-28", "2023-12-31", years[2024][code.lower() + "00"])
    for code in ("HSAP", "HSRU"):
        add(code, "2024-01-01", "2024-04-10", years[2023][code.lower() + "00"])
        add(code, "2024-04-11", "2024-04-11")
    result.sort(key=lambda r: (r["code"], r["start"]))
    for a, b in zip(result, result[1:]):
        if a["code"] == b["code"] and a["end"] >= b["start"]:
            raise ValueError("Overlapping exceptions")
    return result


def save(path, data):
    raw = (json.dumps(data, indent=2, sort_keys=True) + "\n").encode()
    if path.exists():
        if path.read_bytes() != raw:
            raise ValueError(f"Refusing to change {path}")
    else:
        with path.open("xb") as f:
            f.write(raw)
    print(sha256(raw).hexdigest(), path)


def main(destination, repository):
    destination.mkdir(parents=True, exist_ok=True)
    years, sources = {}, {}
    for year, pin in PINS.items():
        years[year], sources[year] = roster(repository, year, pin)
    overrides = exceptions(years)
    save(destination / "chairs.json", {c: years[1787 + 2*c] for c in range(115, 119)})
    save(destination / "chairs-by-year.json", years)
    save(destination / "chair-transitions.json", overrides)
    save(destination / "chair-sources.json", sources)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT)
    parser.add_argument("--repository", type=Path, default=ROOT / "chair-history.git")
    args = parser.parse_args()
    main(args.out, args.repository)
