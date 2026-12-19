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
const dir = "data/backtest-20261218/policy-workbook", dest = "data/backtest-20261218/Policy comparisons.xlsx";
const src = "docs/operations/runs/2026-12-18-policy-atlas";
fs.mkdirSync(dir, {recursive:true});
const inputs = {
  rates: "6eecb0533deee0c3f989ac97bd1251d1646bb4dd15dd1fbc8446be4a668f6327",
  windows: "bbc6f574b2432a91c829e82e813897cd20422fe3115ea23ec5152085f5d56780",
  "policy-sensitivity": "6275922b250d835624065efe03ba9279201f18aabbd7e102b70d00ba68215f9e"
};
const digest = p => createHash("sha256").update(fs.readFileSync(p)).digest("hex");
for (const [file, hash] of Object.entries(inputs)) assert.equal(digest(path.join(src,file+".tsv")),hash);
const data = JSON.parse(execFileSync(python, ["-B","-c",String.raw`
import csv, json, sys
from pathlib import Path
text = set("dimension parent category stage scope policy direction interval_status".split())
def parse(name):
    with (Path(sys.argv[1]) / (name+".tsv")).open(encoding="utf8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t", strict=True):
            if r.get("dimension", "all") not in ("all", "policy") and r.get("rankable") != "1":
                continue
            yield {k: v if k in text else float(v) if v else None for k,v in r.items()}
print(json.dumps([list(parse(k)) for k in ("rates", "windows", "policy-sensitivity")],allow_nan=False))
`,src],{maxBuffer:8<<20,encoding:"utf8"}));
const [rates,windows,sensitivity] = data;
const grouped = rates.filter(r=>r.rankable), areas = rates.filter(r=>r.dimension==="policy");
const totals = rates.find(r=>r.dimension==="all"), all = sensitivity.filter(r=>r.scope==="all");
const cells = sensitivity.filter(r=>r.scope==="policy"), sum = (a,k)=>a.reduce((s,r)=>s+r[k],0);
assert.deepEqual([areas.length,grouped.length,all.length,cells.length,windows.length],[34,829,9,267,276]);
for (const k of ["n","movement_events","origin_events","both_events","law_events","stop_no_movement","stop_before_passage","stop_one_chamber","stop_both_no_law"]) assert.equal(sum(areas,k),totals[k]);
assert.deepEqual([totals.n,totals.law_events,sum(all,"n_pooled"),sum(all,"events_pooled")],[56606,1377,76379,4758]);
const win = new Map(windows.map(r=>[r.stage+"/"+(r.dimension==="all"?"All areas":r.category),r]));
for (const s of sensitivity) {
  const w=win.get(s.stage+"/"+s.policy);
  assert(w && s.n_pooled===w.n && s.events_pooled===w.events && Math.abs(s.full_brier_pooled-w.model_brier)<1e-10);
}
for (const s of all) {
  const parts=cells.filter(r=>r.stage===s.stage);
  for (const k of ["n_pooled","events_pooled","n_117","n_118"]) assert.equal(sum(parts,k),s[k]);
}
const labels={intro_next:"Introduction to activity",committee_next:"Committee to floor or passage",
  floor:"Floor to origin passage",first:"First to second passage",second:"Both chambers to law",
  resolve:"Resolving differences to law",intro:"Introduction to origin passage",
  committee:"Committee to origin passage",day30:"Day 30 to origin passage"};
const kinds={policy:"Policy",bill_type:"Mechanism",industry:"Domain",sector:"Sector",
  referral:"Initial committee",topic:"Topic",policy_type:"Policy and mechanism",policy_topic:"Policy and topic"};
const byRate=(a,b)=>b.law_rate-a.law_rate || a.category.localeCompare(b.category,"en");
areas.sort((a,b)=>b.rankable-a.rankable || byRate(a,b));
grouped.sort((a,b)=>Object.keys(kinds).indexOf(a.dimension)-Object.keys(kinds).indexOf(b.dimension) || byRate(a,b));
const book=Workbook.create(), specs=[], ink="#233B50", blue="#336B87", font="Helvetica Neue";
const count="#,##0", pct="0.00%", loss="0.0000000", diff="+0.0000000;-0.0000000;0.0000000";
const gap='+0.00" pp";-0.00" pp";0.00" pp"';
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
  if(freeze){sheet.freezePanes.freezeRows(7);sheet.freezePanes.freezeColumns(freeze+1);}
  for(const [ref] of opt.links||[]) get(ref).format.font={name:font,size:10,color:blue,underline:"single"};
  specs.push({name,last,end,freeze,role:opt.role||"output",filter:opt.filter!==false,links:opt.links||[],
    checks:rows.map((r,i)=>[i+8,r]),calculated:[],headers,formulas:Object.keys(opt.formulas||{})});
  return sheet;
}
const historical = r=>[r.n,r.movement_events,r.movement_rate,r.origin_events,r.origin_rate,
  r.both_events,r.both_rate,r.law_events,r.law_rate,r.law_expected,100*r.law_gap];
const histHead=["Bills","Moved","Move %","Origin","Origin %","Both","Both %","Laws","Law %","Mix rate","Law gap"];
const hWidths=[13,13,14,12,14,12,13,12,13,14,16];
const area=table("Policy areas","Which bills became law by policy area?",
  "Congresses 115–118. Of 56,606 introduced bills, 1,377 became law. Rates use all bills in the row. The law gap adjusts for timing and chamber.",
  ["Policy area",...histHead,"95% low","95% high","Screen"],[45,...hWidths,14,14,14],
  areas.map(r=>[r.category,...historical(r),r.law_low,r.law_high,r.rankable?"Include":"Exclude"]),
  {fmt:{C:count,D:count,E:pct,F:count,G:pct,H:count,I:pct,J:count,K:pct,L:pct,M:gap,N:pct,O:pct},
   formulas:{E:ratio("D","C"),G:ratio("F","C"),I:ratio("H","C"),K:ratio("J","C"),M:i=>"=(K"+i+"-L"+i+")*100"},
   accent:["K"],compare:["M"]});
area.getRange("B43").values=[["All policy areas"]];
for(const k of "CDFHJ") area.getRange(k+"43").formulas=[["=SUM("+k+"8:"+k+"41)"]];
for(const [k,num] of [["E","D"],["G","F"],["I","H"],["K","J"]]){
  area.getRange(k+"43").formulas=[[ratio(num,"C")(43)]];
  area.getRange(k+"43").setNumberFormat(pct);
}
for (const k of "CDFHJ") area.getRange(k+"43").setNumberFormat(count);
area.getRange("B43:K43").format.font={name:font,size:10,bold:true,color:ink};
area.getRange("B43:K43").format.borders={top:{style:"thin",color:"#89ACBD"}};
area.getRange("B43:K43").format.rowHeight=14;
area.getRange("C43:K43").format.horizontalAlignment="right";
table("Categories","Historical outcomes for groups meeting the ranking criteria",
  "Filter one dimension at a time. Topics and initial committees overlap. Each group has at least 200 bills, 30 in each Congress and 100 bill families.",
  ["Dimension","Category","Parent","Families",...histHead],[27,66,43,14,...hWidths],
  grouped.map(r=>[kinds[r.dimension],r.category,r.parent||null,r.families,...historical(r)]),
  {freeze:2,fmt:{E:count,F:count,G:count,H:pct,I:count,J:pct,K:count,L:pct,M:count,N:pct,O:pct,P:gap},
   formulas:{H:ratio("G","F"),J:ratio("I","F"),L:ratio("K","F"),N:ratio("M","F"),P:i=>"=(N"+i+"-O"+i+")*100"},
   accent:["N"],compare:["P"]});
const stageRows=all.map(r=>[labels[r.stage],r.n_pooled,r.events_pooled,r.events_pooled/r.n_pooled,
  r.full_brier_equal,r.policy_brier_equal,r.delta_equal,r.low,r.high,r.delta_117,r.delta_118,r.delta_pooled]);
table("Held-out stages","Did adding policy improve 90-day predictions?",
  "Congresses 117–118. Positive values favor adding policy. Four of nine gains were positive. All four of their 95% intervals included zero.",
  ["Checkpoint and outcome","Cases","Events","Rate","Full Brier","With policy","Gain","95% low","95% high","117 gain","118 gain","Pooled gain"],
  [35,13,13,13,16,17,17,17,17,17,17,18],stageRows,
  {freeze:0,filter:false,color:blue,fmt:{C:count,D:count,E:pct,F:loss,G:loss,H:diff,I:diff,J:diff,K:diff,L:diff,M:diff},
   formulas:{E:ratio("D","C"),H:i=>"=F"+i+"-G"+i},compare:["H"]});
const sub=cells.map(r=>win.get(r.stage+"/"+r.policy));
table("Policy windows","Recorded and expected events by policy area over 90 days",
  "Filter to one outcome. Expected counts sum individual forecasts. Pooled scores weight each held-out case equally. Lower Brier error is better.",
  ["Policy area","Checkpoint and outcome","Cases","Events","Rate","Ref. expected","Full expected","Ref. Brier","Full Brier","Misses","False alarms"],
  [45,35,13,13,13,19,19,16,16,13,17],
  sub.map(r=>[r.category,labels[r.stage],r.n,r.events,r.rate,r.reference_expected,r.model_expected,
    r.reference_brier,r.model_brier,r.misses,r.false_alarms]),
  {freeze:2,color:blue,fmt:{D:count,E:count,F:pct,G:"#,##0.00",H:"#,##0.00",I:loss,J:loss,K:count,L:count},
   formulas:{F:ratio("E","D")},accent:["F"]});
table("Policy test","How prediction error changed when policy was added",
  "Each Congress gets equal weight. Positive gain favors policy. Missing periods leave 33 gains blank. Only 30 cells met the interval criteria.",
  ["Policy area","Checkpoint and outcome","Cases","Families","117 cases","118 cases","Full Brier","With policy","Gain","95% low","95% high","117 gain","118 gain","Pooled gain","Across periods"],
  [45,35,13,14,14,14,16,16,17,17,17,17,17,18,23],
  cells.map(r=>[r.policy,labels[r.stage],r.n_pooled,r.families_pooled,r.n_117,r.n_118,
    r.full_brier_equal,r.policy_brier_equal,r.delta_equal,r.low,r.high,r.delta_117,r.delta_118,r.delta_pooled,r.direction]),
  {freeze:2,color:blue,fmt:{D:count,E:count,F:count,G:count,H:loss,I:loss,J:diff,K:diff,L:diff,M:diff,N:diff,O:diff},
   formulas:{J:(i,r)=>r[7]===null?null:"=H"+i+"-I"+i},compare:["J"]});
const repo="https://github.com/Jhsiehm/Momentum/blob/codex/passage90-foundation/docs/";
const rows=[
  ["Historical bills","Population","56,626 H.R. and S. records in Congresses 115–118, less 20 reserved numbers. Each bill counts once per group."],
  ["Historical bills","Moved","The bill had substantive committee work, reached floor consideration or passed a chamber."],
  ["Historical bills","Origin and both","Origin means passage in the introducing chamber. Both counts bills that passed the House and Senate."],
  ["Historical bills","Law","A recorded enactment of the same bill includes signatures after adjournment. Provisions in other bills are untracked."],
  ["Historical bills","No recorded movement","47,809 bills had no qualifying movement. Another 4,573 showed activity without passage."],
  ["Historical bills","After passage","2,820 stopped after one chamber. Another 27 passed both without law. The record alone cannot identify why."],
  ["Historical bills","Screen","At least 200 bills, 30 in each Congress and 100 proxy families. Missing, other, mixed and general groups are excluded."],
  ["Historical bills","Mix rate and law gap","Mix rate uses each group’s distribution by Congress, origin and quarter. Gap is law rate minus mix rate in percentage points."],
  ["Historical bills","95% bounds","The policy sheet shows bill-level Wilson intervals on law rates. Related bills can make these appear too precise."],
  ["Classification","Policy and topic","Current official labels may postdate legislative action. One bill can have many topics or initial committee referrals."],
  ["Classification","Mechanism","The proposed action comes from the official introduced title. Initial committee codes identify panels on that date."],
  ["Classification","Domain and sector","Domain maps policy to a broad field. Sector uses title and subject clues. Neither measures commercial exposure."],
  ["Classification","Parent","Sector rows identify the parent domain. Policy and mechanism or topic rows identify the parent policy."],
  ["Classification","Coverage","The sample covered 29 mechanisms, 24 domains and 39 of 147 specific sectors. It deliberately included fallback cases."],
  ["Classification","Label review","Among 55 reviewed bills, five had a wrong assignment, eight an ambiguous one and two a missed detail."],
  ["Held-out data","Scope","Models trained on 115–116 and tested on 117–118. The 76,379 cases cover 23,312 distinct bills across nine outcomes."],
  ["Held-out data","Window","From the day after each checkpoint through day 90. Same-day advances and insufficient follow-up are excluded."],
  ["Held-out data","Day 30","The day-30 check excludes original-chamber passage before or on day 30 and on day 120 after introduction."],
  ["Held-out data","Missing combinations","267 of 306 policy and outcome combinations had cases. The remaining 39 have no rows. Missing rates are undefined."],
  ["Held-out data","Reference and full","The reference uses smoothed historical rates. The full model uses structured information recorded by the checkpoint."],
  ["Held-out data","Misses and false alarms","At a 50% cutoff, misses are events predicted below it. False alarms are forecasts at or above it without an event."],
  ["Held-out data","Brier error","Mean squared error of forecast probabilities against recorded outcomes. Unrecorded events count as zero."],
  ["Policy test","Gain","Full-model Brier minus Brier with policy. The primary gain averages both Congresses equally. Pooled gain weights cases."],
  ["Policy test","95% bounds","Pointwise intervals use 10,000 resamples of bill families. Comparing many groups can generate chance differences."],
  ["Policy test","Interval criteria","Each Congress needs 100 cases, 50 families, 10 events and 10 non-events. Blank intervals did not meet these criteria."],
  ["Policy test","Limits","Family links are approximate. These retrospective comparisons do not establish causal effects or live forecast accuracy."],
  ["Sources","GovInfo BILLSTATUS","Official bill metadata and legislative actions used in the December 18, 2026 study."],
  ["Sources","Historical comparisons","Research protocol, classification rules and ranking criteria."],
  ["Sources","Backtest protocol","Checkpoints, proxy outcomes, family exclusions, reference and model definitions."],
  ["Sources","Review evidence","Individual judgments, missing labels and sampling rules for all 55 reviewed bills."],
  ["Sources","Policy comparison","Observed changes in Brier error, subgroup coverage and interval calculations."]
];
const urls=["https://www.govinfo.gov/bulkdata/BILLSTATUS",repo+"research/STAGE_POLICY_ATLAS_20261218.md",
  repo+"research/STAGE_PROXY_BACKTEST_V1.md",repo+"operations/runs/2026-12-18-policy-atlas/label-review.md",
  repo+"operations/runs/2026-12-18-policy-atlas/sensitivity.md"];
table("Definitions","How to read the comparisons",
  "Historical outcomes cover the entire Congress. The prediction tables cover only eligible 90-day windows in the later two Congresses.",
  ["Section","Measure or source","Interpretation"],[24,29,120],rows,
  {color:blue,freeze:1,links:urls.map((url,i)=>["C"+(rows.length+8-urls.length+i),url])});
book.recalculate();
for(const s of specs){
  const sample=await book.inspect({kind:"region",sheetId:s.name,range:"B7:F9",maxChars:400});
  console.log(s.name,sample.ndjson);
  const image=await book.render({sheetName:s.name,range:"A1:"+s.last+(s.name==="Definitions"?s.end:Math.min(s.end,17)),scale:1,format:"png"});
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
        if ix==1:
            for col,v in zip("CDEFGHIJK",[56606,8797,8797/56606,4224,4224/56606,1404,1404/56606,1377,1377/56606]):
                check_equal(cells[col+"43"].findtext(MAIN+"v"),v,col+"43")
run("check_style","--middle",*roles,*rules)
run("check_formulas")
run("check_worksheet_order")
`;
execFileSync(python,["-B","-c",finish,specFile,raw,dest,tools],{stdio:"inherit"});
console.log("Saved",dest,digest(dest));
