"""Replay selected XML evidence without importing the feature builder or reading targets."""
from collections import defaultdict
from datetime import date
from hashlib import sha256
from math import isclose, log1p
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import json
import re
import subprocess
import sys
import unicodedata


BASE = Path("data/priority-20261219/features")
ROWS, META = BASE/"rows.jsonl", BASE/"manifest.json"
PLAN = Path("docs/operations/runs/2026-12-19-stage-priority/features.md")
SELF = Path("scripts/review_priority_features.py")
IMAGE = "sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515"
SCREENS = ("recent reverse", "older reverse", "hearing", "other committee", "active counterpart",
           "inactive counterpart")


def pins():
    if sha256(PLAN.read_bytes().split(b"\n## Extraction\n")[0]).hexdigest() != (
            "5a0c848450143293d4e074ba68409c84681b14ad572129b1fb0a46f765e3b90f"):
        raise ValueError("Review plan drift")
    if sha256(META.read_bytes()).hexdigest() != "6877b84a7263ecea6d5cb10003c32da4659cd8df5f8498435bb9f345da901c2b":
        raise ValueError("Feature manifest drift")
    meta = json.loads(META.read_bytes())
    files = {Path(p): h for p, h in meta["inputs"].items() if p.endswith(".zip")}
    files[ROWS] = meta["hashes"][ROWS.name]
    for p, digest in files.items():
        if sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError("Changed " + str(p))
    return sorted(p for p in files if p.suffix == ".zip")


def sample():
    pools = defaultdict(list)
    with ROWS.open() as f:
        for line in f:
            r = json.loads(line)
            history, agenda, schedule = r["reciprocity"], r["priority"], r["schedule"]
            tests = (history["reverse_within_90"] > 0,
                     history["reverse_before_join"] > 0 and history["reverse_within_90"] == 0,
                     schedule["heard"], schedule["recent_committee"] and not schedule["heard"],
                     agenda["companion_active"], agenda["companion_present"] and not agenda["companion_active"])
            if any(tests):
                ident, stage, cut = (r[k] for k in ("id", "stage", "checkpoint"))
                key = sha256("\n".join(["priority-xml-review-v1", ident, stage, cut]).encode()).hexdigest()
                for ix, ok in enumerate(tests):
                    if ok:
                        pools[int(ident.split("-")[1]), ix].append((key, ident, r))
    chosen = {}
    for c in range(115, 120):
        for ix, label in enumerate(SCREENS):
            for _, ident, r in sorted(pools[c, ix]):
                if ident not in chosen:
                    chosen[ident] = (label, r)
                    break
    return chosen, {f"{c}/{SCREENS[ix]}": len(pool) for (c, ix), pool in sorted(pools.items())}


def title(b):
    strings = [n.findtext("title", "") for n in b.findall("titles/item")
               if n.findtext("titleType", "").lower() == "official title as introduced"]
    return next(iter(set(strings))) if len(set(strings)) == 1 else ""


def words(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    return re.sub(r"^a bill ", "", " ".join(re.sub(r"[\W_]+", " ", text).split()))


def identity(node):
    return node.findtext("bioguideId") or node.findtext("identifiers/bioguideId")


def joins(b):
    intro = b.findtext("introducedDate")
    for n in b.findall("cosponsors/item"):
        when = n.findtext("sponsorshipDate")
        member = identity(n)
        if member and when and intro and when >= intro:
            yield member, when, n.findtext("sponsorshipWithdrawnDate")


def actions(b, cut):
    start = b.findtext("introducedDate")
    for a in b.findall("actions/item"):
        dt = a.findtext("actionDate")
        if dt and start <= dt <= cut:
            yield (dt, a.findtext("type", ""), a.findtext("sourceSystem/code", ""),
                   a.findtext("actionCode", ""), a.findtext("text", ""))


def advancement(b, cut):
    # Independently retain specific affirmative procedural evidence for inspection.
    evidence = []
    for d, kind, src, code, text in actions(b, cut):
        t = text.casefold()
        if src == "9" and code in {"8000", "17000"}:
            evidence.append((d, "passage", text[:150]))
        elif kind == "Committee" and "discharged" not in t and not t.startswith("referred ") and any(
                x in t for x in ("hearing", "mark up", "mark-up", "markup", "consideration and", "considered",
                                 "to be reported", "reported by", "reported (", "reported an original",
                                 "written report", "supplemental report", "forwarded by")):
            evidence.append((d, "committee", text[:150]))
        elif kind == "Floor" and (code in {"H30000", "H30300", "H37100", "H37300"} or
                                  t.startswith(("considered", "debate", "motion to proceed", "cloture",
                                                "the senate proceeded to", "the house proceeded to", "on passage",
                                                "passed house", "passed senate"))):
            evidence.append((d, "floor", text[:150]))
    return sorted(evidence)


def replay():
    archives = pins()
    chosen, pools = sample()
    cases = {}
    watch, peers = defaultdict(list), defaultdict(list)
    for ident, (screen, r) in chosen.items():
        key, congress = ident.split("-")
        kind = "hr" if key.startswith("hr") else "s"
        cut = r["checkpoint"]
        with ZipFile(f"data/stage-bulk/BILLSTATUS-{congress}-{kind}.zip") as z:
            b = ET.fromstring(z.read(f"BILLSTATUS-{congress}{key}.xml")).find("bill")
        data = cases[ident] = dict(id=ident, screen=screen, stage=r["stage"], cut=cut)
        if screen.endswith("reverse"):
            sponsor = identity(b.find("sponsors/item"))
            backers = {}
            for m, start, end in joins(b):
                if start <= cut and (not end or end > cut) and m != sponsor:
                    backers[m] = max(start, backers.get(m, ""))
            data.update(sponsor=sponsor, active=len(backers), evidence={})
            for m, start in backers.items():
                for c in (int(congress)-1, int(congress)):
                    watch[c, kind, m].append((ident, sponsor, start))
        elif screen in SCREENS[2:4]:
            candidates = [(d, t[:155]) for d, typ, _, _, t in actions(b, cut)
                          if typ == "Committee" and "hearing" in t.lower()]
            held = [d for d, t in candidates if "held" in t.casefold()]
            age = (date.fromisoformat(cut)-date.fromisoformat(max(held))).days if held else None
            data.update(evidence=sorted(candidates), age=age, actual=[int(bool(held)),
                        int(age is not None and age <= 14), log1p(age or 0)],
                        extracted=[r["schedule"][k] for k in ("heard", "recent_hearing", "days_since_hearing_log")])
        else:
            data.update(title=title(b), evidence=[])
            peers[int(congress), "s" if kind == "hr" else "hr", words(title(b))].append(ident)
    for path in archives:
        _, c, chamber = path.stem.split("-")
        if not any(key[:2] == (int(c), chamber) for key in (*watch, *peers)):
            continue
        with ZipFile(path) as z:
            for name in z.namelist():
                b = ET.fromstring(z.read(name)).find("bill")
                member = b.find("sponsors/item")
                dt = b.findtext("introducedDate")
                if member is None or not dt:
                    continue
                lead = identity(member)
                key = name.replace("BILLSTATUS-"+c, "").replace(".xml", "")+"-"+c
                related = watch.get((int(c), chamber, lead), ())
                if related:
                    support = {}
                    for m, start, end in joins(b):
                        if end and end < start:
                            continue
                        support[m] = min(start, support.get(m, start))
                    for ident, sponsor, cutoff in related:
                        d = support.get(sponsor)
                        if not d or d >= cutoff or d >= f"{1789+2*int(c)}-01-03":
                            continue
                        gap = (date.fromisoformat(cutoff)-date.fromisoformat(d)).days
                        item = [gap, key, d, cutoff]
                        log = cases[ident]["evidence"]
                        if lead not in log or item < log[lead]:
                            log[lead] = item
                for ident in peers.get((int(c), chamber, words(title(b))), ()):
                    case = cases[ident]
                    if dt <= case["cut"]:
                        case["evidence"].append([key, dt, advancement(b, case["cut"])])
        print("Reviewed", path.name, file=sys.stderr, flush=True)
    for ident, data in cases.items():
        screen, r = chosen[ident]
        evidence = data["evidence"]
        if screen.endswith("reverse"):
            recent = sum(e[0] <= 90 for e in evidence.values())
            data.update(recent=recent, actual=[len(evidence)/data["active"], recent/data["active"]],
                        extracted=[r["reciprocity"][k] for k in ("reverse_before_join", "reverse_within_90")])
        if screen in SCREENS[4:]:
            data.update(actual=[int(bool(evidence)), int(any(a[2] for a in evidence))],
                        extracted=[r["priority"][k] for k in ("companion_present", "companion_active")])
        data["agreement"] = all(isclose(a, b, abs_tol=1e-12) for a, b in zip(data["actual"], data["extracted"]))
    print(json.dumps(dict(pools=pools, reviewed=list(cases.values())), sort_keys=True, ensure_ascii=False))


def launch():
    command = ["docker", "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
               "--security-opt", "no-new-privileges"]
    for p in [SELF, PLAN, ROWS, META, *pins()]:
        command.extend(["--mount", f"type=bind,source={p.resolve()},target=/study/{p},readonly"])
    subprocess.run(command + [IMAGE, "-O", str(SELF), "_inside"], check=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["_inside"]:
        replay()
    else:
        launch()
