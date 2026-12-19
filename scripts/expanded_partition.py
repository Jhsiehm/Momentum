"""Finalize forecast and blind partitions after the two calendar captures."""
from collections import Counter, defaultdict
from contextlib import ExitStack
from math import log1p, isfinite
from pathlib import Path

from scripts.agenda_inputs import Agendas, SCHEDULE, table, day
from scripts.expanded_design import COMMON, PHASES, TESTS, OLD, CODE, base
from scripts.expanded_extract import ROOT, IMAGE, read, run, stamps, save, verify
from engine import stage_backtest as v1
from engine.expanded_agenda import PHASES as PAIRS, prior

RUN = ROOT/"run1"
ENGINE = [Path("engine/"+k+".py") for k in ("stage_backtest", "stage_priority", "stage_hierarchy",
                                            "stage_agenda", "expanded_agenda")]
INPUT = ROOT/"fixed"
check = v1.require


def schedules(name):
    for chamber in ("house", "senate"):
        yield from table(ROOT/chamber/name)


def extended(daybook, row):
    cut = day(row["checkpoint"])
    direct = {(d, k) for a, d, k in daybook.named.get(row["id"], ()) if a < cut < d <= cut+14}
    panels = {item for p in row["panels"] for item in daybook.panel(p, cut)[1]}
    flags = {"named": int(bool(direct)), "panel_days": log1p(len({d for d, _ in panels}))}
    for tag, entries in (("named", direct), ("panel", panels)):
        flags[tag+"_7"] = int(any(d <= cut+7 for d, _ in entries))
        for k in SCHEDULE:
            flags[tag+"_"+k] = int(any(kind == k for _, kind in entries))
    return {"expanded:"+k: v for k, v in flags.items() if v}


def validate(seen, dates):
    for phase, (test, _) in PAIRS.items():
        check(seen[phase] and seen[test] and seen[phase].isdisjoint(seen[test]), "Family leakage "+phase)
        check(dates[phase].isdisjoint(dates[test]), "Calendar overlap "+phase)
        check(max(dates[phase]) < min(dates[test]), "Temporal leakage "+phase)


def previous(out):
    # No outcomes, coefficients or held forecasts. Compare input values against the original export.
    lookup = {}
    for r in v1.lines(Path("previous.jsonl")):
        r["blocks"] = {k: r["blocks"][k] for k in prior.CORE}
        values = base(r, {k: r["add"][k] for k in ("meetings", "batches", "advance")})
        lookup[r["stage"], r["id"]] = (v1.encode(values),
                                       r["policy"], r["bill_type"], r["checkpoint"])
    matched = Counter()
    for tag in prior.TARGETS:
        for r in v1.lines(INPUT/(tag+".jsonl")):
            key = tag, r["id"]
            if key not in lookup or "test" not in r["roles"]:
                continue
            values = {k[6:]: v for k, v in r["values"].items() if k.startswith("prior:")}
            check(lookup.pop(key) == (v1.encode(values), r["policy"], r["bill_type"], r["checkpoint"]),
                  "Frozen inputs changed "+str(key))
            matched[tag] += 1
    save(out/"overlap.json", dict(identical=matched, absent=sorted(lookup)))


def build(out):
    daybook = Agendas(table(ROOT/"actions/inventory.tsv"), (), schedules("notices.tsv"), schedules("panels.tsv"))
    groups = (*PHASES, *TESTS, "truth")
    counts, seen, dates = defaultdict(Counter), defaultdict(set), defaultdict(set)
    for group in groups:
        (out/group).mkdir()
    for tag in prior.TARGETS:
        print("Partitioning", tag, flush=True)
        with ExitStack() as streams:
            handles = {g: streams.enter_context((out/g/(tag+".jsonl")).open("x")) for g in groups}
            for r in v1.lines(INPUT/(tag+".jsonl")):
                bid, roles = r["id"], r["roles"]
                all_dates = sorted(daybook.dates[bid].union(r["dates"]))
                low, high = f'{1787+2*r["congress"]}-01-03', f'{1789+2*r["congress"]}-01-03'
                check(all(low <= d < high for d in all_dates+[r["checkpoint"], r["horizon"]]), "Cross-term date")
                add = extended(daybook, r)
                values = {k: v for k, v in r["values"].items() if not k.startswith("prior:")}
                values.update(add)
                check(all(isfinite(v) and v != 0 for v in values.values()), "Sparse encoding")
                item = {k: r[k] for k in COMMON}
                blind = v1.encode(dict(item, values=values))
                train = v1.encode(dict(item, values=values, y=r["y"]))
                for g in roles:
                    seen[g].add(r["family"])
                    dates[g].update(all_dates or [r["checkpoint"]])
                    stats = counts[g+"/"+tag]
                    stats["n"] += 1
                    stats["old_named"] += r["values"].get("old:named", 0)
                    stats["named"] += add.get("expanded:named", 0)
                    stats["old_panel"] += int("old:panel_days" in r["values"])
                    stats["panel"] += int("expanded:panel_days" in add)
                    line = train if g in PHASES else blind
                    if g == "test":
                        line = v1.encode(dict(item, values={**r["values"], **add}))
                    handles[g].write(line+"\n")
                if "test" in roles or "past" in roles:
                    handles["truth"].write(v1.encode(dict(id=bid, stage=tag, dates=all_dates,
                                                         y=r["y"], seen=r["seen"]))+"\n")
    validate(seen, dates)
    save(out/"counts.json", dict(rows=counts, families={k: len(v) for k, v in seen.items()},
         dates={k: dict(n=len(v), first=min(v), last=max(v)) for k, v in dates.items()}, gaps=daybook.gaps))
    v1.freeze(out)


def launch(mode):
    fixed = read(INPUT/"manifest.json")
    inputs = {**fixed["outputs"], **stamps([*CODE, *ENGINE, Path("scripts/expanded_partition.py")])}
    out = ROOT/"overlap" if mode == "overlap" else RUN/"partition"
    if mode == "partition":
        for chamber in ("house", "senate"):
            folder = ROOT/chamber
            hashes = read(folder/"manifest.json")["hashes"]
            for name in ("panels.tsv", "notices.tsv"):
                inputs[str(folder/name)] = hashes[name]
                check(set((OLD/chamber/name).read_text().splitlines()) <=
                      set((folder/name).read_text().splitlines()), "v1 calendar loss "+chamber)
        inventory = ROOT/"actions/inventory.tsv"
        inputs[str(inventory)] = fixed["inputs"][str(inventory)]
    mounts = {p: Path(p) for p in inputs}
    if mode == "overlap":
        mounts["previous.jsonl"] = Path("data/agenda-20261219/run1/partition/test.jsonl")
        inputs.update(stamps([mounts["previous.jsonl"]]))
    verify(inputs)
    out.mkdir(parents=True)
    run(IMAGE, ROOT, mode, ["-m", "scripts.expanded_partition", "inside", mode], mounts, {"out": out})
    verify(inputs)
    save(out.parent/(mode+"-manifest.json"), dict(image=IMAGE, inputs=inputs,
         outputs=stamps(sorted(p for p in out.rglob("*") if p.is_file()))))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] in (["overlap"], ["partition"]):
        launch(sys.argv[1])
    elif sys.argv[1:] == ["inside", "overlap"]:
        previous(Path("out"))
    elif sys.argv[1:] == ["inside", "partition"]:
        build(Path("out"))
    else:
        raise SystemExit("Use overlap or partition")
