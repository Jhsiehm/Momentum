// Rebuild from the repository root. Copy this file next to the bundled node_modules
// symlink and pass the bundled Python executable and Spreadsheets container_tools path.
import { Workbook, SpreadsheetFile } from "@oai/artifact-tool";
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import assert from "node:assert/strict";

const [python, tools] = process.argv.slice(2);
if (!python || !tools) throw Error("Pass the bundled Python executable and the spreadsheet container_tools directory.");
const dir = "data/hierarchy-20261219/workbook", dest = "data/hierarchy-20261219/Stage hierarchy.xlsx";
const src = "docs/operations/runs/2026-12-19-stage-hierarchy";
fs.mkdirSync(dir, {recursive:true});
const digest = p => createHash("sha256").update(fs.readFileSync(p)).digest("hex");
const inputs = {
  "summary.json": "f84697782da739ecb494f730060c5dc8fe9fd82ec1a47c42553d0752e53f3e81",
  "category-manifest.json": "ce610f43e2bb3b0cbdc77828d29dcdc33ffd7152b93303ea020036ed94646938",
  "category-scores.tsv": "68c9941bf817ddcc949b1e30babac9ab476af20adc023cf5fc53e3a50bcfd354"
};
for (const [file, hash] of Object.entries(inputs)) assert.equal(digest(path.join(src,file)),hash);
const summary=JSON.parse(fs.readFileSync(path.join(src,"summary.json"),"utf8"));
const meta=JSON.parse(fs.readFileSync(path.join(src,"category-manifest.json"),"utf8"));
assert.equal(meta.sha256,inputs["category-scores.tsv"]);
assert.equal(meta.inputs["results/summary.json"],inputs["summary.json"]);
assert.equal(summary.version,"stage-hierarchy-v1");
assert.equal(summary.release_eligible,false);
const groups=JSON.parse(execFileSync(python, ["-B","-c",String.raw`
import csv,json,sys
from pathlib import Path
root=Path(sys.argv[1])
with (root/"category-scores.tsv").open(encoding="utf8",newline="") as stream:
    rows=[]
    seen=set()
    for r in csv.DictReader(stream,delimiter="\t",strict=True):
        key=tuple(r[k] for k in ["cohort","stage","group","level"])
        if key in seen or None in r or None in r.values():
            raise ValueError("Invalid category record")
        seen.add(key)
        if r["group"] in ("policy_type","policy_type_action"):
            continue
        rows.append({k: v if k in ("cohort","stage","group","level") else None if v=="NA"
                     else float(v) for k,v in r.items()})
if len(seen)!=69228:
    raise ValueError("Unexpected category count")
print(json.dumps(rows,allow_nan=False))
`,src],{maxBuffer:20<<20,encoding:"utf8"}));
const labels={intro_next:"Introduction to activity",committee_next:"Committee to floor or passage",
  floor:"Floor to origin passage",first:"First to second passage",second:"Both chambers to law",
  resolve:"Resolving differences to law",intro:"Introduction to origin passage",
  committee:"Committee to origin passage",day30:"Day 30 to origin passage"};
const cohortNames={fresh:"119th new families",historical:"117th–118th pooled",unlisted:"119th unlisted"};
const arms={current:"Current",hierarchy:"Hierarchy",type_only:"Type only",specific:"Specific"};
const levels={policy:"Policy",type:"Mechanism",issue:"Issue",action:"Action",region:"Region",
  subregion:"Subregion",area:"Direct area",country:"Country",country_action:"Country and action"};
const contrasts=[
  ["raw","Hierarchy minus current","hierarchy","current",1],
  ["practical","Hierarchy minus 98% of current","hierarchy","current",0.98],
  ["type_vs_current","Type only minus current","type_only","current",1],
  ["policy_increment","Hierarchy minus type only","hierarchy","type_only",1],
  ["specific_vs_current","Specific minus current","specific","current",1],
  ["specific_vs_hierarchy","Specific minus hierarchy","specific","hierarchy",1],
  ["specific_practical","Specific minus 98% of current","specific","current",0.98]
];
const close=(a,b)=>assert(Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<1e-10,[a,b]);
const add=(rows,k)=>rows.reduce((v,r)=>v+r[k],0);
const stages=summary.cohorts.flatMap(c=>{
  assert.equal(add(c.stages,"n"),c.cases);
  assert.deepEqual(c.stages.map(r=>r.id),Object.keys(labels));
  return c.stages.map(s=>({...s,cohort:c.id}));
});
assert.equal(stages.length,27);
assert.equal(stages.filter(s=>s.cohort==="unlisted" && s.single_class).length,8);
for (const r of groups.filter(r=>r.group==="all")) {
  const s=stages.find(s=>s.cohort===r.cohort&&s.id===r.stage);
  for (const k of ["n","events","families"]) assert.equal(s[k],r[k]);
  for (const a in arms) for(const k of ["accuracy","brier"]) close(r[a+"_"+k],s[a][k]);
}
for (const s of stages) {
  assert.equal(add(s.periods,"n"),s.n);
  assert.equal(add(s.periods,"events"),s.events);
  for(const a in arms) if(s.n) {
    const m=s[a];
    assert.equal(m.tp+m.fn,s.events);
    assert.equal(m.tp+m.fn+m.tn+m.fp,s.n);
    close((m.tp+m.tn)/s.n,m.accuracy);
    close(m.brier,s.periods.reduce((v,r)=>v+r.n*r[a].brier,0)/s.n);
  }
  for(const [k,a] of [["practical_screen","hierarchy"],["specific_screen","specific"]]) {
    const ci=a==="specific"?"specific_practical":"practical";
    assert.equal(s[k],!!s.n && Math.min(s.events,s.n-s.events)>=10 && s.draws>=9000 &&
      s[a].brier<=.98*s.current.brier && s.intervals[ci][1]<0 && s[a].log_loss<=s.current.log_loss);
  }
}
const support=(r,category=false)=>!r.n?"No cases":!r.events?"No events":r.events===r.n?"All events":
  Math.min(r.events,r.n-r.events)<10?"Sparse":category && !r.supported?"Small":"Both outcomes";
const screen=(s,k)=>!s.n?"No cases":s.sparse?"Too sparse":s[k]?"Met":"Not met";
const cohort=s=>cohortNames[s.cohort];
const stage=s=>labels[s.id];
const delta="+0.00%;-0.00%;0.00%";
const whole=(n,r)=>n?r/n:null;
const ifPresent=f=>(i,r)=>r[2]?f(i,r):null;
const book=Workbook.create(), specs=[], ink="#233B50", blue="#336B87", font="Helvetica Neue";
const count="#,##0", pct="0.00%", loss="0.0000000", diff="+0.0000000;-0.0000000;0.0000000";
const ratio=(a,b)=>n=>'=IFERROR('+a+n+'/'+b+n+',"n.a.")';
const letter=i=>String.fromCharCode(66+i);
function table(name,title,note,headers,widths,rows,opt={}) {
  assert.equal(widths.length,headers.length);
  assert(rows.every(r=>r.length===headers.length && !r.includes(undefined)),name);
  const sheet=book.worksheets.add(name), last=letter(headers.length-1),end=7+rows.length;
  const get=ref=>sheet.getRange(ref), cell=(ref,val)=>get(ref).values=[[val]];
  const style=(ref,bold=false,color=ink,size=10,italic=false)=>get(ref).format.font={name:font,bold,color,size,italic};
  const freeze=opt.freeze??1;
  sheet.showGridLines=false;
  sheet.tabColor=opt.color||ink;
  const region="B2:"+last+end;
  get(region).format.rowHeight=14;
  get(region).format.verticalAlignment="center";
  style(region,false,"#243541");
  widths.forEach((w,i)=>get(letter(i)+"2").format.columnWidth=w);
  get("A2").format.columnWidth=2.83203125;
  cell("B2",title);style("B2",true,ink,14);get("B2").format.rowHeight=23;
  get("B2:"+last+"2").format.borders={bottom:{style:"thin",color:"#AAC6D6"}};
  cell("B3",name);style("B3",false,blue);
  cell("B5",note);style("B5",false,"#344D60",10,true);get("B6").format.rowHeight=6;
  cell("A7","x");style("A7",false,"#B6C8D1");
  const band="B7:"+last+"7";
  get(band).values=[headers];get(band).format.fill="#F2F2F2";
  get(band).format.horizontalAlignment="center";style(band,true);
  get("B8:"+last+end).values=rows;
  const column=k=>get(k+"8:"+k+end);
  for (const [k,f] of Object.entries(opt.formulas||{})) {
    column(k).formulas=rows.map((r,i)=>[f(i+8,r)]);
  }
  for (const [k,fmt] of Object.entries(opt.fmt||{})) {
    column(k).setNumberFormat(fmt);
    column(k).format.horizontalAlignment="right";
  }
  for(const k of opt.accent||[]){
    column(k).format.fill="#E8F1F5";style(k+"8:"+k+end,true,blue);
  }
  for(const k of opt.compare||[]){
    const cf=column(k).conditionalFormats;
    cf.add("cellIs",{operator:"lessThan",formula:0,format:{fill:"#FCEBE4",font:{color:"#853C25"}}});
    cf.add("cellIs",{operator:"greaterThan",formula:0,format:{fill:"#E3F1F1",font:{color:"#155958"}}});
  }
  if(opt.flag) {
    const cf=column(opt.flag).conditionalFormats;
    for(const text of ["No cases","No events","All events","Sparse","Small"])
      cf.add("containsText",{text,format:{fill:"#FFF1D9",font:{color:"#77481C"}}});
  }
  if(freeze){sheet.freezePanes.freezeRows(7);sheet.freezePanes.freezeColumns(freeze+1);}
  for(const [ref] of opt.links||[]) get(ref).format.font={name:font,size:10,color:blue,underline:"single"};
  specs.push({name,last,end,freeze,role:opt.role||"output",filter:opt.filter!==false,links:opt.links||[],
    checks:rows.map((r,i)=>[i+8,r]),calculated:[],headers,formulas:Object.keys(opt.formulas||{})});
  return sheet;
}
const overview=stages.map(s=>[cohort(s),stage(s),s.n,s.events,whole(s.n,s.events),support(s),s.families,
  s.current?.brier??null,s.hierarchy?.brier??null,s.type_only?.brier??null,s.specific?.brier??null,
  s.skill,s.specific_skill,screen(s,"practical_screen"),screen(s,"specific_screen")]);
table("Stage results","Which 90-day predictions improved?",
  "Neither Hierarchy nor Specific met the 2% improvement screen on any target. Lower Brier is better. Positive skill means less error than Current.",
  ["Cohort","Checkpoint and outcome","Cases","Events","Rate","Evidence","Families","Current Brier","Hierarchy Brier","Type only Brier","Specific Brier","Hierarchy skill","Specific skill","Hierarchy screen","Specific screen"],
  [24,35,12,12,13,19,13,17,18,18,17,17,17,21,20],overview,
  {freeze:2,fmt:{D:count,E:count,F:pct,H:count,I:loss,J:loss,K:loss,L:loss,M:delta,N:delta},
   flag:"G",compare:["M","N"],formulas:{F:ifPresent(ratio("E","D")),
   M:ifPresent(i=>'=IFERROR(1-J'+i+'/I'+i+',"n.a.")'),N:ifPresent(i=>'=IFERROR(1-L'+i+'/I'+i+',"n.a.")')}});
const modelRows=[];
for(const s of stages) {
  const sets=[[cohort(s),s]];
  if(s.cohort==="historical") for(const r of s.periods) sets.push([r.congress+"th only",r]);
  for(const [name,v] of sets) for(const [k,arm] of Object.entries(arms)) {
    const m=v[k];
    modelRows.push([name,stage(s),arm,v.n,v.events,support(v),m?.brier??null,m?.accuracy??null,
      m?.log_loss??null,m?.expected??null,m?.tp??null,m?.tn??null,m?.fn??null,m?.fp??null,
      m?.positive_brier??null,m?.negative_brier??null,m?.top_hits??null,m?.top_n??null]);
  }
}
assert.equal(modelRows.length,180);
table("Model scores","Probability error and classification accuracy",
  "Accuracy uses a 50% threshold. With rare events, a model can have high accuracy while missing most advances. Pooled rows include both historical Congresses.",
  ["Cohort","Checkpoint and outcome","Model","Cases","Events","Evidence","Brier","Accuracy","Log loss","Expected","True yes","True no","Misses","False alarms","Event Brier","Other Brier","Top hits","Top size"],
  [24,35,15,12,12,19,15,14,15,14,13,13,12,16,16,16,12,12],modelRows,
  {freeze:3,flag:"G",fmt:{E:count,F:count,H:loss,I:pct,J:loss,K:"#,##0.00",L:count,M:count,N:count,O:count,P:loss,Q:loss,R:count,S:count},
   formulas:{I:(i,r)=>r[3]?'=IFERROR((L'+i+'+M'+i+')/E'+i+',"n.a.")':null},accent:["H"]});
const intervals=stages.flatMap(s=>contrasts.map(([key,label,a,b,scale])=>[
  cohort(s),stage(s),label,s.n,s.families,s.events,support(s),s[a]?.brier??null,s[b]?.brier??null,scale,
  s.n?s[a].brier-scale*s[b].brier:null,s.intervals?.[key][0]??null,s.intervals?.[key][1]??null,s.draws]));
table("Intervals","Paired differences in 90-day Brier error",
  "Negative differences favor the first model. The 98% comparisons test a two percent reduction. Each 95% interval resamples whole bill families.",
  ["Cohort","Checkpoint and outcome","Comparison","Cases","Families","Events","Evidence","First Brier","Second Brier","Scale","Difference","95% low","95% high","Draws"],
  [24,35,36,12,13,12,19,16,17,12,17,17,17,12],intervals,
  {freeze:2,flag:"H",fmt:{E:count,F:count,G:count,I:loss,J:loss,K:"0%",L:diff,M:diff,N:diff,O:count},
   formulas:{L:(i,r)=>r[3]?"=I"+i+"-J"+i+"*K"+i:null},accent:["L"]});

const focusKeys=new Set([...meta.focus_countries.map(c=>"country:"+c),...meta.focus_actions.map(a=>"action:"+a),
  ...meta.focus_countries.flatMap(c=>meta.focus_actions.map(a=>"country_action:"+c+" / "+a))]);
const focus=[],other=[];
for (const r of groups) {
  if (r.group==="all") continue;
  assert(levels[r.group] && cohortNames[r.cohort] && labels[r.stage]);
  if (r.n) close(r.rate,r.events/r.n);
  else assert(r.rate===null && r.current_brier===null && r.specific_accuracy===null);
  assert.equal(r.supported,+((r.n>=100)&&(r.families>=50)&&Math.min(r.events,r.n-r.events)>=10));
  if(focusKeys.has(r.group+":"+r.level)) focus.push(r);
  else if(r.n) other.push(r);
}
assert.deepEqual([focus.length,other.length,focus.filter(r=>r.n).length],[630,4522,198]);
function categoryTable(name,title,note,data,order) {
  const ranks=Object.fromEntries(order.map((k,i)=>[k,i]));
  data.sort((a,b)=>ranks[a.group]-ranks[b.group]||a.level.localeCompare(b.level,"en")||
    Object.keys(labels).indexOf(a.stage)-Object.keys(labels).indexOf(b.stage)||a.cohort.localeCompare(b.cohort,"en"));
  const rows=data.map(r=>[levels[r.group],r.level,cohortNames[r.cohort],labels[r.stage],r.n,r.events,r.rate,
    r.families,support(r,true),r.wilson_low,r.wilson_high,...Object.keys(arms).map(a=>r[a+"_brier"]),
    ...Object.keys(arms).map(a=>r[a+"_accuracy"]),r.train_n,r.train_events,r.specific_offset]);
  table(name,title,note,
    ["Group","Category","Cohort","Checkpoint and outcome","Cases","Events","Rate","Families","Evidence","Rate low","Rate high",
     "Current Brier","Hierarchy Brier","Type only Brier","Specific Brier","Current acc.","Hierarchy acc.","Type only acc.","Specific acc.","Train cases","Train events","Offset"],
    [23,name==="Focus"?55:67,24,35,12,12,13,13,19,13,13,17,18,18,17,17,18,17,17,16,16,16],rows,
    {freeze:2,color:blue,flag:"J",fmt:{F:count,G:count,H:pct,I:count,K:pct,L:pct,M:loss,N:loss,O:loss,P:loss,Q:pct,R:pct,S:pct,T:pct,U:count,V:count,W:diff},
     formulas:{H:(i,r)=>r[4]?ratio("G","F")(i):null},accent:["H"]});
}
categoryTable("Focus","Country mentions, export restrictions and appropriations",
  "Five countries, five action labels and all 25 same-title pairs. Of 630 combinations, 432 had no cases. A mention can refer to a repeal or an existing law.",
  focus,["country","action","country_action"]);
categoryTable("Other categories","Policy, mechanism and other title categories",
  "Includes observed groups outside Focus, except policy combinations. Categories overlap. The 95% bounds describe the event rate and ignore family clustering.",
  other,Object.keys(levels));
const repo="https://github.com/Jhsiehm/Momentum/blob/codex/passage90-foundation/docs/";
const run=repo+"operations/runs/2026-12-19-stage-hierarchy/";
const rows=[
  ["Scope","Outcome","Each case follows one bill from the end of a checkpoint day through the next 90 days. An event is the stated advance on that bill."],
  ["Scope","Activity","Substantive committee work, floor consideration or first passage. Origin means the chamber that introduced the bill."],
  ["Scope","Follow-up","Same-day and prior advances are excluded. Day 30 also excludes passage by day 30 or exactly on day 120."],
  ["Scope","Timing","119th Congress checkpoints run through July 2, 2026. All require full follow-up through their 90th day by September 30."],
  ["Scope","No event","No qualifying action was recorded during that window. The bill could still advance later or contribute language to another bill."],
  ["Scope","Training","Congresses 115–116 supplied one representative per retained bill family and target. The same records trained all models."],
  ["Cohorts","119th new families","6,402 bills and 20,615 cases. Families linked to earlier Congresses were excluded. Links may miss similar proposals."],
  ["Cohorts","117th–118th pooled","23,312 bills and 76,379 cases. Cases get equal weight. These earlier results informed the research design."],
  ["Cohorts","119th unlisted","5,349 bills and 16,058 cases within the new families, excluding families on two earlier case lists. Four targets have no cases."],
  ["Cohorts","Unlisted limits","Four more targets have no events. Only introduction to activity has both outcomes. Selection can change who advances."],
  ["Cohorts","Overlap","A bill may enter several targets. Cohorts and windows overlap. Do not add their counts or average their scores."],
  ["Models","Current","The full stage-proxy-v1 benchmark uses checkpoint information including sponsor, coalition, timing and prior activity."],
  ["Models","Hierarchy","Adds partially pooled estimates by policy, introduced-title mechanism and the combination of policy and mechanism."],
  ["Models","Type only","Adds the mechanism alone. Policy labels in the other variants may have been assigned or corrected after the forecast date."],
  ["Models","Specific","Adds overlapping issue, action and geographic terms to the hierarchy, using only titles explicitly marked as introduced."],
  ["Measures","Brier and skill","Brier is average squared probability error. Skill is the relative reduction in Brier against Current. Positive skill favors the new model."],
  ["Measures","Accuracy","The fraction correctly classified. A probability of 50% or more predicts an event. Acc. abbreviates accuracy."],
  ["Measures","Event and other Brier","Event Brier uses cases with an advance. Other Brier uses the remaining cases. A missing class leaves its score blank."],
  ["Measures","Expected and log loss","Expected sums predicted probabilities. Log loss penalizes confident wrong predictions more severely. Lower is better."],
  ["Measures","Top hits","Events among the 20 largest forecast probabilities, or all cases if fewer. Ties are broken by bill ID."],
  ["Measures","Paired intervals","First model Brier minus the stated scale times second model Brier. Bounds use 10,000 paired draws of test families."],
  ["Measures","Practical screen","Requires at least 10 of each outcome, 9,000 draws, 2% lower Brier, no worse log loss and the interval test below."],
  ["Measures","Interval test","The upper 95% bound for candidate Brier minus 98% of Current Brier must be below zero. Only Hierarchy and Specific are screened."],
  ["Measures","Sparse","Fewer than 10 of either outcome. No cases, no events and all events are flagged separately. Blank scores are unavailable."],
  ["Categories","Coverage","Focus keeps 35 fixed labels for both main cohorts and nine targets. Other categories keeps observed rows in nine dimensions."],
  ["Categories","Omissions","The register also covers policy by mechanism, with and without actions. The unlisted subset has no separate category table."],
  ["Categories","Evidence","Both outcomes means at least 10 of each. On category sheets it also requires 100 cases and 50 families. Small falls short on size."],
  ["Categories","Rate bounds","Nominal 95% Wilson limits for the observed event fraction. Family ties can narrow them artificially. No multiple-test adjustment."],
  ["Categories","Offset","One log-odds term in Specific. Blank means no direct term was fitted. Detailed title terms require five training bills."],
  ["Categories","Places","Country includes territories. Direct areas need an explicit area name. Region and subregion follow each detected country."],
  ["Categories","Pairs","Both terms occur in the same title. They do not establish direction, legal effect or targeting. A review found six missed mentions."],
  ["Sources","GovInfo BILLSTATUS","Official legislative actions, titles, sponsors and metadata."],
  ["Sources","Protocol","Registered study design, model definitions and limits of the retrospective evaluation."],
  ["Sources","Score record","Results by stage and cohort, including confusion counts and family resampling intervals."],
  ["Sources","Category register","All 69,228 rows, including empty combinations and policy intersections."],
  ["Sources","Mention review","All 52 field assessments, including repeal examples, omissions and the ambiguous short title."],
];
const urls=["https://www.govinfo.gov/bulkdata/BILLSTATUS",repo+"research/STAGE_HIERARCHY_20261219.md",
  run+"summary.json",run+"category-scores.tsv",run+"mention-review.md"];
table("Definitions","How to read the 90-day comparisons",
  "Retrospective results from December 19, 2026. The study issued no live forecasts. The model screen was exploratory.",
  ["Section","Measure or source","Interpretation"],[21,29,139],rows,
  {color:blue,freeze:1,links:urls.map((url,i)=>["C"+(rows.length+8-urls.length+i),url])});
book.recalculate();
for(const s of specs){
  const sample=await book.inspect({kind:"region",sheetId:s.name,range:"B7:F9",maxChars:400});
  console.log(s.name,sample.ndjson);
  const image=await book.render({sheetName:s.name,range:"A1:"+s.last+(["Definitions","Stage results"].includes(s.name)?s.end:Math.min(s.end,17)),scale:1,format:"png"});
  fs.writeFileSync(path.join(dir,s.name+".png"),new Uint8Array(await image.arrayBuffer()));
}
const errs=await book.inspect({kind:"match",searchTerm:"#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!",
  options:{useRegex:true,maxResults:30},maxChars:500});
console.log("Error scan",errs.ndjson);
const raw=path.join(dir,"raw.xlsx"),specFile=path.join(dir,"checks.json");
fs.writeFileSync(specFile,JSON.stringify(specs));
await (await SpreadsheetFile.exportXlsx(book)).save(raw);
// Reuse the study's OOXML finisher for the filter and citation relationships.
// Verify every nonblank output value against the source matrices after formatting.
const finish = String.raw`
from scripts.stage_xlsx_finish import enrich, verify, MAIN, check_equal
import json, pathlib, subprocess, sys, zipfile
from lxml import etree
specfile,original,dest,tools=map(pathlib.Path,sys.argv[1:])
specs=json.loads(specfile.read_text())
enrich(original,dest,specs)
roles=[]
rules=[]
for s in specs:
    name=s["name"]
    roles.extend(["--print-"+s["role"],name])
    rules.extend(["--title",name+"!B2:"+s["last"]+"2","--gutter",name+"!A",
                  "--neutral-header",name+"!B7:"+s["last"]+"7"])
def run(tool,*args):
    subprocess.run([sys.executable,str(tools/(tool+".py")),str(dest),*args],check=True)
for _ in range(2):
    run("set_default_font","--middle",*roles)
verify(dest,specs)
with zipfile.ZipFile(dest) as archive:
    strings=["".join(s.itertext()) for s in etree.fromstring(archive.read("xl/sharedStrings.xml"))]
    for ix,s in enumerate(specs,1):
        root=etree.fromstring(archive.read(f"xl/worksheets/sheet{ix}.xml"))
        cells={e.get("r"):e for e in root.iter(MAIN+"c")}
        for j,text in enumerate(s["headers"]):
            x=cells[chr(66+j)+"7"]
            value=x.findtext(MAIN+"v")
            if (strings[int(value)] if x.get("t")=="s" else value)!=text:
                raise ValueError("Header drift")
        for i,row in s["checks"]:
            for j,expected in enumerate(row):
                col=chr(66+j)
                k=col+str(i)
                x=cells.get(k)
                if expected is None and x is not None and (x.findtext(MAIN+"v") or x.findtext(MAIN+"f")):
                    raise ValueError((s["name"],k,"missing value expected"))
                if expected is not None and col in s["formulas"] and x.find(MAIN+"f") is None:
                    raise ValueError((s["name"],k,"missing formula"))
        for j in range(len(s["headers"])):
            column=chr(66+j)
            values=[(i,row[j]) for i,row in s["checks"] if isinstance(row[j],(int,float))]
            if values:
                from math import fsum
                check_equal(fsum(float(cells[column+str(i)].findtext(MAIN+"v")) for i,_ in values),
                            fsum(value for _,value in values),(s["name"],column,"numeric sum"))
run("check_style","--middle",*roles,*rules)
run("check_formulas")
run("check_worksheet_order")
`;
execFileSync(python,["-B","-c",finish,specFile,raw,dest,tools],{stdio:"inherit"});
console.log("Saved",dest,digest(dest));
