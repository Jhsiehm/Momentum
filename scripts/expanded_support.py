"""Predictor-only training support audit, run before any fits. No response values are decoded."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path("data/expanded-20261219")
PINS = {"fixed/manifest.json": "602a7c651b6a3bf28a2990f8abba2fdb25d829f1508a1006bb6ad88c6ee327cd",
        "control/days.tsv": "a30346cff579d807ff7bb58e6a11b7451a534837cca20f45ad632e020ec00800",
        "source/families.tsv": "81b1db15b4918ceea8cc2b7188d54defb208258718f63745ec54ab464791c6ce"}
STAGES = ("intro_next","committee_next","floor","first","second","resolve","intro",
          "committee","day30","short_intro","short_committee")
FIELDS = ("house_gap","senate_gap","house_edge","senate_edge","house_vacant","senate_vacant",
          "house_unattached","senate_tie","senate_full_tie","sponsor_controls_both")
STATES = ("DD","DR","RD","RR")
EXCLUDED = "senate_full_tie"  # Identical to senate_tie at every study checkpoint.
HELD_119 = ("119", "119_unscored", "119_repeat", "119_strict")
DESIGNS = (
    ("early","short_control",112,113,("114",)), ("early","broad_control",108,113,("114",)),
    ("static","short_control",115,116,("117","118",*HELD_119)),
    ("static","broad_control",108,116,("117","118",*HELD_119)),
    ("rolling","candidate",108,118,HELD_119),
)
MISSING = "NA"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    h = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def project(raw):
    # Fixed records are compact and lexically sorted, with the outcome last.
    # Remove the entire suffix before decoding. Ignore all event-date arrays.
    start, found, _ = raw.partition(b',"y":')
    require(found, "Missing record delimiter")
    return json.loads(start+b"}")


def fraction(k, n):
    return round(k/n, 10) if n else MISSING


def seat_features(counts, stamp, fields):
    """Validate every non-sponsor-specific margin against the independent daily panel."""
    day = counts[stamp]
    state = day["house_control"]+day["senate_control"]
    own = {key for key in fields if key.startswith("control:control=")}
    require(own == {f"control:control=H {state[0]} / S {state[1]}"} and
            state in STATES and fields[next(iter(own))] == 1, "Incorrect organizing party")
    parties = [k.rsplit("=",1)[1] for k,v in fields.items() if k.startswith("party:party=") and v]
    require(len(parties) == 1, "Sponsor party missing")
    party = parties[0]
    multiplier = int(party == "D") - int(party == "R")
    values = {k[7:]:v for k,v in fields.items() if k.startswith("margin:")}
    require(values.keys() <= set(FIELDS), "Unexpected additional margin")
    expected = dict(sponsor_controls_both=int(state == party*2),house_unattached=int(day["house_unattached"]))
    for chamber in ("house","senate"):
        diff = int(day[chamber+"_d"])-int(day[chamber+"_r"])
        expected[chamber+"_gap"] = abs(diff)
        expected[chamber+"_edge"] = multiplier*diff
        expected[chamber+"_vacant"] = int(day[chamber+"_vacant"])
    expected.update(senate_tie=int(day["senate_d"] == day["senate_r"]),
                    senate_full_tie=int(day["senate_d"] == day["senate_r"] == "50"))
    require(all(values.get(k,0) == expected[k] for k in FIELDS), "Incorrect daily margin "+stamp)
    return stamp, state, tuple(expected[k] for k in FIELDS)


def split(row, prior_families):
    roles, c = set(row["roles"]), row["congress"]
    cells = set()
    for phase,_,lo,hi,_ in DESIGNS:
        if phase in roles and lo <= c <= hi:
            cells.add((phase,lo))
    if "past" in roles:
        require(c == 114, "Wrong early assessment")
        cells.add("114")
    if "test" in roles:
        require(117 <= c <= 119 and ("final" in roles) == (c == 119), "Wrong assessment")
        cells.add(str(c))
        if c == 119:
            cells.add("119_repeat" if row["seen"] else "119_unscored")
            if not row["seen"] and row["family"] not in prior_families:
                cells.add("119_strict")
    require(bool(cells), "No valid design")
    return cells


class Sample:
    """Compress rows with identical date, chamber control, and ten margin values."""
    def __init__(self):
        self.frequencies = Counter()
        self.dates = {}

    def add(self, point):
        stamp, state, values = point
        require(self.dates.setdefault(stamp,state) == state, "Conflicting daily control")
        self.frequencies[state,values] += 1

    def marked(self, name, out):
        n = sum(self.frequencies.values())
        out[name+"_n"] = n
        sequence = [self.dates[k] for k in sorted(self.dates)]
        out[name+"_dates"] = len(sequence)
        out[name+"_switches"] = sum(a != b for a,b in zip(sequence,sequence[1:])) if sequence else MISSING
        for key in STATES:
            out[name+"_"+key] = sum(v for (s,_),v in self.frequencies.items() if s == key)
        for field in ("senate_tie","senate_full_tie"):
            out[name+"_"+field+"_n"] = sum(v for (_,x),v in self.frequencies.items() if x[FIELDS.index(field)])
        return n


def contrast(train, held):
    out = {}
    n = train.marked("train",out)
    m = held.marked("held",out)
    require(n, "No training support")
    out["unseen_control_n"] = sum(out["held_"+k] for k in STATES if not out["train_"+k])
    out["unseen_control_rate"] = fraction(out["unseen_control_n"],m)
    bounds = [(min(col),max(col)) for col in zip(*(values for state,values in train.frequencies))]
    clipped, shifted, unsupported = Counter(), Counter(), Counter()
    clip_rows = drift_rows = unsupported_rows = 0
    for (_, point),count in held.frequencies.items():
        active, dropped, outside = set(), set(), set()
        for key, value, (lo,hi) in zip(FIELDS,point,bounds):
            if not lo <= value <= hi:
                outside.add(key)
                if key != EXCLUDED:
                    (dropped if lo == hi else active).add(key)
        clipped.update({k:count for k in active})
        shifted.update({k:count for k in dropped})
        unsupported.update({k:count for k in outside})
        clip_rows += count*bool(active)
        drift_rows += count*bool(dropped)
        unsupported_rows += count*bool(outside)
    for key, count in (("any_clipped",clip_rows),("any_dropped_shift",drift_rows),("any_outside",unsupported_rows)):
        out[key+"_n"] = count
        out[key+"_rate"] = fraction(count,m)
    out["excluded_redundant"] = EXCLUDED
    out["varying_candidates"] = sum(lo != hi for lo,hi in bounds)
    out["varying_fields"] = sum(lo != hi and field != EXCLUDED for field,(lo,hi) in zip(FIELDS,bounds))
    for j,(field, (lo,hi)) in enumerate(zip(FIELDS,bounds)):
        sample = [x[j] for _,x in held.frequencies]
        out[field+"_train_min"],out[field+"_train_max"] = lo,hi
        out[field+"_held_min"],out[field+"_held_max"] = min(sample,default=MISSING),max(sample,default=MISSING)
        out[field+"_clipped_n"] = clipped[field]
        out[field+"_clipped_rate"] = fraction(clipped[field],m)
        out[field+"_dropped_shift_n"] = shifted[field]
        out[field+"_outside_n"] = unsupported[field]
    return out


def read_table(path):
    with path.open(encoding="utf-8",newline="") as source:
        yield from csv.DictReader(source,delimiter="\t",strict=True)


def audit(root, destination):
    for path, pin in PINS.items():
        require(digest(root/path) == pin, "Changed input "+path)
    pins = json.loads((root/"fixed/manifest.json").read_bytes())["outputs"]
    registry = {r["family"] for r in read_table(root/"source/families.tsv") if r["previously_scored"] == "1"}
    days = {r["day"]:r for r in read_table(root/"control/days.tsv")}
    require(len(days) == 10204 and len(registry) == 22611, "Missing control or prior records")
    rows, cases = [], 0
    for tag in STAGES:
        file = root/"fixed"/(tag+".jsonl")
        require(digest(file) == pins[str(ROOT/"fixed"/file.name)], "Changed predictors "+tag)
        samples = defaultdict(Sample)
        seen = set()
        with file.open("rb") as stream:
            for line in stream:
                record = project(line)
                bid = record["id"]
                require(tag == record["stage"] and bid not in seen, "Duplicate or mismatched bill")
                seen.add(bid)
                point = seat_features(days,record["checkpoint"],record["values"])
                for cell in split(record,registry):
                    samples[cell].add(point)
        cases += len(seen)
        for phase, arm, lo, hi, groups in DESIGNS:
            for cohort in groups:
                rows.append(dict(stage=tag,phase=phase,arm=arm,train_first=lo,train_last=hi,cohort=cohort,
                                 **contrast(samples[phase,lo], samples[cohort])))
    require(cases == 345462 and len(rows) == 198, "Incomplete fixed inputs")
    require(all(r["train_senate_tie_n"] == r["train_senate_full_tie_n"] and
                r["held_senate_tie_n"] == r["held_senate_full_tie_n"] for r in rows),
            "The pre-fit redundancy finding changed")
    with destination.open("x",encoding="utf-8",newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=list(rows[0]),delimiter="\t",lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(cases, len(rows), digest(destination))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=ROOT)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    audit(args.root,args.output)
