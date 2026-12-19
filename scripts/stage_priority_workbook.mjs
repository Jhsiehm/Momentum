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
const dir = "data/priority-20261219/workbook", dest = "data/priority-20261219/Stage priority.xlsx";
const src = "docs/operations/runs/2026-12-19-stage-priority";
fs.mkdirSync(dir, {recursive:true});
const digest = p => createHash("sha256").update(fs.readFileSync(p)).digest("hex");
const inputs={
  "summary.json":"af77c3e5a276e624ab25ad6e8786bf5027440ea9138ae56b06eb740f54c7be88",
  "variables.tsv":"023147ebb8930cc161225c47e3382a4c5cafca9e74fb98b9feebc8db545bf590",
  "reciprocity.tsv":"088e5325fb10485d781b9103a79725ac6a6c5813e8c4fc8db2080bf7111c799f",
  "strata.tsv":"479a9f74baed4554e9fb986ceff299e910fa1cd81eb7953edd3da380e8d8f87d"
};
for (const [file,hash] of Object.entries(inputs)) assert.equal(digest(path.join(src,file)),hash,file);
const summary=JSON.parse(fs.readFileSync(path.join(src,"summary.json"),"utf8"));
assert.equal(summary.version,"stage-priority-v1");
assert.equal(summary.release_eligible,false);
const {variables,reciprocity,strata}=JSON.parse(execFileSync(python, ["-B","-c",String.raw`
import csv,json,sys
from pathlib import Path
root=Path(sys.argv[1])
tables={}
for filename,total in (("variables",2128),("reciprocity",76),("strata",11049)):
    rows=[]
    with (root/(filename+".tsv")).open(encoding="utf8",newline="") as stream:
        for r in csv.DictReader(stream,delimiter="\t",strict=True):
            if None in r or None in r.values():
                raise ValueError("Malformed source")
            rows.append({k: v if k in ("cohort","stage","proxy","variable","group","value") else None
                         if v in ("NA","") else float(v) for k,v in r.items()})
    if len(rows)!=total:
        raise ValueError(filename)
    tables[filename]=rows
print(json.dumps(tables,allow_nan=False))
`,src],{maxBuffer:32<<20,encoding:"utf8"}));
const labels={intro_next:"Introduction to activity",committee_next:"Committee to floor or passage",
  floor:"Floor to origin passage",first:"First to second passage",second:"Both chambers to law",
  resolve:"Resolving differences to law",intro:"Introduction to origin passage",
  committee:"Committee to origin passage",day30:"Day 30 to origin passage",
  short_intro:"Introduction to activity",short_committee:"Committee to floor or passage"};
const names={fresh:"New 119th",returning:"Returning 119th",prior119:"Earlier 119th",historical:"Earlier 117th–118th",late:"Late 119th",autumn:"Autumn 117th–118th"};
const arms={current:"Stage model",hierarchy:"Hierarchy",recommended:"Core",seasonal:"Core plus season",full:"Full",
  without_priority:"Core without priority",without_schedule:"Core without activity",without_coalition:"Core without coalition",
  without_notices:"Core without notices",without_season:"Full without season"};
const pairs=[
  ["priority","Priority","without_priority","recommended"],["schedule","Recorded activity","without_schedule","recommended"],
  ["coalition","Coalition","without_coalition","recommended"],["notices","House notices","without_notices","recommended"],
  ["season","Season","recommended","seasonal"],["reciprocity","Reciprocity","seasonal","full"],
  ["season_conditional","Season after reciprocity","without_season","full"],
  ["recommended","Core vs. hierarchy","hierarchy","recommended"],["full","Full vs. hierarchy","hierarchy","full"],
  ["extras","Full vs. core","recommended","full"],["vs_current","Full vs. stage model","current","full"],
  ["recommended_practical","Core at 2% threshold","hierarchy","recommended",.98],
  ["full_practical","Full at 2% threshold","hierarchy","full",.98]
];
const stages=summary.cohorts.flatMap(c=>{
  assert.equal(c.cases,c.stages.reduce((n,s)=>n+s.n,0));
  return c.stages.map(s=>({...s,cohort:c.id,stage:s.id,days:c.days}));
});
const group=r=>[names[r.cohort],labels[r.stage],r.stage.startsWith("short_")?14:90];
const close=(a,b)=>assert(Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<1e-10,[a,b]);
const constant=(s,k)=>k==="notices"&&["intro_next","intro","short_intro"].includes(s.stage);
const supported=(s,k)=>!constant(s,k)&&s.contrasts[k]?.supported;
const note="No variation at introduction";
assert.equal(stages.length,40);
assert.equal(stages.filter(s=>constant(s,"notices")&&s.contrasts.notices?.supported).length,2);
for(const s of stages) {
  for(const k of Object.keys(arms)){
    const a=s.arms[k];
    if(!s.n){assert.equal(a,null);continue}
    assert.equal(a.tp+a.fn,s.events);
    assert.equal(a.tp+a.fn+a.fp+a.tn,s.n);
    close(a.accuracy,(a.tp+a.tn)/s.n);
  }
  for(const [k,,b,a,f=1] of pairs) {
    const c=s.contrasts[k];
    if(!s.n){assert.equal(c,null);continue}
    close(c.delta,f*s.arms[b].brier-s.arms[a].brier);
    assert.equal(c.supported,!s.sparse&&c.ci[0]>0);
  }
  for(const k of ["recommended","full"])
    assert.equal(s[k+"_screen"],!!s.n&&s.contrasts[k+"_practical"].supported&&s.arms.hierarchy.brier>0&&s.arms[k].log_loss<=s.arms.hierarchy.log_loss);
}
const support=r=>!r.n?"No cases":!r.events?"No events":r.n===r.events?"All events":Math.min(r.events,r.n-r.events)<10?"Sparse":"Both outcomes";
const screen=(s,k)=>!s.n?"No cases":s.sparse?"Too sparse":s[k]?"Met":"Not met";
const sci="+0.0000E+00;-0.0000E+00;0.0000E+00";
const whole=(n,r)=>n?r/n:null;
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
    if(fmt===loss||fmt===diff){
      const index=k.charCodeAt(0)-66;
      for(let i=0;i<rows.length;i++){
        const value=rows[i][index];
        if(value&&Math.abs(value)<1e-6)
          get(k+(8+i)).setNumberFormat(fmt===loss?"0.0000E+00":sci);
      }
    }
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
const overview=stages.map(s=>[...group(s),s.n,s.events,whole(s.n,s.events),support(s),s.families,
  s.arms.hierarchy?.brier??null,s.arms.recommended?.brier??null,s.arms.full?.brier??null,
  screen(s,"recommended_screen"),screen(s,"full_screen"),
  s.n?pairs.slice(0,6).filter(([k])=>supported(s,k)).map(([,label])=>label).join(", ")||"None":null,
  s.train_n,s.train_events]);
const signalWidth=Math.max(35,Math.ceil(Math.max(...overview.map(r=>r[13]?.length||0))*0.91));
table("Stage results","Did priority and coalition signals improve predictions?",
  "Neither core nor full cleared the 2% screen on new 119th families. Lower Brier is better. The 14-day results cover different targets and dates.",
  ["Cohort","Checkpoint and outcome","Days","Cases","Events","Rate","Evidence","Families","Hierarchy Brier","Core Brier","Full Brier","Core screen","Full screen","Supported gains","Train cases","Train events"],
  [24,36,10,12,12,13,19,13,19,16,16,17,17,signalWidth,16,17],overview,
  {freeze:2,fmt:{D:count,E:count,F:count,G:pct,I:count,J:loss,K:loss,L:loss,P:count,Q:count},flag:"H",
   formulas:{G:(i,r)=>r[3]?ratio("F","E")(i):null},accent:["K"]});
const models=stages.flatMap(s=>Object.entries(arms).map(([k,name])=>{
  const a=s.arms[k];
  return [...group(s),name,s.n,s.events,support(s),a?.brier??null,a?.accuracy??null,a?.log_loss??null,a?.expected??null,
    a?.tp??null,a?.tn??null,a?.fn??null,a?.fp??null,a?.positive_brier??null,a?.negative_brier??null,
    a?.top_hits??null,a?.top_n??null,a?.recall??null,a?.precision??null,a?.lift??null];
}));
table("Model scores","Performance of all ten model variants",
  "A probability of at least 50% predicts advancement. High accuracy can mask missed events. Top precision uses the 20 highest scores or all cases if fewer.",
  ["Cohort","Checkpoint and outcome","Days","Model","Cases","Events","Evidence","Brier","Accuracy","Log loss","Expected","Hits","True no","Misses","False alarms","Event Brier","Other Brier","Top hits","Top size","Recall","Top precision","Top lift"],
  [24,36,10,27,12,12,19,16,14,16,15,11,13,12,17,16,16,13,13,13,16,14],models,
  {freeze:2,flag:"H",fmt:{D:count,F:count,G:count,I:loss,J:pct,K:loss,L:"#,##0.00",M:count,N:count,O:count,P:count,Q:loss,R:loss,S:count,T:count,U:pct,V:pct,W:"0.0000"},
   formulas:{J:(i,r)=>r[4]?'=IFERROR((M'+i+'+N'+i+')/F'+i+',"n.a.")':null},accent:["I"]});
const gains=stages.flatMap(s=>pairs.map(([k,name,b,a,f=1])=>{
  const c=s.contrasts[k];
  return [...group(s),name,s.n,s.events,s.families,support(s),arms[b],arms[a],f,c?.delta??null,c?.ci[0]??null,c?.ci[1]??null,
          !c?"No cases":c.supported?"Yes":"No",constant(s,k)?note:null];
}));
table("Comparisons","Paired Brier gains and 95% intervals",
  "Positive gains favor the candidate. Raw support includes two rounding artifacts near 10⁻¹⁸ for notices at introduction. Those flags do not count as gains.",
  ["Cohort","Checkpoint and outcome","Days","Test","Cases","Events","Families","Evidence","Reference","Candidate","Scale","Brier gain","95% low","95% high","Raw support","Timing limit"],
  [24,36,10,30,12,12,13,19,28,24,11,19,19,19,17,34],gains,
  {freeze:2,flag:"I",fmt:{D:count,F:count,G:count,H:count,L:"0%",M:sci,N:sci,O:sci},accent:["M"]});
const ties=reciprocity.map(r=>{
  if(r.matched_exposed)close(r.difference,(r.matched_stalls-r.expected_stalls)/r.matched_exposed);
  const label=r.proxy==="rolling_mutual_share"?"Mutual backing":"Reverse within 90 days";
  return [...group(r),label,r.exposed,r.exposed_stalls,whole(r.exposed,r.exposed_stalls),r.controls,r.control_stalls,
    whole(r.controls,r.control_stalls),r.matched_exposed,r.matched_controls,r.cells,r.families,r.matched_stalls,r.expected_stalls,
    whole(r.matched_exposed,r.matched_stalls),whole(r.matched_exposed,r.expected_stalls),r.difference,r.se,
    r.matched_exposed?"Matched":"No overlap"];
});
table("Reciprocity","Did bills with reciprocal cosponsorship stall more often?",
  "Positive gaps mean more stalls among matched bills with prior ties. Shared interests can also explain mutual support. These data cannot establish vote trading.",
  ["Cohort","Checkpoint and outcome","Days","Prior ties","Exposed","Stalls","Raw rate","Controls","Control stalls","Control rate","Matched exposed","Matched controls","Cells","Families","Matched stalls","Expected stalls","Matched rate","Weighted rate","Stall gap","Cluster SE","Overlap"],
  [24,36,10,29,14,12,14,14,18,17,21,21,12,14,18,20,17,17,16,16,16],ties,
  {freeze:2,fmt:{D:count,F:count,G:count,H:pct,I:count,J:count,K:pct,L:count,M:count,N:count,O:count,P:count,Q:"0.000",R:pct,S:pct,T:"+0.000%;-0.000%;0.000%",U:"0.000%"},
   formulas:{H:(i,r)=>r[4]?ratio("G","F")(i):null,K:(i,r)=>r[7]?ratio("J","I")(i):null,
     R:(i,r)=>r[10]?ratio("P","L")(i):null,S:(i,r)=>r[10]?ratio("Q","L")(i):null,T:(i,r)=>r[10]?"=R"+i+"-S"+i:null},accent:["T"]});
const words=k=>k.replaceAll("_"," ").replace(/^./,x=>x.toUpperCase());
const sens=variables.map(r=>{
  const [k,v]=r.variable.split(":");
  return [...group(r),words(k),words(v),r.n,r.events,r.nonzero,r.distinct,r.standardized_slope,r.brier_reduction,r.mean_absolute_shift,
        constant(r,k)?note:r.distinct<2?"Constant in evaluation":null];
});
table("Variables","What changed when each signal was neutralized?",
  "One feature at a time was set to its training mean. Positive Brier gains favor keeping the feature. The full model was held fixed. No causal effect is implied.",
  ["Cohort","Checkpoint and outcome","Days","Group","Variable","Cases","Events","Nonzero","Distinct","Slope","Brier gain","Mean absolute shift","Variation limit"],
  [24,36,10,19,36,12,12,13,13,18,19,23,33],sens,
  {role:"input",freeze:2,color:blue,fmt:{D:count,G:count,H:count,I:count,J:count,K:diff,L:sci,M:"0.0000%"},accent:["L"]});
const strataRows=strata.map(r=>{
  assert.equal(r.events+r.stalls,r.n);
  const ids=["current","hierarchy","recommended","seasonal","full"];
  return [...group(r),words(r.group),r.value,r.n,r.events,r.stalls,r.families,support(r),
          ...ids.map(k=>r[k+"_brier"]),...ids.map(k=>r[k+"_correct"]),...ids.map(k=>r[k+"_expected"])];
});
const hdr=["Stage","Hierarchy","Core","Seasonal","Full"];
table("Subgroups","How model scores varied across groups",
  "Groups overlap. Do not add across groups. Correct counts use the 50% threshold. Expected counts sum the model probabilities. A value of 1 means present for an indicator.",
  ["Cohort","Checkpoint and outcome","Days","Group","Value","Cases","Events","Stalls","Families","Evidence",
   ...hdr.map(k=>k+" Brier"),...hdr.map(k=>k+" correct"),...hdr.map(k=>k+" expected")],
  [24,36,10,29,86,12,12,12,13,19,...Array(5).fill(19),...Array(5).fill(21),...Array(5).fill(23)],strataRows,
  {role:"input",freeze:2,color:blue,flag:"K",fmt:{D:count,G:count,H:count,I:count,J:count,L:loss,M:loss,N:loss,O:loss,P:loss,
  Q:count,R:count,S:count,T:count,U:count,V:"#,##0.00",W:"#,##0.00",X:"#,##0.00",Y:"#,##0.00",Z:"#,##0.00"}});
const repo="https://github.com/Jhsiehm/Momentum/blob/codex/passage90-foundation/docs/";
const run=repo+"operations/runs/2026-12-19-stage-priority/";
const rows=[
  ["Study","Scope","House and Senate bills from Congresses 115–119. No joint or other resolutions. All comparisons use reconstructed records."],
  ["Study","Cases and events","A case is one bill at one checkpoint. An event is reaching the specified target within the next 90 or 14 days. Same-day events are excluded."],
  ["Study","Activity","Substantive committee work, floor action or first passage. Origin means the chamber that introduced the bill."],
  ["Study","Stall","The bill did not reach that target in the window. It could advance later or contribute language to a different bill."],
  ["Study","Training","Congresses 115–116. One representative per retained family and target. Similar or repeated bills can share a family."],
  ["Study","Overlap","A bill may enter several targets. Counts across models and categories overlap. Empty numeric cells indicate unavailable results."],
  ...summary.cohorts.map((g,i)=>["Cohorts",names[g.id],g.bills.toLocaleString("en-US")+" bills and "+g.cases.toLocaleString("en-US")+" cases. "+[
    "New families, July 3–September 11, 2026. Prior descriptive work used this snapshot.",
    "Previously tested families, later checkpoints during the same July–September period.",
    "Earlier 119th evaluation through July 2, 2026. These results informed the study design.",
    "Reused historical evaluation. Results pool cases from Congresses 117 and 118.",
    "New families, September 12–November 26, 2026. Two 14-day targets only.",
    "August 1–December 19 in 2022 and 2024. Two 14-day targets only."][i]]),
  ["Models","Stage and hierarchy","Hierarchy adds partially pooled policy and bill-type effects to the stage model. Policy labels may have been assigned later."],
  ["Models","Core","Hierarchy plus leadership and other priority indicators, recorded activity, coalition history and House floor postings."],
  ["Models","Seasonal and full","Seasonal adds the calendar to Core. Full adds reciprocal cosponsorship to Seasonal. Omission tests refit the remaining terms."],
  ["Models","House notices","304 of 520 weekly paths had XML. A posting must occur on or after introduction and before the checkpoint, ruling out variation at introduction."],
  ["Scoring","Brier and log loss","Brier is mean squared probability error. Log loss penalizes confident mistakes more heavily. Lower is better for both."],
  ["Scoring","Raw support","10 or more cases per outcome and a positive lower 95% bound. Bounds use 10,000 paired family draws without a multiple-test correction."],
  ["Scoring","Timing limit","Two notice gains around 10⁻¹⁸ reflect rounding. Comparisons preserves the raw flags. Stage results excludes both from supported gains."],
  ["Scoring","Brier gain","The reference loss times the displayed scale, less the candidate loss. Positive favors the candidate. A scale of 98% tests a 2% reduction."],
  ["Scoring","Model screen","Requires raw support against the 98% threshold, positive hierarchy loss and no higher log loss. Sparse means fewer than ten in one outcome."],
  ["Scoring","Hits and misses","Hits correctly flag events at 50%. True no counts correct negatives. Recall is hits divided by events. Lift divides top precision by event rate."],
  ["Scoring","Variables","Slope is the coefficient for a standardized input. Mean absolute shift is the average size of the probability change after neutralizing that input."],
  ["Ties","Mutual backing","The sponsor and at least one current cosponsor previously backed one another’s other bills in the same Congress."],
  ["Ties","Reverse within 90 days","The sponsor backed a cosponsor’s other bill 1–90 days before the latter joined. Both comparisons require at least one active cosponsor."],
  ["Ties","Matched cells","Match on Congress, chamber, sponsor party, checkpoint quarter, backer count band and policy. Only cells with both sides contribute."],
  ["Ties","Stall gap","Subtract the control stall rate weighted to the exposed distribution from the exposed rate. The clustered standard error can be too small in thin cells."],
  ["Sources","Protocol","The registered primary question, cohorts, exposures, rules and comparisons."],
  ["Sources","Study scores","Probability scores, confusion counts, family intervals and raw support by cohort and target."],
  ["Sources","Reciprocity","All proxy comparisons, counts and weighted controls."],
  ["Sources","Variables","All fixed-model diagnostics with the original variable names."],
  ["Sources","Subgroups","All subgroup observations, including the policy and mechanism combinations."],
  ["Sources","House schedule","Weekly archive, 216 missing dates and exact item-level timing rules."],
  ["Sources","GovInfo","Official BILLSTATUS bulk files including bill actions, sponsorship and legislative metadata."]
];
const urls=[repo+"research/STAGE_PRIORITY_20261219.md",run+"summary.json",run+"reciprocity.tsv",run+"variables.tsv",run+"strata.tsv",run+"notices.md","https://www.govinfo.gov/bulkdata/BILLSTATUS"];
table("Definitions","How to interpret the priority study",
  "December 19, 2026. The historical evaluation issued no live forecasts. Reciprocal participation cannot establish a bargain.",
  ["Section","Measure or source","Interpretation"],[19,32,158],rows,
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
