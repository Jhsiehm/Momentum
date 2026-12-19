"""Index actual bill-action roll links from the official study archives."""
from collections import defaultdict, Counter
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import re
from zipfile import ZipFile
import xml.etree.ElementTree as ET

if __package__:
    from .stage_trends import BULK, digest, save
else:
    from stage_trends import BULK, digest, save

BASE = Path("data/stage-study")
EXAMPLES = Path("docs/operations/runs/2026-12-18-stage-examples.json")


def links(archive):
    path = BULK / archive["name"]
    if digest(path) != archive["sha256"]:
        raise ValueError(path)
    refs = {}
    with ZipFile(path) as z:
        for member in z.namelist():
            buf = z.read(member)
            if b"<recordedVote>" not in buf:
                continue
            c = archive["congress"]
            ident = member.split(str(c), 1)[1].split(".")[0] + "-" + str(c)
            for a in ET.fromstring(buf).findall("bill/actions/item"):
                for v in a.findall("recordedVotes/recordedVote"):
                    fields = [v.findtext(k) for k in ("congress", "chamber", "sessionNumber", "rollNumber")]
                    if (fields[0] != str(c) or fields[1] not in ("House", "Senate")
                            or not all(fields)):
                        raise ValueError((ident, fields))
                    key = "-".join(fields)
                    row = refs.setdefault(key, {}).setdefault(ident, {"dates": [], "codes": [], "url": v.findtext("url")})
                    for k, val in (("dates", a.findtext("actionDate")), ("codes", a.findtext("actionCode"))):
                        if val and val not in row[k]:
                            row[k].append(val)
    return refs


def run():
    manifest = json.loads((BULK / "manifest.json").read_text())
    all_refs = defaultdict(dict)
    with ProcessPoolExecutor(5) as pool:
        for refs in pool.map(links, manifest["archives"]):
            for k, v in refs.items():
                all_refs[k].update(v)
    selected = set(json.loads((BASE / "final/bills.json").read_text()))
    selected.update(x["bill_id"] for x in json.loads(EXAMPLES.read_text()))
    summary = dict(keys=len(all_refs), ambiguous=sum(len(v)>1 for v in all_refs.values()),
                   selected=len(selected), selected_rolls=sum(bool(selected.intersection(v)) for v in all_refs.values()))
    print(summary)
    save(BASE / "official-votes.json", dict(summary=summary, votes=dict(all_refs),
         inputs=digest(BULK / "manifest.json"), extractor=digest(Path(__file__))))


if __name__ == "__main__":
    run()
