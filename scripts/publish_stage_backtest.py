"""Export the reviewed stage diagnostic without raw documents or local paths."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def table(path):
    with path.open(newline="", encoding="utf-8") as stream:
        yield from csv.DictReader(stream, delimiter="\t", strict=True)


def inventory(root, stages):
    """Use exactly one cell per original ID and target, including every exclusion."""
    partition = root / "partition"
    bills = {r["id"]: r for r in table(partition / "families.tsv")}
    chosen = {(r["id"], r["stage"]): r["role"] for r in table(partition / "selection.tsv")}
    for role in ("train", "test"):
        with (root / "source" / role / "dispositions.jsonl").open() as f:
            for line in f:
                r = json.loads(line)
                bid, stage, status = r["id"], r["stage"], r["status"]
                if stage not in stages or stage in bills[bid] or int(bills[bid]["congress"]) != r["congress"]:
                    raise ValueError("Inconsistent or duplicate stage record")
                bills[bid][stage] = chosen.pop((bid, stage)) if status == "eligible" else status
    if chosen or len(bills) != 56626 or any(len(row) != 3 + len(stages) for row in bills.values()):
        raise ValueError("Incomplete stage inventory")
    buf = io.StringIO()
    writer = csv.DictWriter(buf, ["id", "congress", "family", *stages], delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(bills.values())
    return buf.getvalue().encode()


def publish(root, dest):
    report = read(root / "verification/report.json")
    summary = read(root / "results/summary.json")
    if (report["status"] != "reconciled" or report["release_eligible"] is not False
            or report["reviewer_sha256"] != digest(Path(__file__).with_name("review_stage_backtest.py"))
            or report["summary_sha256"] != digest(root / "results/summary.json")):
        raise ValueError("Missing or mismatched review")
    for group in ("registration", "forecast_lock", "partition", "results", "fit"):
        key = group.replace("_", "-") + ".json" if group in ("registration", "forecast_lock") else group + "/hashes.json"
        if digest(root / key) != report["input_manifests"][group]:
            raise ValueError("Reviewed manifest changed " + key)
    for group in ("partition", "results", "fit"):
        for name, checksum in read(root / group / "hashes.json").items():
            if digest(root / group / name) != checksum:
                raise ValueError("Artifact changed " + name)
    for file in (root / "registration.json", root / "forecast-lock.json"):
        doc = read(file)
        for name, checksum in doc.get("inputs", doc.get("files")).items():
            if digest(Path(name)) != checksum:
                raise ValueError("Locked input changed " + name)
    stages = [s["id"] for s in summary["stages"]]
    files = {name: name for name in ("registration.json", "forecast-lock.json", "fit-start.json",
                                     "source-start.json", "prior-ids.txt")}
    files.update({"summary.json": "results/summary.json", "review.json": "verification/report.json",
                  "selection-counts.json": "partition/counts.json", "score-hashes.json": "results/hashes.json",
                  "fit-hashes.json": "fit/hashes.json", "partition-hashes.json": "partition/hashes.json",
                  "train-source.json": "source/train/manifest.json", "test-source.json": "source/test/manifest.json"})
    for stage in stages:
        files[stage + ".tsv"] = "results/" + stage + ".tsv"
        files["models/" + stage + ".json"] = "fit/" + stage + "/model.json"
    exports = {name: (root / src).read_bytes() for name, src in files.items()}
    exports["inventory.tsv"] = inventory(root, stages)
    for name, body in exports.items():
        path = dest / name
        if b"/Users/" in body or (path.exists() and path.read_bytes() != body):
            raise ValueError("Private path or conflicting export " + name)
    for name, body in exports.items():
        path = dest / name
        path.parent.mkdir(exist_ok=True, parents=True)
        if not path.exists():
            with path.open("xb") as f:
                f.write(body)
    print("Verified and exported", len(exports), "files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    publish(args.run, args.destination)
