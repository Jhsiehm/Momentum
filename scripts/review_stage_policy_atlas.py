"""Verify the frozen policy atlas from independently expanded bill memberships. No fitting."""
import argparse
from collections import Counter
import csv
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
from statistics import NormalDist

import numpy as np


BASE = Path("docs/operations/runs/2026-12-18-stage-backtest")
PRIOR = Path("data/stage-study/projection3")
CLASS = Path("data/backtest-20261218/taxonomy/classification.tsv")
YEARS = (115, 116, 117, 118)
STOPS = ("no_movement", "before_passage", "one_chamber", "both_no_law", "law")
STAGES = ("intro_next", "committee_next", "floor", "first", "second",
          "resolve", "intro", "committee", "day30")


def check(ok, error):
    if not ok:
        raise ValueError(error)


def hashed(path):
    return sha256(path.read_bytes()).hexdigest()


def records(path):
    with path.open(newline="", encoding="utf8") as f:
        reader = csv.DictReader(f, delimiter="\t", strict=True)
        check(len(reader.fieldnames) == len(set(reader.fieldnames)), "Duplicate header")
        for row in reader:
            check(None not in row and None not in row.values(), "Malformed record")
            yield row


def original(ledger):
    """Optional non-public source check for every date and every label assignment."""
    check(hashed(CLASS) == "f734436742a5f475d470c68ebc41555221a26b5b8505d8a43316a796ec6257a2",
          "Classification changed")
    remaining = set(ledger)
    for item in records(CLASS):
        row = ledger[item["id"]]
        remaining.remove(item["id"])
        check(all(row[k] == v for k, v in item.items()), ("Label mismatch", item["id"]))
    check(not remaining, "Missing labels")
    index = PRIOR / "index.json"
    check(hashed(index) == "62e18e31972292dc53491e7993103a7c25db873eae0696e4fb610a2c65066dda",
          "Projection index changed")
    pins = json.loads(index.read_bytes())["files"]
    remaining = set(ledger)
    for year in YEARS:
        for kind in ("s", "hr"):
            p = PRIOR / f"BILLSTATUS-{year}-{kind}.jsonl"
            check(hashed(p) == pins[p.name], p.name)
            with p.open() as source:
                for line in source:
                    raw = json.loads(line)
                    bid = raw["id"]
                    remaining.remove(bid)
                    bill = ledger[bid]
                    active = raw["intro"] and "reserved number" not in raw["flags"]
                    check(bill["status"] == ("included" if active else "excluded"), bid)
                    dates = {k: raw[k] or "" for k in ("intro", "committee", "floor", "resolve", "law")}
                    dates["first"] = raw["house" if kind == "hr" else "senate"] or ""
                    dates["second"] = max(raw["house"], raw["senate"]) if raw["house"] and raw["senate"] else ""
                    check(all(bill[k] == v for k, v in dates.items()) and
                          bool(bill["law"]) == raw["enacted"], ("Endpoint", bid))
                    check(bill["policy"] == (raw["policy"] or "Unknown") and
                          set(bill["topics"].split(" | ")) == set(raw["subjects"] or ["Unknown"]) and
                          set(bill["referrals"].split(" | ")) == set(raw["referrals"] or ["Unknown"]),
                          ("Bill metadata", bid))
    check(not remaining, "Missing original projection")


def expand(ledger):
    """Generate a sparse category-by-bill incidence list from the complete register."""
    ids, categories, category_no, bill_no, facts = {}, {}, [], [], []
    for k, b in ledger.items():
        if b["status"] == "excluded":
            check(b["stop"] == "excluded", k)
            continue
        c = int(b["congress"])
        intro = date.fromisoformat(b["intro"])
        # Cap the small tail of the two-year term at the eighth calendar quarter.
        q = min(7, (intro.year - (2017 + 2*(c-115))) * 4 + (intro.month-1)//3)
        stage = [bool(b[field]) for field in ("first", "second", "law")]
        more = int(bool(b["committee"]) or bool(b["floor"]) or stage[0])
        flags = [more] + list(map(int, stage))
        stop = max(i for i, happened in enumerate([1] + flags) if happened)
        check(c in YEARS and q >= 0 and b["status"] == "included"
              and b["stop"] == STOPS[stop], ("Stop", k))
        facts.append((c, q, int(k.startswith("s")), stop, int(bool(b["resolve"])), *flags))
        ids[k] = len(ids)
        policy, mechanism = b["policy"], b["bill_type"]
        labels = {("all", "", "All bills"), ("policy", "", policy), ("bill_type", "", mechanism),
                  ("industry", "", b["industry"]), ("sector", b["industry"], b["sector"]),
                  ("policy_type", policy, mechanism)}
        labels.update(("referral", "", ref) for ref in b["referrals"].split(" | "))
        for topic in b["topics"].split(" | "):
            labels.add(("topic", "", topic))
            labels.add(("policy_topic", policy, topic))
        for label in sorted(labels):
            category_no.append(categories.setdefault(label, len(categories)))
            bill_no.append(ids[k])
    check(len(ids) == 56606, "Unexpected population")
    return ids, categories, np.array(category_no), np.array(bill_no), np.array(facts).T


def headline(label):
    dim, parent, name = label
    exclude = {"unknown", "other", "general", "mixed", "unclassified", "unspecified", "unclear"}
    terms = [s.lower().split()[0] for s in (parent, name) if s]
    return dim != "all" and exclude.isdisjoint(terms) and not name.endswith((" — mixed", " — general"))


def historical(ids, categories, groups, bills, data, ledger):
    def totals(a):
        return np.bincount(groups, weights=a[bills])
    c, q, origin, stop, resolve, *outcomes = data
    strata = (c-115)*16 + q*2 + origin
    family = np.unique([ledger[k]["family"] for k in ids], return_inverse=True)[1].ravel()
    stride = int(family.max()) + 1
    combined, codes = np.unique(stride*groups + family[bills], return_inverse=True)
    keys = combined // stride
    cluster_sizes = np.bincount(codes)
    families = np.bincount(keys)
    counts = np.bincount(groups)
    result = dict(n=counts, families=families, resolution=totals(resolve))
    for j, tag in enumerate(STOPS):
        result["stop_"+tag] = totals(stop == j)
    support = (counts >= 200) & (families >= 100)
    for year in YEARS:
        by_year = totals(c == year)
        support &= by_year >= 30
        result[f"n_{year}"] = by_year
    result["rankable"] = (support & np.array([headline(k) for k in categories])).astype(int)
    z = NormalDist().inv_cdf(.975)
    for name, y in zip(("movement", "origin", "both", "law"), outcomes):
        events = totals(y)
        rate = events / counts
        mean_by_stratum = np.bincount(strata, weights=y)/np.bincount(strata)
        expected = totals(mean_by_stratum[strata])/counts
        hits = np.bincount(codes, weights=y[bills])
        deviation = hits - cluster_sizes*rate[keys]
        variance = np.bincount(keys, weights=deviation**2)
        se = np.sqrt(variance * families / np.maximum(families-1, 1))/counts
        se[(rate == 0) | (rate == 1) | (families < 2)] = np.nan
        # Quadratic roots of the binomial score-test equation.
        center = (events + .5*z*z)/(counts+z*z)
        radius = z*np.sqrt(events*(1-rate) + .25*z*z)/(counts+z*z)
        result.update({name + "_" + field: vector for field, vector in (
            ("events", events), ("rate", rate), ("expected", expected), ("gap", rate-expected),
            ("events_115_116", totals(y*(c < 117))), ("events_117_118", totals(y*(c >= 117))),
            ("low", center-radius), ("high", center+radius), ("family_se", se))})
    return result


def window(stage, ids, ledger, groups, bills, pins):
    path = BASE / (stage + ".tsv")
    check(hashed(path) == pins[path.name], "Forecast bytes changed")
    matrix = np.zeros((len(ids), 8))
    for row in records(path):
        bid = row["id"]
        i = ids[bid]
        check(matrix[i, 0] == 0 and row["congress"] in ("117", "118")
              and (ledger[bid]["family"], ledger[bid]["congress"]) == (row["family"], row["congress"]),
              ("Repeated or mislinked score", stage, bid))
        r, p, y = float(row["baseline"]), float(row["model"]), int(row["observed"])
        err = row["threshold_error"]
        check(err == ("correct" if bool(y) == (p >= .5) else "miss" if y else "false_alarm"),
              "Threshold mismatch")
        matrix[i] = (1, y, r, p, float(row["baseline_squared"]), float(row["model_squared"]),
                     int(err == "miss"), int(err == "false_alarm"))
    active = matrix[bills, 0] == 1
    subset, index = groups[active], bills[active]
    n, k, a, b, u, v, m, f = [np.bincount(subset, weights=col[index]) for col in matrix.T]
    support = np.flatnonzero(n)
    return dict(n=n, events=k, rate=k/np.maximum(n, 1), reference_expected=a,
                model_expected=b, reference_brier=u/np.maximum(n, 1), model_brier=v/np.maximum(n, 1),
                misses=m, false_alarms=f), set(support.tolist()), int(active.sum()), int(matrix[:, 0].sum())


def compare(rows, expected, wanted, categories):
    count = 0
    for row in rows:
        label = tuple(row.pop(k) for k in ("dimension", "parent", "category"))
        i = categories[label]
        wanted.remove(i)
        check(row.keys() == expected.keys(), f"Column mismatch {label}")
        for field, vec in expected.items():
            value = float(vec[i])
            if value != value:
                check(row[field] == "", f"Not blank {label} {field}")
            else:
                # Count fields must be exact, floats tolerate ordinary summation differences.
                actual = float(row[field])
                integral = field in {"rankable", "n", "families", "resolution", "misses", "false_alarms"} or (
                    field.startswith(("n_", "stop_")) or "events" in field)
                ok = actual == value if integral else abs(actual-value) <= 1e-10*max(1, abs(value))
                check(ok, (label, field, actual, value))
            count += 1
    check(not wanted, f"Missing groups {len(wanted)}")
    return count


def review(path, sources):
    import itertools
    atlas = {}
    for b in records(path / "bills.tsv"):
        check(b["id"] not in atlas, "Duplicate bill")
        atlas[b["id"]] = b
    inventory = BASE / "inventory.tsv"
    check(hashed(inventory) == "c1a9a555ab3f8033068177267f2cdd642a05183298cc4eb688a43fd46bb221e9",
          "Inventory digest")
    all_bills = set(atlas)
    for r in records(inventory):
        k = r["id"]
        all_bills.remove(k)
        b = atlas[k]
        check(k.endswith("-" + b["congress"]) and b["congress"] == r["congress"]
              and b["family"] == r["family"] and b["chamber"] == ("House" if k.startswith("hr") else "Senate"),
              ("Inventory mismatch", k))
    check(not all_bills and len(atlas) == 56626, "Inventory changed")
    if sources:
        original(atlas)
    ids, categories, groups, bills, data = expand(atlas)
    expected = historical(ids, categories, groups, bills, data, atlas)
    historical_values = compare(records(path / "rates.tsv"), expected, set(categories.values()), categories)
    checks = BASE / "score-hashes.json"
    check(hashed(checks) == "1c6a6a477fc88af0be2b3e0724c3a7ccd8ee48a3d90310584a7ebb9c96fa9b71", "Score pins")
    pins, results = json.loads(checks.read_bytes()), {}
    for stage, lines in itertools.groupby(records(path / "windows.tsv"), lambda r: r.pop("stage")):
        check(stage in STAGES and stage not in results, "Unexpected endpoint")
        vectors, keys, memberships, cases = window(stage, ids, atlas, groups, bills, pins)
        n = len(keys)
        values = compare(lines, vectors, keys, categories)
        results[stage] = dict(cases=cases, groups=n, memberships=memberships, fields=values)
    check(set(results) == set(STAGES), "Incomplete window ledger")
    return dict(status="reconciled", inventory=len(atlas), included=len(ids), original_projection=sources,
                historical_groups=len(categories), historical_memberships=len(groups), historical_fields=historical_values,
                by_dimension=Counter(k[0] for k in categories), rankable=int(expected["rankable"].sum()),
                windows=results, totals={k:sum(v[k] for v in results.values()) for k in next(iter(results.values()))},
                hashes={file:hashed(path / (file + ".tsv")) for file in ("bills", "rates", "windows")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--sources", action="store_true", help="Also check original projections and classification")
    args = parser.parse_args()
    print(json.dumps(review(args.path, args.sources), indent=2, sort_keys=True))
