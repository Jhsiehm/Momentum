"""Multi-label mentions. All regexes are literal signals, never claims of stance or legal effect."""
import argparse
import csv
import json
from pathlib import Path
import re

# Scan each document once for triggers. Context tests run on a short window at the trigger.
RULES = [
    ("Spending / Appropriations", r"appropriation(?:s)?|appropriated"),
    ("Spending / Continuing resolutions", r"continuing (?:appropriations|resolution(?:s)?)|further continuing appropriations"),
    ("Spending / Supplemental appropriations", r"supplemental (?:emergency )?appropriations"),
    ("Spending / Emergency appropriations", r"emergency (?:supplemental )?appropriations"),
    ("Spending / Rescissions", r"rescission(?:s)?|rescinding"),
    ("Diplomacy / Foreign affairs", r"foreign (?:affairs|relations|policy)|department of state|state department"),
    ("Diplomacy / Treaties", r"treaty|treaties|international agreements?"),
    ("Diplomacy / Diplomatic missions", r"embass(?:y|ies)|consulates?|diplomatic missions?"),
    ("Foreign assistance / Development aid", r"foreign (?:aid|assistance)|international development|development assistance|usaid"),
    ("Foreign assistance / Humanitarian relief", r"humanitarian (?:aid|assistance|relief|response)"),
    ("Foreign assistance / Security assistance", r"security (?:cooperation|assistance)|military (?:aid|assistance|financing)|foreign military sales|defense assistance"),
    ("Security / Defense", r"defense|armed forces|military|pentagon"),
    ("Security / Arms transfers", r"arms (?:sales?|exports?|transfers?|trade)|defense articles?|weapons transfers?"),
    ("Security / Nuclear weapons", r"nuclear (?:weapons?|arms|nonproliferation|deterrence)|nonproliferation"),
    ("Security / Foreign adversary language", r"foreign adversar(?:y|ies)|countries of concern|country of concern"),
    ("Security / Cybersecurity", r"cyber ?security|cyberattacks?|cyber threats?"),
    ("Economic restrictions / Sanctions", r"sanctions?|sanctioned|sanctioning|embargo(?:es)?"),
    ("Economic restrictions / Asset freezes", r"freez(?:e|ing) (?:of )?assets|block(?:ing|ed)? (?:of )?(?:assets|property)"),
    ("Investment / Foreign investment", r"foreign (?:direct )?investments?|cfius|outbound investments?"),
    ("Trade / Tariffs", r"tariffs?|customs dut(?:y|ies)|import dut(?:y|ies)"),
    ("Trade / Trade agreements", r"(?:free )?trade agreements?|trade promotion authority"),
    ("Technology / Semiconductors", r"semiconductors?|microchips?|integrated circuits?|advanced computing chips?"),
    ("Technology / Telecommunications", r"telecommunications?|5g|broadband|wireless networks?"),
    ("Technology / Artificial intelligence", r"artificial intelligence|machine learning|generative ai"),
    ("Technology / Data privacy", r"data (?:protection|privacy)|personal information|consumer privacy"),
    ("Resources / Critical minerals", r"critical (?:minerals?|materials?)|rare earths?|lithium|cobalt"),
    ("Energy / Fossil fuels", r"petroleum|crude oil|natural gas|coal|mineral fuels?"),
    ("Energy / Nuclear power", r"nuclear (?:power|energy|reactors?|fuel)"),
    ("Energy / Clean energy", r"renewable energy|clean energy|solar energy|wind energy|energy storage"),
    ("Health / Medicare", r"medicare"),
    ("Health / Medicaid", r"medicaid"),
    ("Health / Drug prices", r"(?:prescription )?drug (?:prices?|costs?|pricing)|insulin"),
    ("Health / Opioids", r"opioids?|fentanyl|naloxone"),
    ("Health / Mental health", r"mental health|behavioral health|suicide prevention"),
    ("Immigration / Refugees and asylum", r"refugees?|asylum"),
    ("Immigration / Visas", r"visas?|nonimmigrants?"),
    ("Immigration / Borders", r"border (?:security|patrol|wall|enforcement)"),
    ("Environment / Climate", r"climate change|greenhouse gas(?:es)?|carbon emissions?"),
    ("Environment / Public lands", r"public lands?|national (?:parks?|forests?|monuments?)"),
    ("Taxes / Tax credits", r"tax credits?|refundable credits?"),
    ("Education / Student loans", r"student (?:loans?|debt|aid)"),
    ("Education / Elementary and secondary", r"elementary and secondary education|public schools?|secondary schools?"),
    ("Agriculture / Nutrition assistance", r"supplemental nutrition assistance|food stamps?|school meals?"),
    ("Financial services / Banking", r"banks?|banking|credit unions?"),
    ("Financial services / Digital assets", r"digital assets?|cryptocurrenc(?:y|ies)|stablecoins?"),
    ("Transportation / Aviation", r"aviation|airports?|airlines?|aircraft"),
    ("Transportation / Rail", r"railroads?|railways?|passenger rail|amtrak"),
    ("Transportation / Highways", r"highways?|interstate system"),
    ("Housing / Affordable housing", r"affordable housing|rental assistance|public housing"),
    ("Veterans / Disability", r"service connected disabilit(?:y|ies)|veterans disability"),
    ("Civil rights / Voting", r"voting rights|voter registration|election security"),
    ("Commemoration / Postal naming", r"postal service building|post office building|post office located"),
]
TRIGGERS = [r"(?:re ?)?export(?:ation|ing|ed|s)?", r"import(?:ation|ing|ed|s)?"]
PATTERNS = TRIGGERS+[p for _, p in RULES]
MATCH = re.compile(r"\b(?:" + "|".join(PATTERNS) + r")\b")
IDENTIFY = re.compile("|".join(f"({s})" for s in PATTERNS))
BAN = re.compile(r"\b(?:ban(?:s|ned|ning)?|prohibit(?:s|ing|ed|ion(?:s)?)?|moratorium|embargo)(?: on| of| against| from)?(?: (?:the|any|all|certain|direct|indirect|new|further|such|crude|oil|gas|natural|energy|arms|weapons|petroleum|u\.s\.)){0,6} $")
AFTER_BAN = re.compile(r"^ (?:ban(?:s|ned)?|prohibition(?:s)?|embargo(?:es)?|(?:is |are |shall be )?prohibited)\b")
CONTROL = re.compile(r"^ (?:administration (?:act|regulations)|control(?:s|led)?|restrictions?|regulations?|licen[cs](?:e|es|ing)|authorizations?|permits?)\b")
LIMIT = re.compile(r"\b(?:restrict(?:ions? on|ing|s)?|control(?:s on|ling|s)?|limit(?:ations? on|ing|s)?|regulat(?:ing|e|ion of)|licens(?:e|ing)(?: of)?)(?: the| any| certain)? $")
HYPHENS = str.maketrans({c: " " for c in "-‐‑–—"})


def concepts(text):
    result = set()
    normalized = " ".join(text.lower().translate(HYPHENS).split())
    for m in MATCH.finditer(normalized):
        k = IDENTIFY.fullmatch(m.group()).lastindex-1
        left = normalized[max(m.start()-110, 0):m.start()]
        if k < 2:
            root = "Trade / " + ("Export" if k == 0 else "Import")
            right = normalized[m.end():m.end()+90]
            result.add(root+"s")
            if BAN.search(left) or AFTER_BAN.match(right):
                result.add(root+" bans")
            if CONTROL.match(right) or LIMIT.search(left):
                result.add(root+" controls and licensing")
        else:
            name = RULES[k-2][0]
            result.add(name)
            if name.endswith(" appropriations") or name == "Spending / Appropriations":
                if "emergency supplemental appropriations" == m.group() or "supplemental emergency appropriations" == m.group():
                    result.update(("Spending / Supplemental appropriations", "Spending / Emergency appropriations"))
                if re.search(r"\bauthoriz(?:e|ing|es|ation(?:s)? of)(?: the| annual| such| of)? $", left):
                    result.add("Spending / Authorization of appropriations")
                if re.search(r"\bmak(?:e|es|ing)(?: [a-z]+){0,6} $", left):
                    result.add("Spending / Making appropriations")
                if re.search(r"\b(?:defense|military construction)(?:,? [a-z]+){0,3} $", left):
                    result.add("Spending / Defense appropriations")
                if re.search(r"\bforeign operations(?:,? [a-z]+){0,5} $", left):
                    result.add("Spending / Foreign operations appropriations")
    if any(x.startswith("Spending / ") and "appropriations" in x for x in result):
        result.add("Spending / Appropriations")
    return result


def classify(text):
    from scripts.stage_geography import areas, geography
    terms = set()
    actions = concepts(text)
    for action in actions:
        terms.add("issue / "+action.split(" / ")[0])
        terms.add("action / "+action)
    for region, sub, place in geography(text):
        terms.update(("region / "+region, f"subregion / {region} / {sub}", f"country / {place}"))
        terms.update(f"pair / {place} / {a}" for a in actions)
    terms.update("area / "+a for a in areas(text))
    return terms


def classify_channel(values):
    # Co-mentions stay within one source field, even for two titles of the same bill.
    return sorted({term for text in values for term in classify(text)})


def build(source, out):
    import hashlib
    from scripts import stage_geography
    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()
    manifest = json.loads((source/"manifest.json").read_bytes())
    seen = set()
    out.mkdir(exist_ok=False)
    with (out/"fine.tsv").open("x") as f, (out/"metadata.jsonl").open("x") as dest:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "terms"])
        for name, checksum in sorted(manifest["hashes"].items()):
            path = source/name
            if digest(path) != checksum:
                raise ValueError("Source drift")
            with path.open() as src:
                for line in src:
                    r = json.loads(line)
                    if r["id"] in seen:
                        raise ValueError("Duplicate bill")
                    seen.add(r["id"])
                    labels = {k: classify_channel(r[k]) for k in
                              ("introduced", "later_titles", "subjects", "summaries")}
                    w.writerow([r["id"], json.dumps(labels["introduced"], ensure_ascii=False)])
                    dest.write(json.dumps(dict(id=r["id"], policy=r["policy"], **labels),
                                          ensure_ascii=False, sort_keys=True)+"\n")
            print(name, len(seen), flush=True)
    if len(seen) != 74254:
        raise ValueError("Bad bill count")
    meta = dict(bills=len(seen), hashes={p.name: digest(p) for p in out.iterdir()},
                documents=digest(source/"manifest.json"), script=digest(Path(__file__)),
                geography=digest(Path(stage_geography.__file__)))
    (out/"manifest.json").write_text(json.dumps(meta, sort_keys=True, indent=2)+"\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    build(args.source, args.out)
