"""Create label-separated historical risk sets for the priority study. No fitting or scoring."""
from collections import Counter, defaultdict
import csv
from datetime import date, datetime, timedelta
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile
from zoneinfo import ZoneInfo

from scripts import hierarchy_holdout as hold
from scripts import stage_backtest_data as data
from scripts.stage_backtest_docker import digest, run, save, stamps, verify
from scripts.stage_hierarchy_inputs import components, table
from engine import stage_backtest as v1

ROOT = Path("data/priority-20261219")
PREVIOUS = Path("data/hierarchy-20261219/run1")
OLD = Path("data/backtest-20261218/run1")
LAST = "97261713f5dcd1b846050130cea77eded642268b"
END = "2026-12-10"
SHORT = {"short_intro": "intro_next", "short_committee": "committee_next"}
check = v1.require


def roster():
    """Extend the frozen July roster by first-parent changes through November 26."""
    checks = hold.REPOSITORY
    filename = hold.stage_chairs.MEMBERS

    def git(*args):
        return subprocess.check_output(["git", "--git-dir", str(checks), *args])

    check(digest(hold.ROSTERS) == hold.ROSTER_SHA, "Roster changed")
    snapshots = json.loads(hold.ROSTERS.read_bytes())["snapshots"]
    log = git("log", "--first-parent", "--reverse", "--format=%H %cI", hold.LAST+".."+LAST, "--", filename)
    for line in log.decode().splitlines():
        commit, iso = line.split()
        stamp = datetime.fromisoformat(iso).astimezone(ZoneInfo("America/New_York")).date()
        raw = git("show", commit+":"+filename)
        check(snapshots[-1]["day"] <= stamp.isoformat() <= "2026-11-26", "Roster time")
        snapshots.append(dict(commit=commit, committed=iso, day=stamp.isoformat(),
                              roles=hold.parse_roster(raw), sha256=hold.sha256(raw).hexdigest()))
    check(len(snapshots) == 30 and snapshots[-1]["commit"] == LAST, "Roster extension incomplete")
    save(ROOT/"chairs.json", snapshots)


def short_window(r, tag):
    base = SHORT[tag]
    start = r[data.START[base]]
    if "reserved number" in r["flags"] or not r["intro"]:
        return "reserved or missing introduction", start, None, None
    if not start or start < r["intro"]:
        return "absent checkpoint", start, None, None
    end = (date.fromisoformat(start)+timedelta(days=14)).isoformat()
    c = r["congress"]
    if end >= f"{1789+2*c}-01-03" or end > END:
        return "incomplete", start, end, None
    if c in (117, 118) and not (start[:4] == str(1788+2*c) and "08-01" <= start[5:] <= "12-19"):
        return "outside autumn", start, end, None
    if c == 119 and start < "2026-09-12":
        return "before late period", start, end, None
    event = min((r[k] for k in data.NEXT[base] if r[k]), default=None)
    if event and event <= start:
        return "same day or earlier", start, end, None
    return "eligible", start, end, int(bool(event and event <= end))


def forward_window(r, tag):
    day = r.get(data.START.get(tag, tag))
    if tag == "day30" and day:
        day = (date.fromisoformat(day) + timedelta(days=30)).isoformat()
    if not day:
        return "absent checkpoint", day, None, None
    if day < "2026-07-03":
        return "earlier checkpoint", day, None, None
    if day > "2026-09-11":
        return "incomplete", day, None, None
    return data.window(r, tag)


def paths(c, k):
    name = f"BILLSTATUS-{c}-{k}"
    return data.PROJECTION/(name+".jsonl"), data.trends.BULK/(name+".zip")


def sources():
    reg = PREVIOUS/"registration.json"
    original = OLD/"registration.json"
    check(digest(reg) == "2f7727e0cf082b3760018a1e40e8a43a09226d45918e94c7bb229fa316689f6e"
          and digest(original) == "bb3a193da597aad0571cc4e786d1cad97c884074a82b5378cfe0faf8f604f75f", "Input identity")
    inputs = json.loads(reg.read_bytes())["inputs"]
    older = json.loads(original.read_bytes())["inputs"]
    pins = {str(p): v for p, v in data.PINS.items()}
    for p in [PREVIOUS/"partition"/n for n in ("train.jsonl", "test.jsonl", "truth.jsonl", "inventory.tsv")]:
        pins[str(p)] = inputs[str(p)]
    for p in (OLD/"prior-ids.txt", OLD/"source/train/families.jsonl", OLD/"source/test/families.jsonl",
              hold.OUTPUT/"families.jsonl"):
        pins[str(p)] = (older if OLD in p.parents else inputs)[str(p)]
    verify(pins)
    index = json.loads((data.PROJECTION/"index.json").read_bytes())
    archives = {r["name"]: r for r in json.loads(data.ARCHIVES.read_bytes())["archives"]}
    for c in range(114, 120):
        for k in ("hr", "s"):
            proj, z = paths(c, k)
            pins[str(proj)] = index["files"][proj.name]
            if c >= 115:
                pins[str(z)] = archives[z.name]["sha256"]
    verify(pins)
    return pins


def write_new(out):
    snapshots = json.loads((ROOT/"chairs.json").read_bytes())
    parties, chairs, changes = [json.loads(p.read_bytes()) for p in (data.rates.PARTIES, data.CHAIRS, data.CHANGES)]
    history = data.history((r for c in range(114, 119) for k in ("hr", "s") for r in hold.projection(c, k)),
                           json.loads(data.PERIODS.read_bytes()), set(range(114, 119)))
    graph = components(r for d in (OLD/"source/train", OLD/"source/test", hold.OUTPUT)
                       for r in v1.lines(d/"families.jsonl"))
    check(len(graph) == 74254, "Incomplete graph")
    old = {f for k, f in graph.items() if not k.endswith("-119")}
    future = {f for k, f in graph.items() if int(k.split("-")[1]) >= 117}
    trained = {f for k, f in graph.items() if int(k.split("-")[1]) <= 116}
    exposed = {graph[k] for k in (OLD/"prior-ids.txt").read_text().splitlines() if k in graph}
    seen = {r["family"] for r in v1.lines(PREVIOUS/"partition/test.jsonl") if r["congress"] == 119}
    seen_new = set()
    by_bill = {}
    inventory = {}
    best = {}
    for c in range(115, 120):
        for kind in ("hr", "s"):
            for r in hold.projection(c, kind):
                bid, tags = r["id"], {}
                fam = graph[bid]
                inventory[bid] = tags
                if c == 119:
                    for tag in v1.STAGES:
                        status, day, end, y = forward_window(r, tag)
                        if status == "eligible":
                            if fam in old:
                                status = "earlier family"
                            else:
                                status = "returning" if fam in seen else "fresh"
                                seen_new.add(fam)
                                by_bill.setdefault(bid, {})[tag] = (status, day, end, y)
                        tags[tag] = status
                for tag in SHORT:
                    status, day, end, y = short_window(r, tag)
                    if status == "eligible":
                        if c <= 116 and fam in future:
                            status = "later family"
                        elif c in (117, 118) and fam in trained:
                            status = "earlier family"
                        elif c == 119 and fam in old:
                            status = "earlier family"
                        elif fam in exposed:
                            status = "prior publication"
                        elif c <= 116:
                            best[tag, fam] = min(bid, best.get((tag, fam), bid), key=v1.representative)
                            status = "train"
                        else:
                            status = "late" if c == 119 else "autumn"
                        if status in ("train", "late", "autumn"):
                            by_bill.setdefault(bid, {})[tag] = (status, day, end, y)
                    tags[tag] = status
    counts = defaultdict(Counter)
    used = set()
    with (out/"train.jsonl").open("x") as train, (out/"test.jsonl").open("x") as test, \
            (out/"truth.jsonl").open("x") as truth, (out/"queries.jsonl").open("x") as queries:

        def emit(r, role, y=None):
            item = {k: r[k] for k in ("id", "congress", "family", "policy", "bill_type", "stage",
                                       "checkpoint", "horizon", "x")}
            key = item["id"], item["stage"]
            check(key not in used, "Duplicate checkpoint")
            used.add(key)
            if role == "train":
                data.record(train, dict(item, y=y))
            else:
                data.record(test, dict(item, cohort=role))
                if y is not None:
                    data.record(truth, dict(id=item["id"], stage=item["stage"], y=y))
            data.record(queries, {k: item[k] for k in ("id", "stage", "checkpoint", "congress", "x")})
            counts[role][r["stage"]] += 1

        for role in ("train", "test"):
            for r in v1.lines(PREVIOUS/"partition"/(role+".jsonl")):
                emit(r, "train" if role == "train" else "prior119" if r["congress"] == 119 else "historical",
                     r.get("y"))
        for r in v1.lines(PREVIOUS/"partition/truth.jsonl"):
            data.record(truth, r)
        for c in range(115, 120):
            for k in ("hr", "s"):
                with ZipFile(paths(c, k)[1]) as z:
                    for r in hold.projection(c, k):
                        bid = r["id"]
                        pending = by_bill.pop(bid, {})
                        if not pending:
                            continue
                        fam = graph[bid]
                        for tag, (role, *_) in list(pending.items()):
                            if role == "train" and best[tag, fam] != bid:
                                inventory[bid][tag] = "duplicate"
                                del pending[tag]
                            if role == "late" and fam in seen | seen_new:
                                inventory[bid][tag] = "previous 119 family"
                                del pending[tag]
                        if not pending:
                            continue
                        bill = data.source_bill(z, r)
                        dated = data.parse_dated(bill, r["intro"], r["chamber"], Counter())
                        ctx = (hold.context(r, parties, snapshots) if c == 119 else
                               data.rates.covariates(r, parties, chairs, changes))
                        policy, kind = hold.labels(z.read(f"BILLSTATUS-{c}{bid.split('-')[0]}.xml"), r)
                        for tag, (role, day, end, y) in pending.items():
                            x = data.features(r, SHORT.get(tag, tag), day, dated, ctx, history)
                            emit(dict(id=bid, stage=tag, family=fam, congress=c, checkpoint=day, horizon=end,
                                      x=x, policy=policy, bill_type=kind), role, y)
                print(c, k, len(used), flush=True)
    check(not by_bill and set(inventory) == set(graph), "Missing inventory")
    with (out/"inventory.tsv").open("x") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "family", *v1.STAGES, *SHORT])
        for bid, fields in sorted(inventory.items()):
            w.writerow([bid, graph[bid], *[fields.get(tag, "previous study") for tag in (*v1.STAGES, *SHORT)]])
    v1.write(out/"counts.json", counts)
    v1.freeze(out)


def launch():
    ROOT.mkdir(exist_ok=True, parents=True)
    roster()
    pins = sources()
    code = [Path("scripts")/(k+".py") for k in (*hold.CODE, "hierarchy_holdout", "stage_hierarchy_inputs",
                                                  "stage_priority_source", "stage_backtest_docker")]
    code.append(Path("engine/stage_backtest.py"))
    out = ROOT/"source"
    out.mkdir()
    save(ROOT/"source-start.json", dict(inputs=pins, code=stamps(code), chairs=digest(ROOT/"chairs.json"),
                                       image=hold.IMAGE))
    run(hold.IMAGE, ROOT, "source", ["-m", "scripts.stage_priority_source", "extract"],
        {**{k: Path(k) for k in pins}, **{str(k): k for k in code}, str(ROOT/"chairs.json"): ROOT/"chairs.json"},
        {"out": out})


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["extract"]:
        write_new(Path("out"))
    elif not sys.argv[1:]:
        launch()
    else:
        raise SystemExit("Unexpected arguments")
