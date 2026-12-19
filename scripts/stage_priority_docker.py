"""Bind, seal, fit once, then score and review with separate offline Docker mounts."""
import argparse
import json
from pathlib import Path
import subprocess

from scripts.stage_backtest_docker import digest, now, run, save, stamps, verify

ROOT = Path("data/priority-20261219")
PREVIOUS = Path("docs/operations/runs/2026-12-19-stage-hierarchy")
HISTORY = Path("data/hierarchy-20261219")
MODEL = [Path("engine/stage_"+k+".py") for k in ("backtest", "hierarchy", "priority")]
ANALYSIS = Path("engine/stage_priority_analysis.py")
JOIN = Path("scripts/stage_priority_inputs.py")
PREP = [MODEL[0], JOIN, Path("scripts/stage_priority_docker.py"), Path("scripts/stage_backtest_docker.py")]
PLAN = Path("docs/research/STAGE_PRIORITY_20261219.md")
PINS = {
    str(PREVIOUS/"forecast-lock.json"): "c9efd4c4d4d3c1ba5b62fe3a3eb3c8814c5690bdd4bbdffa81b43ce1ffd49f43",
    str(PREVIOUS/"registration.json"): "2f7727e0cf082b3760018a1e40e8a43a09226d45918e94c7bb229fa316689f6e",
    str(ROOT/"source/hashes.json"): "56e11fa88ec0b8f79ff12ed4c6005f91e547fae1b58a08893b7dbfce3f09b5e7",
    str(ROOT/"features/manifest.json"): "6877b84a7263ecea6d5cb10003c32da4659cd8df5f8498435bb9f345da901c2b",
    str(ROOT/"notices/manifest.json"): "7577dbf2c33c51889a3a1f9e425bdc47706a83ce510aea6531dc77fc5291c715",
}


def read(path):
    return json.loads(path.read_bytes())


def bind(image):
    verify(PINS)
    orig = read(ROOT/"source-start.json")
    features = read(ROOT/"features/manifest.json")
    notices = read(ROOT/"notices/manifest.json")
    if not image == features["image"] == orig["image"] == read(PREVIOUS/"registration.json")["image"]:
        raise ValueError("Container drift")
    models = {str(PREVIOUS/"models"/(Path(k).parent.name+".json")): v
              for k, v in read(PREVIOUS/"forecast-lock.json")["files"].items() if k.endswith("/model.json")}
    if len(models) != 9:
        raise ValueError("Missing comparator")
    inputs = {**PINS, **models, **stamps([ROOT/"source-start.json"]), str(ROOT/"chairs.json"): orig["chairs"],
              **orig["inputs"], **orig["code"], **features["inputs"], "scripts/stage_floor_notices.py": notices["script"]}
    for folder, hashes in (("source", read(ROOT/"source/hashes.json")), ("features", features["hashes"]),
                           ("notices", notices["hashes"])):
        inputs.update({str(ROOT/folder/key): value for key, value in hashes.items()})
    verify(inputs)
    return inputs


def prepare(image, root):
    inputs = bind(image)
    root.mkdir(exist_ok=False)
    save(root/"start.json", dict(utc=now(), image=image, inputs=inputs, code=stamps(PREP)))
    run(image, root, "partition", ["-m", "scripts.stage_priority_inputs"],
        {str(MODEL[0]): MODEL[0], str(JOIN): JOIN, "source": ROOT/"source",
         "features": ROOT/"features", "house.tsv": ROOT/"notices/house.tsv"}, {"output": root})


def seal(image, root):
    start = read(root/"start.json")
    verify(start["code"])
    if start["image"] != image or start["inputs"] != bind(image):
        raise ValueError("Changed source")
    part = root/"partition"
    verify({str(part/k): v for k, v in read(part/"hashes.json").items()})
    save(root/"registration.json", dict(version="stage-priority-v1", utc=now(), image=image,
         parent=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
         training=[115, 116], reused=[117, 118, 119], new=[119], last_outcome="2026-12-10",
         maximum_fits=92, seed=20261220, draws=10000, horizons=[90, 14],
         code=stamps([*MODEL, ANALYSIS, *PREP, PLAN, Path("Dockerfile.stage-backtest")]),
         inputs={**start["inputs"], **stamps([root/"start.json", *sorted(part.iterdir())])},
         externally_timestamped=False, release_eligible=False, development_only=True))


def execute(image, root, phase):
    registration = root/"registration.json"
    record = read(registration)
    verify(record["inputs"])
    verify(record["code"])
    if image != record["image"]:
        raise ValueError("Wrong image")
    part = root/"partition"
    code = {str(p): p for p in MODEL}
    cmd = ["-m", "engine.stage_priority", phase]
    if phase == "fit":
        save(root/"fit-start.json", dict(utc=now(), registration=digest(registration)))
        temp = root/"prediction"
        temp.mkdir()
        baselines = {"baseline/"+Path(k).name: Path(k) for k in record["inputs"]
                     if Path(k).parent == PREVIOUS/"models"}
        if len(baselines) != 9:
            raise ValueError("Wrong fit mounts")
        run(image, root, phase, cmd, {**code, **baselines, "partition/train.jsonl": part/"train.jsonl",
            "partition/test.jsonl": part/"test.jsonl"}, {"output": temp})
        (temp/"fit").rename(root/"fit")
        temp.rmdir()
        save(root/"forecast-lock.json", dict(utc=now(), registration=digest(registration),
             files=stamps(sorted(p for p in (root/"fit").rglob("*") if p.is_file()))))
        return
    lock = read(root/"forecast-lock.json")
    if digest(registration) != lock["registration"]:
        raise ValueError("Different registration")
    verify(lock["files"])
    if phase == "score":
        temp = root/"scoring"
        temp.mkdir()
        run(image, root, phase, cmd, {**code, str(ANALYSIS): ANALYSIS, "fit": root/"fit",
            "partition/test.jsonl": part/"test.jsonl", "partition/truth.jsonl": part/"truth.jsonl"}, {"output": temp})
        (temp/"results").rename(root/"results")
        temp.rmdir()
    elif phase == "review":
        dest = root/"verification"
        dest.mkdir()
        scripts = [Path("scripts/review_stage_"+name+".py") for name in ("backtest", "hierarchy", "priority")]
        run(image, root, phase, [scripts[-1], "run", "--report", "review/report.json"],
            {**{str(p): p for p in scripts}, "run": root, "source": ROOT/"source", "previous": HISTORY/"run1",
             "v1": Path("data/backtest-20261218/run1"), "projection": Path("data/stage-study/projection3"),
             "source119": HISTORY/"source119", "features/rows.jsonl": ROOT/"features/rows.jsonl",
             "house.tsv": ROOT/"notices/house.tsv"}, {"review": dest})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("phase", choices=("prepare", "seal", "fit", "score", "review"))
    cli.add_argument("--run", type=Path, default=ROOT/"run1")
    cli.add_argument("--image", default="momentum-stage:v1")
    args = cli.parse_args()
    image = subprocess.check_output(["docker", "image", "inspect", args.image, "--format", "{{.Id}}"],
                                    text=True).strip()
    if args.phase in ("prepare", "seal"):
        {"prepare": prepare, "seal": seal}[args.phase](image, args.run)
    else:
        execute(image, args.run, args.phase)
    print(args.phase, "finished", args.run)
