"""Post-result descriptive checks only. No refitting, replacement cohort or additional screen."""
from collections import defaultdict
import csv
import io
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from scripts.stage_priority_publish import PUBLIC, put, read, verify, check_public


def rows(name):
    with (PUBLIC/name).open() as f:
        yield from csv.DictReader(f, delimiter="\t", strict=True)


def table(items):
    output = io.StringIO()
    w = csv.DictWriter(output, fieldnames=list(items[0]), delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(items)
    return output.getvalue().encode()


def diagnose():
    check_public(PUBLIC)
    inputs = read(PUBLIC/"registration.json")["inputs"]
    groups, cases = defaultdict(list), {}
    for tag in ("intro_next", "first"):
        by_id = {r["id"]: r for r in rows("evidence/"+tag+".tsv")}
        for r in rows(tag+".tsv"):
            x = by_id[r["id"]]
            field = "schedule:action_burst" if tag == "intro_next" else "notices:posted"
            active = int(float(x[field]) > 0)
            for chamber in ("both", x["chamber"]):
                groups[tag, r["cohort"], chamber, field, active].append(r)
            if tag == "intro_next" and r["cohort"] == "fresh" and active:
                cases[r["id"]] = r
    aggregate = []
    for (tag, cohort, chamber, field, active), subset in sorted(groups.items()):
        n = len(subset)
        result = dict(stage=tag, cohort=cohort, chamber=chamber, feature=field, positive=active, n=n,
                      events=sum(int(x["observed"]) for x in subset),
                      dates=len({x["checkpoint"] for x in subset}), families=len({x["family"] for x in subset}))
        for key in ("current", "hierarchy", "recommended", "without_schedule", "without_notices", "full"):
            result[key] = sum(float(x[key+"_squared"]) for x in subset)/n
        aggregate.append(result)
    evidence = []
    for kind in ("hr", "s"):
        base = f"BILLSTATUS-119-{kind}"
        archive = Path("data/stage-bulk")/(base+".zip")
        projection = Path("data/stage-study/projection3")/(base+".jsonl")
        verify({str(path): inputs[str(path)] for path in (archive, projection)})
        with projection.open() as f, ZipFile(archive) as z:
            for bill in map(json.loads, f):
                r = cases.pop(bill["id"], None)
                if not r:
                    continue
                member = "BILLSTATUS-119"+r["id"].split("-")[0]+".xml"
                xml = ET.fromstring(z.read(member)).find("bill")
                items = [a for a in xml.findall("actions/item") if a.findtext("actionDate") == r["checkpoint"]
                         and a.findtext("type") != "IntroReferral"]
                if len(items) != 1:
                    raise ValueError("Ambiguous same-day action")
                event = min((bill[k] for k in ("committee", "floor", "first") if bill[k]), default="")
                if int(bool(event and r["checkpoint"] < event <= r["horizon"])) != int(r["observed"]):
                    raise ValueError("Event discrepancy")
                evidence.append(dict(id=r["id"], family=r["family"], checkpoint=r["checkpoint"],
                                     horizon=r["horizon"], type=items[0].findtext("type"),
                                     action=items[0].findtext("text"), next_event=event or "NA",
                                     observed=r["observed"], schedule_gain=float(r["without_schedule_squared"])
                                     - float(r["recommended_squared"]), source=member))
    if cases or len(evidence) != 13:
        raise ValueError("Incomplete screen")
    put(PUBLIC/"cluster-cases.tsv", table(sorted(evidence, key=lambda v: v["id"])))
    put(PUBLIC/"cluster-summary.tsv", table(aggregate))


if __name__ == "__main__":
    diagnose()
