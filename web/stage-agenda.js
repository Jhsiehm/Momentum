import {icon} from './icons.js';

const arms = [
  ['core', 'Prior core'], ['agenda', 'Agenda'], ['margins', 'Agenda + margins'],
  ['elections', 'Agenda + elections'], ['combined', 'Agenda + both'],
  ['current', 'Stage model'], ['prior_full', 'Prior full'],
  ['no_meetings', 'Without meeting history'], ['no_batches', 'Without batches'],
  ['no_advance', 'Without advance notices']
];
const signals = [
  ['meetings', 'Meeting history'], ['batches', 'Shared timing'], ['advance', 'Advance notices'],
  ['margin', 'Party margins'], ['election', 'Elections'], ['politics', 'Margins and elections'],
  ['conditional_margin', 'Margins after elections'], ['conditional_election', 'Elections after margins']
];
const comparisons = [
  ['agenda', 'Against prior core'], ['current', 'Against stage model'],
  ['prior_full', 'Against prior full'], ['practical', 'Against 98% of prior core loss']
];
const pct = x => Number.isFinite(x) ? (100*x).toFixed(2)+'%' : 'Unavailable';
const yesNo = value => value === true ? 'Yes' : value === false ? 'No' : 'Unavailable';
const masks = ['No notice','Hearing','Markup or business','Hearing and markup','Other',
  'Hearing and other','Markup and other','All three'];

function caution(s) {
  if (!s.n) return 'No eligible cases';
  const warnings = [];
  if (!s.events || s.events === s.n) warnings.push('Only one outcome');
  else if (s.sparse) warnings.push('Fewer than 10 events or non-events');
  if (s.effective_blocks < 20) warnings.push('Fewer than 20 effective date groups');
  return warnings.join(' · ');
}

export function agendaComparison({api, $, esc, current, count, decimal, change, interval, table}) {
  function lazy(id, name, path, render) {
    const section = $(id), root = section.querySelector('div');
    section.ontoggle = () => {
      if (!section.open || !current()) return;
      section.ontoggle = null;
      load();
    };
    async function load() {
      root.innerHTML = `<p role="status">Loading ${name}…</p>`;
      try {
        const report = await api(path);
        if (current()) render(root, report);
      } catch (error) {
        if (!current()) return;
        root.innerHTML = `<p role="alert">${esc(error.message)}</p>
          <button type="button" class="secondary">Retry ${name}</button>`;
        root.querySelector('button').onclick = load;
      }
    }
  }

  function detail(s) {
    const rows = pairs => pairs.map(([key, label]) => {
      const c = s.contrasts[key];
      return `<tr><th scope="row">${label}</th><td>${change(c?.delta, 6)}</td>
        <td>${interval(c?.date_ci)}</td><td>${interval(c?.family_ci)}</td>
        <td>${yesNo(c?.supported)}</td></tr>`;
    }).join('');
    const headers = ['Comparison','Brier gain','Date groups · 95%','Bill families · 95%','Supported'];
    const scores = arms.map(([key, label]) => {
      const a = s.arms[key];
      return `<tr><th scope="row">${label}</th><td>${decimal(a?.brier, 6)}</td>
        <td>${decimal(a?.log_loss, 6)}</td><td>${pct(a?.accuracy)}</td><td>${count(a?.tp)}</td>
        <td>${count(a?.fn)}</td><td>${count(a?.fp)}</td><td>${count(a?.tn)}</td>
        <td>${decimal(a?.expected,2)}</td><td>${count(a?.top_hits)} / ${count(a?.top_n)}</td></tr>`;
    }).join('');
    return `<h4>Did the agenda model clear the 2% screen? ${yesNo(s.agenda_screen)}</h4>
      <p>A positive Brier gain means lower average squared probability error. The last row tests whether
      the reduction exceeds 2% of prior core loss. Passing also requires positive core loss,
      support for that last row and no increase in log loss.</p>
      ${table('Agenda against earlier models', headers, rows(comparisons))}
      <h4>Which signals helped?</h4>
      <p>The first three rows compare the agenda model with a model omitting that group. The next
      three add political context to the agenda model. The final two add one group after the other.</p>
      ${table('Paired comparisons for committee and political signals', headers, rows(signals))}
      <h4>Scores and decisions</h4>
      <p>At a 50% threshold, high accuracy can hide missed events. Lower Brier and log loss are better.
      Expected events sum the forecast probabilities. Top hits count events among the 20 highest scores
      or all cases if fewer.</p>
      ${table('Agenda study model scores', ['Model','Brier loss','Log loss','Accuracy','Hits',
        'Misses','False alarms','Correct negatives','Expected events','Top hits / size'],scores)}`;
  }

  lazy('stage-agenda', 'agenda study', 'stage-agenda', (root, {cohorts}) => {
    if (!cohorts.length) {
      root.innerHTML = '<p role="status">No agenda results were saved.</p>';
      return;
    }
    root.innerHTML = `<div class="hierarchy-heading"><h2>Do committee agendas improve predictions?</h2>
      <a class="secondary" href="/api/stage-agenda" download="stage-agenda.json">${icon('download')}Agenda study JSON</a></div>
      <p>The agenda model adds committee work, bills moving together and advance notices to the earlier
      core model. Separate comparisons test party margins and the election calendar.</p>
      <div class="consumer-form hierarchy-filters">
        <label>Congress and window<select id="agenda-cohort">
          ${cohorts.map(g=>`<option value="${esc(g.id)}">${esc(g.label)} · ${count(g.days)} days</option>`).join('')}
        </select></label>
        <label>Compare scores<select id="agenda-score">
          <option value="brier">Brier loss</option><option value="log_loss">Log loss</option>
          <option value="accuracy">Accuracy at 50%</option>
        </select></label>
      </div>
      <p role="status" id="agenda-status"></p>
      <p class="consumer-muted">Select a target for paired intervals and decision counts.
      The last column lists supported Brier gains for individual additions.
      <span class="stage-scroll-tip">Scroll across for more columns.</span></p>
      <div id="agenda-overview"></div>
      <details class="research-tools"><summary>What counts as support?</summary>
        <p>Models trained on the 115th and 116th Congresses. The evaluation excludes extended
        bill families used for training. Researchers had previously seen outcomes for these bills,
        and two House referral dates helped shape the study.
        The 14-day windows cover a different selection of bills and just two targets.</p>
        <p>Brier loss is the average squared error of a probability. Log loss gives a larger
        penalty to confident mistakes. Paired 95% intervals use 10,000 draws, grouping cases
        once by linked meeting dates and separately by extended bill family. Bills without dates
        are grouped by checkpoint. Large clusters reduce the effective number of date groups.</p>
        <p>Support requires at least 10 events and 10 non-events, 20 effective date groups and
        both lower bounds above 10⁻¹⁰. Intervals are separate for each comparison and unadjusted
        for multiple tests. Results cannot establish causality or authorize release.</p>
        <p>Shared timing includes referrals and other committee work recorded on the same day.
        Party margins include seat gaps and vacancies. Election timing includes midterms and regular
        House primaries in the sponsor’s state. These measures cannot establish individual motives.</p>
        <p>Advance notices must precede the checkpoint and describe a meeting in the following
        14 days. House coverage is limited to selected Energy and Commerce dates. Senate coverage
        uses selected Congressional Record schedules. A missing notice does not rule out a plan.</p>
      </details>
      <section id="agenda-detail"></section>
      <details class="research-tools" id="agenda-weekly">
        <summary>Separate weekly test of named notices</summary><div></div>
      </details>`;
    const group = $('agenda-cohort'), metric = $('agenda-score'), target = $('agenda-detail');
    let index = 0;
    function render() {
      const g = cohorts.find(c => c.id === group.value);
      const accuracy = metric.value === 'accuracy';
      $('agenda-status').textContent = `${count(g.bills)} bills · ${count(g.cases)} evaluations · ${count(g.days)} days. `
        + (accuracy ? 'Higher accuracy is better.' : 'Lower loss is better.');
      if (!g.stages.length) {
        $('agenda-overview').textContent = 'No saved targets.';
        target.replaceChildren();
        return;
      }
      const rows = g.stages.map((s, i)=>{
        const gains = signals.slice(0,5).filter(([key])=>s.contrasts[key]?.supported).map(([,label])=>label);
        const scores = ['core','agenda','combined'].map(key=>{
          const x = s.arms[key]?.[metric.value];
          return `<td>${accuracy ? pct(x) : decimal(x, 6)}</td>`;
        }).join('');
        return `<tr><th scope="row"><button type="button" data-agenda-index="${i}" aria-controls="agenda-detail"
          aria-pressed="${i===index}"><span>${esc(s.label)}<small>${esc(s.target)}</small>
          ${caution(s)?`<small class="stage-caution">${caution(s)}</small>`:''}</span>${icon('chevron')}</button></th>
          <td>${count(s.events)} / ${count(s.n)}</td>${scores}
          <td>${s.n ? gains.join(', ') || 'None' : 'Unavailable'}</td></tr>`;
      }).join('');
      $('agenda-overview').innerHTML = table('Agenda scores by target',
        ['Stage and target','Events / cases','Prior core','Agenda','Agenda + both','Supported Brier gains'],rows);
      const buttons = root.querySelectorAll('[data-agenda-index]');
      function choose(i, focus) {
        index = i;
        const s = g.stages[i];
        buttons.forEach((b,j)=>b.setAttribute('aria-pressed', i===j));
        target.innerHTML = `<h3 tabindex="-1">${esc(s.label)} → ${esc(s.target)}</h3>
          <p>${count(s.events)} events in ${count(s.n)} evaluations from ${count(s.families)} families.
          Training used ${count(s.train_n)} cases with ${count(s.train_events)} events.</p>
          ${s.n?`<p>${count(s.blocks)} date groups · ${decimal(s.effective_blocks, 1)} effective groups ·
          ${count(s.largest_block)} cases in the largest group.</p>`:''}
          ${caution(s)?`<p class="stage-caution">${caution(s)}. The support rule cannot be met.</p>`:''}
          ${s.n?detail(s):''}
          <button class="secondary" type="button" id="agenda-return">${icon('arrowLeft')}Back to targets</button>`;
        $('agenda-return').onclick = () => buttons[i].focus();
        if (focus) {
          target.querySelector('h3').focus({preventScroll:true});
          target.scrollIntoView({block:'start'});
        }
      }
      buttons.forEach((b,i)=>b.onclick=()=>choose(i,true));
      choose(index,false);
    }
    group.onchange = () => { index=0; render(); };
    metric.onchange = render;
    render();
    lazy('agenda-weekly','weekly study','stage-agenda/weekly', weekly);
  });

  function weekly(root, report) {
    const bounds = values => Array.isArray(values) && values.length===2 && values.every(Number.isFinite)
      ? values.map(value=>change(value,8)).join(' to ') : 'Unavailable';
    const relation = values => bounds(values)==='Unavailable' ? 'is unavailable'
      : values[0]>0 ? 'is above zero' : values[1]<0 ? 'is below zero' : 'includes zero';
    root.innerHTML = `<div class="hierarchy-heading"><h3>Committee work in the next week</h3>
      <a class="secondary" href="/api/stage-agenda/weekly" download="weekly-summary.json">${icon('download')}Weekly JSON</a></div>
      <p>Each Sunday, did a notice naming this bill help predict a hearing, markup, consideration
      or order to report during the next Monday–Sunday? Referral alone does not count. This test uses
      selected introductions. A single bill can contribute many weeks.</p>
      <p>The baseline uses chamber, bill age and past work. The second model adds notices available by
      Saturday. Here the change is notice-model loss minus baseline loss.
      <strong>Negative changes favor notices.</strong> The comparison across all weeks is primary.</p>
      <p>Categories describe the announced agenda. A mixed item can mention several bills or topics.
      Its label cannot establish the purpose of each mention or which action the committee took.</p>
      <div class="consumer-form hierarchy-filters"><label>Weekly evaluation<select id="agenda-week-term">
        ${['119','118','117'].map(c=>`<option value="${c}">${c}th Congress</option>`).join('')}
      </select></label></div><div id="agenda-week-scores"></div>`;
    const choose = $('agenda-week-term');
    function show() {
      const g=report[choose.value], a=g.all;
      const rows=['all','named',...masks.map((_,i)=>String(i))].map((k,i)=>{
        const r=g[k];
        return `<tr><th scope="row">${['All weeks','Any named notice',...masks][i]}</th>
          <td>${count(r.events)} / ${count(r.n)}</td><td>${count(r.changed)}</td>
          <td>${decimal(r.base?.brier,8)}</td><td>${decimal(r.enhanced?.brier,8)}</td>
          <td>${change(r.brier_delta,8)}</td></tr>`;
      }).join('');
      $('agenda-week-scores').innerHTML = `<p role="status">${count(g.named.n)} of ${count(a.n)}
        bill-weeks had a qualifying notice. Those weeks contain ${count(g.named.events)} of ${count(a.events)}
        recorded events. The named subset overlaps the categories below.</p>
        ${table('Weekly Brier changes by notice type',['Group','Events / bill-weeks','Forecasts changed',
          'Baseline','With notices','Change'],rows)}
        <p>95% intervals for the all-week change, grouped separately by ${count(a.week_clusters)}
        Sunday dates (${bounds(a.week_ci95)}) and ${count(a.family_clusters)} families (${bounds(a.family_ci95)}).
        The week interval ${relation(a.week_ci95)}. The family interval ${relation(a.family_ci95)}.
        These estimates do not jointly account for both sources of dependence.</p>
        ${table('All-week model scores',['Model','Log loss','Accuracy','Misses','False alarms'],
          ['base','enhanced'].map((k,i)=>`<tr><th scope="row">${i?'With notices':'Baseline'}</th>
          <td>${decimal(a[k]?.logloss,8)}</td><td>${pct(a[k]?.accuracy)}</td>
          <td>${count(a[k]?.misses)}</td><td>${count(a[k]?.false_alarms)}</td></tr>`).join(''))}`;
    }
    choose.onchange=show;
    show();
  }
}
