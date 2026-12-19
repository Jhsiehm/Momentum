"""Retrospective execution only. Exact input bindings, one fit, no evaluation labels before lock."""
import argparse
import json
from pathlib import Path
import subprocess

from scripts.stage_backtest_docker import digest, now, run, save, stamps, verify

BASE = Path("data/agenda-20261219")
ROOT = BASE/"run1"
OLD = Path("data/priority-20261219/run1/partition")
PREV = Path("docs/operations/runs/2026-12-19-stage-priority")
PUBLIC = Path("docs/operations/runs/2026-12-19-stage-agenda")
PLAN = Path("docs/research/STAGE_AGENDA_20261219.md")
IMAGE = "sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515"
MODEL = [Path("engine/stage_"+x+".py") for x in ("backtest", "hierarchy", "priority", "agenda")]
JOIN = Path("scripts/agenda_inputs.py")
PREP = [MODEL[0], JOIN, Path("scripts/agenda_docker.py"), Path("scripts/stage_backtest_docker.py")]
FINE = Path("docs/operations/runs/2026-12-19-stage-hierarchy/fine.tsv")
PINS = {
    str(PREV/"inventory.tsv"): "9041361c9773bbf6b854d4ae9de8bd0d78d54e976953ab5bbb2ec2c8615053dd",
    str(PREV/"fit-hashes.json"): "ccd890775b67a0a1ec4618a01a9a3faf3b99962f1dbfa075c2c004f8292db772",
    str(PREV/"partition-hashes.json"): "ef8c0a42d87dec6acbe82d165c44d1cc91247b916df74a39d22409463a03ecf6",
    str(PREV/"forecast-lock.json"): "eb95f7fd95b77b49dea843d45485a43c59c40bcfcd42effc2d9d0fd486658cf7",
    str(BASE/"actions/manifest.json"): "d1622dcc3863ce6a90fbe7948b9ec56b45bb033d11f68a8fc6f9cd1740fe66f7",
    str(BASE/"context/manifest.json"): "7e86b679f563bff363fc25fbffb31f415eeafbfa50cec3899e1e4c859da53892",
    str(FINE): "af33853e95fad6428f0c0b25aa426d6cb002410c3c25b5bd3068ce37beeb3ced",
}


def read(path):
    return json.loads(path.read_bytes())


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def sources():
    verify(PINS)
    pins = dict(PINS)
    pins.update({str(OLD/k): v for k, v in read(PREV/"partition-hashes.json").items()})
    for k, v in read(PREV/"fit-hashes.json").items():
        if k.endswith("/model.json"):
            pins[str(PREV/"models"/(Path(k).parent.name+".json"))] = v
    for folder in ("actions", "context", "house", "senate"):
        path = BASE/folder
        meta = read(path/"manifest.json")
        pins[str(path/"manifest.json")] = digest(path/"manifest.json")
        for k, v in meta["outputs" if folder == "context" else "hashes"].items():
            pins[str(path/k)] = v
        if folder in ("actions", "context"):
            pins.update(meta["inputs"])
    pins["scripts/agenda_context.py"] = read(BASE/"context/manifest.json")["script_sha256"]
    verify(pins)
    return pins


def prepare():
    pins = sources()
    ROOT.mkdir()
    save(ROOT/"start.json", dict(utc=now(), image=IMAGE, code=stamps(PREP), inputs=pins))
    files = {f"{d}/{f}.tsv": BASE/d/(f+".tsv") for d in ("house", "senate") for f in ("notices", "panels")}
    files.update({"actions/"+f: BASE/"actions"/f for f in ("events.tsv", "inventory.tsv")})
    files.update({"previous/"+role+".jsonl": OLD/(role+".jsonl") for role in ("train", "test", "truth")})
    run(IMAGE, ROOT, "partition", ["-m", "scripts.agenda_inputs"],
        {**files, "inventory.tsv": PREV/"inventory.tsv", "context/rows.jsonl": BASE/"context/rows.jsonl",
         str(JOIN): JOIN, str(MODEL[0]): MODEL[0]}, {"output": ROOT})


def seal():
    start = read(ROOT/"start.json")
    verify(start["code"])
    if start["inputs"] != sources() or start["image"] != IMAGE:
        raise ValueError("Source drift")
    part = ROOT/"partition"
    verify({str(part/k): v for k, v in read(part/"hashes.json").items()})
    code = [*MODEL, *PREP, PLAN, PUBLIC/"weekly-protocol.md", Path("Dockerfile.stage-backtest"),
            *sorted(Path("scripts").glob("agenda_*.py"))]
    save(ROOT/"registration.json", dict(version="stage-agenda-v1", image=IMAGE, utc=now(),
         parent=git("rev-parse", "HEAD"), training=[115, 116], evaluation=[117, 118, 119],
         code=stamps(code), inputs={**start["inputs"], **stamps([ROOT/"start.json", BASE/"weekly/registration.json",
                                                        *sorted(part.iterdir())])},
         seed=20261221, draws=10000, max_stage_fits=77, release_eligible=False, prospective=False,
         externally_timestamped=False, development_only=True))


def execute(phase):
    reg = ROOT/"registration.json"
    record = read(reg)
    verify(record["code"])
    verify(record["inputs"])
    if record["image"] != IMAGE:
        raise ValueError("Wrong image")
    part = ROOT/"partition"
    code = {str(p): p for p in MODEL}
    cmd = ["-m", "engine.stage_agenda", phase]
    if phase == "fit":
        head = git("rev-parse", "HEAD")
        if (head != git("rev-parse", "@{upstream}") or digest(PUBLIC/"registration.json") != digest(reg)
                or git("status", "--porcelain", "--", *record["code"], str(PUBLIC/"registration.json"))):
            raise ValueError("Pre-fit commit not synced")
        save(ROOT/"fit-start.json", dict(utc=now(), registration=digest(reg), pushed=head))
        temp = ROOT/"prediction"
        temp.mkdir()
        models = {"baseline/"+Path(k).name: Path(k) for k in record["inputs"]
                  if Path(k).parent == PREV/"models"}
        if len(models) != 11:
            raise ValueError("Missing comparator")
        run(IMAGE, ROOT, phase, cmd, {**code, **models, "partition/train.jsonl": part/"train.jsonl",
            "partition/test.jsonl": part/"test.jsonl"}, {"output": temp})
        (temp/"fit").rename(ROOT/"fit")
        temp.rmdir()
        save(ROOT/"forecast-lock.json", dict(utc=now(), registration=digest(reg),
             files=stamps(sorted(p for p in (ROOT/"fit").rglob("*") if p.is_file()))))
        return
    lock = read(ROOT/"forecast-lock.json")
    if lock["registration"] != digest(reg):
        raise ValueError("Changed registration")
    verify(lock["files"])
    if phase == "score":
        temp = ROOT/"scoring"
        temp.mkdir()
        run(IMAGE, ROOT, phase, cmd, {**code, "fit": ROOT/"fit", "partition/test.jsonl": part/"test.jsonl",
            "partition/truth.jsonl": part/"truth.jsonl"}, {"output": temp})
        (temp/"results").rename(ROOT/"results")
        temp.rmdir()
    elif phase == "review":
        dest = ROOT/"verification"
        dest.mkdir()
        scripts = [Path("scripts/review_stage_"+k+".py") for k in ("backtest", "hierarchy", "priority", "agenda")]
        files = {d+"/"+f+".tsv": BASE/d/(f+".tsv") for d in ("house", "senate") for f in ("notices", "panels")}
        run(IMAGE, ROOT, phase, [scripts[-1], "run", "--report", "review/report.json"],
            {**files, **{str(p): p for p in scripts}, "previous": OLD.parent, "run": ROOT,
             "inventory.tsv": PREV/"inventory.tsv", "actions": BASE/"actions",
             "context/rows.jsonl": BASE/"context/rows.jsonl"}, {"review": dest})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("phase", choices=("prepare", "seal", "fit", "score", "review"))
    step = cli.parse_args().phase
    if step in ("prepare", "seal"):
        {"prepare": prepare, "seal": seal}[step]()
    else:
        execute(step)
    print(step, "finished", ROOT)
