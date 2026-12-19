"""No-fit replay of weekly committee probabilities and review budgets after score lock.

Uses the public v2 calendars and dated events, never a producer module. Reconstructs
the historical risk set and label for each Sunday. Tests coefficient identities on the
archived estimates, without optimizing parameters or emitting model artifacts.
"""
from array import array
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from hashlib import sha256
from itertools import product, zip_longest
import json
from math import isclose, isfinite, sqrt
from pathlib import Path

import numpy as np

IMAGE = "sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515"
VERSION = "committee-recall-v1"
RUNS = Path("docs/operations/runs")
OLD = RUNS/"2026-12-19-expanded-agenda"
NEW = RUNS/"2026-12-19-committee-recall"
ARCHIVE = {
    "weekly-summary.json": "7322d22e5d030b31a1a42723661e0e826d4f7d6045490abb218c4077f6940061",
    "weekly-registration.json": "952e249f271b21457c97b4f49cc52194fe026dca02c852c212842ca877ae0e40",
    "weekly-forecast-lock.json": "26714a11c54c79c95e92576f0d59a8fe9180cdf5761d6ae432a4a1c42c1eea08",
    "weekly-score-hashes.json": "46a3ad940c1247f88c8b05e49e0c61cc1f720c4e337bca3d10ced2200e36e4b9",
    "weekly-stops.tsv": "dc6d8febf946841832008703c0ae28652b1e12c2d037b39db2a9cab5d88f4930",
    "weekly-train.tsv": "d68b56c7c91092dda2e5d17d945934dcc99ee6d4817d1d91a60d98da43d74656",
    "weekly-cases.tsv": "dea2091ae5c06419b98089ed0e108b74b4de540de204e6b6a09334f124a51de1",
    "weekly-model.tsv": "2c737b00d2255aaa5c1cdcfe8958fdde644008cc1506cca95fa73d58144d9821",
    "actions/events.tsv": "76a5c1a84df59fd7e0733036bae7d1b49a12c189f78b1584c8a8ecf95e520283",
    "house/notices.tsv": "eebfc16c8ea2e4cb40b788fa22fdbe17d52200b6b22e43f49f5d8c2d63d0267e",
    "senate/notices.tsv": "e123d0ad76195e3efa55478c0d5d566e30083c93ba1c4cad1aa86b71875bb0b4",
    "inputs/source-families.tsv": "81b1db15b4918ceea8cc2b7188d54defb208258718f63745ec54ab464791c6ce",
    "inputs/source-weekly.tsv": "bba4b40aa99ed466c116b54a87462088775680ac2615a616b1f7d26a3d2933fe",
}
ARMS = ("expanded108", "pooled")
GROUPS = ("117", "118", "119", "119_unscored")
CAPS = {"top5": 5, "top10": 10, "top20": 20, "top50": 50}
THRESHOLDS = {"p10": .10, "p25": .25, "p50": .50}
BINS = (0., .001, .003, .01, .03, .10, .25, .50, .75, .90, 1.)
FEATURES = ("id", "family", "previously_scored", "sunday", "weeks", "origin", "prior", "age_band", "mask")
END = date(2026, 12, 10).toordinal()
KEYS = tuple(product(("hr", "s"), ("none", "referral", "work"), range(6), range(8)))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(path):
    h = sha256()
    with path.open("rb") as src:
        for chunk in iter(lambda: src.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load(path):
    def mapping(pairs):
        require(len(pairs) == len(dict(pairs)), "Repeated JSON key")
        return dict(pairs)
    return json.loads(path.read_bytes(), object_pairs_hook=mapping)


def records(path, columns=None):
    with path.open(encoding="utf-8", newline="") as data:
        reader = csv.DictReader(data, delimiter="\t", strict=True)
        require(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames), "Invalid header")
        if columns is not None:
            require(tuple(reader.fieldnames) == tuple(columns), "Changed columns "+str(path))
        for row in reader:
            require(None not in row and None not in row.values(), "Ragged row "+str(path))
            yield row


def same(actual, result, key="summary"):
    """All required fields, integer values and nulls are exact."""
    if isinstance(result, dict):
        require(isinstance(actual, dict) and result.keys() <= actual.keys(), "Missing fields "+key)
        for k, v in result.items():
            same(actual[k], v, key+"."+k)
    elif isinstance(result, list):
        require(isinstance(actual, list) and len(result) == len(actual), "Wrong array length "+key)
        for i,v in enumerate(result):
            same(actual[i],v,key+"."+str(i))
    elif isinstance(result, float):
        require(type(actual) in (int,float) and isfinite(actual) and
                isclose(actual,result,rel_tol=1e-10,abs_tol=1e-12), f"{key} {actual} != {result}")
    else:
        require(type(actual) is type(result) and actual == result, f"{key} {actual} != {result}")


def ordinal(stamp):
    return date.fromisoformat(stamp).toordinal()


def weeks(start, last, terminal, actions, notices):
    """Rebuild weekly labels and features using ordinal days and direct calendar membership."""
    first = start+(7-start%7)%7  # Python date ordinal 1 falls on Monday.
    final = min(terminal-1, last-7)
    referral = min((d for d,k in actions if d >= start and k == "referral"), default=last+1)
    work = {d for d,k in actions if k != "referral" and start <= d <= terminal}
    earliest = min(work, default=last+1)
    hits = {day-1-(day-1)%7 for day in work}
    bits = defaultdict(int)
    for available, meeting, kind in notices:
        cut = meeting-1-(meeting-1)%7
        if start <= available < cut:
            bits[cut] |= kind
    for cut in range(first, final+1, 7):
        age = cut-start
        band = (age>=14)+(age>=42)+(age>=90)+(age>=180)+(age>=365)
        prior = "work" if cut >= earliest else "referral" if cut >= referral else "none"
        yield cut, prior, band, bits.get(cut,0), int(cut in hits)


def source():
    graph = {r["id"]:(r["family"], r["role"], int(r["previously_scored"]), int(r["previously_listed"]))
             for r in records(OLD/"inputs/source-families.tsv")}
    require(len(graph) == 144388, "Inventory")
    stops = {}
    for r in records(OLD/"weekly-stops.tsv"):
        require(r["id"] not in stops, "Repeated terminal date")
        stops[r["id"]] = ordinal(r["stop"])
    roster, reps, families = {}, {}, set()
    for r in records(OLD/"inputs/source-weekly.tsv"):
        k, c = r["id"], int(r["congress"])
        fam, role, seen, listed = graph[k]
        require(k not in roster and k.endswith("-"+str(c)) and 108 <= c <= 119, "Bad roster "+k)
        require((fam,role,seen) == (r["family"],r["role"],int(r["previously_scored"])) and
                role == ("train" if c <= 116 else "test") and seen in (0,1), "Role "+k)
        intro, end = ordinal(r["intro"]), min(date(1789+2*c,1,2).toordinal(), END)
        stop = stops.get(k,end+1)
        require(intro < stop and intro+90 <= end, "Ineligible roster row "+k)
        roster[k] = (fam,seen,c,intro,end,stop)
        if c <= 116:
            reps[fam] = min(k,reps.get(fam,k))
        else:
            require(seen or not listed,"Prior listing "+k)
            families.add(fam)
    require(len(roster) == 111953 and not families.intersection(reps), "Selection or family overlap")
    work, notices = defaultdict(set), defaultdict(set)
    for r in records(OLD/"actions/events.tsv"):
        kind = r["kind"]
        require(kind in ("referral","hearing","markup","consideration","order"), "Unknown event")
        work[r["id"]].add((ordinal(r["day"]),kind))
    for chamber in ("house","senate"):
        for r in records(OLD/chamber/"notices.tsv"):
            a, m = ordinal(r["available"]),ordinal(r["meeting"])
            require(a < m, "Invalid notice chronology")
            notices[r["id"]].add((a,m,{"hearing":1,"markup":2,"other":4}[r["kind"]]))
    return roster, set(reps.values()), work, notices


def cell(r):
    return r["origin"],r["prior"],int(r["age_band"]),int(r["mask"])


def hierarchy(counts, key):
    """Evaluate the registered shrinkage identity on fixed sufficient statistics."""
    mask = key[-1]
    require(1 <= mask <= 7, "Mask zero must reuse v2")
    selected = [(k,n,y) for k,(n,y) in counts.items() if k[3]]
    total = sum(n for _,n,_ in selected)
    p = (sum(y for _,_,y in selected)+.5)/(total+1)
    for column,weight in ((3,20),(0,20),(1,10),(2,10)):
        selected = [(k,n,y) for k,n,y in selected if k[column] == key[column]]
        if selected:
            p = (sum(y for _,_,y in selected)+weight*p)/(sum(n for _,n,_ in selected)+weight)
    return p


def models(train,events,path):
    counts = {key:(train[key],events[key]) for key in KEYS}
    supplied = {}
    for row in records(OLD/"weekly-train.tsv"):
        if row["arm"] == ARMS[0]:
            key = cell(row)
            require(key not in supplied, "Repeated training cell")
            supplied[key] = int(row["n"]),int(row["y"])
    require(supplied == {k:v for k,v in counts.items() if v[0]}, "Aggregate training totals")
    previous = {}
    for row in records(OLD/"weekly-model.tsv"):
        if row["arm"] == ARMS[0]:
            key = cell(row)
            require(key not in previous and (int(row["n"]),int(row["y"])) == counts[key], "V2 cell support")
            previous[key] = float(row["enhanced"])
    require(previous.keys() == counts.keys(), "V2 coverage")
    output, maximum = {}, 0.
    for row in records(path):
        key = cell(row)
        require(key not in output and (int(row["n"]),int(row["y"])) == counts[key], "Pooled cell support")
        frozen, p = (float(row[a]) for a in ARMS)
        require(frozen == previous[key] and 0 <= frozen <= 1 and 0 <= p <= 1, "Baseline or probability")
        expected = hierarchy(counts,key) if key[-1] else frozen
        maximum = max(maximum,abs(expected-p))
        require(abs(expected-p) <= 1e-14 and (key[-1] or p == frozen),"Pooling identity "+str(key))
        output[key] = (frozen,p)
    require(output.keys() == counts.keys(), "Pooled model coverage")
    return output,maximum


def offsets(s, size):
    values = [] if s == "NA" else [int(i) for i in s.split("|")]
    require(size > 0 and values == sorted(set(values)) and
            all(0 <= i < size for i in values), "Malformed positive offsets")
    return set(values)


def rebuilt_weeks(roster, reps, actions, notices, training):
    for k in sorted(roster):
        family, seen, c, intro, end, terminal = roster[k]
        if (training and k not in reps) or (not training and c <= 116):
            continue
        origin = "hr" if k.startswith("hr") else "s"
        for t,state,band,mask,y in weeks(intro,end,terminal,actions.get(k,()),notices.get(k,())):
            yield k, family, seen, t, (origin,state,band,mask), y


DT = np.dtype([("bill","i4"),("family","i4"),("term","i4"),("seen","i4"),("day","i4"),("y","i4"),("mask","i4"),
               ("base","f8"),("pooled","f8")])


def ledger(forecast_hash, prepared):
    data = source()
    train, events = Counter(), Counter()
    trained = set()
    for bid, _, _, _, key, y in rebuilt_weeks(*data,True):
        trained.add(bid)
        train[key] += 1
        events[key] += y
    require(len(trained) == 42920 and sum(train.values()) == 2570147 and len(data[1]) == 43095,
            "Changed representative population")
    table, max_error = models(train,events,NEW/"model.tsv")
    fields = ("origin","prior","age_band","mask","n","y",ARMS[0])
    expected = sha256(("\t".join(fields)+"\n").encode())
    for row in sorted(records(NEW/"model.tsv"),key=cell):
        expected.update(("\t".join(row[k] for k in fields)+"\n").encode())
    require(expected.hexdigest() == prepared["train.tsv"],"Prepared sufficient statistics")
    test = rebuilt_weeks(*data,False)
    old, new = records(OLD/"weekly-cases.tsv"), records(NEW/"cases.tsv", (*FEATURES,*ARMS,"positive_offsets"))
    packed, probs = array("i"), array("d")
    digest_ = sha256(("\t".join((*FEATURES,*ARMS))+"\n").encode())
    feature_fields = (*FEATURES,ARMS[0])
    label_fields = ("id","sunday","weeks","positive_offsets")
    features = sha256(("\t".join(feature_fields)+"\n").encode())
    labels = sha256(("\t".join(label_fields)+"\n").encode())
    names, fams, runs = [], {}, 0
    for original, row in zip_longest(old,new):
        require(original and row and all(row[k] == original[k] for k in (*FEATURES,"positive_offsets")),
                "Missing or changed archived case")
        k = row["id"]
        if not names or names[-1] != k:
            require(not names or names[-1] < k, "Bill ID order")
            names.append(k)
        digest_.update(("\t".join(row[a] for a in (*FEATURES,*ARMS))+"\n").encode())
        features.update(("\t".join(row[a] for a in feature_fields)+"\n").encode())
        labels.update(("\t".join(row[a] for a in label_fields)+"\n").encode())
        key, size, start = cell(row), int(row["weeks"]), ordinal(row["sunday"])
        p = tuple(float(row[arm]) for arm in ARMS)
        require(p == table[key] and p[0] == float(original[ARMS[0]]), "Probability lookup "+k)
        hits = offsets(row["positive_offsets"],size)
        family, seen = row["family"],int(row["previously_scored"])
        family_code = fams.setdefault(family,len(fams))
        c, index = int(k[-3:]), len(names)-1
        for offset in range(size):
            checkpoint = start+offset*7
            y = int(offset in hits)
            require(next(test,None) == (k,family,seen,checkpoint,key,y),"Window or label "+k+" "+str(checkpoint))
            packed.extend((index,family_code,c,seen,checkpoint,y,key[-1]))
            probs.extend(p)
        runs += 1
    require(next(test,None) is None and runs == 204898 and digest_.hexdigest() == forecast_hash, "Incomplete or changed forecast bytes")
    require(features.hexdigest() == prepared["features.tsv"] and labels.hexdigest() == prepared["labels.tsv"],
            "Prepared predictors or evaluation offsets")
    values = np.empty(len(packed)//7,dtype=DT)
    for key,column in zip(DT.names[:7],np.frombuffer(packed,dtype=np.int32).reshape(-1,7).T):
        values[key] = column
    values["base"],values["pooled"] = np.frombuffer(probs,dtype=np.float64).reshape(-1,2).T
    audit = dict(eligible_roster=len(data[0]), training_representatives=len(data[1]),
                 training_bills=len(trained),training_weeks=sum(train.values()),
                 model_cells=len(table), maximum_model_difference=max_error, forecast_runs=runs,
                 forecast_sha256=digest_.hexdigest(), evaluation_bills=len(names), evaluation_weeks=len(values),
                 evaluation_events=int(values["y"].sum()), shared_training_families=0)
    return values,names,audit


def divide(num,den):
    return float(num/den) if den else None


def calibration(y,p):
    n = len(y)
    bucket = np.searchsorted(BINS[1:-1],p,side="right")
    count = np.bincount(bucket,minlength=10)
    hits = np.bincount(bucket,weights=y,minlength=10)
    predictions = np.array([p[bucket == j].sum() for j in range(10)])
    parts = [dict(lo=lo,hi=hi,n=int(count[j]),events=int(hits[j]), mean_p=divide(predictions[j],count[j]),
                  rate=divide(hits[j],count[j])) for j,(lo,hi) in enumerate(zip(BINS,BINS[1:]))]
    correct = np.where(y,np.clip(p,1.e-12,1-1.e-12),1-np.clip(p,1.e-12,1-1.e-12))
    return dict(mean_p=float(p.mean()),brier=float(np.square(y-p).mean()),logloss=float(-np.log(correct).mean()),
                ece=float(np.abs(predictions-hits).sum()/n),bins=parts)


def interval(influence, group):
    components = np.bincount(group, weights=influence)
    g = len(components)
    if g < 2:
        return None
    return 1.96*sqrt(float(components @ components)*g/(g-1))


def paired(axes,left,right):
    """right minus left ratios. Re-center individual residuals before clustering."""
    result = dict(estimate=None,week_ci95=None,family_ci95=None)
    terms, residuals = [], []
    for num,den in (left,right):
        size = int(np.sum(den))
        if size == 0:
            return result
        theta = float(np.sum(num)/size)
        terms.append(theta)
        residuals.append((num-theta*den)/size)
    change = terms[1]-terms[0]
    result["estimate"] = change
    for key,axis in zip(("week_ci95","family_ci95"),axes):
        half = interval(residuals[1]-residuals[0],axis)
        result[key] = [change-half,change+half] if half is not None else None
    return result


def ranks(days,ids,p):
    """Sort once, with ascending canonical bill ID as the secondary key within each week."""
    order = np.lexsort((ids,-p,days))
    cut = np.flatnonzero(np.diff(days[order]))+1
    starts = np.r_[0,cut]
    ends = np.r_[cut,len(order)]
    ordinal_rank = np.empty_like(order)
    ordinal_rank[order] = np.arange(1,len(order)+1)-np.repeat(starts,ends-starts)
    return ordinal_rank,[order[start:end] for start,end in zip(starts,ends)]


def boundary(p,cap):
    k = min(cap,len(p))
    level = p[k-1]
    at_level = int((p == level).sum())
    selected = int((p[:k] == level).sum())
    return dict(n=len(p),alerts=k,boundary_p=float(level),tie_pool=at_level,tie_selected=selected,
                tied=int(at_level > selected))


def scores(y,flags,periods,ties):
    selected, hits, events = int(flags.sum()),int(y[flags].sum()),int(y.sum())
    false, miss = selected-hits,events-hits
    return dict(alerts=selected,tp=hits,fp=false,fn=miss,tn=len(y)-false-events,
                precision=divide(hits,selected),recall=divide(hits,events),accuracy=1-(false+miss)/len(y),
                alert_rate=selected/len(y),per_week=selected/periods,tied_weeks=ties)


def allocation(view, names, group, selections, cutoffs):
    p = (view["base"],view["pooled"])
    days, ids = view["day"],view["bill"]
    flags, ties = {}, {}
    references = 0
    for a,arm in enumerate(ARMS):
        order, splits = ranks(days,ids,p[a])
        flags[arm] = {**{label:order <= cap for label,cap in CAPS.items()},
                      **{label:p[a] >= threshold for label,threshold in THRESHOLDS.items()}}
        flags[arm]["rank"] = order
        ties[arm] = Counter()
        for slots in splits:
            stamp = date.fromordinal(int(days[slots[0]])).isoformat()
            key = (group,stamp,arm)
            require(key in selections,"Missing weekly rank")
            ranked = selections.pop(key)
            require(set(ranked) == set(range(1,min(50,len(slots))+1)), "Incomplete or extra review ranks")
            for j,i in enumerate(slots[:50]):
                expected = (names[ids[i]],p[a][i])
                require(ranked[j+1] == expected,"Wrong rank "+repr((key,j+1)))
            for label,cap in CAPS.items():
                b = boundary(p[a][slots],cap)
                require(cutoffs.pop((*key,cap),None) == b,"Wrong boundary "+repr((key,cap)))
                ties[arm][label] += b["tied"]
            references += len(ranked)
    return flags,ties,references


def check_group(group, view, names, selections, cutoffs, actual):
    y = view["y"]
    dates, w = np.unique(view["day"],return_inverse=True)
    family, f = np.unique(view["family"],return_inverse=True)
    axes = (w.ravel(),f.ravel())
    size = np.ones_like(y)
    result = dict(n=len(y),events=int(y.sum()),prevalence=float(y.mean()),weeks=len(dates),families=len(family),
                  arms={a:calibration(y,p) for a,p in zip(ARMS,(view["base"],view["pooled"]))},
                  brier_gain=paired(axes,(np.square(view["pooled"]-y),size),(np.square(view["base"]-y),size)),
                  rules={})
    result["subsets"] = {}
    for name in ("named","unnamed",*map(str,range(8))):
        subset = view["mask"] > 0 if name == "named" else view["mask"] == (0 if name == "unnamed" else int(name))
        m = int(subset.sum())
        hits = int(y[subset].sum())
        result["subsets"][name] = dict(n=m,events=hits,prevalence=divide(hits,m),arms={
            a:calibration(y[subset],p[subset]) for a,p in zip(ARMS,(view["base"],view["pooled"]))} if m else {})
        require(set(actual["subsets"][name]["arms"]) == (set(ARMS) if m else set()),"Missing subset arm")
    require(set(result["subsets"]) == set(actual["subsets"]), "Mismatched diagnostic layers")
    flags,ties,orders = allocation(view,names,group,selections,cutoffs)
    for rule in (*CAPS,*THRESHOLDS):
        cell_ = {arm:scores(y,flags[arm][rule],len(dates),ties[arm][rule]) for arm in ARMS}
        a,b = [flags[key][rule] for key in ARMS]
        cell_["delta"] = {
            "recall": paired(axes,(a*y,y),(b*y,y)),
            "precision": paired(axes,(a*y,a),(b*y,b)),
            "alert_rate": paired(axes,(a,size),(b,size)),
        }
        if rule in ("p10","p25"):
            cell_["vs_p50"] = {}
            for name in ARMS:
                before,after = flags[name]["p50"],flags[name][rule]
                cell_["vs_p50"][name] = {
                    "recall":paired(axes,(before*y,y),(after*y,y)),
                    "precision":paired(axes,(before*y,before),(after*y,after)),
                    "alert_rate":paired(axes,(before,size),(after,size)),
                }
        result["rules"][rule] = cell_
    require(set(actual["arms"]) == set(ARMS) and set(actual["rules"]) == set(result["rules"]), "Missing or extra rule")
    same(actual,result,group)
    return dict(n=len(y),events=result["events"],families=len(family),weeks=len(dates),ranked_rows=orders,
                cutoff_rows=8*len(dates),brier_gain=result["brier_gain"],top20=result["rules"]["top20"]),flags


def allocations():
    rank = defaultdict(dict)
    for r in records(NEW/"rankings.tsv"):
        target = rank[r["group"],r["sunday"],r["arm"]]
        k = int(r["rank"])
        require(k not in target,"Repeated allocation rank")
        target[k] = r["id"],float(r["p"])
    limits = {}
    for r in records(NEW/"cutoffs.tsv"):
        key = r["group"],r["sunday"],r["arm"],int(r["k"])
        require(key not in limits,"Repeated allocation cutoff")
        limits[key] = {k:int(r[k]) for k in ("n","alerts","tie_pool","tie_selected","tied")}
        limits[key]["boundary_p"] = float(r["boundary_p"])
    return rank,limits


def extremes(view,flags):
    """Independent error selection by squared loss, bill ID and checkpoint."""
    positive = view["y"] == 1
    old = flags[ARMS[0]]["top20"]
    new = flags[ARMS[1]]["top20"]
    for rule,kind in (("p50","miss"),("p50","false_alarm"),("top20","miss"),
                      ("top20","false_alarm"),("top20","recovered"),("top20","lost")):
        if kind == "recovered":
            mask = positive & new & ~old
        elif kind == "lost":
            mask = positive & old & ~new
        elif kind == "miss":
            mask = positive & ~flags[ARMS[1]][rule]
        else:
            mask = ~positive & flags[ARMS[1]][rule]
        candidates = np.nonzero(mask)[0]
        if not len(candidates):
            yield rule,kind,0,0,None
            continue
        selected = view["base" if kind == "recovered" else "pooled"][candidates]
        error = np.square(view["y"][candidates]-selected)
        worst = candidates[error == max(error)]
        i = worst[np.lexsort((view["day"][worst],view["bill"][worst]))[0]]
        yield rule,kind,len(candidates),len(worst),int(i)


def check_extremes(view,names,flags,group,errors,selections):
    filled = 0
    for rule,kind,pool,ties,i in extremes(view,flags):
        k = group,rule,kind
        item = errors.pop(k)
        selected = selections.pop(k)
        entry = dict(group=group,rule=rule,kind=kind,eligible=pool,ties=ties,
                     status="empty" if i is None else "selected")
        require(int(item["eligible"]) == pool and int(item["ties"]) == ties,"Wrong error pool "+repr(k))
        if i is None:
            require(item["id"] == "NA" and item["sunday"] == "NA","Replacement for absent error "+repr(k))
        else:
            r = view[i]
            require(item["id"] == names[r["bill"]] and ordinal(item["sunday"]) == r["day"]
                    and int(item["observed"]) == r["y"],"Wrong selected case "+repr(k))
            chosen = float(r["base" if kind == "recovered" else "pooled"])
            entry.update(id=names[r["bill"]],sunday=date.fromordinal(int(r["day"])).isoformat(),
                         expanded108=float(r["base"]),pooled=float(r["pooled"]),mask=int(r["mask"]),
                         observed=int(r["y"]),loss=(chosen-int(r["y"]))**2)
            for arm in ARMS:
                rank = int(flags[arm]["rank"][i])
                entry["rank_"+arm] = rank if rank <= 50 else None
            filled += 1
        same(selected,entry,"Selected error "+repr(k))
        for name,value in entry.items():
            require(item[name] == ("NA" if value is None else str(value)), "Error trace differs "+name)
        if i is not None:
            require(item["date_check"] == "pass" and ordinal(item["horizon_end"]) == int(r["day"])+7 and
                    (item["stop"] == "NA" or ordinal(item["stop"]) > int(r["day"])), "Invalid source date trace")
    return filled


def lock_entries(pins,names,label):
    by_name = {Path(k).name:v for k,v in pins.items()}
    require(len(pins) == len(by_name) and by_name.keys() == set(names),"Incomplete "+label+" file set")
    return by_name


def bindings():
    names = ("registration","fit-start","forecast-lock","score-hashes","trace-hashes")
    chain = {name:digest(NEW/(name+".json")) for name in names}
    register,start,lock,score,trace = (load(NEW/(name+".json")) for name in names)
    require(start["registration"] == lock["registration"] == chain["registration"] and
            start["pushed"] == lock["pushed"] and len(lock["pushed"]) == 40 and
            score["forecast_lock"] == chain["forecast-lock"] and trace["score_lock"] == chain["score-hashes"],
            "Broken registration or forecast chain")
    require(register["version"] == VERSION and register["image"] == IMAGE and
            register["release_eligible"] is False, "Wrong protocol or production claim")
    same(register,dict(primary=dict(group="119_unscored",rule="top20",metric="recall"),
                       arms=list(ARMS),groups=list(GROUPS),training=list(range(108,117)),
                       weeks={"117":694710,"118":749880,"119":771205,"119_unscored":416996},
                       budgets=CAPS,thresholds=THRESHOLDS,prior_weights=[20,20,10,10],bin_edges=list(BINS),
                       errors=[[x,y] for x,y in (("p50","miss"),("p50","false_alarm"),("top20","miss"),
                                                ("top20","false_alarm"),("top20","recovered"),("top20","lost"))],
                       max_new_fits=1,historical_labels_previously_exposed=True,externally_timestamped=False,
                       prospective=False,release_eligible=False),"Registration")
    times = [datetime.fromisoformat(obj["utc"]) for obj in (register,start,lock,score,trace)]
    require(all(t.utcoffset() is not None for t in times) and times == sorted(times),"Out-of-order receipts")
    require(register["inputs"] == {str(OLD/name):sig for name,sig in ARCHIVE.items()},"Archive drift")
    required = {"scripts/review_committee_recall.py", "tests/test_review_committee_recall.py",
                "scripts/committee_recall.py", "tests/test_committee_recall.py",
                "engine/committee_recall.py","Dockerfile.stage-backtest","docs/research/COMMITTEE_RECALL_20261219.md"}
    require(required == set(register["code"]),"Changed implementation inventory")
    for path,expected in {**register["code"],**register["inputs"]}.items():
        require(digest(Path(path)) == expected,"Changed input or code "+path)
    prepared = lock_entries(register["prepared"],["features.tsv","labels.tsv","train.tsv","coverage.json"],"source")
    models_ = lock_entries(lock["fitted"],["model.tsv"],"model")
    predictions = lock_entries(lock["forecasts"],["rankings.tsv","cutoffs.tsv","forecasts.tsv"],"predictions")
    forecasts = predictions.pop("forecasts.tsv")
    results = lock_entries(score["scores"],["summary.json","cases.tsv","selected.json"],"scores")
    traces = lock_entries(trace["trace"],["errors.tsv"],"traces")
    for path,expected in {**models_,**predictions,**results,**traces}.items():
        require(digest(NEW/path) == expected,"Changed output "+path)
    require(digest(NEW/"coverage.json") == prepared["coverage.json"],"Coverage file drift")
    return chain,forecasts,prepared


def unique_slots(stream):
    out = {}
    for row in stream:
        k = row["group"],row["rule"],row["kind"]
        require(k not in out, "Repeated error slot")
        out[k] = row
    require(len(out) == 24,"Missing error slots")
    return out


def review():
    chain,h,prepared = bindings()
    print("Verified registered inputs, code and locks.",flush=True)
    matrix,names,coverage = ledger(h,prepared)
    print("Verified dated opportunities, training aggregates, probabilities, and labels.",flush=True)
    supplied = load(NEW/"coverage.json")
    same(supplied,dict(runs=coverage["forecast_runs"],eligible_bills=coverage["evaluation_bills"],
                       training_weeks=coverage["training_weeks"]))
    target = load(NEW/"summary.json")
    same(target,dict(version=VERSION,primary=dict(group="119_unscored",rule="top20",metric="recall")))
    require(set(target["groups"]) == set(GROUPS),"Changed population")
    archived = load(OLD/"weekly-summary.json")
    selections,cutoffs = allocations()
    errors = unique_slots(records(NEW/"errors.tsv"))
    selected = unique_slots(load(NEW/"selected.json"))
    groups = {}
    for group in GROUPS:
        flag = matrix["term"] == int(group[:3])
        if group == "119_unscored":
            flag &= matrix["seen"] == 0
        view = matrix[flag]
        report = target["groups"][group]
        results,flags = check_group(group,view,names,selections,cutoffs,report)
        results["bills"] = len(np.unique(view["bill"]))
        population = {"117":(694710,11017,103),"118":(749880,12086,102),
                      "119":(771205,13079,100),"119_unscored":(416996,5861,100)}
        require((len(view),results["bills"],results["weeks"]) == population[group] and
                supplied["groups"][group] == len(view),"Registered census "+group)
        results["filled_error_slots"] = check_extremes(view,names,flags,group,errors,selected)
        old = archived[group]["all"]
        same(report,{k:old[k] for k in ("n","events","prevalence")})
        same(report["arms"][ARMS[0]],{k:old["arms"][ARMS[0]][k] for k in ("brier","logloss","mean_p")})
        groups[group] = results
        print("Replayed",group,results["n"],flush=True)
    require(not (selections or cutoffs or errors or selected),"Leftover allocations, boundaries or error slots")
    return dict(version=VERSION,scope="post-score retrospective arithmetic replay",
                fits=0,release_eligible=False,prospective=False,certified=False,discrepancies=0,
                image=IMAGE,chain_sha256=chain,coverage=coverage,groups=groups)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    require(not args.report.exists(),"Existing review output")
    result = review()
    with args.report.open("x",encoding="utf-8") as output:
        print(json.dumps(result,indent=2,sort_keys=True,allow_nan=False),file=output)
    print(digest(args.report))
