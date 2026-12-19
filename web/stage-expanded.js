import {icon} from './icons.js';

const terms = {
  '119_unscored': '119th · first-time stage-test IDs',
  '119_repeat': '119th · prior stage-test list',
  '119_strict': '119th · no prior evaluation family',
  '119': '119th · all eligible IDs',
  '118': '118th Congress',
  '117': '117th Congress',
  '114': '114th · earlier comparison'
};
const percent = x => Number.isFinite(x) ? (100*x).toFixed(2)+'%' : 'Unavailable';
const yes = value => value === true ? 'Yes' : value === false ? 'No' : 'Unavailable';
const comparisons = {
  total: 'Full update vs frozen model',
  practical: 'Above the 2% threshold',
  coverage: 'More notices · shorter history',
  expanded: 'More notices · longer history',
  history: 'Longer history · original notices',
  earlier: 'Longer history · expanded notices',
  joint: 'More notices and longer history',
  short_margin: 'Party margins · shorter history',
  broad_margin: 'Party margins · longer history',
  broad: 'Longer history with margins',
  static: 'Expanded notices, history and margins vs frozen',
  update: 'Training through 118 · no margins',
  updated_control: 'Training through 118 · with margins',
  margin: 'Party margins · through 118',
  notices: 'More notices · through 118 with margins'
};

function labels(early) {
  const short = early ? '112–113' : '115–116';
  const long = early ? '108–113' : '108–116';
  return {
    frozen:'Frozen agenda model',
    narrow: short+' · original notices',
    coverage: short+' · expanded notices',
    short_control: short+' · expanded + margins',
    history: long+' · original notices',
    both: long+' · expanded notices',
    broad_control: long+' · expanded + margins',
    rolling:'108–118 · expanded notices',
    limited:'108–118 · original + margins',
    candidate:'108–118 · expanded + margins'
  };
}

function warning(s) {
  if (!s.n) return 'No eligible cases';
  const notes = [];
  if (!s.events || s.n === s.events) notes.push('Only one outcome');
  else if (s.sparse) notes.push('Fewer than 10 events or non-events');
  if (s.effective_blocks < 20) notes.push('Fewer than 20 effective date groups');
  return notes.join(' · ');
}

export function expandedComparison({api, $, esc, current, count, decimal, change, interval, table}) {
  function loadOnOpen(id, name, suffix, render) {
    const section = $(id), root = section.querySelector('div');
    section.ontoggle = () => {
      if (!section.open || !current()) return;
      section.ontoggle = null;
      load();
    };
    async function load() {
      root.innerHTML = `<p role="status">Loading ${name}…</p>`;
      try {
        const report = await api('stage-expanded'+suffix);
        if (current()) render(root, report);
      } catch (error) {
        if (!current()) return;
        root.innerHTML = `<p role="alert">${esc(error.message)}</p>
          <button type="button" class="secondary">Retry ${name}</button>`;
        root.querySelector('button').onclick = load;
      }
    }
  }

  const link = (suffix, file, label) => `<a class="secondary" href="/api/stage-expanded${suffix}" download="${file}.json">
    ${icon('download')}${label} JSON</a>`;

  function detail(s, cohort) {
    const rolling = cohort.startsWith('119'), early = cohort === '114';
    const gains = Object.entries(comparisons).filter(([key])=>key in s.contrasts).map(([key,label])=>{
      const c = s.contrasts[key];
      return `<tr><th scope="row">${label}</th><td>${change(c?.delta,6)}</td>
        <td>${interval(c?.date_ci)}</td><td>${interval(c?.family_ci)}</td><td>${yes(c?.supported)}</td></tr>`;
    }).join('');
    const scores = Object.entries(labels(early)).filter(([key])=>key in s.arms).map(([key,label])=>{
      const a = s.arms[key];
      return `<tr><th scope="row">${label}</th><td>${decimal(a?.brier,6)}</td>
        <td>${decimal(a?.log_loss,6)}</td><td>${percent(a?.accuracy)}</td>
        <td>${count(a?.tp)}</td><td>${count(a?.fn)}</td><td>${count(a?.fp)}</td><td>${count(a?.tn)}</td>
        <td>${decimal(a?.expected,2)}</td><td>${count(a?.top_hits)} / ${count(a?.top_n)}</td></tr>`;
    }).join('');
    return `<h3 tabindex="-1">${esc(s.label)} → ${esc(s.target)} · ${count(s.days)} days</h3>
      <p>${count(s.events)} events in ${count(s.n)} cases from ${count(s.families)} bill families.
      ${s.n?`${count(s.blocks)} date groups, ${decimal(s.effective_blocks,1)} effective groups and
      ${count(s.largest_block)} cases in the largest group.`:''}</p>
      ${warning(s)?`<p class="stage-caution">${warning(s)}. This sample cannot establish support.</p>`:''}
      ${s.n?`<h4>${rolling?'Did the update pass the 2% screen? '+yes(s.screen):'The 2% screen applies only to the 119th Congress.'}</h4>
      <p>Positive gains mean lower Brier loss. The shorter training period spans ${early?'112–113':'115–116'}
      and the longer one spans ${early?'108–113':'108–116'}.
      ${rolling?'The full update trains through the 118th with expanded notices and party margins.':''}</p>
      ${table('Expanded agenda gains by comparison',
        ['Change tested','Brier gain','Date groups · 95%','Bill families · 95%','Supported'],gains)}
      <h4>Model scores and decisions</h4>
      <p>Lower losses and higher accuracy are better. The 50% decision threshold can miss many rare
      events even when accuracy is high. Expected events sum the probabilities. Top hits count events
      among the highest 20 scores or all cases if fewer.</p>
      ${table('Expanded agenda model scores',['Training and inputs','Brier loss','Log loss','Accuracy',
        'Hits','Misses','False alarms','Correct negatives','Expected events','Top hits / size'],scores)}`:''}
      <button class="secondary" type="button" id="expanded-return">${icon('arrowLeft')}Back to targets</button>`;
  }

  loadOnOpen('stage-expanded','expanded agenda study','',(root,{cohorts})=>{
    if (!cohorts.length) {
      root.innerHTML = '<p role="status">No expanded results were saved.</p>';
      return;
    }
    root.innerHTML = `<div class="hierarchy-heading"><h2>Do more notices and earlier records help?</h2>
      ${link('','expanded-agenda','Stage')}</div>
      <p>Compare broader committee schedules, longer training histories and dated party margins.
      A positive Brier gain means the change reduced average squared probability error.
      This is retrospective research. Live predictions remain unchanged.</p>
      <details class="research-tools" id="expanded-committees">
        <summary>Explore coverage by committee</summary><div></div>
      </details>
      <details class="research-tools" id="expanded-weekly">
        <summary>Separate weekly test of notices naming a bill</summary><div></div>
      </details>
      <div class="consumer-form hierarchy-filters">
        <label>Evaluation sample<select id="expanded-cohort">
          ${cohorts.map(g=>`<option value="${esc(g.id)}">${terms[g.id]}</option>`).join('')}
        </select></label>
        <label>Change to compare<select id="expanded-pair"></select></label>
        <label>Score<select id="expanded-score">
          <option value="brier">Brier loss</option><option value="log_loss">Log loss</option>
          <option value="accuracy">Accuracy at 50%</option>
        </select></label>
      </div>
      <p role="status" id="expanded-status"></p>
      <p class="consumer-muted" id="expanded-sample"></p>
      <p class="consumer-muted">Choose a target for score details and paired intervals. Gain and support
      always refer to Brier loss. <span class="stage-scroll-tip">Scroll across for more columns.</span></p>
      <div id="expanded-overview"></div>
      <details class="research-tools"><summary>How to interpret the comparisons</summary>
        <p>The original notice archive covered selected House Energy and Commerce dates and Senate listings.
        The expanded archive searches across House committees and more Senate schedules. The first
        qualifying House notices date to the 113th Congress. An audit of 80 excluded House meetings found
        one hearing naming four bills. It stayed outside the test. A missing record can reflect a gap in
        coverage, and a posting cannot establish that a meeting happened.</p>
        <p>The 14-day targets use different eligibility windows from the 90-day targets.
        Rebuilt models use one training representative per bill family and target. The frozen model
        preserves the previous agenda study. Updating training through the 118th also changes the
        eligible representatives. The 114th comparison uses only earlier training data.</p>
        <p>Paired intervals use 10,000 draws, grouping cases separately by linked dates and by bill family.
        Support requires at least 10 events and 10 non-events, 20 effective date groups and both lower
        bounds above 10⁻¹⁰. There is no adjustment for testing many comparisons.</p>
        <p>The 2% screen compares the full update with 98% of frozen Brier loss. It requires support for
        that comparison, positive frozen loss and no increase in log loss. It cannot authorize release.</p>
      </details><section id="expanded-detail"></section>`;
    const cohort = $('expanded-cohort'), metric = $('expanded-score'), pair = $('expanded-pair');
    const target = $('expanded-detail');
    let g, index = 0;
    const pairs = {
      total:['frozen','candidate'], coverage:['narrow','coverage'], history:['narrow','history'],
      expanded:['history','both'], earlier:['coverage','both'], joint:['narrow','both'],
      short_margin:['coverage','short_control'], broad_margin:['both','broad_control'],
      broad:['short_control','broad_control'], static:['frozen','broad_control'],
      update:['both','rolling'], updated_control:['broad_control','candidate'],
      margin:['rolling','candidate'], notices:['limited','candidate']
    };
    function render() {
      const accuracy = metric.value === 'accuracy', names = labels(g.id==='114');
      $('expanded-status').textContent = `${count(g.bills)} bills · ${count(g.cases)} evaluations. `
        + (accuracy?'Higher accuracy is better.':'Lower loss is better.');
      $('expanded-sample').textContent = g.id === '119_strict'
        ? 'Sensitivity check within the first-time IDs. The main training split keeps families separate. This smaller subset also excludes relatives of bills on earlier stage-test and split-exclusion lists. Check the event and date-group counts before interpreting differences. Earlier research exposure is still possible.'
        : g.id === '119_unscored'
        ? 'First-time stage-test IDs exclude prior stage evaluations, earlier training families and previously listed forecast or evaluation sets. Most have a relative in a previous evaluation. This subset overlaps the full 119th, and prior research exposure is possible.'
        : g.id === '119_repeat' ? 'These IDs appeared in the earlier stage evaluation or its split exclusions. This group overlaps the full 119th sample.'
        : g.id === '114' ? 'The historical check compares training on the 112th–113th and 108th–113th Congresses. No frozen comparator or rolling update was tested here.'
        : 'Historical evaluation. The 119th samples overlap. A bill can appear at several targets.';
      const box = $('expanded-overview');
      if (!g.stages.length || !pairs[pair.value]) {
        box.textContent = 'No saved comparisons.';
        target.replaceChildren();
        return;
      }
      const methods = pairs[pair.value];
      const rows = g.stages.map((s,i)=>{
        const c=s.contrasts[pair.value];
        const scores = methods.map(key=>{
          const a=s.arms[key]?.[metric.value];
          return `<td>${accuracy?percent(a):decimal(a,6)}</td>`;
        }).join('');
        return `<tr><th scope="row"><button type="button" data-expanded-index="${i}" aria-controls="expanded-detail"
          aria-pressed="${i===index}"><span>${esc(s.label)}<small>${esc(s.target)} · ${count(s.days)} days</small>
          ${warning(s)?`<small class="stage-caution">${warning(s)}</small>`:''}</span>${icon('chevron')}</button></th>
          <td>${count(s.events)} / ${count(s.n)}</td>${scores}
          <td>${change(c?.delta,6)}</td><td>${yes(c?.supported)}</td></tr>`;
      }).join('');
      box.innerHTML = table('Expanded agenda by target',['Stage and target','Events / cases',
        ...methods.map(k=>names[k]),'Brier gain','Supported'],rows);
      const buttons = box.querySelectorAll('[data-expanded-index]');
      function select(i,focus) {
        index=i;
        buttons.forEach((b,j)=>b.setAttribute('aria-pressed',i===j));
        target.innerHTML=detail(g.stages[i],g.id);
        $('expanded-return').onclick=()=>buttons[i].focus();
        if (focus) {
          target.querySelector('h3').focus({preventScroll:true});
          target.scrollIntoView({block:'start'});
        }
      }
      buttons.forEach((b,i)=>b.onclick=()=>select(i,true));
      select(index,false);
    }
    function switchCohort() {
      g = cohorts.find(c=>c.id === cohort.value);
      const previous = pair.value;
      const keys = Object.keys(pairs).filter(k=>g.stages.some(s=>k in s.contrasts));
      pair.innerHTML = keys.map(k=>`<option value="${k}">${comparisons[k]}</option>`).join('');
      if (keys.includes(previous)) pair.value=previous;
      index=0;
      render();
    }
    cohort.onchange=switchCohort;
    pair.onchange=metric.onchange=render;
    switchCohort();
    loadOnOpen('expanded-weekly','weekly study','/weekly',weekly);
    loadOnOpen('expanded-committees','committee coverage','/committees',committees);
  });

  function committees(root,{panels}) {
    root.innerHTML=`<div class="hierarchy-heading"><h3>What did each committee’s records cover?</h3>
      ${link('/committees','committee-coverage','Coverage')}</div>
      <p>Counts cover the 108th–119th Congresses. Bill columns count distinct IDs per parent committee.
      Introduced counts initial committee links. Work, hearing and markup counts use dated actions,
      including later links. Scheduled days count distinct posted meeting dates. Named counts compare
      the original and expanded archives. A bill can appear under several committees.
      Coverage varies over time. Zero can mean there was no usable record.</p>
      <div class="consumer-form hierarchy-filters">
        <label>Chamber<select id="expanded-chamber"><option value="">All chambers</option>
          ${[...new Set(panels.map(p=>p.chamber))].sort().map(v=>`<option>${esc(v)}</option>`).join('')}
        </select></label>
        <label>Committee name or code<input id="expanded-search" type="search" placeholder="Search committees"></label>
      </div><div id="expanded-panel-rows"></div>`;
    const filter=$('expanded-chamber'), search=$('expanded-search');
    function show() {
      const q=search.value.trim().toLowerCase();
      const hits=panels.filter(p=>(!filter.value || filter.value === p.chamber)
        && (p.name+' '+p.panel).toLowerCase().includes(q));
      const rows=hits.map(p=>`<tr><th scope="row">${esc(p.name)}<small>${esc(p.chamber)} · ${esc(p.panel)}</small></th>
        ${['introduced','work_bills','hearings','markups','meetings','old_named_bills','named_bills']
          .map(k=>`<td>${count(p[k])}</td>`).join('')}</tr>`).join('');
      $('expanded-panel-rows').innerHTML=`<p role="status">${count(hits.length)} of ${count(panels.length)} committees</p>
        ${hits.length ? table('Committee records by parent committee',['Committee','Introduced','Any work',
          'Hearing bills','Markup bills','Scheduled days','Named before','Named now'],rows) : 'No matching committees.'}`;
    }
    filter.onchange=search.oninput=show;
    show();
  }

  function weekly(root,report) {
    const groups=['all','old_named','named','new_named','no_notice',...Array.from({length:8},(_,i)=>String(i))];
    const names=['All weeks','Prior notice','Expanded notice','Newly covered','No expanded notice',
      'None','Hearing','Markup or business','Hearing and markup','Other','Hearing and other',
      'Markup and other','All three'];
    const methods = {frozen:'Frozen weekly model',base115:'115–116 · no notices',old115:'115–116 · original',
      expanded115:'115–116 · expanded',base108:'108–116 · no notices',expanded108:'108–116 · expanded'};
    const bounds=ci=>Array.isArray(ci) && ci.length===2 && ci.every(Number.isFinite)
      ? ci.map(x=>change(x,8)).join(' to ') : 'Unavailable';
    const relation=ci=>bounds(ci)==='Unavailable' ? 'unavailable'
      : ci[0]>0 ? 'above zero' : ci[1]<0 ? 'below zero' : 'includes zero';
    root.innerHTML=`<div class="hierarchy-heading"><h3>Did a posted bill appear in committee work the next week?</h3>
      ${link('/weekly','expanded-weekly','Weekly')}</div>
      <p>Each Sunday, the test asks whether a hearing, markup, consideration or order to report occurs
      Monday through Sunday. Referral alone is excluded. The same bill can contribute many weeks.
      A qualifying notice must name the bill by Saturday and schedule the meeting for the next week.
      The first sample covers 119th IDs outside the earlier stage test and prior listings.
      Selected bills contribute weeks from introduction until first floor action or passage,
      with a complete following week required. This is a test of recorded committee activity.</p>
      <p>Notice types describe scheduled business. They cannot establish that the meeting happened.</p>
      <p>Positive gains mean lower Brier loss. Compare more notices with the same 115–116 training period,
      then earlier history with expanded notices. The two 95% intervals group weeks and families separately.</p>
      <div class="consumer-form hierarchy-filters"><label>Weekly sample<select id="expanded-week-term">
        ${['119_unscored','119','118','117'].map(c=>`<option value="${c}">${terms[c]}</option>`).join('')}
      </select></label></div><div id="expanded-week-results"></div>`;
    const select=$('expanded-week-term');
    function show() {
      const g=report[select.value], a=g.all;
      const pairs=['coverage','history'].map((k,i)=>{
        const p=a.pairs?.[k];
        return `<tr><th scope="row">${i?'Longer history':'More notices'}</th><td>${change(p?.gain,8)}</td>
        <td>${bounds(p?.week_ci95)}</td><td>${bounds(p?.family_ci95)}</td></tr>`;
      }).join('');
      const notes=['coverage','history'].map((k,i)=>{
        const p=a.pairs?.[k];
        return `${i?'Longer history':'More notices'} · weekly interval ${relation(p?.week_ci95)},
          family interval ${relation(p?.family_ci95)}.`;
      }).join(' ');
      const scores=Object.entries(methods).map(([key,label])=>{
        const m=a.arms?.[key];
        return `<tr><th scope="row">${label}</th><td>${decimal(m?.brier,8)}</td><td>${decimal(m?.logloss,8)}</td>
          <td>${percent(m?.accuracy)}</td><td>${count(m?.misses)}</td><td>${count(m?.false_alarms)}</td></tr>`;
      }).join('');
      const summaries=groups.map((key,i)=>{
        const r=g[key];
        return `<tr><th scope="row">${names[i]}</th><td>${count(r.events)} / ${count(r.n)}</td>
          <td>${decimal(r.arms?.old115?.brier,8)}</td><td>${decimal(r.arms?.expanded115?.brier,8)}</td>
          <td>${decimal(r.arms?.expanded108?.brier,8)}</td></tr>`;
      }).join('');
      $('expanded-week-results').innerHTML=`<p role="status">${count(a.events)} events in ${count(a.n)} bill-weeks.
        ${count(g.named.n)} weeks had a qualifying notice, including ${count(g.new_named.n)} newly covered weeks.</p>
        ${table('All-week Brier improvements',['Change tested','Gain','Weeks · 95%','Families · 95%'],pairs)}
        <p class="consumer-muted">${notes} Each interval accounts for one source of dependence.</p>
        ${table('Weekly model scores',['Training and notices','Brier loss','Log loss','Accuracy','Misses','False alarms'],scores)}
        <h4>Which weeks had notices?</h4>
        <p>The first five rows overlap. The final eight separate all combinations of posting types.
        A mixed agenda label cannot establish why a bill was mentioned or what work occurred.</p>
        ${table('Weekly Brier scores by notice type',['Group','Events / bill-weeks','Original · 115–116',
          'Expanded · 115–116','Expanded · 108–116'],summaries)}`;
    }
    select.onchange=show;
    show();
  }
}
