"""119th Congress source extraction only. Run from the repository root.

Run 'chairs' on the host first to materialize the frozen public Git evidence.
'build' verifies the pin, then launches the isolated extraction in the sealed
image. No fit, selection, family exclusion, outcome statistics or predictions.
"""
import argparse
from collections import Counter
from datetime import date, datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile
from zoneinfo import ZoneInfo

if __package__:
    from . import stage_backtest_data as v1, stage_chairs, stage_taxonomy as taxonomy
else:
    import stage_backtest_data as v1
    import stage_chairs
    import stage_taxonomy as taxonomy


require = v1.require
digest = v1.trends.digest
ROOT = Path("data/hierarchy-20261219")
ROSTERS = ROOT / "chairs119.json"
OUTPUT = ROOT / "source119"
REPOSITORY = v1.STUDY / "chair-history.git"
RESET = "7bf2c8f10c850c7fe837bc191e4a93861a5afd8b"
LAST = "6eb22fcac8bc53af454fe03f4adf221f9ddb45ec"
ROSTER_SHA = "cd87a039a11fdbb75ed324a935dc46acb9bdd8405703bebbf3ae61201a180340"
IMAGE = "sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515"
CUTOFF = date(2026, 9, 30)
LATEST = CUTOFF - timedelta(days=90)
TYPES = ("hr", "s")
CODE = {
    "stage_backtest_data": "f6f997358103abd7a4abc14d983622d1b3a87bf6425fb4da667f71a8a9584cf2",
    "stage_taxonomy": "6a689b77c8cde23f7e19e734499421ba735606a2e41f10519dc8678cb7c2d2da",
    "stage_correlates": "3ddab8e58039b37c64f4194b7eb9996ec10fad845fbefc0646a616289fd31e9b",
    "stage_trends": "d01a08241e3e5a713126746000839529a987a770cf3f2a3efcd012073a8dd439",
    "stage_chairs": "9c04670b0dcae93f5baff4138c0c27f28a5dc2468763e511fd63f58854433f96",
}


def parse_roster(raw):
    """Narrow parser for the pinned standing-panel records, omitting vacancies."""
    chunks = re.split(r"^([A-Z0-9]+): *$", raw.decode(), flags=re.M)
    blocks = dict(zip(chunks[1::2], chunks[2::2]))
    require(len(blocks) == len(chunks[1::2]), "Duplicate committee")
    result = {}
    for key in stage_chairs.HOUSE + stage_chairs.SENATE:
        entries = re.split(r"^- name: ", blocks.get(key, ""), flags=re.M)[1:]
        chairs = [e for e in entries if re.search(r"^  title: Chair(?:man|woman)?$", e, re.M)]
        if not chairs:
            continue
        require(len(chairs) == 1, "Multiple chairs for " + key)
        item = chairs[0]
        ids = re.findall(r"^  bioguide: ([A-Z][0-9]{6})$", item, re.M)
        require(len(ids) == 1 and "  rank: 1\n" in item and "  party: majority\n" in item,
                "Ambiguous roster for " + key)
        result[key.lower() + "00"] = ids[0]
    require(len(result) == len(set(result.values())), "Multiple panels for one chair")
    return result


def prepare_rosters():
    """Only mainline membership changes from the 119th reset to the last prior change."""
    def git(*args):
        return subprocess.check_output(["git", "--git-dir", str(REPOSITORY), *args])

    filename = stage_chairs.MEMBERS
    log = git("log", "--first-parent", "--reverse", "--format=%H %cI", RESET+"^.."+LAST,
              "--", filename).decode().splitlines()
    snapshots = []
    for change in log:
        commit, iso = change.split()
        day = datetime.fromisoformat(iso).astimezone(ZoneInfo("America/New_York")).date()
        raw = git("show", commit+":"+filename)
        require(date(2025, 1, 3) <= day < LATEST, "Snapshot outside 119 review period")
        snapshots.append(dict(commit=commit, committed=iso, day=day.isoformat(), roles=parse_roster(raw),
                              sha256=sha256(raw).hexdigest()))
    require(len(snapshots) == 26 and snapshots[0]["commit"] == RESET and not snapshots[0]["roles"]
            and snapshots[-1]["commit"] == LAST, "Wrong snapshot inventory")
    require(all(a["day"] <= b["day"] for a, b in zip(snapshots, snapshots[1:])), "History order")
    data = dict(repository="https://github.com/unitedstates/congress-legislators", path=filename,
                availability="Use the last first-parent revision strictly before introduction, Eastern date",
                snapshots=snapshots)
    ROSTERS.parent.mkdir(parents=True, exist_ok=True)
    v1.trends.save(ROSTERS, data)
    print(digest(ROSTERS), ROSTERS)
    require(digest(ROSTERS) == ROSTER_SHA, "Unexpected 119 roster evidence")


def context(row, parties, snapshots):
    intro = row["intro"]
    roles = next((s["roles"] for s in reversed(snapshots) if s["day"] < intro), {})
    # Use the full latest snapshot. Never backfill a vacancy from an older roster.
    return v1.rates.covariates(row, parties, {intro[:4]: roles}, [])


def window(row, stage):
    """Reject immature observations before asking v1 for a label, even for early hits."""
    require(stage in v1.STAGES, "Bad stage")
    day = row.get(v1.START.get(stage, stage))
    if day and stage == "day30":
        day = (date.fromisoformat(day) + timedelta(days=30)).isoformat()
    end = (date.fromisoformat(day) + timedelta(days=90)).isoformat() if day else None
    if "reserved number" in row["flags"] or not row["intro"] or not day or day < row["intro"]:
        return v1.window(row, stage)
    if day > CUTOFF.isoformat():
        return "post-cutoff checkpoint", day, end, None
    if end > CUTOFF.isoformat():
        return "incomplete window", day, end, None
    status, start, horizon, y = v1.window(row, stage)
    require((day, end) == (start, horizon), "v1 cutoff mismatch")
    return status, day, end, y


def labels(raw, row):
    """No final title, subject, outcome or current status enters mechanism assignment."""
    title = taxonomy.introduced(raw, row)
    policy = (row.get("policy") or "").strip() or taxonomy.UNKNOWN
    return policy, taxonomy.classify(title, policy)["bill_type"]


def inputs():
    pinned = {Path("scripts") / (module + ".py"): value for module, value in CODE.items()}
    pinned.update({p: v1.PINS[p] for p in (v1.PROJECTION / "index.json", v1.ARCHIVES, v1.PERIODS,
                                            v1.rates.PARTIES)})
    pinned[ROSTERS] = ROSTER_SHA
    for path, pin in pinned.items():
        require(digest(path) == pin, f"Input mismatch {path}")
    index = json.loads((v1.PROJECTION / "index.json").read_bytes())
    require(index["inputs"] == pinned[v1.ARCHIVES], "Projection provenance mismatch")
    archive = {i["bill_type"]: i for i in json.loads(v1.ARCHIVES.read_bytes())["archives"]
               if i["congress"] == 119}
    for kind in TYPES:
        src = archive[kind]
        require(src["name"] == f"BILLSTATUS-119-{kind}.zip", "Unexpected archive")
        pinned[v1.trends.BULK / src["name"]] = src["sha256"]
        for c in (118, 119):
            name = f"BILLSTATUS-{c}-{kind}.jsonl"
            pinned[v1.PROJECTION / name] = index["files"][name]
    for path, pin in pinned.items():
        require(digest(path) == pin, f"Input mismatch {path}")
    own = Path("scripts/hierarchy_holdout.py")
    pinned[own] = digest(own)
    return pinned, archive


def projection(c, kind):
    return v1.read_projection(v1.PROJECTION / f"BILLSTATUS-{c}-{kind}.jsonl", c, kind)


def extract(out):
    pinned, archives = inputs()
    parties = json.loads(v1.rates.PARTIES.read_bytes())
    snapshots = json.loads(ROSTERS.read_bytes())["snapshots"]
    previous = v1.history((r for k in TYPES for r in projection(118, k)),
                          json.loads(v1.PERIODS.read_bytes()), {118})
    require(any(p["bills"] for p in previous.values()) and any(p["compared"] for p in previous.values()),
            "Missing prior-Congress history")
    require(not any(out.iterdir()), "Destination is not empty")
    rows, audit, families = [out / name for name in ("rows.jsonl", "dispositions.jsonl", "families.jsonl")]
    diagnostics = Counter()
    sizes, latest_intro = {}, {}
    with rows.open("x") as f, audit.open("x") as d, families.open("x") as a:
        for kind in TYPES:
            item = archives[kind]
            sizes[kind] = 0
            latest_intro[kind] = ""
            with ZipFile(v1.trends.BULK / item["name"]) as z:
                for r in projection(119, kind):
                    sizes[kind] += 1
                    latest_intro[kind] = max(latest_intro[kind], r["intro"] or "")
                    bill = v1.source_bill(z, r)
                    family = v1.family_record(r, bill, diagnostics)
                    v1.record(a, family)
                    interval = v1.parse_dated(bill, r["intro"], r["chamber"], diagnostics)
                    ctx = context(r, parties, snapshots) if r["intro"] else {}
                    policy, mechanism = labels(z.read(f"BILLSTATUS-119{r['id'].split('-')[0]}.xml"), r)
                    for stage in v1.STAGES:
                        status, day, horizon, y = window(r, stage)
                        case = dict(id=r["id"], congress=119, stage=stage, checkpoint=day, horizon=horizon)
                        v1.record(d, dict(**case, status=status))
                        if status != "eligible":
                            require(y is None, "Unexpected indicator on excluded row")
                            continue
                        require(y in (0, 1) and day <= LATEST.isoformat() and horizon <= CUTOFF.isoformat(),
                                "Ineligible observation")
                        x = v1.features(r, stage, day, interval, ctx, previous)
                        v1.record(f, dict(**case, y=y, family=family["family"], sponsor=r.get("sponsor"),
                                          x=x, policy=policy, bill_type=mechanism))
            require(sizes[kind] == item["bills"] == len(z.infolist()), "Archive inventory mismatch")
            require(CUTOFF.isoformat() < latest_intro[kind] <= v1.trends.CUT, "Insufficient archive coverage")
    manifest = dict(version="hierarchy-holdout-119-v1", congresses=[119], stages=v1.STAGES,
                    cutoff=CUTOFF.isoformat(), latest_checkpoint=LATEST.isoformat(),
                    image=IMAGE, inventory=sizes, latest_introduction=latest_intro,
                    source_last_modified={k: item["last_modified"] for k, item in archives.items()},
                    inputs={str(p): h for p, h in pinned.items()},
                    code={p.name: h for p, h in pinned.items() if p.suffix == ".py"},
                    chair_snapshots=[{k: s[k] for k in ("commit", "committed", "sha256")} for s in snapshots],
                    chair_rule="Prior Eastern day, first-parent membership snapshot. Missing panels stay unknown.",
                    history_congress=118, hashes={p.name: digest(p) for p in (rows, audit, families)},
                    limitations="Current public renditions. No historical availability or negative certification. "
                                "Current policy can postdate the checkpoint. Family links are for screening only.",
                    fits=0, predictions=0, release_eligible=False)
    v1.trends.save(out / "manifest.json", manifest)
    verify(out)


def verify(out):
    """Check all identity joins and horizons without aggregating or scoring labels."""
    pinned, archive = inputs()
    receipt = json.loads((out / "manifest.json").read_bytes())
    require(receipt["inputs"] == {str(p): h for p, h in pinned.items()}, "Source drift")
    names = ("families.jsonl", "dispositions.jsonl", "rows.jsonl")
    for name in names:
        require(digest(out / name) == receipt["hashes"][name], "Output drift " + name)
    seen = set()
    with (out / names[0]).open() as families, (out / names[1]).open() as audit, (out / names[2]).open() as rows:
        for line in families:
            family = json.loads(line)
            ident = family["id"]
            require(ident not in seen and ident.endswith("-119"), "Invalid identity")
            seen.add(ident)
            for stage in v1.STAGES:
                case = json.loads(next(audit))
                require((case["id"], case["stage"], case["congress"]) == (ident, stage, 119), "Bad disposition")
                if case.pop("status") != "eligible":
                    continue
                row = json.loads(next(rows))
                start, end = map(date.fromisoformat, (row["checkpoint"], row["horizon"]))
                require(all(row[k] == v for k, v in case.items()) and row["family"] == family["family"]
                        and start + timedelta(days=90) == end <= CUTOFF and row["y"] in (0, 1)
                        and row["bill_type"] and row["policy"] and row["x"]["chair"] in ("Yes", "No", "Unknown"),
                        "Bad source row")
        require(next(audit, None) is None and next(rows, None) is None, "Extra rows")
    require(len(seen) == sum(v["bills"] for v in archive.values()), "Missing families")
    print("Verified", len(seen), "inventory IDs and", len(seen)*len(v1.STAGES), "dispositions")
    print(digest(out / "manifest.json"), out / "manifest.json")


def launch():
    pinned, _ = inputs()
    command = ["docker", "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
               "--security-opt", "no-new-privileges"]
    for p in sorted(pinned):
        command += ["--mount", f"type=bind,source={p.resolve(strict=True)},target=/study/{p},readonly"]
    OUTPUT.mkdir(parents=True, exist_ok=False)
    command += ["--mount", f"type=bind,source={OUTPUT.resolve()},target=/study/{OUTPUT}",
                IMAGE, "scripts/hierarchy_holdout.py", "_inside"]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("step", choices=("chairs", "build", "verify", "_inside"))
    action = cli.parse_args().step
    if action == "chairs":
        prepare_rosters()
    elif action == "build":
        launch()
    elif action == "verify":
        verify(OUTPUT)
    else:
        extract(OUTPUT)
