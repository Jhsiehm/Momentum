"""Offline development diagnostic, intentionally outside the certified forecasting ledger.

No application or evidence-store imports. Fit receives no evaluation labels or raw archives.
"""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
import json
import math
from pathlib import Path
import re

import numpy as np

VERSION = "stage-proxy-v1"
TRAIN = (115, 116)
TEST = (117, 118)
PENALTY = 0.005
SEED = 20261218
DRAWS = 10_000
STAGES = {
    "intro_next": ("Introduction", "Committee work or further"),
    "committee_next": ("Committee work", "Floor or first passage"),
    "floor": ("Floor consideration", "Origin passage"),
    "first": ("Passed one chamber", "Second passage"),
    "second": ("Passed both chambers", "Enactment"),
    "resolve": ("Resolving differences", "Enactment"),
    "intro": ("Introduction", "Origin passage"),
    "committee": ("Committee work", "Origin passage"),
    "day30": ("Day 30", "Origin passage"),
}
GROUPS = {
    "timing": "Calendar and pace",
    "party": "Sponsor party",
    "control": "Party control and alignment",
    "chair": "Committee chair",
    "referrals": "Initial committees",
    "sponsorship": "Prior sponsor record",
    "voting": "Prior party agreement",
    "coalition": "Cosponsor support",
    "activity": "Procedural activity",
}


def require(value, message):
    if not value:
        raise ValueError(message)


def hashfile(path):
    h = sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, separators=(",", ":"))


def write(path, data):
    with path.open("x", encoding="utf-8") as dest:
        dest.write(encode(data) + "\n")


def lines(path):
    with path.open(encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def freeze(root):
    write(root / "hashes.json", {str(p.relative_to(root)):hashfile(p)
                                for p in sorted(root.rglob("*")) if p.is_file()})


def validate(root):
    for name, sig in json.loads((root / "hashes.json").read_bytes()).items():
        require(hashfile(root / name) == sig, "Changed input " + name)


def components(records):
    """Transitive closure including identifiers of linked non-inventory bills."""
    parents, inventory = {}, {}
    def find(k):
        parents.setdefault(k,k)
        while parents[k] != k:
            parents[k] = parents[parents[k]]
            k = parents[k]
        return k
    for row in records:
        bid = row["id"]
        require(bid not in inventory and re.fullmatch(r"(hr|s)[1-9]\d*-11[5-8]",bid), "Duplicate or malformed ID")
        inventory[bid] = int(bid.split("-")[1])
        keys = ["key:"+str(v) for v in [row["family"],row.get("short_family")] if v]
        for k in keys + row["related"]:
            a,b = sorted([find(bid),find(k)])
            parents[b] = a
    return {k:find(k) for k in inventory}


def representative(bid):
    return sha256((VERSION+"\n"+bid).encode()).hexdigest()


def partition(source, prior, out):
    out.mkdir(exist_ok=False)
    sources = [source / role for role in ("train","test")]
    family = components(r for d in sources for r in lines(d / "families.jsonl"))
    require(Counter(int(k.split("-")[1]) for k in family) ==
            {115:11199,116:14148,117:15066,118:16213}, "Unexpected inventory")
    future = {v for k,v in family.items() if int(k.split("-")[1]) in TEST}
    seen = {family[k] for k in prior.read_text().splitlines() if k in family}
    with (out / "families.tsv").open("x") as f:
        f.write("id\tcongress\tfamily\n")
        for bid in sorted(family):
            f.write(f"{bid}\t{bid.split('-')[1]}\t{family[bid]}\n")
    best = {}
    for r in lines(sources[0] / "rows.jsonl"):
        key = r["stage"], family[r["id"]]
        best[key] = min(best.get(key,r["id"]),r["id"],key=representative)
    counts = defaultdict(Counter)
    with (out / "train.jsonl").open("x") as train, (out / "test.jsonl").open("x") as test, \
            (out / "truth.jsonl").open("x") as truth, (out / "selection.tsv").open("x") as log:
        log.write("id\tstage\trole\tfamily\tcongress\n")
        used = set()
        for d, periods in zip(sources,(TRAIN,TEST)):
            for r in lines(d / "rows.jsonl"):
                bid, key, c = r["id"], r["stage"], r["congress"]
                fam = family[bid]
                require((bid,key) not in used and c in periods and c == int(bid.split("-")[1])
                        and key in STAGES and type(r["y"]) is int and r["y"] in (0,1), "Invalid case")
                used.add((bid,key))
                item = {k:r[k] for k in ("stage","congress","id","checkpoint","horizon","policy","x")}
                item["family"] = fam
                if c in TRAIN and fam in future:
                    role = "future_family"
                elif fam in seen:
                    role = "prior_exposure"
                elif c in TRAIN and bid != best[key,fam]:
                    role = "duplicate_train"
                elif c in TRAIN:
                    role = "train"
                    train.write(encode(dict(item,y=r["y"]))+"\n")
                else:
                    role = "test"
                    test.write(encode(item)+"\n")
                    truth.write(encode(dict(id=bid,stage=key,y=r["y"]))+"\n")
                counts[key][f"{c}_{role}"] += 1
                log.write(f"{bid}\t{key}\t{role}\t{fam}\t{c}\n")
    write(out / "counts.json",dict(counts))
    freeze(out)


def features(row):
    """Whitelist only. No history of current-bill passage after the simulated cutoff."""
    x = row["x"]
    raw = {}
    def add(group, **values):
        for name,value in values.items():
            raw[group+":"+name] = float(value)
    def one(group, name, val):
        raw[group+":"+name+"="+str(val)] = 1.
    add("core", senate=x["chamber"]=="Senate", long=x["days_left"]>365,
        reported=row["stage"]=="day30" and x["reported"]==1)
    one("timing", "month", x["month"])
    add("timing", days=x["days_left"]/730, age=math.log1p(x["age_days"]),
        interval=math.log1p(x["previous_interval"] or 0), no_interval=x["previous_interval"] is None)
    one("party","party",x["party"])
    for name in ("alignment","other_alignment","control"):
        one("control",name,x[name])
    one("chair","chair",x["chair"])
    for panel in x["referrals"]:
        one("referrals","referral",panel)
    add("referrals",count=len(x["referrals"]),unassigned=not x["referrals"])
    n,k = x["prior_bills"],x["prior_passed"]
    require(0<=k<=n, "Bad sponsor record")
    add("sponsorship", count=math.log1p(n), rate=(k+1)/(n+10), none=n==0)
    n,k = x["prior_compared"],x["prior_aligned"]
    require(0<=k<=n, "Bad voting record")
    add("voting", count=math.log1p(n), agreement=(k+9)/(n+10), sparse=n<10)
    add("coalition", cosponsors=math.log1p(x["cosponsors"]), opposite=math.log1p(x["opposition"] or 0),
        both=x["bipartisan"] or 0, missing=x["bipartisan"] is None)
    add("activity", actions=math.log1p(x["actions"]), days=math.log1p(x["action_days"]),
        recent=math.log1p(x["actions_30"]), recency=math.log1p(x["recency"] or 0),
        missing=x["recency"] is None, committee=x["committee"],calendar=x["calendar"],
        floor=x["floor"],reported=0 if row["stage"]=="day30" else x["reported"])
    one("policy","area",row["policy"] or "Unknown")
    return raw


def design(train,test):
    raw = [features(r) for r in train]
    names = sorted(set().union(*raw))
    def matrix(rows):
        return np.asarray([[r.get(k,0.) for k in names] for r in rows],dtype=float)
    a = matrix(raw)
    mean, scale = a.mean(axis=0), np.maximum(a.std(axis=0),0.1)
    return names,mean,scale,(a-mean)/scale,(matrix(map(features,test))-mean)/scale


def reference(train,test):
    def cell(r):
        return (r["x"]["chamber"], r["stage"]=="day30" and bool(r["x"]["reported"]))
    def sub(r):
        return cell(r)+(r["x"]["days_left"]>365,)
    counts, hits = Counter(),Counter()
    for r in train:
        for k in [cell(r),sub(r)]:
            counts[k] += 1
            hits[k] += r["y"]
    rate = (1+sum(r["y"] for r in train))/(len(train)+2)
    def smooth(k,parent):
        return (hits[k]+5*parent)/(counts[k]+5)
    return rate,[smooth(sub(r),smooth(cell(r),rate)) for r in test]


def sigmoid(z):
    return np.exp(-np.logaddexp(0.,-z))


def solve(matrix,y):
    """Damped Newton with a prespecified average-loss penalty on the slopes."""
    n,d = matrix.shape
    x = np.column_stack((np.ones(n),matrix))
    penalty = np.full(d+1,PENALTY)
    penalty[0] = 0
    w = np.zeros(d+1)
    def loss(v):
        z = x@v
        return float(np.mean(np.logaddexp(0.,z)-y*z)+.5*np.dot(penalty*v,v))
    for i in range(80):
        p = sigmoid(x@w)
        grad = x.T@(p-y)/n+penalty*w
        norm = float(np.max(np.abs(grad)))
        if norm <= 1e-7:
            return dict(coef=w.tolist(),gradient=norm,iterations=i,objective=loss(w))
        hessian = x.T@((p*(1-p))[:,None]*x)/n+np.diag(penalty)
        step = np.linalg.solve(hessian,grad)
        before = loss(w)
        for j in range(30):
            alpha = .5**j
            proposed = w-alpha*step
            if loss(proposed) <= before-1e-4*alpha*np.dot(grad,step):
                w = proposed
                break
        else:
            raise ArithmeticError("Line search did not converge")
    raise ArithmeticError("Iteration cap reached")


def arms(groups):
    for key in ["core","model","policy"]+["without_"+g for g in GROUPS]:
        allowed = {"core",*GROUPS}
        if key == "core":
            allowed = {"core"}
        elif key == "policy":
            allowed.add("policy")
        elif key.startswith("without_"):
            allowed.remove(key[8:])
        yield key,[j for j,g in enumerate(groups) if g in allowed]


def validate_rows(items, training):
    ids, families = set(),set()
    for r in items:
        require(set(r)=={"stage","congress","id","checkpoint","horizon","x","family","policy"} |
                ({"y"} if training else set()), "Unexpected row fields or leaked outcome")
        require(r["stage"] in STAGES and r["congress"] in (TRAIN if training else TEST)
                and r["id"].endswith("-"+str(r["congress"])), "Invalid role")
        require(r["id"] not in ids and r["family"] and (not training or r["family"] not in families),
                "Duplicate or missing key")
        require((date.fromisoformat(r["horizon"])-date.fromisoformat(r["checkpoint"])).days == 90
                and r["x"]["days_left"] > 90, "Invalid horizon")
        ids.add(r["id"])
        families.add(r["family"])
    return ids,families


def fit(train_file,test_file,out):
    out.mkdir(exist_ok=False)
    train,test = defaultdict(list),defaultdict(list)
    for src,dest in [(train_file,train),(test_file,test)]:
        for row in lines(src):
            dest[row["stage"]].append(row)
    require(set(train)==set(test)==set(STAGES),"Stage coverage failure")
    require(not {r["family"] for rows in train.values() for r in rows}.intersection(
        r["family"] for rows in test.values() for r in rows), "Training family seen in evaluation")
    for s in STAGES:
        a,b = train[s],test[s]
        ta,fa = validate_rows(a,True)
        tb,fb = validate_rows(b,False)
        require(ta.isdisjoint(tb) and fa.isdisjoint(fb) and {r["y"] for r in a} == {0,1}
                and {r["congress"] for r in b} == set(TEST), "Unusable stage or family overlap")
    for s in STAGES:
        a,b = train[s],test[s]
        folder = out / s
        folder.mkdir()
        names,mean,scale,xa,xb = design(a,b)
        groups = [name.split(":")[0] for name in names]
        y = np.asarray([r["y"] for r in a],dtype=float)
        np.savez_compressed(folder/"design.npz",train=xa,test=xb)
        rate,base = reference(a,b)
        prediction = [dict(id=r["id"],stage=s,congress=r["congress"],checkpoint=r["checkpoint"],
                           family=r["family"],p={"baseline":base[i],"rate":rate}) for i,r in enumerate(b)]
        model = dict(columns=names,groups=groups,mean=mean.tolist(),scale=scale.tolist(),
                     penalty=PENALTY,arms={},n=len(a),events=int(y.sum()))
        for arm,keep in arms(groups):
            print("Starting fit",s,arm,flush=True)
            result = solve(xa[:,keep],y)
            model["arms"][arm] = dict(keep=keep,**result)
            w = np.asarray(result["coef"])
            probabilities = sigmoid(xb[:,keep]@w[1:]+w[0])
            for r,p in zip(prediction,probabilities):
                r["p"][arm] = float(p)
        write(folder / "model.json",model)
        with (folder / "predictions.jsonl").open("x") as f:
            for r in prediction:
                f.write(encode(r)+"\n")
    freeze(out)


def metric(ids, y, p):
    n = len(ids)
    require(n and n==len(p)==len(y) and np.isfinite(p).all() and ((p>=0)&(p<=1)).all(),
            "Invalid probability vector")
    pos = y == 1
    yes = p >= .5
    n1 = int(pos.sum())
    sq = (p-y)**2
    clipped = np.clip(p,1e-15,1-1e-15)
    order = sorted(range(n),key=lambda j:(-p[j],ids[j]))
    top = order[:20]
    hits = int(y[top].sum())
    cutoff = p[top[-1]]
    eq = p == cutoff
    bins = np.minimum((p*10).astype(int),9)
    calibration = []
    for j in range(10):
        k = bins == j
        calibration.append(dict(bin=j,n=int(k.sum()),events=int(y[k].sum()),
                                expected=float(p[k].sum())))
    return dict(brier=float(sq.mean()),positive_brier=float(sq[pos].mean()) if n1 else None,
                negative_brier=float(sq[~pos].mean()) if n1<n else None,expected=float(p.sum()),
                log_loss=-float(np.where(pos,np.log(clipped),np.log1p(-clipped)).mean()),
                tp=int((yes&pos).sum()),fp=int((yes&~pos).sum()),
                tn=int((~yes&~pos).sum()),fn=int((~yes&pos).sum()),accuracy=float((yes==pos).mean()),
                top_hits=hits,top_n=len(top),precision=hits/len(top),recall=hits/n1 if n1 else None,
                lift=(hits/len(top))/(n1/n) if n1 else None,top_ids=[ids[i] for i in top],
                cutoff_ties=int(eq.sum()),cutoff_slots=len(top)-int((p>cutoff).sum()),calibration=calibration)


def bootstrap(rows,y,p,draws=DRAWS):
    """Exact multinomial draws of global family IDs. Repeated bills move together."""
    fam = {k:i for i,k in enumerate(sorted({r["family"] for r in rows}))}
    idx = np.array([fam[r["family"]] for r in rows])
    counts = len(fam)
    losses = {k:(a-y)**2 for k,a in p.items()}
    diffs = {"raw":losses["model"]-losses["baseline"],
             "practical":losses["model"]-.98*losses["baseline"],
             "policy":losses["model"]-losses["policy"]}
    diffs.update({g:losses["without_"+g]-losses["model"] for g in GROUPS})
    paired = []
    for c in TEST:
        pick = np.array([r["congress"] == c for r in rows])
        paired.append(np.column_stack([np.bincount(idx[pick],minlength=counts)]+[
            np.bincount(idx[pick],weights=v[pick],minlength=counts) for v in diffs.values()]))
    matrix = np.column_stack(paired)
    rng = np.random.default_rng(SEED)
    result = []
    for j in range(0,draws,64):
        m = min(64,draws-j)
        buckets = rng.integers(counts,size=(m,counts))
        buckets += (np.arange(m)*counts)[:,None]
        freq = np.bincount(buckets.ravel(),minlength=m*counts).reshape(m,counts)
        values = (freq @ matrix).reshape(m,len(TEST),-1)
        valid = values[(values[:,:,0]>0).all(axis=1)]
        result.append((valid[:,:,1:]/valid[:,:,:1]).mean(axis=1))
    result = np.vstack(result)
    require(len(result)>0, "No paired draws")
    bounds = np.quantile(result,[.025,.975],axis=0,method="linear").T.tolist()
    return dict(draws=draws,valid=len(result),invalid=draws-len(result),families=counts,
                seed=SEED,intervals=dict(zip(diffs,bounds)))


def summarize(stage,meta,rows,y,draws=DRAWS):
    ids = [r["id"] for r in rows]
    names = {"baseline","rate","core","model","policy"} | {"without_"+k for k in GROUPS}
    require(len(ids)==len(set(ids)) and all(set(r["p"])==names for r in rows),
            "Repeated case or unexpected comparison")
    prob = {k:np.array([r["p"][k] for r in rows]) for k in sorted(names)}
    def group(c):
        indices = [i for i,r in enumerate(rows) if c is None or r["congress"]==c]
        y0 = y[indices]
        keys = [ids[i] for i in indices]
        scores = {k:metric(keys,y0,p[indices]) for k,p in prob.items()}
        return dict(congress=c,n=len(indices),events=int(y0.sum()),arms=scores,
                    baseline=scores["baseline"],model=scores["model"])
    periods = [group(c) for c in TEST]
    means = {a:{k:sum(r["arms"][a][k] for r in periods)/len(TEST)
                for k in ("brier","log_loss","accuracy")} for a in sorted(names)}
    ref,full = means["baseline"]["brier"],means["model"]["brier"]
    boot = bootstrap(rows,y,prob,draws)
    ci = boot["intervals"]
    ablation = []
    for g,label in GROUPS.items():
        changes = [r["arms"]["without_"+g]["brier"]-r["model"]["brier"] for r in periods]
        ablation.append(dict(group=g,label=label,delta=sum(changes)/len(changes),
                             periods=changes,ci=ci[g]))
    sparse = any(min(r["events"],r["n"]-r["events"])<10 for r in periods)
    single = any(r["events"] in (0,r["n"]) for r in periods)
    screen = not single and full <= .98*ref and boot["valid"]>=9000 and ci["practical"][1]<0 and all(
        r["model"]["brier"]<r["baseline"]["brier"] and
        r["model"]["log_loss"]<=r["baseline"]["log_loss"] for r in periods)
    return dict(id=stage,label=STAGES[stage][0],target=STAGES[stage][1],train_n=meta["n"],
                train_events=meta["events"],periods=periods,pooled=group(None),means=means,
                baseline_brier=ref,model_brier=full,skill=1-full/ref,
                ci=ci["raw"],practical_delta=full-.98*ref,bootstrap=boot,ablation=ablation,
                policy_delta=full-means["policy"]["brier"],sparse=sparse,single_class=single,
                practical_screen=bool(screen))


def score(fit_dir,truth_file,out):
    validate(fit_dir)
    out.mkdir(exist_ok=False)
    truth = {}
    for row in lines(truth_file):
        key = row["id"],row["stage"]
        require(key not in truth and type(row["y"]) is int and row["y"] in (0,1),"Bad outcome")
        truth[key] = row["y"]
    stages = []
    for s in STAGES:
        meta = json.loads((fit_dir / s / "model.json").read_bytes())
        rows = list(lines(fit_dir / s / "predictions.jsonl"))
        outcomes = []
        for r in rows:
            key = r["id"],s
            require(r["stage"]==s and key in truth and r["congress"] in TEST and "y" not in r,
                    "Forecast/observation mismatch")
            outcomes.append(truth.pop(key))
        summary = summarize(s,meta,rows,np.array(outcomes,dtype=int))
        stages.append(summary)
        print("Scored",s,len(rows),flush=True)
        with (out / (s+".tsv")).open("x") as f:
            tab = csv.writer(f,delimiter="\t",lineterminator="\n")
            models = sorted(rows[0]["p"])
            tab.writerow(["id","congress","family","checkpoint","observed","threshold_error",
                          *models,"baseline_squared","model_squared"])
            for r,y in zip(rows,outcomes):
                p = r["p"]
                err = ("miss" if y else "false_alarm") if (p["model"]>=.5)!=y else "correct"
                tab.writerow([r["id"],r["congress"],r["family"],r["checkpoint"],y,err,
                              *(p[k] for k in models),(p["baseline"]-y)**2,(p["model"]-y)**2])
    require(not truth,"Missing predictions")
    write(out/"summary.json",dict(version=VERSION,mode="retrospective",training=TRAIN,evaluation=TEST,
         release_eligible=False,independent_success=False,certified_labels=0,issued_forecasts=0,
         fits=len(STAGES)*(3+len(GROUPS)),stages=stages))
    freeze(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=["partition","fit","score"])
    phase = parser.parse_args().phase
    if phase == "partition":
        partition(Path("source"),Path("prior-ids.txt"),Path("output/partition"))
    elif phase == "fit":
        fit(Path("train.jsonl"),Path("test.jsonl"),Path("output/fit"))
    else:
        score(Path("fit"),Path("truth.jsonl"),Path("output/results"))
