"""Run one isolated development-only stage backtest on the original pinned study files."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess

BASE = Path("data/backtest-20261218")
DEFAULT = BASE / "run1"
MODEL = Path("engine/stage_backtest.py")
BUILDER = Path("scripts/stage_backtest_data.py")
PLAN = Path("docs/research/STAGE_PROXY_BACKTEST_V1.md")
REVIEW = Path("scripts/review_stage_backtest.py")
RUNS = Path("docs/operations/runs")
CODE = [MODEL,BUILDER,PLAN,Path("scripts/stage_trends.py"),Path("scripts/stage_correlates.py"),
        Path("Dockerfile.stage-backtest"),Path("scripts/stage_backtest_docker.py")]


def digest(p):
    with p.open("rb") as src:
        h = hashlib.sha256()
        for chunk in iter(lambda:src.read(1<<20),b""):
            h.update(chunk)
        return h.hexdigest()


def save(path,obj):
    with path.open("x") as f:
        json.dump(obj,f,indent=2,sort_keys=True,allow_nan=False)
        f.write("\n")


def stamps(paths):
    return {str(p):digest(p) for p in paths}


def verify(record):
    for key,code in record.items():
        if digest(Path(key)) != code:
            raise ValueError("Changed binding "+key)


def now():
    return datetime.now(timezone.utc).isoformat()


def run(image,root,phase,cmd,read,write):
    args = ["docker","run","--rm","--network","none","--read-only","--cap-drop","ALL",
            "--security-opt","no-new-privileges","--tmpfs","/tmp:rw,noexec,nosuid,size=256m"]
    for mapping,flag in [(read,",readonly"),(write,"")]:
        for target,host in mapping.items():
            args += ["--mount",f"type=bind,source={host.resolve(strict=True)},target=/study/{target}{flag}"]
    args += [image,*map(str,cmd)]
    logs = root / "logs"
    logs.mkdir(exist_ok=True)
    with (logs / (phase+".log")).open("x") as f:
        print(now(),args,file=f,flush=True)
        done = subprocess.run(args,stdout=f,stderr=subprocess.STDOUT)
        print(now(),done.returncode,file=f)
        done.check_returncode()


def sources(image,root):
    root.mkdir(parents=True,exist_ok=False)
    dst = root / "source"
    dst.mkdir()
    public = sorted(RUNS.glob("202611*.md"))
    prior = sorted({k.lower() for p in public for k in re.findall(
        r"(?<![a-zA-Z0-9])(?:hr|s)[1-9]\d*-11[5-8]\b",p.read_text(),re.I)})
    if not public or not prior:
        raise RuntimeError("Missing previous study receipts")
    with (root / "prior-ids.txt").open("x") as f:
        f.writelines(k+"\n" for k in prior)
    save(root/"source-start.json",dict(image=image,started_utc=now(),public=stamps(public),
        prior=digest(root/"prior-ids.txt"),source_code=stamps([BUILDER,PLAN,*CODE[3:5]])))
    def extract(pair):
        role,first = pair
        files = [BUILDER,*CODE[3:5],Path("data/stage-study/projection3/index.json"),
                 Path("data/stage-study/voting2/member-periods.json"),Path("data/stage-bulk/manifest.json")]
        files.extend(RUNS / ("2026-12-18-stage-"+k+".json") for k in
                     ("chairs-by-year","chair-transitions","parties"))
        for c in range(first-1,first+2):
            for chamber in ("hr","s"):
                name = f"BILLSTATUS-{c}-{chamber}"
                files.append(Path("data/stage-study/projection3")/(name+".jsonl"))
                if c >= first:
                    files.append(Path("data/stage-bulk")/(name+".zip"))
        run(image,root,"source-"+role,[BUILDER,"source/"+role,"--congress",first,first+1],
            {str(p):p for p in files},{"source":dst})
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(extract,[("train",115),("test",117)]))


def prepare(image,root):
    meta = json.loads((root/"source-start.json").read_bytes())
    verify(meta["public"])
    verify(meta["source_code"])
    if meta["image"] != image or meta["prior"] != digest(root/"prior-ids.txt"):
        raise ValueError("Source image or prior index changed")
    for role in ("train","test"):
        src = root/"source"/role
        manifest = json.loads((src/"manifest.json").read_bytes())
        verify({str(src/k):v for k,v in manifest["hashes"].items()})
    run(image,root,"partition",[MODEL,"partition"],{str(MODEL):MODEL,"source":root/"source",
        "prior-ids.txt":root/"prior-ids.txt"},{"output":root})


def seal(image,root):
    meta = json.loads((root/"source-start.json").read_bytes())
    verify(meta["source_code"])
    if image != meta["image"]:
        raise ValueError("Different container")
    files = [root/"source-start.json",root/"prior-ids.txt",*sorted((root/"source").glob("*/*")),
             *sorted((root/"partition").iterdir())]
    rows = json.loads((root/"partition/hashes.json").read_bytes())
    verify({str(root/"partition"/k):v for k,v in rows.items()})
    save(root/"registration.json",dict(version="stage-proxy-v1",utc=now(),image=image,
        head=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
        training=[115,116],held_out=[117,118],maximum_fits=108,code=stamps(CODE),inputs=stamps(files),
        development_only=True,release_eligible=False,externally_timestamped=False))


def execute(image,root,phase):
    registration = root/"registration.json"
    record = json.loads(registration.read_bytes())
    verify(record["inputs"])
    verify(record["code"])
    if image != record["image"]:
        raise RuntimeError("Image changed")
    if phase=="fit":
        locked = root/"prediction"
        locked.mkdir()
        save(root/"fit-start.json",dict(utc=now(),registration=digest(registration)))
        run(image,root,phase,[MODEL,phase],{str(MODEL):MODEL,"train.jsonl":root/"partition/train.jsonl",
                 "test.jsonl":root/"partition/test.jsonl"},{"output":locked})
        (locked/"fit").rename(root/"fit")
        locked.rmdir()
        save(root/"forecast-lock.json",dict(utc=now(),registration=digest(registration),
             files=stamps(sorted(p for p in (root/"fit").rglob("*") if p.is_file()))))
        return
    lock = json.loads((root/"forecast-lock.json").read_bytes())
    if digest(registration) != lock["registration"]:
        raise RuntimeError("Changed registration")
    verify(lock["files"])
    if phase=="score":
        tmp = root/"scoring"
        tmp.mkdir()
        run(image,root,phase,[MODEL,phase],{str(MODEL):MODEL,"fit":root/"fit",
            "truth.jsonl":root/"partition/truth.jsonl"},{"output":tmp})
        (tmp/"results").rename(root/"results")
        tmp.rmdir()
    elif phase=="review":
        dest = root/"verification"
        dest.mkdir()
        run(image,root,phase,[REVIEW,"run","--report","review/report.json"],
            {str(REVIEW):REVIEW,"run":root},{"review":dest})


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=("sources","partition","seal","fit","score","review"))
    p.add_argument("--run",type=Path,default=DEFAULT)
    p.add_argument("--image",default="momentum-stage:v1")
    args = p.parse_args()
    im = subprocess.check_output(["docker","image","inspect",args.image,"--format","{{.Id}}"],text=True).strip()
    if args.phase in ("sources","partition","seal"):
        {"sources":sources,"partition":prepare,"seal":seal}[args.phase](im,args.run)
    else:
        execute(im,args.run,args.phase)
    print(args.phase,"finished",args.run)
