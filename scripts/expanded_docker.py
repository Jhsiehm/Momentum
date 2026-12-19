"""Register, fit, lock, score and independently replay the expanded committee experiment."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess

from engine.expanded_agenda import VERSION, SEED, DRAWS, PHASES, prior
from scripts.expanded_extract import ROOT, IMAGE, DOCS, check, read, run, stamps, save, verify
from scripts.expanded_partition import ENGINE, RUN, OLD, CODE
from scripts.stage_backtest_docker import now, digest

PLAN = Path("docs/research/EXPANDED_AGENDA_20261219.md")
PART = RUN/"partition"
REG = RUN/"registration.json"
REVIEW = [Path("scripts/review_stage_"+n+".py") for n in ("backtest", "hierarchy", "priority", "agenda")]
REVIEW.append(Path("scripts/review_expanded_agenda.py"))
BASELINE = OLD/"models"
ORDER = tuple(PHASES)
DATES = {"early": ([108, 113], [114]), "static": ([108, 116], [117, 118, 119]),
         "rolling": ([108, 118], [119])}


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def inventory(folder):
    return stamps(sorted(p for p in folder.rglob("*") if p.is_file()))


def seal():
    code = {*ENGINE, *CODE, *REVIEW, PLAN, DOCS/"weekly-protocol.md", Path("Dockerfile.stage-backtest"),
            Path("scripts/replay_expanded_public.py"), Path("scripts/replay_weekly_public.py"),
            *Path("scripts").glob("expanded_*.py"), *Path("scripts").glob("agenda_*.py"),
            *Path("tests").glob("test_expanded_*.py"), *Path("tests").glob("test_review_expanded_*.py"),
            *Path("scripts").glob("review_expanded_*.py")}
    inputs = stamps([RUN/"partition-manifest.json", ROOT/"overlap-manifest.json", ROOT/"weekly/registration.json",
                     ROOT/"source/families.tsv", DOCS/"committee-coverage.json", DOCS/"committee-coverage.tsv",
                     OLD/"SHA256SUMS", *[ROOT/k/"manifest.json" for k in
                     ("house", "senate", "actions", "control", "extracted", "source", "fixed")]])
    for folder in ("extracted", "source", "fixed"):
        manifest = read(ROOT/folder/"manifest.json")
        verify(manifest["inputs"])
        verify(manifest["outputs"])
    for path in (RUN/"partition-manifest.json", ROOT/"overlap-manifest.json"):
        manifest = read(path)
        check(manifest["image"] == IMAGE, "Environment drift")
        verify(manifest["inputs"])
        verify(manifest["outputs"])
        inputs.update(manifest["outputs"])
    for chamber in ("house", "senate"):
        folder = ROOT/chamber
        for k in ("notices.tsv", "panels.tsv"):
            inputs[str(folder/k)] = read(folder/"manifest.json")["hashes"][k]
    published = {r.split("  ", 1)[1]: r.split("  ", 1)[0] for r in (OLD/"SHA256SUMS").read_text().splitlines()}
    for tag in prior.TARGETS:
        inputs[str(BASELINE/(tag+".json"))] = published["models/"+tag+".json"]
    check(len(inventory(PART)) == 79, "Incomplete partition")
    check(all(inputs[k] == v for k, v in inventory(PART).items()), "Partition not bound")
    verify(inputs)
    record = dict(version=VERSION, utc=now(), parent=git("rev-parse", "HEAD"), code=stamps(sorted(code)),
                  inputs=inputs, image=IMAGE, seed=SEED, draws=DRAWS, training_ranges_and_tests=DATES,
                  primary="119_unscored", sensitivity="119_strict", max_stage_fits=165,
                  release_eligible=False, prospective=False, externally_timestamped=False, development_only=True)
    save(REG, record)
    save(DOCS/"registration.json", record)
    print(digest(REG))


def lock(phase, reg, root=RUN):
    record = read(root/(phase+"-lock.json"))
    check(record["registration"] == reg and record["files"] == inventory(root/phase) and record["files"],
          "Unbound or modified forecast "+phase)


def synced(record):
    head = git("rev-parse", "HEAD")
    check(head == git("rev-parse", "@{upstream}"), "Registration not synced")
    for name, sig in {**record["code"], str(DOCS/"registration.json"): digest(REG),
                      str(DOCS/"weekly-registration.json"): digest(ROOT/"weekly/registration.json")}.items():
        check(sha256(subprocess.check_output(["git", "show", head+":"+name])).hexdigest() == sig,
              "Registration not committed "+name)
    return head


def mounts(phase):
    # Mount individual files only. No raw source, truth, family list, held dates or later years.
    held = PHASES[phase][0]
    files = {str(p): p for p in ENGINE}
    for tag in prior.TARGETS:
        for name in (phase, held):
            files[name+"/"+tag+".jsonl"] = PART/name/(tag+".jsonl")
        if phase == "static":
            files["baseline/"+tag+".json"] = BASELINE/(tag+".json")
    return files


def execute(phase):
    registration, record = digest(REG), read(REG)
    check(record["image"] == IMAGE and record["version"] == VERSION and not record["release_eligible"],
          "Wrong experiment")
    verify(record["inputs"])
    verify(record["code"])
    earlier = ORDER[:ORDER.index(phase)] if phase in ORDER else ORDER
    for name in earlier:
        lock(name, registration)
    if phase in ORDER:
        head = synced(record)
        path = RUN/phase
        check(not path.exists(), "Refit refused")
        save(RUN/(phase+"-start.json"), dict(utc=now(), pushed=head, registration=registration))
        path.mkdir()
        run(IMAGE, RUN, phase, ["-m", "engine.expanded_agenda", "fit", phase], mounts(phase), {"out": path})
        verify(record["inputs"])
        verify(record["code"])
        check(digest(REG) == registration and len(inventory(path)) == 23, "Fit incomplete or registration changed")
        save(RUN/(phase+"-lock.json"), dict(utc=now(), registration=registration, files=inventory(path)))
    elif phase == "score":
        out = RUN/"results"
        out.mkdir()
        files = {str(p): p for p in ENGINE}
        files["run/families.tsv"] = ROOT/"source/families.tsv"
        for name in ORDER:
            files["run/"+name] = RUN/name
        for name in ("past", "test", "final", "truth"):
            files["run/partition/"+name] = PART/name
        run(IMAGE, RUN, phase, ["-m", "engine.expanded_agenda", "score"], files, {"out": out})
        save(RUN/"score-lock.json", dict(utc=now(), registration=registration, files=inventory(out)))
    elif phase == "review":
        check(inventory(RUN/"results") == read(RUN/"score-lock.json")["files"], "Changed result")
        dest = ROOT/"review"
        dest.mkdir()
        files = {str(p): p for p in REVIEW}
        files.update({"run": RUN, "previous": OLD})
        for folder in ("source", "extracted", "control", "actions"):
            files[folder] = ROOT/folder
        for chamber in ("house", "senate"):
            for name in ("notices.tsv", "panels.tsv"):
                files[chamber+"/"+name] = ROOT/chamber/name
        run(IMAGE, ROOT, phase, [REVIEW[-1], "run", "--report", "review/report.json"], files, {"review": dest})
    for name in earlier:
        lock(name, registration)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("phase", choices=("seal", *ORDER, "score", "review"))
    stage = cli.parse_args().phase
    if stage == "seal":
        seal()
    else:
        execute(stage)
    print(stage, "complete")
