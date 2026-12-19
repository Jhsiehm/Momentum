"""Trace one-chamber cases to recorded actions, without changing research labels."""
import argparse
from collections import Counter
from contextlib import ExitStack
import csv
from functools import lru_cache
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from xml.etree.ElementTree import fromstring
from zipfile import ZipFile

BASE = Path("data/stage-study")
BULK = Path("data/stage-bulk")
PUBLIC = Path("docs/operations/runs/2026-12-18-stage-stalls.tsv")
COLUMNS = ("id", "origin", "first_passage", "pattern", "evidence_date", "evidence",
           "latest_date", "latest_action", "identical_law_bills", "related_law_bills", "actions_url")
INPUTS = {
    "bills.json": "9627b65105b6c7844439e212e70008fa87b56650a9328d61004cd78f94d0e29f",
    "memberships.json": "5b2f446821083c757002adfc215e7c798135d621937b84f7989f87fe8e2d1c4d",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def trace(row, bill):
    """Rank explicit outcomes first, then use the latest recognized receiving step."""
    origin = row["chamber"]
    uid = row["id"]
    actions = [(a.findtext("actionDate"), a.findtext("actionCode"), a.findtext("text", ""))
               for a in bill.findall("actions/item") if a.findtext("actionDate") >= row["first"]]
    require(all(date <= row["latest_date"] for date, _, _ in actions), uid)
    require(any(code == ("8000" if origin == "House" else "17000") and date == row["first"]
                for date, code, _ in actions), uid)
    require(not any(code == ("17000" if origin == "House" else "8000")
                    for _, code, _ in actions), uid)
    # In this fixed sample the three contested steps occurred in the Senate.
    for day, code, text in actions:
        if code == "18000" and "failed of passage in senate" in text.lower():
            require("43 - 53" in text and uid == "hr662-118", uid)
            return "Senate passage failed", day, "Senate vote 43–53. The order required 60 yes votes."
        if text.startswith("Cloture on the motion to proceed") and "not invoked in Senate" in text:
            require("48 - 44" in text and uid == "hr7024-118", uid)
            return "Senate cloture failed", day, "Cloture on proceeding failed 48–44. A reconsideration motion followed."
        if text.startswith("Motion to table the motion to proceed to the measure agreed to in Senate"):
            require("51 - 48" in text and uid == "hr6126-118", uid)
            return "Motion to proceed tabled", day, "Senate voted 51–48 to table the motion. Cloture became moot."
        if "H. Res. 1160" in text and "is laid on the table" in text:
            require(any("inserting the texts of all bills" in t and "H.R. 815" in t
                        for _, _, t in actions), uid)
            return "Different vehicle", day, "House rule packaged the text in H.R. 815. The original bill was tabled."
        if text.startswith("Senate incorporated this measure in H.R. 2670"):
            require(any("Indefinitely postponed by Senate" in t for _, _, t in actions), uid)
            return "Different vehicle", day, "Senate incorporated the bill in H.R. 2670 and postponed the original."
    # XML is reverse chronological. Preserve its order within the same day.
    require([d for d, _, _ in actions] == sorted((d for d, _, _ in actions), reverse=True), uid)
    for day, code, text in actions:
        if origin == "Senate":
            if code == "H15000" and text == "Held at the desk.":
                return "House desk", day, "The House held the Senate bill at the desk."
            if code == "H14000" and text == "Received in the House.":
                return "Receipt only", day, "House receipt recorded. No later House step identified."
        elif "Placed on Senate Legislative Calendar" in text:
            return "Senate calendar", day, "Senate calendar placement recorded."
        elif "Hearings held" in text and text.startswith("Committee on"):
            return "Senate hearing", day, "Senate committee or subcommittee hearing recorded."
        elif (text.startswith("Received in the Senate") and "referred to the Committee" in text
              or text.startswith("Read twice and referred to the Committee")
              or uid == "hr4693-118" and text.startswith("Referred to the Committee on Environment")):
            return "Senate referral", day, "Senate committee referral recorded."
        elif text == "Received in the Senate.":
            return "Receipt only", day, "Senate receipt recorded. No later Senate step identified."
    return "No receiving step found", row["latest_date"], "Only originating-chamber actions recognized after passage."


def latest_label(text):
    """Short descriptions for the public log. The local workbook input retains full text."""
    if "Placed on Senate Legislative Calendar" in text:
        return "Calendar placement"
    if "referred to the Committee" in text or text.startswith("Referred to the Committee"):
        return "Committee referral"
    for prefix, label in (
        ("Held at the desk", "Held at desk"),
        ("Received in the", "Receipt"),
        ("Motion to reconsider laid", "Reconsideration motion tabled"),
        ("Referred to the Subcommittee", "Subcommittee referral"),
        ("The Clerk was authorized", "Technical corrections authorized"),
        ("The title of the measure", "Title amended"),
        ("Pursuant to the provisions of H. Res. 1160", "Original bill tabled"),
        ("Star Print ordered", "Corrected print ordered"),
        ("Motion by Senator Schumer to reconsider", "Reconsideration motion filed"),
        ("Committee on", "Hearing"),
        ("Cloture motion on the motion to proceed", "Cloture motion moot"),
        ("Senate ordered measure printed", "Printing ordered"),
        ("Under the order of 10/24/23", "Passage failed"),
    ):
        if text.startswith(prefix):
            return label
    raise ValueError(f"Unreviewed final action: {text}")


def screen(bills, members, archives):
    @lru_cache(maxsize=None)
    def law_record(congress, kind, number):
        key = f"BILLSTATUS-{congress}{kind}{number}.xml"
        bill = fromstring(archives[congress, kind].read(key)).find("bill")
        return bill.findtext("laws/item/number")

    cohort = [bills[m["id"]] for m in members if m["stage"] == "first" and m["panel"] == "Completed"]
    require(len(cohort) == len({r["id"] for r in cohort}) == 1000, "Unexpected cohort")
    selected = [r for r in cohort if not r["second"]]
    require(len(selected) == 696, "Unexpected single-chamber count")
    for row in selected:
        uid = row["id"]
        c = row["congress"]
        kind = "hr" if row["chamber"] == "House" else "s"
        member = f"BILLSTATUS-{c}{uid.split('-')[0]}.xml"
        raw = archives[c, kind].read(member)
        require(sha256(raw).hexdigest() == row["sha256"], uid)
        bill = fromstring(raw).find("bill")
        require(not row["enacted"] and row["latest"] == bill.findtext("latestAction/text")
                and row["latest_date"] == bill.findtext("latestAction/actionDate"), uid)
        pattern, day, evidence = trace(row, bill)
        linked = {"Identical bill": set(), "Related bill": set()}
        for related in bill.findall("relatedBills/item"):
            target_kind = related.findtext("type", "").lower()
            latest = related.findtext("latestAction/text", "")
            if target_kind not in ("hr", "s") or not re.match(r"Became (Public|Private) Law", latest):
                continue
            other_c = int(related.findtext("congress"))
            number = related.findtext("number")
            law = law_record(other_c, target_kind, number)
            require(law and law in latest, f"Linked law mismatch: {uid}")
            target = f"{target_kind}{number}-{other_c}"
            for role in related.findall("relationshipDetails/item/type"):
                linked[role.text].add(target)
        if pattern == "Different vehicle":
            require(("hr2670-118" if kind == "s" else "hr815-118") in linked["Related bill"], uid)
        yield dict(id=uid, origin=row["chamber"], first_passage=row["first"], pattern=pattern,
                   evidence_date=day, evidence=evidence, latest_date=row["latest_date"],
                   latest_action=row["latest"], identical_law_bills=", ".join(sorted(linked["Identical bill"])),
                   related_law_bills=", ".join(sorted(linked["Related bill"])), actions_url=row["url"])


def save(destination, payload):
    if destination.exists():
        require(destination.read_bytes() == payload, f"Refusing to change {destination}")
    else:
        with destination.open("xb") as f:
            f.write(payload)
    print(sha256(payload).hexdigest(), destination)


def main(study, out, tsv):
    raw = {}
    for name, expected in INPUTS.items():
        data = (study / name).read_bytes()
        require(sha256(data).hexdigest() == expected, f"Unexpected input: {name}")
        raw[name] = json.loads(data)
    with ExitStack() as stack:
        archives = {(c, k): stack.enter_context(ZipFile(BULK / f"BILLSTATUS-{c}-{k}.zip"))
                    for c in (117, 118) for k in ("hr", "s")}
        rows = list(screen(raw["bills.json"], raw["memberships.json"], archives))
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({**row, "latest_action": latest_label(row["latest_action"])})
    save(tsv, stream.getvalue().encode())
    save(out, (json.dumps(rows, indent=2, ensure_ascii=False) + "\n").encode())
    print(Counter((r["origin"], r["pattern"]) for r in rows))
    for name in ("identical_law_bills", "related_law_bills"):
        print(name, sum(bool(r[name]) for r in rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, default=BASE / "final")
    parser.add_argument("--out", type=Path, default=BASE / "stalls.json")
    parser.add_argument("--tsv", type=Path, default=PUBLIC)
    args = parser.parse_args()
    main(args.study, args.out, args.tsv)
