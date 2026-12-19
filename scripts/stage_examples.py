"""Replay the 30 deliberately selected December 18, 2026 legislative examples.

Read only. This is a casebook, not a classifier or a passage-label generator.
The selection and readouts are editorial. Dates, evidence and categories come
from the retained source records. See the accompanying receipt for provenance.
"""
import hashlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data/stage-examples"
BULK = ROOT / "data/stage-bulk"
OUTPUT = ROOT / "docs/operations/runs/2026-12-18-stage-examples.json"
API = ("latest", "updated", "exchanges", "deferred", "hr11236", "hr1329",
       "hr2312", "hr2317", "s4668")
ARCHIVE_HASH = {
    "hr": "0a50474bc48847dde98470016542a5e8d609aba7a0da7e310ad28c45872bdd92",
    "s": "85e85e659bc55a8d5ab286400c1056b3bff907727971a340d6c437fadc60c352",
}

# Each key names a particular snapshot example, not a representative sample.
# For each bill select one actual CRS subject and describe the procedural evidence.
CASES = {
    "Introduced": {
        "hr221": ("Executive agency funding and structure", "Judiciary referral only."),
        "hr237": ("Food supply, safety, and labeling", "Energy and Commerce referral only."),
        "hr233": ("Research ethics", "Education and Workforce referral only."),
        "hr214": ("District of Columbia", "Two referrals. No committee work recorded."),
        "hr10179": ("Federally chartered organizations", "Judiciary referral only."),
    },
    "Committee consideration": {
        "hr177": ("Parks, recreation areas, trails", "A subcommittee held a hearing."),
        "hr184": ("Forests, forestry, trees", "The committee ordered a substitute reported, 21–17."),
        "hr210": ("Dental care", "Veterans’ Affairs held hearings in March and May."),
        "s1555": ("Manufacturing", "Further hearings followed a committee report."),
        "s2252": ("Food assistance and relief", "The Senate put the reported bill on its calendar."),
    },
    "Floor consideration": {
        "hr11236": ("Securities", "The House vote was 242–177, short of the two-thirds required."),
        "hr1329": ("Smithsonian Institution", "The House rejected passage, 204–216."),
        "hr2312": ("Wages and earnings", "The House postponed further proceedings after a recommittal vote."),
        "hr2270": ("Child care and development", "The House postponed further proceedings after a recommittal vote."),
        "hr8872": ("Poverty and welfare assistance", "The House debated the bill and postponed further proceedings."),
    },
    "Passed one chamber": {
        "hr7008": ("Securities", "The House passed it. Senate cloture on proceeding failed, 53–47."),
        "s855": ("Intellectual property", "The Senate passed an amended bill. The House held it at the desk."),
        "hr1665": ("Telephone and wireless communication", "The House passed it. A Senate committee held hearings."),
        "hr7257": ("Electric power generation and transmission", "The House passed it. The Senate placed it on its calendar."),
        "s4600": ("Military operations and strategy", "The Senate passed an amended bill. The House held it at the desk."),
    },
    "Passed second chamber": {
        "hr197": ("Land transfers", "The Senate agreed without amendment by unanimous consent."),
        "hr1681": ("Infrastructure development", "The Senate agreed without amendment by unanimous consent."),
        "hr2493": ("Rural conditions and development", "The Senate agreed without amendment by voice vote."),
        "s3798": ("Crimes against property", "The House passed the Senate bill by voice vote without a recorded change."),
        "hr9342": ("Government Publishing Office (GPO)", "The Senate agreed without amendment by unanimous consent."),
    },
    "Resolving differences": {
        "hr2290": ("Monuments and memorials", "The House changed Senate amendments. Senate concurrence motions followed."),
        "hr2317": ("Land transfers", "The Senate received the House’s change to the Senate amendment."),
        "s1353": ("Monuments and memorials", "Senators moved to concur with the House change and proposed another amendment."),
        "s4668": ("School athletics", "The Senate took up the House changes. Concurrence motions remain in the record."),
        "hr3944": ("Appropriations", "The House requested a conference in 2025. The record shows no later agreement."),
    },
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def api_rows():
    by_id = {}
    for name in API:
        obj = json.loads((INPUT / (name + ".json")).read_bytes())
        rows = obj["bills"] if "bills" in obj else [obj["bill"]]
        for row in rows:
            uid = row["type"].lower() + row["number"]
            by_id.setdefault(uid, []).append((name, row))
    return by_id


def extract(uid, stage, topic, readout, raw, matches):
    kind = "hr" if uid.startswith("hr") else "s"
    number = uid[len(kind):]
    chamber = "house" if kind == "hr" else "senate"
    bill = ET.fromstring(raw).find("bill")
    url = f"https://www.congress.gov/bill/119th-congress/{chamber}-bill/{number}"
    require((bill.findtext("congress"), bill.findtext("type"), bill.findtext("number"))
            == ("119", kind.upper(), number), uid)
    require(bill.findtext("legislationUrl") == (None if uid == "hr237" else url), uid)
    actions = bill.findall("actions/item")  # Newest first in the retained records.
    latest = bill.findtext("latestAction/actionDate")
    latest_text = bill.findtext("latestAction/text")
    require(max(a.findtext("actionDate") for a in actions) == latest <= "2026-12-18", uid)
    require(not bill.findall("laws/item") and
            not any(a.findtext("type") in {"President", "Veto", "BecameLaw"} for a in actions), uid)

    def loc(code):
        return [a for a in actions if a.findtext("sourceSystem/code") == "9"
                and a.findtext("actionCode") == code]

    house, senate = loc("8000"), loc("17000")
    first, second = (house, senate) if kind == "hr" else (senate, house)
    require(len(house) <= 1 and len(senate) <= 1, uid)
    require(not house or house[0].findtext("text").startswith("Passed/agreed to in House"), uid)
    require(not senate or senate[0].findtext("text").startswith("Passed/agreed to in Senate"), uid)
    if stage == "Introduced":
        require(all(a.findtext("type") == "IntroReferral" for a in actions), uid)
        selected = loc("1000")[0]
    elif stage == "Committee consideration":
        require(not any(a.findtext("type") == "Floor" for a in actions), uid)
        selected = next(a for a in actions if a.findtext("type") == "Committee" and
                        any(term in a.findtext("text").lower() for term in
                            ("hearings held", "ordered to be reported", "reported by")))
    elif stage == "Floor consideration":
        require(not first and not second and
                any(a.findtext("actionCode") == "H30000" for a in actions), uid)
        selected = (loc("9000") or [a for a in actions
                    if a.findtext("text").startswith("POSTPONED PROCEEDINGS")])[0]
    elif stage == "Passed one chamber":
        require(first and not second, uid)
        selected = first[0]
    else:
        require(first and second and first[0].findtext("actionDate") < second[0].findtext("actionDate"), uid)
        if stage == "Passed second chamber":
            selected = second[0]
            require(not loc("19500") and not loc("20500") and
                    ("without amendment" in selected.findtext("text") or
                     "pass the bill Agreed to by voice vote" in selected.findtext("text")), uid)
        else:
            require(stage == "Resolving differences", uid)
            if kind == "hr":
                selected = next(a for a in loc("19500") if
                                "with amendment" in a.findtext("text") or
                                "request a conference Agreed" in a.findtext("text"))
            else:
                selected = next(a for a in actions if a.findtext("text").startswith(
                    f"Motion by Senator Thune to concur in the House amendment to S. {number} made"))
            require(selected.findtext("actionDate") > second[0].findtext("actionDate"), uid)

    for name, api in matches:
        require((api["congress"], api["title"], api["introducedDate"],
                 api["latestAction"]["actionDate"], api["latestAction"]["text"]) ==
                (119, bill.findtext("title"), bill.findtext("introducedDate"), latest, latest_text),
                f"{uid} disagrees with {name}")
    if not matches:
        require(uid in {"s1353", "hr3944"} and raw == (INPUT / f"{uid}.xml").read_bytes(), uid)

    committees = []
    for item in bill.findall("committees/item"):
        label = item.findtext("chamber") + " " + item.findtext("name")
        activities = list(dict.fromkeys(a.text for a in item.findall("activities/item/name")))
        committees.append({"name": label, "code": item.findtext("systemCode"), "roles": activities})
    subjects = [x.text for x in bill.findall("subjects/legislativeSubjects/item/name")]
    require(topic in subjects and committees and bill.findtext("policyArea/name"), uid)
    return dict(
        stage=stage, bill=("H.R. " if kind == "hr" else "S. ") + number, bill_id=uid + "-119",
        title=bill.findtext("title"), introduced=bill.findtext("introducedDate"),
        stage_date=selected.findtext("actionDate"), evidence=selected.findtext("text"),
        evidence_code=selected.findtext("actionCode"), evidence_source=selected.findtext("sourceSystem/name"),
        latest_date=latest, latest_action=latest_text,
        house_passed=house[0].findtext("actionDate") if house else None,
        senate_passed=senate[0].findtext("actionDate") if senate else None,
        committees=" • ".join(c["name"] for c in committees), committee_roles=committees,
        policy=bill.findtext("policyArea/name"), topic=topic, subjects=subjects, readout=readout,
        congress_url=url, actions_url=url + "/all-actions",
        xml_url=f"https://www.govinfo.gov/bulkdata/BILLSTATUS/119/{kind}/BILLSTATUS-119{uid}.xml",
        xml_sha256=hashlib.sha256(raw).hexdigest(), api_match=bool(matches),
        api_records=[name + ".json" for name, _ in matches],
    )


def replay():
    api = api_rows()
    raw = {}
    require(len(CASES) == 6 and all(len(group) == 5 for group in CASES.values()), "stage counts")
    ids = [uid for group in CASES.values() for uid in group]
    require(len(set(ids)) == 30, "duplicate example")
    for kind, digest in ARCHIVE_HASH.items():
        path = BULK / f"BILLSTATUS-119-{kind}.zip"
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, str(path))
        with zipfile.ZipFile(path) as archive:
            for uid in ids:
                if uid.startswith(kind):
                    raw[uid] = archive.read(f"BILLSTATUS-119{uid}.xml")
    rows = [extract(uid, stage, topic, readout, raw[uid], api.get(uid, []))
            for stage, group in CASES.items() for uid, (topic, readout) in group.items()]
    require(sum(row["api_match"] for row in rows) == 28, "API coverage")
    return (json.dumps(rows, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    payload = replay()
    if sys.argv[1:] == ["--check"]:
        require(payload == OUTPUT.read_bytes(), "Casebook differs from retained sources")
        print(f"30 distinct cases verified. SHA-256 {hashlib.sha256(payload).hexdigest()}")
    elif not sys.argv[1:]:
        sys.stdout.buffer.write(payload)
    else:
        raise SystemExit("Usage: python3 -m scripts.stage_examples [--check]")
