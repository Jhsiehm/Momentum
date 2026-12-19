"""Post-score support diagnostic for the registered margin arm. No fitting or adjusted forecasts."""
from collections import defaultdict
from math import fsum
from statistics import mean

from scripts.report_stage_agenda import PUBLIC, read, table, write, check, recover


def summarize(train, test, coefficients):
    columns = sorted(k for k in train[0] if k.startswith("margin:"))
    fixed = coefficients["arms"]["margins"]
    index = {k: j for j, k in enumerate(fixed["extra_columns"])}
    base = 1+len(coefficients["columns"])
    check(base+len(index)+len(fixed["levels"]) == len(fixed["coef"]), "Design layout")
    rows = []
    for key in columns:
        a = [float(r[key]) for r in train]
        b = [float(r[key]) for r in test]
        lo, hi = min(a), max(a)
        meta = dict(feature=key, training_min=lo, training_max=hi, training_mean=mean(a),
                    evaluation_min=min(b), evaluation_max=max(b), evaluation_mean=mean(b),
                    outside=sum(x < lo or x > hi for x in b))
        if key in index:
            i = index[key]
            center, scale, beta = fixed["extra_mean"][i], fixed["extra_scale"][i], fixed["coef"][base+i]
            check(abs(mean(a)-center) < 1.e-10 and hi > lo, "Margin centering")
            meta.update(coefficient=beta, scale=scale, mean_z=(mean(b)-center)/scale,
                        mean_logit_term=beta*(mean(b)-center)/scale)
        else:
            check(lo == hi and key in coefficients["constant"], "Missing slope")
        rows.append(meta)
    return rows


def diagnose():
    recover(PUBLIC)
    training, held = defaultdict(list), defaultdict(list)
    for stage, dest in (("train", training), ("test", held)):
        for r in table(PUBLIC/(stage+"-features.tsv")):
            group = (r["stage"], r["cohort"]) if stage == "test" else r["stage"]
            dest[group].append({k: v for k, v in r.items() if k.startswith("margin:")})
    details, totals = [], []
    for c in read(PUBLIC/"summary.json")["cohorts"]:
        for s in c["stages"]:
            tag, n = s["id"], s["n"]
            if not n:
                continue
            a, b = training[tag], held[tag, c["id"]]
            check((len(a), len(b)) == (s["train_n"], n), "Group sizes")
            rows = summarize(a, b, read(PUBLIC/"models"/(tag+".json")))
            meta = dict(cohort=c["id"], stage=tag, n=n, events=s["events"])
            details.extend(dict(meta, **r) for r in rows)
            v = s["arms"]
            totals.append(dict(meta, prevalence=s["events"]/n,
                               agenda_mean=v["agenda"]["expected"]/n, margin_mean=v["margins"]["expected"]/n,
                               agenda_brier=v["agenda"]["brier"], margin_brier=v["margins"]["brier"],
                               mean_margin_logit_terms=fsum(r.get("mean_logit_term", 0.) for r in rows)))
    write(PUBLIC/"margin-support.tsv", details)
    write(PUBLIC/"margin-errors.tsv", totals)


if __name__ == "__main__":
    diagnose()
