// Run with the workspace artifact-tool runtime from the repository root.
import { Workbook, SpreadsheetFile } from "@oai/artifact-tool";
import fs from "node:fs";
import path from "node:path";

const base="data/stage-study/", dest=base+"display/", which=process.argv[2];
if(!["analysis","ledger","members"].includes(which)) throw Error("Expected analysis, ledger or members");
const load=file=>JSON.parse(fs.readFileSync(file,"utf8")), data=file=>load(base+file+".json");
const casebook=load("docs/operations/runs/2026-12-18-stage-examples.json");
const findings=data("final/findings"), rates=data("assoc/rates"), summary=data("assoc/summary");
const roster=load("docs/operations/runs/2026-12-18-stage-parties.json");
const names={intro:"Introduced",committee:"Committee work",floor:"Floor consideration",
  first:"Passed one chamber",second:"Passed both chambers",resolve:"Resolving differences",
  house:"Passed House",senate:"Passed Senate"};
const stages=Object.keys(names), milestones=stages.slice(0,6);
const targets={intro:"First passage",committee:"First passage",floor:"First passage",first:"Second passage",second:"Own bill became law",resolve:"Own bill became law"};
const wb=Workbook.create(), specs=[], font="Helvetica Neue", ink="#233B50", blue="#336B87";
const col=i=>String.fromCharCode(i+66);
const count="#,##0", percent="0.00%", day="mmm d, yyyy", dec="0.000000";
const date=d=>d?Date.parse(d.slice(0,10)+"T00:00:00Z")/86400000+25569:null;
const ratio=(n,d)=>i=>'=IFERROR('+n+i+'/'+d+i+',"n.a.")';
const text=(v,n=90)=>v?.length>n?v.slice(0,n-1).replace(/\s+\S*$/,"")+"…":v;
const fmt=(r,bold=false,color=ink,size=10)=>r.format.font={name:font,size,bold,color};
function table(name,title,note,head,widths,rows,options={}){
  const {formats={},formulas={},links=[],freeze=1,role="input",wrap=[],preview=6,filter=true}=options;
  const s=wb.worksheets.add(name), last=col(head.length-1), end=rows.length+7;
  const at=x=>s.getRange(x);
  if(rows.some(r=>r.length!==head.length)||widths.length!==head.length) throw Error(name);
  s.showGridLines=false;
  s.tabColor=role==="output"?ink:blue;
  let area=at("B2:"+last+end);
  fmt(area,false,"#243541");
  area.format.verticalAlignment="center";
  area.format.rowHeight=14;
  widths.forEach((w,i)=>at(col(i)+"2").format.columnWidth=w);
  at("A2").format.columnWidth=2.83203125;
  at("B2").values=[[title]];fmt(at("B2"),true,ink,14);
  at("B2:"+last+"2").format.borders={bottom:{style:"thin",color:"#A9C6D4"}};
  at("B2").format.rowHeight=22;
  at("B3").values=[[name]];fmt(at("B3"),false,blue);
  at("B5").values=[[note]];at("B5").format.font={name:font,size:10,italic:true,color:"#344D60"};
  at("B6").format.rowHeight=6;
  at("A7").values=[["x"]];fmt(at("A7"),false,"#B6C8D1");
  const band=at("B7:"+last+"7");band.values=[head];band.format.fill="#F2F2F2";
  fmt(band,true,ink);band.format.horizontalAlignment="center";
  const body=at("B8:"+last+end);
  body.values=rows;
  for(const [k,fn] of Object.entries(formulas)) at(k+"8:"+k+end).formulas=rows.map((_,i)=>[fn(i+8)]);
  for(const [k,f] of Object.entries(formats)){const r=at(k+"8:"+k+end);r.setNumberFormat(f);r.format.horizontalAlignment="right";}
  const heights=[];
  if(wrap.length){
    for(const k of wrap) at(k+"8:"+k+end).format.wrapText=true;
    for(let i=0;i<rows.length;i++){
      const lines=Math.max(1,...wrap.map(k=>{
        const j=k.charCodeAt(0)-66;
        const chars=Math.max(8,Math.floor(widths[j]*0.94));
        let n=1, len=0;
        for(const word of String(rows[i][j]??"").split(" ")){
          if(len&&len+word.length>chars){ n++;len=0; }
          len+=word.length+1;
        }return n;
      }));
      heights.push(lines===1?14:Math.min(400,lines*15));
    }
    for(let i=0;i<heights.length;){
      let j=i+1;while(j<heights.length&&heights[j]===heights[i]) j++;
      if(heights[i]>14) at("B"+(8+i)+":B"+(7+j)).format.rowHeight=heights[i];
      i=j;
    }
  }
  for(const key of new Set(links.map(([cell])=>cell[0]))){
    const a=at(key+"8:"+key+end);
    a.format.font={name:font,size:10,color:blue,underline:"single"};
  }
  if(freeze){s.freezePanes.freezeRows(7);s.freezePanes.freezeColumns(freeze+1);}
  specs.push({name,last,end,links,role,filter,freeze,heights,preview:col(Math.min(head.length,preview)-1),
    checks:[0,Math.floor(rows.length/2),rows.length-1].map(i=>[i+8,rows[i]]),formats,calculated:Object.keys(formulas)});
  console.log(name,rows.length);
  return s;
}
const sorted=r=>r.sort((a,b)=>(a.period==="All"?0:+a.period)-(b.period==="All"?0:+b.period)||
    milestones.indexOf(a.stage)-milestones.indexOf(b.stage)||a.variable.localeCompare(b.variable)||a.level.localeCompare(b.level));
const first=(c,k,v)=>rates.find(r=>r.stage==="intro"&&r.period===c&&r.variable===k&&r.level===v);
const panelRows=[];
for(const panel of ["Latest","Completed"])for(const stage of stages){
  const x=findings[panel][stage], d=x.disposition;
  panelRows.push([panel,names[stage],date(x.earliest),date(x.latest),x.n,x.reached.first,x.reached.second,
      x.enacted,d.Open||0,d["Failed passage vote"]||0,d["Veto recorded"]||0,d["No law recorded"]||0,
      x.missing.policy,x.missing.subjects,x.source.BICAM||0]);
}
if(which==="ledger"){
  const b=data("final/bills"), rows=Object.values(b).sort((a,b)=>b.congress-a.congress||a.id.localeCompare(b.id));
  const m=data("final/memberships");
  table("Stage log","First date each bill reached a milestone",
    "Select Latest or Completed, then a stage. Each list has 1,000 distinct bills. A bill can appear in several lists.",
    ["Panel","Stage reached","Rank","Bill ID","First date","Origin","Furthest stage","Outcome","Policy area","Subject index","Source"],
    [17,30,12,20,20,15,30,26,43,47,16],m.map(x=>{const r=b[x.id];return [x.panel,names[x.stage],x.rank,r.id,date(x.date),r.chamber,names[r.last_stage],r.disposition,r.policy||"Unassigned",r.focus||"Unassigned",r.source]}),
    {formats:{D:count,F:day},freeze:4,wrap:["J","K"],preview:7});
  table("Bill index","Committee and topic index for unique bills",
    "Select the bill ID to see all actions. The subject index shows the least frequent assigned term. A title excerpt helps identify untagged bills.",
    ["Bill ID","Origin","Policy area","Subject index","Title excerpt","All committees","All subcommittees","Sponsor","Party","Source","Flags"],
    [22,14,39,45,68,64,65,48,13,16,44],
    rows.map(r=>[r.id,r.chamber,r.policy||"Unassigned",r.focus||"Unassigned",text(r.title,150),
      r.committees.join(" / ")||"Unassigned",(r.subcommittees||[]).join(" / ")||"None listed",r.sponsor_name||"Unavailable",r.party||"—",r.source,r.flags.join(", ")||null]),
    {links:rows.map((r,i)=>["B"+(i+8),r.url]),wrap:["D","E","F","G","H","I","L"],preview:5});
  table("Milestones","Debate, passage, votes and enactment by bill",
    "Dates mark the first recorded event. Blank means no qualifying date. A failed vote can precede later passage. A veto can be overridden.",
    ["Bill ID","Introduced","Committee","Floor","House passed","Senate passed","Differences","House failure","Senate failure","Veto","Law","Outcome","Last action date"],
    [22,19,19,19,21,21,20,21,21,19,19,26,23],
    rows.map(r=>[r.id,...["intro","committee","floor","house","senate","resolve","failed_house","failed_senate","veto","law"].map(k=>date(r[k])),r.disposition,date(r.latest_date)]),
    {formats:Object.fromEntries("CDEFGHIJKLN".split("").map(c=>[c,day])),preview:7});
  const g=data("final/groups");
  table("Categories","Bills by committee, policy and legislative subject",
    "Select one panel and stage. Multiple committees and subjects can apply to one bill. Their counts overlap.",
    ["Panel","Stage","Category","Name","Bills","One chamber or more","Both chambers","Became law"],
    [17,30,23,72,13,29,23,20],g.map(x=>[x.panel,names[x.stage],x.field,x.name,x.n,x.first,x.second,x.enacted]),
    {formats:{F:count,G:count,H:count,I:count},freeze:2,wrap:["E"],preview:5});
}else if(which==="analysis"){
  const overview=milestones.map(k=>{
    const row=rates.find(x=>x.period==="All"&&x.variable==="All"&&x.stage===k);
    const disp=summary.dispositions.filter(r=>r.stage===k);
    const total=key=>disp.reduce((a,r)=>a+(r[key]||0),0);
    return [names[k],targets[k],row.events,row.n,null,row.low,row.high,total("same day"),total("advanced already"),total("short window")];
  });
  table("Advancement","How often did bills advance within 90 days?",
    "Congresses 115–118. Each window starts after the first milestone day. Same-day advances and short windows are excluded.",
    ["Starting point","Next outcome","Events","Eligible","Rate","95% low","95% high","Same day","Already past","Too late"],
    [30,27,14,14,14,15,15,16,19,15],overview,
    {formats:{D:count,E:count,F:percent,G:percent,H:percent,I:count,J:count,K:count},formulas:{F:ratio("D","E")},freeze:0,role:"output",filter:false,preview:10});
  const s=wb.worksheets.getItem("Advancement");
  const main=[["Chair sponsor","Yes","chair","Yes"],["Chair sponsor","No","chair","No"],["Chair sponsor","Unknown","chair","Unknown"],
    ["Sponsor alignment","Majority","alignment","Majority"],["Sponsor alignment","Minority","alignment","Minority"],
    ["Introduced in","January","month","01"],["Introduced in","August","month","08"]];
  const block=s.getRange("B16:K26");fmt(block);block.format.rowHeight=14;
  s.getRange("A16").values=[["x"]];fmt(s.getRange("A16"),false,"#B6C8D1");
  s.getRange("B16").values=[["First passage within 90 days of introduction"]];fmt(s.getRange("B16"),true);
  const b=s.getRange("B18:H18");b.values=[["Factor","Group","Events","Eligible","Rate","95% low","95% high"]];fmt(b,true);b.format.fill="#F2F2F2";b.format.horizontalAlignment="center";
  s.getRange("B19:H25").values=main.map(([label,level,k,v])=>{const r=first("All",k,v);return [label,level,r.events,r.n,null,r.low,r.high]});
  s.getRange("F19:F25").formulas=main.map((_,i)=>[ratio("D","E")(i+19)]);
  s.getRange("D19:E25").setNumberFormat(count);s.getRange("F19:H25").setNumberFormat(percent);
  for(const [i,txt] of [[28,"Chair sponsorship remained associated with passage after matching on party, chamber, Congress, session year and policy."],
    [29,"The chair comparison and party splits are on separate tabs. See Methods for selection limits and the scope of the estimates."],
    [30,"Momentum has no eligible passage forecasts to score. The rates above describe recorded historical events."]]){
    const a=s.getRange("B"+i);a.values=[[txt]];fmt(a,i===30);a.format.rowHeight=15;
  }
  specs[0].renderEnd=30;
  const analogous=data("assoc/analogs");
  table("Examples","Five bills at each stage of the 119th Congress",
    "The evidence date supports the example. Select a bill number for its Congress.gov action history. These examples were chosen for clarity.",
    ["Bill","Stage","Evidence date","What happened","Policy area","Specific subject","Committees","Sponsor","Full title","Latest action date"],
    [19,31,21,59,40,43,62,47,81,24],
    casebook.map((x,i)=>[x.bill,x.stage,date(x.stage_date),x.readout,x.policy,x.topic,x.committees,analogous[i].sponsor,x.title,date(x.latest_date)]),
    {links:casebook.map((x,i)=>["B"+(i+8),x.actions_url]),formats:{D:day,K:day},wrap:["E","F","G","H","I","J"],preview:5});
  table("Stage trends","Latest 1,000 bills to reach each stage",
    "Latest includes the open 119th Congress. Completed stops at the 118th. The counts overlap. A first passage can precede committee work.",
    ["Panel","Milestone","From","Through","Bills","Passed one or more","Passed both","Laws","Open","Failed vote","Veto","Other nonlaws","No policy","No subject","BICAM"],
    [17,30,20,20,13,26,20,13,13,18,12,21,16,18,14],panelRows,
    {formats:{D:day,E:day,...Object.fromEntries("FGHIJKLMNOP".split("").map(c=>[c,count]))},freeze:2,preview:9});
  table("Last stage","Where bills stopped in completed Congresses",
    "Each row covers a separate 1,000-bill list. Only bills without an enacted law enter the stage columns. A last action cannot establish motive.",
    ["Cohort","Without law","Introduction","Committee","Floor","One chamber","Both chambers","Differences","Check total"],
    [31,19,20,18,14,21,23,18,18],stages.map(k=>{const x=findings.Completed[k];return [names[k],x.n-x.enacted,...milestones.map(i=>x.last_without_law[i]||0),null]}),
    {formats:Object.fromEntries("CDEFGHIJ".split("").map(c=>[c,count])),formulas:{J:i=>"=SUM(D"+i+":I"+i+")"},role:"output",freeze:0,filter:false,preview:9});
  const labels={chair:"Chair of assigned panel",alignment:"Origin majority",other_alignment:"Other chamber majority",
    control:"House and Senate control",party:"Sponsor party",session:"Session year",month:"Month",quarter:"Quarter",chamber:"Origin"};
  const alias=k=>labels[k]||k[0].toUpperCase()+k.slice(1);
  const groups=(tab,title,note,subset,detail=false)=>{
    const a=sorted(subset);
    table(tab,title,note,["Congress","Variable","Category","Events","Eligible","Rate","95% low","95% high"],
       [17,34,detail?69:43,15,15,15,16,16],a.map(r=>[r.period,alias(r.variable),r.level,r.events,r.n,null,r.low,r.high]),
       {formats:{E:count,F:count,G:percent,H:percent,I:percent},formulas:{G:ratio("E","F")},freeze:2,wrap:["D"],preview:8});
  };
  const starts=rates.filter(r=>r.stage==="intro");
  groups("Politics","First passage by party and control within 90 days",
    "Majority refers to the sponsor’s party in the chamber of origin unless specified. H and S give House and Senate control at introduction.",
    starts.filter(r=>/^(party|alignment|chamber$|control|other_alignment|chair|All)/.test(r.variable)));
  const compareRows=["All","115","116","117","118"].map(c=>{const m=summary.matched[c];return [c,m.matched,m.unmatched,m.hits,null,m.peers,m.peer_expected,null,null]});
  table("Chair comparison","Chair sponsors and comparable nonchair sponsors",
    "The peer rate weights each stratum by its number of matched chair bills. Peers share party, chamber, Congress, session year and policy.",
    ["Congress","Matched chairs","Unmatched","Chair events","Chair rate","Peer bills","Expected events","Peer rate","Gap in pts"],
    [18,23,18,20,17,17,24,16,19],compareRows,
    {formats:{C:count,D:count,E:count,F:percent,G:count,H:"0.00",I:percent,J:"0.00"},formulas:{F:ratio("E","C"),I:ratio("H","C"),J:i=>"=(F"+i+"-I"+i+")*100"},role:"output",freeze:0,filter:false,preview:9});
  groups("Season","First passage by time of introduction within 90 days",
    "Month 01 is January. Year 1 and Year 2 refer to the two years of each Congress. Few final-quarter bills have a full window in Year 2.",
    starts.filter(r=>/^(month|session|quarter)/.test(r.variable)));
  const plainTsv=(file,n)=>fs.readFileSync(file,"utf8").trimEnd().split("\n").slice(1).map(x=>{
    const fields=x.split("\t"); if(fields.length!==n||x.includes('"'))throw Error(file);return fields;
  });
  const checks=plainTsv("docs/operations/runs/2026-12-18-stage-cases/member-match.tsv",14);
  table("Member comparison","Sponsor history after matching comparable bills",
    "Earlier passage compares at least 10% with zero. Party agreement compares at least 95% with below 90%. The lower group is reweighted.",
    ["Prior measure","Congress","High events","High bills","High rate","Peer rate","Gap in pts","Peer bills","Peer events","Unmatched high","Unmatched low","Other groups","Shared strata"],
    [26,16,19,16,16,16,16,17,19,23,23,20,22],
    checks.map(r=>[r[0]==="agreement"?"Party agreement":"Earlier passage",r[1],+r[6],+r[5],null,+r[12],null,+r[8],+r[9],+r[7],+r[10],+r[2],+r[4]]),
    {formats:{D:count,E:count,F:percent,G:percent,H:"0.00",I:count,J:count,K:count,L:count,M:count,N:count},
     formulas:{F:ratio("D","E"),H:i=>"=(F"+i+"-G"+i+")*100"},role:"output",freeze:2,preview:8});
  groups("Policy","First passage by policy area within 90 days",
    "Policy reflects the latest CRS classification. The majority split uses the sponsor’s party in the chamber of origin.",
    starts.filter(r=>r.variable.startsWith("policy")),true);
  groups("Referrals","First passage by committee within 90 days",
    "Codes identify origin committees listed for referral or original reporting on introduction day. Multiple committees can count the same bill.",
    starts.filter(r=>r.variable==="initial committee").map(r=>({...r,level:committeeName(r.level)})),true);
  const attention=Object.entries(findings.priority).flatMap(([c,v])=>v.groups.map(g=>[c,g.chamber,{committee:"Substantive committee work",bipartisan:"Opposite-party cosponsor",calendar:"Calendar placement"}[g.signal],g.value,g.events,g.n,null]));
  table("Day 30","Procedural attention by day 30 and subsequent passage",
    "First passage after day 30 and before day 120. Exact boundary dates are excluded. No means the signal was absent from the record.",
    ["Congress","Origin","Signal by day 30","Recorded","Events","At risk","Rate"],[18,17,43,17,17,17,16],
    attention,{formats:{F:count,G:count,H:percent},formulas:{H:ratio("F","G")},preview:7});
  table("Historical peers","Historical comparisons for the 30 examples",
    "Peers share a stage, origin and policy. Rates start at stage entry. They do not account for time already spent waiting or a failed vote.",
    ["Example","Stage","Outcome","Peer events","Peers","Peer rate","95% low","95% high","Origin events","Origin bills","Origin rate","Origin and policy"],
    [17,29,26,18,13,16,15,16,19,18,17,56],
    analogous.map((x,i)=>[casebook[i].bill,names[x.stage],targets[x.stage],x.matched.events,x.matched.n,null,x.matched.low,x.matched.high,x.chamber.events,x.chamber.n,null,x.level]),
    {formats:{E:count,F:count,G:percent,H:percent,I:percent,J:count,K:count,L:percent},formulas:{G:ratio("E","F"),L:ratio("J","K")},wrap:["M"],preview:8});
  const parties=Object.entries(roster).flatMap(([c,p])=>[p.House,p.Senate].map((r,i)=>[+c,i?"Senate":"House",r.D,r.R,r.other,r.vacant,r.majority,
     i?(c==="117"?"From Jan 20, 2021":"Organizing division"):"Initial election results",i?"Senate history":"House history"]));
  parties.splice(5,0,[117,"Senate",46,51,2,1,"R","Jan 3–19, 2021","Senate history"]);
  table("Seats","Party composition and chamber control",
    "Counts exclude delegates. Independents caucusing with Democrats count under Other. A vice-presidential tie break can determine control.",
    ["Congress","Chamber","Democrats","Republicans","Other","Unfilled","Control","Basis","Source"],
    [17,17,19,21,14,14,15,32,22],parties,{links:parties.map((r,i)=>["J"+(8+i),r[1]==="House"?"https://history.house.gov/Institution/Party-Divisions/Party-Divisions/":"https://www.senate.gov/about/parties-leadership/party-division.shtml"]),preview:9});
  const perf=data("performance"), models={context:"Context",milestone:"Action milestone",baseline:"Milestone and chamber",rate:"Training rate"};
  table("Model audit","Earlier enactment results for comparison",
    "No passage pairs were available. These day-180 results cover enactment only. Lower Brier and log loss are better. The top 20 were selected after scoring.",
    ["Congress","Model","Bills","Laws","Brier","Log loss","Top 20 hits","Precision","Recall"],
    [17,32,14,14,18,18,18,17,17],Object.entries(perf.periods).flatMap(([c,v])=>Object.entries(models).map(([key,label])=>{
      const m=v.arms[key];return [+c,label,v.n,v.events,m.brier,m.log_loss,m.top20.hits,null,null]})),
    {formats:{D:count,E:count,F:dec,G:dec,H:count,I:percent,J:percent},formulas:{I:i=>"=H"+i+"/20",J:ratio("H","E")},role:"output",freeze:0,filter:false,preview:9});
  const today=plainTsv("data/stage-votes/supplement/dec18.tsv",14);
  table("Dec 18 votes","Senate supplement for December 18, 2026",
    "H.R. 11270 passed the Senate after the bulk snapshot. The later nomination votes are separate. This supplement does not change the frozen lists.",
    ["Roll","Member","Party","State","Position","Question","Bioguide","Bill ID","Date"],
    [13,38,13,13,19,66,19,20,21],today.map(r=>[+r[3],r[6],r[7],r[8],r[9],r[10],r[4],r[12]||null,date(r[0])]),
    {links:today.map((r,i)=>["B"+(i+8),r[13]]),formats:{J:day},wrap:["C","G"],preview:6});
  const notes=[
    ["Scope","H.R. and S. bills only. The latest official archives were retrieved on December 18, 2026, Eastern time."],
    ["Status and ranking","First stage date descending, then bill ID ascending. Later success does not remove a bill from an earlier list."],
    ["Current Congress","Open means no law was recorded yet in Congress 119. Bills without further action can still move."],
    ["Completed lists","Each stage has its own most recent 1,000 entries through Congress 118. Late introductions have little time left."],
    ["First passage","For H.R. bills, the House must pass the bill. For S. bills, the Senate must pass it. Another vehicle is separate."],
    ["Differences","Both chambers passed the bill and a coded exchange followed. Two example motions have only floor codes."],
    ["Historical sources","The two differences lists include older BICAM data. Some action histories are incomplete."],
    ["Committee work","A hearing, markup, forwarding or report counts. Referral alone does not. Work before introduction is excluded."],
    ["Floor","Debate, consideration, proceeding motions or passage decisions count. A calendar entry alone does not."],
    ["Clock","For 115–118, count from the next calendar day through day 90. Remove same-day advances and incomplete windows."],
    ["Chair","Match the sponsor to a standing committee chair on an initial referral. Unknown includes uncovered dates or panels."],
    ["Matching","Compare only groups with both chair and other sponsors. Weight the peer rate by chair counts within each group."],
    ["Member comparison","Match Congress, chamber, party, control, session year, quarter, policy, chair status and the other prior measure. The peer rate weights each group by the number of high-group bills. See Members and votes for the raw rates."],
    ["Timing of sources","The stage archive and Voteview end no later than December 17. The December 18 supplement is separate. Roll 317 shows Senate passage of H.R. 11270 by 88–9. Individual records for roll 328 were unavailable at review."],
    ["Uncertainty","Wilson intervals illustrate uncertainty in each rate. Bills share families and sponsors, and groups overlap."],
    ["Inference","These counts cannot isolate the effect of a chair, party control, timing or leaders’ priorities. Associations can shift."],
    ["Peer sample","A small group can show 100% after one event. A rate marked n.a. has no eligible peers. Origin counts omit policy matching."],
    ["Last stage","The highest coded milestone does not prove why work stopped or whether the same proposal passed in another bill."],
    ["Source gaps","The latest introduction list lacks subjects for 990 bills and policy areas for 491. The ledger keeps these unassigned."],
    ["Model audit","The earlier model used historical cases already examined during development. No new passage model was fitted or tested."]
  ];
  table("Methods","Definitions and limits of the historical comparisons","Use the separate bill ledger to inspect individual records and category counts.",
    ["Term","Interpretation"],[32,105],notes,{freeze:0,role:"support",filter:false,wrap:["C"],preview:2});
}else{
  const history=file=>data("voting2/"+file), people=data("members"), byPerson=history("member-totals");
  const periods=new Map(history("member-periods").map(r=>[[r.bio,r.congress,r.chamber].join("|"),r]));
  const profile=data("sponsors/members").sort((a,b)=>b.sponsored-a.sponsored||a.name.localeCompare(b.name));
  const billRoles=data("sponsors/bills").sort((a,b)=>b.introduced.localeCompare(a.introduced)||a.id.localeCompare(b.id));
  const bills=new Map(billRoles.map(r=>[r.id,r]));
  const rolls=history("rolls").filter(r=>r.selected).sort((a,b)=>b.date.localeCompare(a.date)||a.id.localeCompare(b.id));
  const byRoll=new Map(rolls.map(r=>[[r.congress,r.chamber,r.number].join("|"),r]));
  const p=history("prior-rates").sort((a,b)=>(a.period==="All"?0:+a.period)-(b.period==="All"?0:+b.period)||
    b.measure.localeCompare(a.measure)||b.rate-a.rate);
  table("Prior history","Did the sponsor’s earlier record matter?",
    "Compare first passage within 90 days of introduction. Both measures use only the previous Congress. The same bills enter both comparisons.",
    ["Congress","Earlier measure","Sponsor group","Passed","Eligible","Rate","95% low","95% high"],
    [16,36,33,14,15,15,15,15],p.map(r=>[r.period,r.measure.replace("Previous ",""),r.level,r.events,r.n,null,r.low,r.high]),
    {formats:{E:count,F:count,G:percent,H:percent,I:percent},formulas:{G:ratio("E","F")},freeze:2,role:"output",preview:8});
  const rollFields=r=>[...["records","cast","not_voting","sample","yea","nay","aligned","compared"].map(k=>r?.[k]||0),null];
  const rollLabels=["Positions","Yea or nay","Not voting","On selected bills","Passage yeas","Passage nays","Agreed","Compared","Agreement"];
  const rollWidths=[18,18,18,24,20,21,15,17,18];
  const counts=keys=>Object.fromEntries([...keys].map(k=>[k,count]));
  table("Member profiles","House and Senate members across Congresses 106–119",
    "Select an ID for the member biography. Sponsorship covers the 7,284 selected bills. Voting covers the full study period. See Reading guide.",
    ["Bioguide","Member","Chambers","Sponsored","Cosponsored","Original","Withdrew","Undated",...rollLabels],
    [18,40,26,18,21,15,16,15,...rollWidths],profile.map(r=>[r.bioguide,r.name,
      [...new Set(people[r.bioguide].terms.map(t=>t.chamber))].join(" / "),r.sponsored,r.cosponsored,r.original,r.withdrawn,r.undated_cosponsored,...rollFields(byPerson[r.bioguide])]),
    {links:profile.map((r,i)=>["B"+(8+i),r.url]),formats:{...counts("EFGHIJKLMNOPQ"),R:percent},formulas:{R:ratio("P","Q")},freeze:2,wrap:["C"],preview:7});
  const terms=profile.flatMap(r=>people[r.bioguide].terms.map(t=>[r.bioguide,r.name,t.chamber,t.state,t.district,date(t.start),date(t.end),t.party,
    t.caucus,t.delegate_or_commissioner?"Yes":"No",t.party_affiliations.map(a=>a.start+" – "+a.end+"  "+a.party).join(" / ")||null]));
  table("Service terms","Member service and changes of party or chamber",
    "Terms intersect the study period. Earlier start dates and future scheduled end dates are retained. Check party changes before interpreting a full term.",
    ["Bioguide","Member","Chamber","State","District","Term begins","Term ends","Term party","Caucus","Delegate or commissioner","Party changes within term"],
    [18,40,16,13,14,21,21,24,20,34,64],terms,
    {formats:{G:day,H:day},freeze:2,wrap:["C","L"],preview:8});
  const panel=data("member-panel").sort((a,b)=>b.congress-a.congress||a.chamber.localeCompare(b.chamber)||a.bioguide.localeCompare(b.bioguide));
  table("Member by Congress","Voting patterns by Congress and chamber",
    "Zero positions means no vote history was joined for the period. Agreement excludes the member from the party count and omits tied peers.",
    ["Bioguide","Member","Congress","Chamber","Voteview IDs",...rollLabels],
    [18,40,16,16,28,...rollWidths],panel.map(r=>[r.bioguide,people[r.bioguide].name,r.congress,r.chamber,
      r.icpsr_ids.join(", ")||null,...rollFields(periods.get([r.bioguide,r.congress,r.chamber].join("|")))]),
    {formats:{...counts("GHIJKLMN"),O:percent},formulas:{O:ratio("M","N")},freeze:2,wrap:["C"],preview:8});
  const byBill=new Map();
  for(const r of rolls){const g=byBill.get(r.id)||[0,0];g[0]++;g[1]+=Number(r.direct);byBill.set(r.id,g);}
  table("Bill sponsors","Sponsorship and recorded votes for every selected bill",
    "Select an ID for Congress.gov. Each person counts once per bill. BICAM does not supply cosponsor dates. Six bills appear only in the example set.",
    ["Bill ID","Introduced","Sponsor","Bioguide","Party","Cosponsors","Original","Withdrew","Active","First join","Last join","Roll calls","Passage rolls","Source","Title excerpt"],
    [20,20,40,18,13,19,15,15,13,20,20,17,20,18,70],
    billRoles.map(r=>[r.id,date(r.introduced),r.sponsor,r.sponsor_id,r.party,r.cosponsors,r.original,r.withdrawn,r.active,
      date(r.first_join),date(r.last_join),...(byBill.get(r.id)||[0,0]),r.source,text(r.title,130)]),
    {links:billRoles.map((r,i)=>["B"+(8+i),r.url]),formats:{C:day,...counts("GHIJMN"),K:day,L:day},freeze:1,wrap:["D","P"],preview:7});
  const votes=history("example-casts").map(([id,ch,d,clerk,no,bio,party,cast,agree])=>{
    const r=byRoll.get([119,ch,no].join("|"));return [id,people[bio].name,party,cast,ch,date(d),+clerk,r.direct?"Yes":"No",r.question,bio,+no,
      agree===""?null:agree==="1"?"Yes":"No",bio===bills.get(id).sponsor_id?"Yes":"No",r.match];
  });
  table("Example votes","Individual choices on recorded questions for the 30 examples",
    "Filter by bill, then question. A yea supports the stated motion. Cloture and amendments are separate from passage. Bills without a linked roll are absent.",
    ["Bill ID","Member","Party","Position","Chamber","Vote date","Clerk roll","Passage vote","Question","Bioguide","Voteview roll","With party","Sponsor","Bill link"],
    [20,40,13,22,16,20,17,20,60,18,21,18,15,28],votes,
    {formats:{G:day},freeze:2,wrap:["C","J"],preview:8});
  table("Roll calls","Recorded questions on the selected bills",
    "Voteview links the question to the bill. The final columns compare official bill actions. Linked clerk numbers open the official vote record.",
    ["Bill ID","Chamber","Date","Question","Result","Passage vote","Yeas","Nays","D yeas","D nays","R yeas","R nays","Session","Clerk roll","Voteview roll","Bill link"],
    [20,16,20,56,32,20,12,12,14,14,14,14,16,17,21,30],
    rolls.map(r=>[r.id,r.chamber,date(r.date),r.question,r.result,r.direct?"Yes":"No",r.yeas,r.nays,r.d_yeas,r.d_nays,r.r_yeas,r.r_nays,
      +r.session,+r.clerk,+r.number,r.match]),
    {formats:{D:day,...counts("HIJKLM")},links:rolls.flatMap((r,i)=>r.url?[["O"+(8+i),r.url]]:[]),freeze:1,wrap:["E","F"],preview:6});
  const stopped=data("stalls");
  table("Second chamber stalls","What happened after first passage?",
    "These 696 bills did not pass both chambers. A related law can cover different provisions. Select the bill ID to review all actions.",
    ["Bill ID","Origin","First passage","Last pattern","Evidence date","Evidence","Last date","Last action","Identical law links","Related law links"],
    [20,16,21,34,21,60,20,65,29,36],stopped.map(r=>[r.id,r.origin,date(r.first_passage),r.pattern,date(r.evidence_date),r.evidence,
       date(r.latest_date),r.latest_action,r.identical_law_bills||null,r.related_law_bills||null]),
    {formats:{D:day,F:day,H:day},links:stopped.map((r,i)=>["B"+(8+i),r.actions_url]),wrap:["E","G","I","J","K"],preview:6});
  const guide=[
    ["Coverage","Roll calls cover the 106th through the 119th Congress, through December 17, 2026. The 119th was ongoing. Voice votes and unanimous consent supply no individual positions."],
    ["Join keys","Join on Bioguide for people and the bill ID for bills. Join a Voteview roll using Congress, chamber and Voteview roll number. Official clerk numbers also need a session."],
    ["Prior passage","Use each sponsor’s bills in the preceding Congress. Divide those that passed their chamber of origin during that Congress by that sponsor’s introductions."],
    ["Current outcome","The first tab counts origin passage on days 1–90 after introduction in Congresses 115–118. Previous passage and agreement are separate groupings of the same bills."],
    ["Positions","These include recorded questions of all types, including present and not voting. Only actual yeas and nays count as votes cast. The Voteview coding for elections can reduce a choice among candidates to a binary position."],
    ["Passage","A direct vote on passage or a motion to suspend the rules and pass an H.R. or S. bill. Other questions, including cloture, amendments and concurrence, are separate."],
    ["With party","Count how often a D or R member voted with a majority of other members of that party voting on the same direct passage question. Ties and missing votes are excluded. No comparison gives n.a."],
    ["Time and party","Use Voteview’s party at the member ID and Congress level for votes. The term roster separately shows changes where known. Dates and retirements can differ between sources."],
    ["Legislative roles","Selected bill counts cover the 7,278 distinct stage bills and six additional examples. An original cosponsor joined at introduction. Withdrawal and later rejoining can both appear."],
    ["Full histories","The Individual-votes archive has one TSV per Congress and chamber. Vote-and-bill-indexes contains the roll questions, roles, service roster, legislative subjects and case records."],
    ["Limits","Historical patterns can reflect selection into recorded votes, agenda control or other differences. These are retrospective rates. No future outcomes were predicted."],
  ];
  table("Reading guide","How to use the member and vote records","Use the bill ID and Bioguide fields across tabs. The two local ZIP files hold the expanded records.",
    ["Field","Definition"],[31,105],guide,{freeze:0,role:"support",filter:false,wrap:["C"],preview:2});
}
function committeeName(id){
 const labels={hlig:"House Intelligence",hsag:"House Agriculture",hsap:"House Appropriations",hsas:"House Armed Services",hsba:"House Financial Services",hsbu:"House Budget",hsed:"House Education and Workforce",hsfa:"House Foreign Affairs",hsgo:"House Oversight",hsha:"House Administration",hshm:"House Homeland Security",hsif:"House Energy and Commerce",hsii:"House Natural Resources",hsju:"House Judiciary",hspw:"House Transportation and Infrastructure",hsru:"House Rules",hssm:"House Small Business",hsso:"House Ethics",hssy:"House Science, Space, and Technology",hsvr:"House Veterans’ Affairs",hswm:"House Ways and Means",slia:"Senate Indian Affairs",slin:"Senate Intelligence",ssaf:"Senate Agriculture, Nutrition, and Forestry",ssap:"Senate Appropriations",ssas:"Senate Armed Services",ssbk:"Senate Banking, Housing, and Urban Affairs",ssbu:"Senate Budget",sscm:"Senate Commerce, Science, and Transportation",sseg:"Senate Energy and Natural Resources",ssev:"Senate Environment and Public Works",ssfi:"Senate Finance",ssfr:"Senate Foreign Relations",ssga:"Senate Homeland Security and Governmental Affairs",sshr:"Senate Health, Education, Labor, and Pensions",ssju:"Senate Judiciary",ssra:"Senate Rules and Administration",sssb:"Senate Small Business and Entrepreneurship",ssva:"Senate Veterans’ Affairs"};
 return labels[id.slice(0,4)]?id+"  "+labels[id.slice(0,4)]:id;
}
if(which==="analysis"){
  const s=wb.worksheets.getItem("Advancement"), x=s.getRange("D8"), y=s.getRange("E8"), rate=s.getRange("F8");
  const before=x.values[0][0], denom=y.values[0][0];
  x.values=[[0]];wb.recalculate();if(rate.values[0][0]!==0)throw Error("Zero events");
  y.values=[[0]];wb.recalculate();if(rate.values[0][0]!=="n.a.")throw Error("Zero denominator");
  x.values=[[before]];y.values=[[denom]];
}
wb.recalculate();
fs.writeFileSync(dest+which+".json",JSON.stringify(specs));
for(const t of specs){
  const check=await wb.inspect({kind:"table",range:t.name+"!B7:F9",include:"values,formulas",tableMaxRows:3,tableMaxCols:5,maxChars:500});
  console.log(check.ndjson.slice(0,240));
  const img=await wb.render({sheetName:t.name,range:"A1:"+t.preview+(t.renderEnd||Math.min(13,t.end)),scale:1,format:"png"});
  fs.writeFileSync(path.join(dest,t.name+".png"),new Uint8Array(await img.arrayBuffer()));
}
const errors=await wb.inspect({kind:"match",searchTerm:"#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!",options:{useRegex:true,maxResults:10},summary:"Formula error scan"});
console.log(errors.ndjson.slice(0,600));
await (await SpreadsheetFile.exportXlsx(wb)).save(dest+which+".xlsx");
