"""Extract official text channels separately. Use only introduced titles in experimental features."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re
from xml.etree import ElementTree
from zipfile import ZipFile

BULK = Path("data/stage-bulk")
INDEX = "8fb76412bbbd68f3f10f3d97a92d291a0b239ec98f3b4d86b5fa1f00895e00ce"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean(value):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", value or "")).split())


def separate(bill):
    introduced, other, subjects, summaries = set(), set(), set(), set()
    for item in bill.findall("titles/item"):
        role = item.findtext("titleType", "").strip().lower()
        text = clean(item.findtext("title"))
        if text:
            at_intro = re.fullmatch(r"(?:official title|short title(?:s|\(s\))?) as introduced", role)
            (introduced if at_intro else other).add(text)
    for item in bill.findall("subjects/legislativeSubjects/item"):
        if value := clean(item.findtext("name")):
            subjects.add(value)
    for item in bill.findall("summaries/summary"):
        if value := clean(item.findtext("cdata/text") or item.findtext("text")):
            summaries.add(value)
    policy = clean(bill.findtext("policyArea/name")) or "Unknown"
    return dict(introduced=sorted(introduced), later_titles=sorted(other-introduced),
                subjects=sorted(subjects), summaries=sorted(summaries), policy=policy)


def main(out):
    source = BULK/"manifest.json"
    if digest(source) != INDEX:
        raise ValueError("Wrong archive manifest")
    archives = {r["name"]: r for r in json.loads(source.read_bytes())["archives"]}
    out.mkdir(exist_ok=False)
    pins, seen = {}, set()
    for c in range(115, 120):
        for kind in ("hr", "s"):
            archive = BULK/f"BILLSTATUS-{c}-{kind}.zip"
            pins[str(archive)] = digest(archive)
            if pins[str(archive)] != archives[archive.name]["sha256"]:
                raise ValueError("Archive changed")
            with ZipFile(archive) as z, (out/f"{c}-{kind}.jsonl").open("x") as dest:
                count = 0
                for item in z.namelist():
                    xml = ElementTree.fromstring(z.read(item)).find("bill")
                    number = xml.findtext("number") or xml.findtext("billNumber")
                    bid = f"{kind}{number}-{c}"
                    if (item != f"BILLSTATUS-{c}{kind}{number}.xml" or bid in seen or
                            xml.findtext("congress") != str(c) or
                            (xml.findtext("type") or xml.findtext("billType")).lower() != kind):
                        raise ValueError("Bill identity mismatch " + bid)
                    seen.add(bid)
                    dest.write(json.dumps(dict(id=bid, **separate(xml)), ensure_ascii=False, sort_keys=True)+"\n")
                    count += 1
                if count != archives[archive.name]["bills"]:
                    raise ValueError("Incomplete inventory")
                print(c, kind, count, flush=True)
    if len(seen) != 74254:
        raise ValueError("Unexpected coverage")
    hashes = {f.name: digest(f) for f in out.iterdir()}
    (out/"manifest.json").write_text(json.dumps(dict(inputs=pins, index=INDEX, script=digest(Path(__file__)),
                                                    hashes=hashes), indent=2, sort_keys=True)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    main(parser.parse_args().out)
