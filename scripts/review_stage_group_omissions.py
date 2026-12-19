"""Separate no-fit SQL check of stage and broad-policy group omissions."""
from pathlib import Path
from hashlib import sha256
import csv
import json
import math
import sqlite3

D=Path("docs/operations/runs")
B=D/"2026-12-18-stage-backtest"
A=D/"2026-12-18-policy-atlas"
def check(ok,msg):
    if not ok: raise ValueError(msg)
def pin(path,h):
    check(sha256(path.read_bytes()).hexdigest()==h,path)
def rows(path):
    with path.open(newline="") as f:
        yield from csv.DictReader(f,delimiter="\t",strict=True)


def main():
    pin(B/"score-hashes.json","1c6a6a477fc88af0be2b3e0724c3a7ccd8ee48a3d90310584a7ebb9c96fa9b71")
    pins=json.loads((B/"score-hashes.json").read_bytes())
    pin(A/"bills.tsv","053d4e2148f1349ec216c37987a47508c3a5ef9eb4868e7e9f321395d62e2a47")
    pin(A/"policy-sensitivity.tsv","6275922b250d835624065efe03ba9279201f18aabbd7e102b70d00ba68215f9e")
    db=sqlite3.connect(":memory:")
    db.execute("pragma temp_store=memory")
    db.execute("create table bill(id text primary key, congress int, family text, policy text)")
    db.executemany("insert into bill values(:id,:congress,:family,:policy)",(r for r in rows(A/"bills.tsv") if r["status"]=="included"))
    groups=("activity","chair","coalition","control","party","referrals","sponsorship","timing","voting")
    cols=",".join("p_"+n+" real not null" for n in groups)
    db.execute(f"create table score(stage text,id text,congress int,family text,y int,p real,{cols},primary key(stage,id))")
    for filename,h in pins.items():
        if not filename.endswith(".tsv"):continue
        stage=filename[:-4]
        pin(B/filename,h)
        bind=",".join(":without_"+n for n in groups)
        db.executemany(f"insert into score values(:stage,:id,:congress,:family,:observed,:model,{bind})",
            (dict(r,stage=stage) for r in rows(B/filename)))
    db.execute("create temp view paired as select * from bill join score using(id,congress,family)")
    check(db.execute("select count(*) from paired").fetchone()[0]==76379,"Coverage")
    inputs={(r["stage"],r["policy"]):r for r in rows(A/"policy-sensitivity.tsv") if r['scope']=='policy'}
    eligible={}
    measurements=",".join("avg((p_"+g+"-p)*(p_"+g+"+p-2*y))" for g in groups)
    sql=f"""select stage,policy,congress,count(*),sum(y),count(distinct family),avg((p-y)*(p-y)),{measurements}
        from paired group by stage,policy,congress order by stage,policy,congress"""
    seen=set()
    for stage,policy,c,n,k,f,full,*diff in db.execute(sql):
        key=(stage,policy)
        r=inputs[key]
        seen.add(key)
        check([int(r[tag+"_"+str(c)]) for tag in ("n","events","families")]==[n,k,f],key)
        check(abs(float(r["full_brier_"+str(c)])-full)<1e-12,key)
        if n>=100 and f>=50 and min(k,n-k)>=10:
            eligible.setdefault(key,{})[c]=diff
    retained={k:v for k,v in eligible.items() if len(v)==2}
    check(seen==set(inputs) and set(retained)=={k for k,r in inputs.items() if r['interval_status']=='paired family'} and len(retained)==30, "Support")
    by_group = {(r["stage"], r["category"], r["group"]): r for r in rows(A/"group-omissions.tsv")
                if r["dimension"] == "policy"}
    errors = []
    for (stage, policy), periods in sorted(retained.items()):
        for group, a, b in zip(groups, periods[117], periods[118]):
            saved = by_group.pop((stage, policy, group))
            for field, value in zip(("delta_117","delta_118","delta_equal"), (a,b,(a+b)/2)):
                error = abs(float(saved[field]) - value)
                check(math.isfinite(error) and error < 1e-12, (stage,policy,group,field))
                errors.append(error)
    check(not by_group and len(errors) == 810, "Omission coverage")
    print(len(errors), "broad-policy estimates matched. Largest absolute difference", max(errors))
    db.close()


if __name__ == "__main__":
    main()
