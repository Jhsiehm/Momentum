"""Publish derived evidence only. Rehydrate the pre-score prediction hashes from public tables."""
import argparse
from collections import Counter, defaultdict
from contextlib import ExitStack
import csv
from hashlib import sha256
import json
from pathlib import Path

from scripts.stage_backtest_docker import digest, verify

BASE = Path("data/priority-20261219")
ROOT = BASE/"run1"
PUBLIC = Path("docs/operations/runs/2026-12-19-stage-priority")
REG = "24940848d0fcfe42d487c68111018fd1825ec51d1b53bd3622bb130e9011c446"
LOCK = "eb95f7fd95b77b49dea843d45485a43c59c40bcfcd42effc2d9d0fd486658cf7"
FOCUS = ("current", "hierarchy", "recommended", "seasonal", "full")
SIGNALS = ("priority", "schedule", "coalition", "notices", "season", "reciprocity")
TITLES = {"intro_next": "Introduction → activity", "committee_next": "Committee → floor / passage",
          "floor": "Floor → first passage", "first": "First → second passage", "second": "Second → law",
          "resolve": "Resolution → law", "intro": "Introduction → first passage",
          "committee": "Committee → first passage", "day30": "Day 30 → first passage",
          "short_intro": "Introduction → activity", "short_committee": "Committee → floor / passage"}


def read(path):
    return json.loads(path.read_bytes())


def put(path, content):
    if path.exists():
        if path.read_bytes() != content:
            raise ValueError("Refusing to replace "+str(path))
        return
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("xb") as f:
        f.write(content)


def ledger(dest):
    writers, counts, classes = {}, Counter(), Counter()
    with ExitStack() as stack:
        for role in ("train", "test"):
            with (ROOT/"partition"/(role+".jsonl")).open() as f:
                for line in f:
                    r = json.loads(line)
                    tag, cohort = r["stage"], r.get("cohort", "train")
                    item = {k: r[k] for k in ("id", "checkpoint", "horizon", "family", "policy", "bill_type")}
                    item["cohort"] = cohort
                    item.update({k: r["x"][k] for k in ("chamber", "party", "chair", "cosponsors")})
                    item.update({g+":"+k: v for g, data in r["blocks"].items() for k, v in data.items()})
                    if tag not in writers:
                        path = dest/"evidence"/(tag+".tsv")
                        path.parent.mkdir(parents=True, exist_ok=True)
                        stream = stack.enter_context(path.open("x"))
                        writers[tag] = csv.DictWriter(stream, list(item), delimiter="\t", lineterminator="\n")
                        writers[tag].writeheader()
                    writers[tag].writerow(item)
                    counts[cohort] += 1
                    classes[role, r["id"]] += 1
    return {"by_role": counts, "bills": Counter(role for role, _ in classes)}


def package(dest):
    verify({str(ROOT/"registration.json"): REG, str(ROOT/"forecast-lock.json"): LOCK})
    for source in ("partition", "fit", "results"):
        path = ROOT/source
        verify({str(path/k): v for k, v in read(path/"hashes.json").items()})
    verify(read(ROOT/"forecast-lock.json")["files"])
    verify(read(ROOT/"registration.json")["inputs"])
    for filename in ("registration.json", "fit-start.json", "forecast-lock.json"):
        put(dest/filename, (ROOT/filename).read_bytes())
    for src in ("fit", "results"):
        put(dest/(src+"-hashes.json"), (ROOT/src/"hashes.json").read_bytes())
    for filename in read(ROOT/"results/hashes.json"):
        put(dest/filename, (ROOT/"results"/filename).read_bytes())
    for tag in TITLES:
        put(dest/"models"/(tag+".json"), (ROOT/"fit"/tag/"model.json").read_bytes())
    put(dest/"inventory.tsv", (BASE/"source/inventory.tsv").read_bytes())
    report = ledger(dest)
    counts = defaultdict(Counter)
    with (dest/"inventory.tsv").open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            for tag in TITLES:
                counts[tag][row[tag]] += 1
    report["dispositions"] = counts
    if sum(report["by_role"].values()) != 151673 or any(sum(d.values()) != 74254 for d in counts.values()):
        raise ValueError("Missing input evidence")
    put(dest/"inventory-counts.json", (json.dumps(report, indent=2, sort_keys=True)+"\n").encode())
    for phase in ("partition", "fit", "score", "review"):
        log = (ROOT/"logs"/(phase+".log")).read_text().splitlines()
        if not log[0].split(" ", 1)[1].startswith("['docker'"):
            raise ValueError("Unexpected log")
        put(dest/"execution"/(phase+".txt"), ("\n".join([log[0].split()[0]+" start", *log[1:]])+"\n").encode())
    print(report["by_role"], report["bills"])


def comparison(summary):
    text = ["# All target comparisons", "",
            "[Study receipt](../2026-12-19-stage-priority.md) · [Methods](../../../research/STAGE_PRIORITY_20261219.md) · "
            "[Scores and paired intervals](summary.json) · [Variables](variables.tsv) · [Strata](strata.tsv) · "
            "[Stall comparisons](reciprocity.tsv) · [Errors](errors.md)", "",
            "Lower Brier loss is better. Accuracy uses a 50% threshold. Core adds priority, procedure, "
            "member history and prior House postings to the hierarchy. Seasonal adds timing. Full also adds "
            "reciprocal support. Current is the original stage model. Target links open all paired cases. "
            "Input files include 56 added fields for training and evaluation. Model files include all arms.", "",
            "Positive gains indicate reduced Brier. The four core signals compare refitted omissions to Core. "
            "Season compares Seasonal to Core. Reciprocity compares Full to Seasonal. Bold requires ten of each "
            "outcome and positive lower 95% bound. Screens also require improvement beyond 2% and no log-loss "
            "increase. Two literal flags for notices at introduction reflect floating-point noise. "
            "Those comparisons are labeled constant.", ""]
    for c in summary["cohorts"]:
        text.extend([f"## {c['label']} · {c['days']} days", "",
                     f"{c['bills']:,} distinct bills and {c['cases']:,} windows. Cases recur across targets.", "",
                     "| Target | Events / N | Families | Current | Hierarchy | Core | Seasonal | Full | Accuracy, current / hierarchy / core / full | Screen |",
                     "|---|---:|---:|---:|---:|---:|---:|---:|---|---|"])
        for s in c["stages"]:
            tag, arms = s["id"], s["arms"]
            values = " | ".join(f"{arms[k]['brier']:.6f}" if s["n"] else "—" for k in FOCUS)
            acc = " / ".join(f"{arms[k]['accuracy']:.2%}" for k in FOCUS if k != "seasonal") if s["n"] else "—"
            screens = [label for k, label in (("recommended", "Core"), ("full", "Full")) if s[k+"_screen"]]
            flag = "No cases" if not s["n"] else "Sparse" if s["sparse"] else ", ".join(screens) or "None"
            text.append(f"| [{TITLES[tag]}]({tag}.tsv) | {s['events']:,} / {s['n']:,} | {s['families']:,} | {values} | {acc} | {flag} |")
        text.extend(["", "| Inputs and fits | Priority | Procedure | Coalition | Notices | Season | Reciprocity |",
                     "|---|---:|---:|---:|---:|---:|---:|"])
        for s in c["stages"]:
            tag, row = s["id"], []
            for name in SIGNALS:
                pair = s["contrasts"][name]
                label = "—"
                if pair:
                    label = f"{pair['delta']:+.6f}"
                    if pair["supported"]:
                        label = "**"+label+"**"
                    if name == "notices" and tag in ("intro", "intro_next", "short_intro"):
                        label = "Constant"
                row.append(label)
            text.append(f"| [{TITLES[tag]}](evidence/{tag}.tsv) · [fits](models/{tag}.json) | "+" | ".join(row)+" |")
        text.extend(["", "| Target | Core gain [95% interval] | Full gain [95% interval] | Full gain over current [95% interval] |",
                     "|---|---:|---:|---:|"])
        for s in c["stages"]:
            entries = []
            for name in ("recommended", "full", "vs_current"):
                v = s["contrasts"][name]
                entries.append(f"{v['delta']:+.6f} [{v['ci'][0]:+.6f}, {v['ci'][1]:+.6f}]" if v else "—")
            text.append("| "+TITLES[s["id"]]+" | "+" | ".join(entries)+" |")
        text.append("")
    return "\n".join(text).encode()


def check_public(dest):
    """Recover every fitted model hash and every locked prediction stream from exported records."""
    summary = read(dest/"summary.json")
    verify({str(dest/"registration.json"): REG, str(dest/"forecast-lock.json"): LOCK})
    hashes = read(dest/"fit-hashes.json")
    for key, value in read(dest/"forecast-lock.json")["files"].items():
        suffix = key.split("/fit/")[1]
        if (digest(dest/"fit-hashes.json") if suffix == "hashes.json" else hashes[suffix]) != value:
            raise ValueError("Forecast digest mismatch")
    verify({str(dest/k): v for k, v in read(dest/"results-hashes.json").items()})
    if comparison(summary) != (dest/"comparisons.md").read_bytes():
        raise ValueError("Summary display mismatch")
    counts = Counter()
    for tag in TITLES:
        if digest(dest/"models"/(tag+".json")) != hashes[tag+"/model.json"]:
            raise ValueError("Unbound coefficients")
        model = read(dest/"models"/(tag+".json"))
        pub = {}
        with (dest/"evidence"/(tag+".tsv")).open() as f:
            for r in csv.DictReader(f, delimiter="\t", strict=True):
                if None in r or None in r.values() or r["id"] in pub:
                    raise ValueError("Malformed or duplicate feature row")
                pub[r["id"]] = r
                counts[r["cohort"]] += 1
        encoded = sha256()
        with (dest/(tag+".tsv")).open() as f:
            for r in csv.DictReader(f, delimiter="\t", strict=True):
                row = pub.pop(r["id"])
                if None in r or None in r.values() or any(row[k] != r[k] for k in row if k in r):
                    raise ValueError("Unpaired case")
                item = {k: r[k] for k in ("id", "stage", "family", "checkpoint", "cohort")}
                item.update(congress=int(r["congress"]), p={k: float(r[k]) for k in model["arms"]})
                encoded.update((json.dumps(item, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode())
        if (encoded.hexdigest() != hashes[tag+"/predictions.jsonl"] or len(pub) != model["train_n"]
                or any(r["cohort"] != "train" for r in pub.values())):
            raise ValueError("Prediction reconstruction failed")
    if counts != read(dest/"inventory-counts.json")["by_role"]:
        raise ValueError("Missing observations")
    print("Rebuilt all 11 prediction hashes from the public TSVs.", counts)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=PUBLIC)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    if not args.check:
        package(args.out)
        put(args.out/"comparisons.md", comparison(read(args.out/"summary.json")))
    check_public(args.out)
