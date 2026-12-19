"""Offline, body-only descriptive screen of GovInfo XML versions.

The inputs and natural-text cache are never used by the prediction pipeline.
Keep all outputs local. Replay from the repository root in momentum-stage:v1,
with scripts and both inputs mounted read-only and only the output writable:

  docker run --rm --network none --read-only --cpus 3 --cap-drop ALL \
    -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/tests:/study/tests:ro" \
    -v "$PWD/data/stage-study/projection3:/study/data/stage-study/projection3:ro" \
    -v "$PWD/data/hierarchy-20261219/text:/study/data/hierarchy-20261219/text:ro" \
    -v "$PWD/data/hierarchy-20261219/text-scan:/study/data/hierarchy-20261219/text-scan:rw" \
    momentum-stage:v1 -m scripts.stage_text_mentions --workers 3
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import gzip
from hashlib import sha256
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from .stage_bill_text import ROOT, GROUPS, digest, frozen, member_key, require

VERSION = "stage-body-mentions-v1"
MANIFEST = "2244c861254da5e34fac6d326d654add8bef84a77c48981bea0561550ff575c2"
PROJECTION = Path("data/stage-study/projection3")
INDEX = "62e18e31972292dc53491e7993103a7c25db873eae0696e4fb610a2c65066dda"
OUT = ROOT.parent / "text-scan"
BODY = frozenset({"legis-body", "engrossed-amendment-body", "resolution-body"})
SKIP = frozenset({"toc", "toc-entry", "table-of-contents", "metadata", "deleted-phrase",
                  "deleted-text", "attestation", "endorsement", "pagebreak", "linebreak-number"})
BLOCK = frozenset({"text", "header", "enum", "section", "subsection", "paragraph", "subparagraph",
                   "clause", "subclause", "item", "entry", "row", "li", "p", "title", "division",
                   "amendment", "quoted-block", "after-quoted-block", "appropriations", "subtitle"})


class Body:
    """Keep mixed-content inline words, separate structural blocks, suppress explicit deletions."""
    def __init__(self):
        self.depth = self.blocked = 0
        self.pieces = []
        self.bodies = 0

    def start(self, tag, attrs):
        tag = tag.rsplit("}", 1)[-1]
        if not self.depth and tag not in BODY:
            return
        self.depth += 1
        if self.blocked or tag in SKIP or attrs.get("changed") == "deleted":
            self.blocked += 1
            return
        if self.depth == 1:
            self.bodies += 1
        if tag in BLOCK or tag in BODY:
            self.pieces.append(" ")

    def data(self, text):
        if self.depth and not self.blocked:
            self.pieces.append(text)

    def end(self, tag):
        if not self.depth:
            return
        self.depth -= 1
        if self.blocked:
            self.blocked -= 1
        elif tag.rsplit("}", 1)[-1] in BLOCK:
            self.pieces.append(" ")

    def close(self):
        return " ".join("".join(self.pieces).split()), self.bodies


def body_text(raw):
    # GovInfo routinely supplies an external DTD name. ElementTree does not fetch
    # the DTD. Reject internal entity declarations, including non-ASCII encodings.
    require(b"<!ENTITY" not in raw and b"\x00" not in raw, "Unexpected XML encoding or entity")
    parser = ET.XMLParser(target=Body())
    parser.feed(raw)
    return parser.close()


def encode(row):
    return (json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def status_ids():
    require(digest(PROJECTION / "index.json") == INDEX, "Changed status index")
    idx = json.loads((PROJECTION / "index.json").read_bytes())
    ids = set()
    for c in range(115, 120):
        for kind in ("hr", "s"):
            name = f"BILLSTATUS-{c}-{kind}.jsonl"
            path = PROJECTION / name
            require(digest(path) == idx["files"][name], "Changed status rows")
            with path.open() as rows:
                for line in rows:
                    bid = json.loads(line)["id"]
                    require(bid not in ids, "Repeated status identity")
                    ids.add(bid)
    require(len(ids) == 74254, "Wrong status universe")
    return ids


def prepare(job):
    meta, out = job
    path = ROOT / meta["name"]
    require(digest(path) == meta["sha256"], f"Changed archive {path}")
    dest = out / (path.stem + ".jsonl.gz")
    part = dest.with_suffix(".part")
    count = 0
    with ZipFile(path) as archive, part.open("xb") as handle, gzip.GzipFile(
            fileobj=handle, filename="", mode="wb", compresslevel=1, mtime=0) as stream:
        for name in sorted(archive.namelist(), key=member_key):
            bid, version = member_key(name)
            raw = archive.read(name)
            try:
                text, bodies = body_text(raw)
            except (ET.ParseError, ValueError) as exc:
                raise ValueError(f"Unreadable XML {path.name}/{name}") from exc
            stream.write(encode(dict(id=bid, version=version, session=meta["session"],
                                     sha256=sha256(raw).hexdigest(), bodies=bodies, text=text)))
            count += 1
    require(count == meta["documents"], "Document count changed")
    if dest.exists():
        require(digest(dest) == digest(part), f"Refusing changed text cache {dest}")
        part.unlink()
    else:
        part.rename(dest)
    print("Extracted", path.name, count, flush=True)
    return dict(name=dest.name, sha256=digest(dest), documents=count)


def prepare_cache(out, workers):
    manifest = ROOT / "manifest.json"
    require(digest(manifest) == MANIFEST, "Archive manifest mismatch")
    files = json.loads(manifest.read_bytes())["archives"]
    require([(r["congress"], r["session"], r["bill_type"]) for r in files] == list(GROUPS),
            "Expected two sessions of H.R. and S. text in Congresses 115–119")
    cache = out / "body-cache"
    cache.mkdir(parents=True, exist_ok=True)
    index = cache / "index.json"
    if index.exists():
        info = json.loads(index.read_bytes())
        require(info["source"] == MANIFEST and info["version"] == VERSION,
                "Text cache from another source or extractor")
    else:
        # Larger archives first. Each worker reads its own ZIP and no shared document state.
        with ProcessPoolExecutor(max_workers=workers) as pool:
            parts = list(pool.map(prepare, [(m, cache) for m in sorted(
                files, key=lambda m: -m["expanded_bytes"])]))
        info = dict(source=MANIFEST, version=VERSION, parts=parts)
        frozen(index, encode(info))
    require(len(info["parts"]) == len(files) and sum(t["documents"] for t in info["parts"]) == 91262,
            "Incomplete text cache")
    return info["parts"]


GEO = "e1d164c923a6751d5d6284de2d94aaf1d15a93e9131092860190db1adc60a2af"
CONCEPTS = "a032e2d6dc2f1d3c3c96e0757e57956d866d4a34d42361f9f9df251614771759"


def labels(raw):
    """Classify one physical source document. Do not combine versions of a bill."""
    from .stage_geography import areas, geography
    from .hierarchy_detail import concepts
    text = raw["text"]
    return dict(id=raw["id"], version=raw["version"], session=raw["session"],
                sha256=raw["sha256"], bodies=raw["bodies"], characters=len(text),
                countries=sorted({c for _, _, c in geography(text)}), areas=sorted(set(areas(text))),
                concepts=sorted(set(concepts(text))))


def scan_part(job):
    info, out = job
    source = out / "body-cache" / info["name"]
    require(digest(source) == info["sha256"], f"Changed body cache: {source}")
    dest = out / "version-parts" / source.name.removesuffix(".gz")
    count = 0
    with gzip.open(source, "rb") as f, dest.with_suffix(".part").open("xb") as temp:
        for line in f:
            temp.write(encode(labels(json.loads(line))))
            count += 1
    require(count == info["documents"], f"Wrong number of versions: {source}")
    part = dest.with_suffix(".part")
    if dest.exists():
        require(digest(dest) == digest(part), f"Existing part differs: {dest}")
        part.unlink()
    else:
        part.rename(dest)
    print("Classified", source.name, count, flush=True)
    return dest


def consolidate(destinations, out, ids):
    by_doc, counts = {}, Counter()
    for part in destinations:
        with part.open("rb") as f:
            for line in f:
                row = json.loads(line)
                k = row["id"], row["version"], row["session"]
                require(k[0] in ids and k not in by_doc, f"Unknown ID or repeated document: {k}")
                by_doc[k] = line
                counts["characters"] += row["characters"]
                counts["missing_body"] += int(not row["bodies"])
                counts["empty_text"] += int(not row["characters"])
                counts["zero_hits"] += int(not (row["countries"] or row["concepts"] or row["areas"]))
                for field in ("countries", "concepts", "areas"):
                    counts[field + "_documents"] += bool(row[field])
    available = {k[0] for k in by_doc}
    introduced = {bid for bid, version, _ in by_doc if version in ("ih", "is")}
    pairs = Counter((bid, v) for bid, v, _ in by_doc)
    repeats = sorted((bid, v) for (bid, v), n in pairs.items() if n > 1)
    require((len(by_doc), len(pairs), len(available), len(introduced)) == (91262, 91261, 73862, 73275)
            and repeats == [("hr1516-118", "rh")], "Missing or additional version keys")
    rows = out / "mentions.jsonl"
    frozen(rows, b"".join(by_doc[key] for key in sorted(by_doc)))
    gaps = out / "coverage-gaps.json"
    frozen(gaps, encode(dict(no_xml=sorted(ids - available), other_version_only=sorted(available - introduced),
                             repeated_bill_version=repeats)))
    summary = dict(version=VERSION, source=MANIFEST, statuses=INDEX, script=digest(Path(__file__)),
                   concept_rules=CONCEPTS, geography_rules=GEO, body_cache=digest(out / "body-cache" / "index.json"),
                   status_ids=len(ids), bills=len(available), introduced_bills=len(introduced),
                   records=len(by_doc), distinct_bill_versions=len(pairs), counts=counts,
                   sha256=digest(rows), gap_sha256=digest(gaps),
                   interpretation="Published XML legislative bodies only. Zero matches and missing documents "
                                  "are different. No statement of legal effect, position or policy target. "
                                  "Any co-mention must use one ID, version and session together.")
    frozen(out / "manifest.json", (json.dumps(summary, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps(summary, sort_keys=True), flush=True)


def run(out, workers=3, prepare_only=False):
    require(1 <= workers <= 4, "Use 1 through 4 workers")
    files = prepare_cache(out, workers)
    if prepare_only:
        return
    from . import hierarchy_detail, stage_geography
    require(digest(Path(stage_geography.__file__)) == GEO
            and digest(Path(hierarchy_detail.__file__)) == CONCEPTS, "Changed matching rules")
    ids = status_ids()
    (out / "version-parts").mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(scan_part, [(item, out) for item in files]))
    consolidate(parts, out, ids)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    run(args.out, args.workers, args.prepare_only)
