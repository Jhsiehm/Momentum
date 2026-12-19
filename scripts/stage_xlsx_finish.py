"""Add native source relationships and filters, format and verify the study exports."""
import argparse
import json
from math import isclose
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as xml

DISPLAY = Path("data/stage-study/display")
OUT = Path("data/outputs/momentum-20261218")
MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
OFFICE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL = "http://schemas.openxmlformats.org/package/2006/relationships"


def serialize(root):
    return xml.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def enrich(src, dst, specs):
    with ZipFile(src) as zin, ZipFile(dst, "w", ZIP_DEFLATED) as zout:
        for file in zin.namelist():
            raw = zin.read(file)
            if file.startswith("xl/worksheets/sheet") and file.endswith(".xml"):
                n = int(file.split("sheet")[-1].split(".")[0])
                spec = specs[n-1]
                root = xml.fromstring(raw)
                data = root.find(MAIN+"sheetData")
                if spec["filter"]:
                    data.addnext(xml.Element(MAIN+"autoFilter", ref=f"B7:{spec['last']}{spec['end']}"))
                if spec["links"]:
                    target = f"xl/worksheets/_rels/sheet{n}.xml.rels"
                    if target in zin.namelist():
                        raise ValueError("Unexpected existing relationships")
                    links = xml.Element(MAIN+"hyperlinks", nsmap={"r": OFFICE})
                    rels = xml.Element("{"+REL+"}Relationships", nsmap={None: REL})
                    for i, (ref, url) in enumerate(spec["links"], 1):
                        if not url.startswith("https://"):
                            raise ValueError("Unexpected link")
                        link = xml.SubElement(links, MAIN+"hyperlink", ref=ref)
                        link.set("{"+OFFICE+"}id", f"rId{i}")
                        xml.SubElement(rels, "{"+REL+"}Relationship", Id=f"rId{i}",
                                       Type=OFFICE+"/hyperlink", Target=url, TargetMode="External")
                    root.find(MAIN+"autoFilter").addnext(links)
                    zout.writestr(target, serialize(rels))
                raw = serialize(root)
            zout.writestr(file, raw)


def check_equal(actual, expected, label):
    if isinstance(expected, (int, float)):
        if actual is None or not isclose(float(actual), expected, abs_tol=1e-10):
            raise ValueError((label, actual, expected))
    elif (actual or None) != (expected or None):
        raise ValueError((label, actual, expected))


def verify(path, specs):
    with ZipFile(path) as z:
        if z.testzip():
            raise ValueError("CRC error")
        strings = ["".join(s.itertext()) for s in xml.fromstring(z.read("xl/sharedStrings.xml"))] \
            if "xl/sharedStrings.xml" in z.namelist() else []
        for num, spec in enumerate(specs, 1):
            root = xml.fromstring(z.read(f"xl/worksheets/sheet{num}.xml"))
            sheet = spec["name"]
            if spec["freeze"]:
                p = root.find(".//"+MAIN+"pane")
                if p is None or p.get("xSplit") != str(spec["freeze"]+1) or p.get("ySplit") != "7":
                    raise ValueError(f"{sheet} panes")
            if spec["filter"] and root.find(MAIN+"autoFilter").get("ref") != f"B7:{spec['last']}{spec['end']}":
                raise ValueError(f"{sheet} filters")
            if spec["links"]:
                refs = xml.fromstring(z.read(f"xl/worksheets/_rels/sheet{num}.xml.rels"))
                targets = {x.get("Id"): x.get("Target") for x in refs}
                if [[x.get("ref"), targets[x.get("{"+OFFICE+"}id")]]
                    for x in root.find(MAIN+"hyperlinks")] != spec["links"]:
                    raise ValueError(f"{sheet} citation failure")
            cells = {}
            for el in root.iter(MAIN+"c"):
                if el.get("t") == "e":
                    raise ValueError((sheet, el.get("r"), el.findtext(MAIN+"v")))
                v = el.findtext(MAIN+"v")
                if el.get("t") == "s":
                    v = strings[int(v)]
                if el.find(MAIN+"f") is not None and v is None:
                    raise ValueError((sheet, el.get("r"), "Missing formula result"))
                cells[el.get("r")] = v
            for i, row in spec["checks"]:
                for j, v in enumerate(row):
                    k = chr(66+j)
                    if k not in spec["calculated"] and v is not None:
                        got = cells.get(k+str(i))
                        if isinstance(v, str) and v.isdigit() and got is not None:
                            v = int(v)
                        check_equal(got, v, (sheet, i, k))
            if sheet == "Advancement":
                for k, expected in {"F8":1436/53182, "F13":110/122, "F19":221/1588, "F25":22/1834}.items():
                    check_equal(cells[k], expected, k)
            if sheet == "Historical peers":
                check_equal(cells["G36"], "n.a.", "no peers")
            if sheet == "Last stage":
                for i in range(8, 16):
                    check_equal(cells[f"J{i}"], int(cells[f"C{i}"]), i)
            if sheet == "Stage log":
                if Counter((cells[f"B{i}"], cells[f"C{i}"]) for i in range(8, 16008)).most_common()[-1][1] != 1000:
                    raise ValueError("Missing membership")
                if sum(int(cells[f"D{i}"]) for i in range(8, 16008)) != 16*500500:
                    raise ValueError("Rank sum")
            if sheet == "Bill index" and len(set(cells[f"B{i}"] for i in range(8, 7286))) != 7278:
                raise ValueError("Missing bill")
            if sheet in {"Prior history","Member profiles","Member by Congress"}:
                num, den, target = {"Prior history":"EFG","Member profiles":"PQR","Member by Congress":"MNO"}[sheet]
                for i in range(8, spec["end"]+1):
                    a, b = int(cells[num+str(i)]), int(cells[den+str(i)])
                    check_equal(cells[target+str(i)], a/b if b else "n.a.", (sheet,i))
            if sheet == "Bill sponsors":
                if len(set(cells[f"B{i}"] for i in range(8,spec["end"]+1))) != 7284:
                    raise ValueError("Missing sponsor")
                if sum(int(cells[f"G{i}"]) for i in range(8,spec["end"]+1)) != 88841:
                    raise ValueError("Cosponsor count mismatch")
            print(sheet, spec["end"]-7, "records,", len(spec["links"]), "links checked", flush=True)


if __name__ == "__main__":
    from collections import Counter
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("which", choices=["ledger", "analysis","members"])
    p.add_argument("tools", type=Path, help="Spreadsheets skill container_tools directory")
    args = p.parse_args()
    specs = json.loads((DISPLAY / (args.which+".json")).read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    dest = OUT / {"ledger":"Bill-ledger.xlsx","analysis":"Advancement.xlsx","members":"Members-and-votes.xlsx"}[args.which]
    enrich(DISPLAY / (args.which+".xlsx"), dest, specs)
    roles, rules = [], []
    for s in specs:
        name = s["name"]
        roles.extend(["--print-"+s["role"], name])
        rules += ["--title", name+"!B2:"+s["last"]+"2", "--gutter", name+"!A",
                  "--neutral-header", name+"!B7:"+s["last"]+"7"]
    def run(script, *opts):
        subprocess.run([sys.executable, str(args.tools / (script+".py")), str(dest), *opts], check=True)
    run("set_default_font", "--middle", *roles)
    if any(s["freeze"] and s["role"] == "output" for s in specs):
        # Stabilize the order of repeated titles after creating sheet-local print areas.
        run("set_default_font", "--middle", *roles)
    verify(dest, specs)
    run("check_style", "--middle", *roles, *rules)
    run("check_formulas")
    run("check_worksheet_order")
