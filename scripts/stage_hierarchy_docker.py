"""One-shot hierarchy comparison, isolated feature and outcome mounts. Run as a module."""
import argparse
import json
from pathlib import Path
import subprocess

from scripts.stage_backtest_docker import digest, now, run, save, stamps, verify

ROOT = Path("data/hierarchy-20261219")
OLD = Path("data/backtest-20261218/run1")
RUNS = Path("docs/operations/runs")
V1 = RUNS/"2026-12-18-stage-backtest"
ATLAS = RUNS/"2026-12-18-policy-atlas/bills.tsv"
STAGES = RUNS/"2026-12-18-stage-cases/stages.tsv"
EXAMPLES = RUNS/"2026-12-18-stage-examples.json"
PLAN = Path("docs/research/STAGE_HIERARCHY_20261219.md")
MODEL = [Path("engine/"+name+".py") for name in ("stage_hierarchy", "stage_backtest")]
CODE = [*MODEL, PLAN, Path("Dockerfile.stage-backtest"), *[
    Path("scripts/"+name+".py") for name in ("hierarchy_holdout", "hierarchy_documents", "hierarchy_detail",
        "stage_geography", "stage_hierarchy_inputs", "stage_hierarchy_docker", "stage_backtest_docker",
        "stage_taxonomy", "stage_backtest_data", "stage_trends", "stage_correlates", "stage_chairs")]]
PINS = {
    str(V1/"registration.json"): "bb3a193da597aad0571cc4e786d1cad97c884074a82b5378cfe0faf8f604f75f",
    str(V1/"forecast-lock.json"): "2b89b6981212f2ac5b5751dacbd9b6614d300c326ecf700b1b3a351b92d44ce4",
    str(ATLAS): "053d4e2148f1349ec216c37987a47508c3a5ef9eb4868e7e9f321395d62e2a47",
    str(STAGES): "ea435143634e478de8d42a34f4e2a8b0b6a2e7d27b43d30465f719950397edb0",
    str(EXAMPLES): "727a841936adcef75c0425e577cbacdf8fca16a5bc69b00c0e5da6b7cf1590f9",
    str(ROOT/"source119/manifest.json"): "6a2422b9bd2a0e7a4d0641bcdb4d485dbc5fae5ce36916b9ee69ebc6e065285c",
}


def read(path):
    return json.loads(path.read_bytes())


def bind(image):
    verify(PINS)
    original = read(V1/"registration.json")
    if original["image"] != image:
        raise ValueError("Image changed")
    inputs = dict(PINS)
    inputs.update({k: v for k, v in original["inputs"].items()
                   if k.endswith(("/families.jsonl", "/train.jsonl", "/test.jsonl", "/truth.jsonl"))})
    for k, v in read(V1/"forecast-lock.json")["files"].items():
        if k.endswith("/model.json"):
            inputs[str(V1/"models"/(Path(k).parent.name+".json"))] = v
    for d in ("source119", "documents", "detail"):
        root = ROOT/d
        meta = read(root/"manifest.json")
        inputs[str(root/"manifest.json")] = digest(root/"manifest.json")
        inputs.update({str(root/k): v for k, v in meta["hashes"].items()})
    inputs.update(read(ROOT/"source119/manifest.json")["inputs"])
    inputs.update(read(ROOT/"documents/manifest.json")["inputs"])
    detail = read(ROOT/"detail/manifest.json")
    inputs.update({"scripts/hierarchy_documents.py": read(ROOT/"documents/manifest.json")["script"],
                   "scripts/hierarchy_detail.py": detail["script"], "scripts/stage_geography.py": detail["geography"]})
    if digest(ROOT/"documents/manifest.json") != detail["documents"]:
        raise ValueError("Different title inputs")
    verify(inputs)
    return inputs


def prepare(image, root):
    inputs = bind(image)
    root.mkdir(exist_ok=False)
    save(root/"start.json", dict(image=image, utc=now(), inputs=inputs, code=stamps(CODE)))
    run(image, root, "partition", ["-m", "scripts.stage_hierarchy_inputs"], {
        "scripts/stage_hierarchy_inputs.py": Path("scripts/stage_hierarchy_inputs.py"),
        "engine/stage_backtest.py": MODEL[1], "v1": OLD, "source119": ROOT/"source119",
        "stages.tsv": STAGES, "examples.json": EXAMPLES, "fine.tsv": ROOT/"detail/fine.tsv", "bills.tsv": ATLAS},
        {"output": root})


def seal(image, root):
    start = read(root/"start.json")
    verify(start["code"])
    if start["image"] != image or start["inputs"] != bind(image):
        raise ValueError("Source or container drift")
    part = root/"partition"
    verify({str(part/k): v for k, v in read(part/"hashes.json").items()})
    save(root/"registration.json", dict(version="stage-hierarchy-v1", utc=now(), image=image,
         parent=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
         training=[115, 116], reused=[117, 118], new=[119], end="2026-09-30", maximum_fits=27,
         code=start["code"], inputs={**start["inputs"], **stamps([root/"start.json", *sorted(part.iterdir())])},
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
    if phase == "fit":
        save(root/"fit-start.json", dict(utc=now(), registration=digest(registration)))
        temp = root/"prediction"
        temp.mkdir()
        run(image, root, phase, ["-m", "engine.stage_hierarchy", phase],
            {**code, "partition/train.jsonl": part/"train.jsonl", "partition/test.jsonl": part/"test.jsonl",
             "baseline": V1/"models"}, {"output": temp})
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
        run(image, root, phase, ["-m", "engine.stage_hierarchy", phase],
            {**code, "fit": root/"fit", "partition/test.jsonl": part/"test.jsonl",
             "partition/truth.jsonl": part/"truth.jsonl"}, {"output": temp})
        (temp/"results").rename(root/"results")
        temp.rmdir()
    elif phase == "review":
        dest = root/"verification"
        dest.mkdir()
        scripts = [Path("scripts/review_stage_"+name+".py") for name in ("backtest", "hierarchy")]
        run(image, root, phase, [scripts[1], "run", "--report", "review/report.json"],
            {**{str(p): p for p in scripts}, "run": root, "v1": OLD, "published": V1,
             "source119": ROOT/"source119", "atlas/bills.tsv": ATLAS}, {"review": dest})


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
