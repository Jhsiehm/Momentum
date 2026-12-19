"""Reproduce a fixed-stratum mention review. Reads no scores or outcomes."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

from scripts import hierarchy_detail as rules, stage_geography as geo


SOURCE = Path("data/hierarchy-20261219/documents")
PLAN = Path("docs/operations/runs/2026-12-19-stage-hierarchy/mention-review.md")
PINS = {
    PLAN: "45204fd05d082184d461c74f2d345bc54cedfadf437dc4ea6201a71a5522028b",
    Path(rules.__file__): "a032e2d6dc2f1d3c3c96e0757e57956d866d4a34d42361f9f9df251614771759",
    Path(geo.__file__): "e1d164c923a6751d5d6284de2d94aaf1d15a93e9131092860190db1adc60a2af",
}
ACTION = {
    "ban": "Trade / Export bans", "control": "Trade / Export controls and licensing",
    "make": "Spending / Making appropriations", "authorize": "Spending / Authorization of appropriations",
}
PLACES = {
    "China": r"china|chinese|prc", "Taiwan": r"taiwan(?:ese)?", "Ukraine": r"ukrain(?:e|ian)",
    "Russia": r"russia(?:n)?", "Iran": r"iran(?:ian)?", "North Korea": r"north korean?|dprk",
    "South Korea": r"south korean?|rok", "Japan": r"japan(?:ese)?", "Canada": r"canad(?:a|ian)",
}
QUOTAS = {**dict.fromkeys(ACTION, 4), **dict.fromkeys(PLACES, 1), "China": 2, "Taiwan": 2, "Ukraine": 2,
          "area": 3, "ambiguous": 4, "pair": 4, "export gap": 4, "spending gap": 3,
          "subject action": 3, "subject place": 3}
COUNTRY_CUES = {k: re.compile(r"\b(?:" + p + r")\b", re.I) for k, p in PLACES.items()}
AREA = re.compile(r"\b(?:indo[- ]pacific|middle east|south china sea|europe|gulf of mexico)\b", re.I)
AMBIG = re.compile(r"\b(?:georgia|jordan|turkey|guinea|chad|new mexico|new jersey)\b", re.I)
EXPORT = re.compile(r"\b(?:re[- ]?)?export\w*\b", re.I)
SPEND = re.compile(r"\bappropriat\w*\b", re.I)
RESTRICT = re.compile(r"\b(?:ban(?:s|ned|ning)?|prohibit\w*|restrict\w*|prevent\w*|control\w*|licens\w*|limit\w*|block\w*|embargo\w*)\b", re.I)


def strata(text, channel, actions, places):
    if channel == "subjects":
        if EXPORT.search(text) or SPEND.search(text):
            yield "subject action"
        if any(COUNTRY_CUES[k].search(text) for k in ("China", "Taiwan", "Ukraine")):
            yield "subject place"
        return
    for key, label in ACTION.items():
        if label in actions:
            yield key
    for key, rx in COUNTRY_CUES.items():
        if rx.search(text):
            yield key
    if AREA.search(text):
        yield "area"
    if AMBIG.search(text):
        yield "ambiguous"
    if places and any(t.startswith("Trade / ") or t in ("Economic restrictions / Sanctions",
                                                         "Spending / Appropriations") for t in actions):
        yield "pair"
    if (not {ACTION["ban"], ACTION["control"]} & actions
            and EXPORT.search(text) and RESTRICT.search(text)):
        yield "export gap"
    if (not {ACTION["make"], ACTION["authorize"]} & actions
            and SPEND.search(text) and re.search(r"\b(?:mak\w*|authoriz\w*)\b", text, re.I)):
        yield "spending gap"


def main():
    for path, expected in PINS.items():
        payload = path.read_bytes()
        if path == PLAN:
            payload = payload.split(b"\n## Results\n")[0]
        if sha256(payload).hexdigest() != expected:
            raise ValueError(f"Plan or rule changed: {path}")
    pools = defaultdict(list)
    seen, files = set(), {}
    for c in range(115, 120):
        for kind in ("hr", "s"):
            path = SOURCE / f"{c}-{kind}.jsonl"
            files[path.name] = sha256(path.read_bytes()).hexdigest()
            with path.open(encoding="utf8") as stream:
                for line in stream:
                    row = json.loads(line)
                    ident = row["id"]
                    if ident in seen:
                        raise ValueError("Duplicate ID")
                    seen.add(ident)
                    for channel in ("introduced", "subjects"):
                        for text in set(row[channel]):
                            if channel == "subjects" and not (SPEND.search(text) or EXPORT.search(text)
                                    or any(COUNTRY_CUES[k].search(text) for k in ("China", "Taiwan", "Ukraine"))):
                                continue
                            actions = rules.concepts(text)
                            places = [r[2] for r in geo.geography(text)]
                            for tag in strata(text, channel, actions, places):
                                rank = sha256(f"mention-review-v1\n{ident}\n{text}".encode()).digest()
                                pools[tag].append((rank, ident, text))
    if len(seen) != 74254:
        raise ValueError("Incomplete inventory")
    selected, rows, counts = set(), [], {}
    for tag, wanted in QUOTAS.items():
        count = 0
        for _, ident, text in sorted(pools[tag]):
            if ident in selected:
                continue
            selected.add(ident)
            actions = rules.concepts(text)
            countries = [p[2] for p in geo.geography(text)]
            pairs = sorted(t for t in rules.classify(text) if t.startswith("pair / "))
            if tag == "pair" and not pairs:
                raise ValueError("Missing same-field co-mention")
            rows.append(dict(id=ident, group=tag, field=text, countries=countries,
                             areas=geo.areas(text), actions=sorted(actions)))
            count += 1
            if count == wanted:
                break
        counts[tag] = [len({r[1] for r in pools[tag]}), wanted, count]
    print(json.dumps(dict(files=files, inventory=len(seen), counts=counts, sample=len(rows))))
    for row in rows:
        print(json.dumps(row, ensure_ascii=False))


if __name__ == "__main__":
    main()
