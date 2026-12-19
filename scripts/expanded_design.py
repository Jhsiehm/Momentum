"""Fix opportunities, dated predictors and training representatives before adding broader schedules."""
from collections import Counter, defaultdict
from contextlib import ExitStack
from datetime import date, timedelta
from pathlib import Path

from engine import stage_backtest as v1
from scripts import expanded_source as src
from scripts.agenda_inputs import Agendas, table, day
from scripts.expanded_extract import ROOT, IMAGE, TERMS, check, read, run, stamps, save, verify

OLD = src.PRIOR
CODE = src.CODE+[Path("scripts/agenda_inputs.py"), Path("scripts/expanded_design.py")]
PINS = {str(ROOT/"control/days.tsv"): "a30346cff579d807ff7bb58e6a11b7451a534837cca20f45ad632e020ec00800",
        str(ROOT/"actions/inventory.tsv"): "3f2f9e385be0d0518cc6930072b8352b31494a3cfde972533b16d831064a39d5",
        str(ROOT/"actions/events.tsv"): "76a5c1a84df59fd7e0733036bae7d1b49a12c189f78b1584c8a8ecf95e520283",
        str(ROOT/"source/manifest.json"): "20d7c159648e896fd22c4b0f84815c30e60a7249a88d9ec78a3b82345efdc836"}
COMMON = ("id", "stage", "congress", "family", "checkpoint", "horizon", "policy", "bill_type")
PHASES = ("early", "static", "rolling")
TESTS = ("past", "test", "final")


def records():
    for c in TERMS:
        yield from v1.lines(ROOT/"source"/f"{c}.jsonl")


def opportunities(r, past):
    c, roles = r["congress"], []
    if r["role"] == "train":
        roles.append("static")
        if c < 114 and r["family"] not in past:
            roles.append("early")
        if c == 114 and (r["stage"] not in src.SHORT or "2016-08-01" <= r["checkpoint"] <= "2016-12-19"):
            roles.append("past")
    if r["rolling"]:
        roles.append("rolling")
    if r["role"] == "test":
        roles.append("test")
        if c == 119:
            roles.append("final")
    return roles


def representatives(past):
    best = {}
    for r in records():
        for phase in opportunities(r, past):
            if phase in PHASES:
                k = (phase, r["stage"], r["family"])
                choice = (-r["congress"], v1.representative(r["id"]), r["id"])
                best[k] = min(choice, best.get(k, choice))
    return {k: v[-1] for k, v in best.items()}


def political(x, seats):
    side = x["party"]
    h, s = seats["house_control"], seats["senate_control"]
    sign = {"D": 1, "R": -1}.get(side, 0)
    origin, other = (h, s) if x["chamber"] == "House" else (s, h)

    def affiliation(majority):
        return "Other" if not sign else ("Majority" if side == majority else "Minority")

    updated = dict(x, control=f"H {h} / S {s}", alignment=affiliation(origin), other_alignment=affiliation(other))
    gap = {"sponsor_controls_both": int(sign != 0 and h == s == side)}
    for chamber in ("house", "senate"):
        diff = int(seats[chamber+"_d"])-int(seats[chamber+"_r"])
        gap[chamber+"_gap"] = abs(diff)
        gap[chamber+"_edge"] = sign*diff
        gap[chamber+"_vacant"] = int(seats[chamber+"_vacant"])
    gap["senate_tie"] = int(seats["senate_tie"])
    gap["senate_full_tie"] = int(seats["senate_full_tie"])
    gap["house_unattached"] = int(seats["house_unattached"])
    return updated, gap


def base(row, additions):
    raw = {k: v for k, v in v1.features(row).items() if v and not k.startswith("policy:")}
    raw.update({g+":"+k: v for g, d in {**row["blocks"], **additions}.items() for k, v in d.items() if v})
    return raw


def fixed(row, seats, extra):
    updated, gap = political(row["x"], seats)
    values = base(dict(row, x=updated), dict(meetings=extra["meetings"], batches=extra["batches"],
                                            old=extra["advance"], margin=gap))
    if row["congress"] >= 117:
        values.update({"prior:"+k: v for k, v in base(row, extra).items()})
    return values


def build(out):
    def schedules(name):
        for chamber in ("house", "senate"):
            yield from table(OLD/chamber/name)

    past = {r["family"] for r in table(ROOT/"source/families.tsv") if r["id"].endswith("-114")}
    best = representatives(past)
    seats = {r["day"]: r for r in table(ROOT/"control/days.tsv")}
    activity = Agendas(table(ROOT/"actions/inventory.tsv"), table(ROOT/"actions/events.tsv"),
                       schedules("notices.tsv"), schedules("panels.tsv"))
    counts, records_seen, matched = defaultdict(Counter), Counter(), set()
    with ExitStack() as files:
        streams = {t: files.enter_context((out/(t+".jsonl")).open("x")) for t in src.TARGETS}
        last, cache = None, {}
        for r in records():
            bid, tag, cut = r["id"], r["stage"], r["checkpoint"]
            roles = []
            for phase in opportunities(r, past):
                if phase in PHASES and best[phase, tag, r["family"]] != bid:
                    continue
                roles.append(phase)
                counts[phase][tag] += 1
            if not roles:
                continue
            if bid != last:
                last, cache = bid, {}
            if cut not in cache:
                cache[cut] = activity.values(bid, cut)
            chosen = {k: r[k] for k in COMMON}
            values = fixed(r, seats[cut], cache[cut])
            # The expanded notice join needs only the panels known at this checkpoint.
            active = {p for d, p, _ in activity.own.get(bid, []) if d <= day(cut) and p != "unknown"}
            introduction, panels = activity.inventory[bid]
            item = dict(chosen, roles=roles, y=r["y"], seen=r["seen"], intro=date.fromordinal(introduction).isoformat(),
                        panels=sorted(active.union(panels)), dates=sorted(activity.dates[bid]), values=values)
            src.data.record(streams[tag], item)
            records_seen[r["congress"]] += 1
            if r["congress"] not in matched:
                print("Writing", r["congress"], flush=True)
                matched.add(r["congress"])
    check(set(counts) == set(PHASES+TESTS) and all(set(d) == set(src.TARGETS) for d in counts.values()),
          "Missing stage or phase")
    save(out/"counts.json", dict(terms=records_seen, phases=counts))


def launch():
    inputs = {**PINS, **read(ROOT/"source/manifest.json")["outputs"], **stamps([*CODE, *[
              OLD/c/f for c in ("house", "senate") for f in ("panels.tsv", "notices.tsv")]])}
    verify(inputs)
    out = ROOT/"fixed"
    out.mkdir()
    run(IMAGE, ROOT, "fixed", ["-m", "scripts.expanded_design", "inside"],
        {p: Path(p) for p in inputs}, {"out": out})
    verify(inputs)
    save(out/"manifest.json", dict(inputs=inputs, outputs=stamps(sorted(out.iterdir())), image=IMAGE))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["inside"]:
        build(Path("out"))
    elif not sys.argv[1:]:
        launch()
    else:
        raise SystemExit("No arguments expected")
