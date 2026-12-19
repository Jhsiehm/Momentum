import {icon} from './icons.js';

const samples = {
  '119_unscored': '119th · outside earlier test lists',
  '119': '119th · all eligible bills',
  '118': '118th Congress',
  '117': '117th Congress'
};
const rules = {
  top20: 'Top 20 per week', top5: 'Top 5 per week', top10: 'Top 10 per week',
  top50: 'Top 50 per week', p50: 'At least 50%', p25: 'At least 25%', p10: 'At least 10%'
};
const percent = (x, digits = 2) => Number.isFinite(x) ? (100*x).toFixed(digits)+'%' : '—';
const moment = value => {
  const date = value ? new Date(value) : null;
  return date && Number.isFinite(date.getTime()) ? date.toISOString().slice(0,16).replace('T',' ')+' UTC' : '—';
};
const options = (values, order) => order.map(k=>`<option value="${k}">${values[k]}</option>`).join('');

export function committeeRecall({api, $, esc, current, count, decimal, change, table}) {
  const study = $('committee-recall'), freezes = $('bill-freeze');
  const rate = value => percent(value);
  const points = value => Number.isFinite(value) ? change(100*value,2)+' pp' : '—';
  const signed = value => Number.isFinite(value) ? change(value,8) : '—';
  const range = (bounds, format) => Array.isArray(bounds) && bounds.length === 2 && bounds.every(Number.isFinite)
    ? bounds.map(v=>format(v)).join(' to ') : '—';

  function contrast(r, name, format=points) {
    return `<tr><th scope="row">${name}</th><td>${format(r?.estimate)}</td>
      <td>${range(r?.week_ci95,format)}</td><td>${range(r?.family_ci95,format)}</td></tr>`;
  }

  function resultLine(r) {
    const a=r.expanded108, b=r.pooled, change=r.delta.recall;
    const difference=(value,noun)=>value===0 ? 'the same number of '+noun+'s'
      : count(Math.abs(value))+(value>0?' more ':' fewer ')+noun+(Math.abs(value)===1?'':'s');
    const summary='Compared with baseline, the pooled model caught '+difference(b.tp-a.tp,'event')
      +' with '+difference(b.alerts-a.alerts,'alert')+'.';
    const bounds=[change?.week_ci95, change?.family_ci95];
    if (!bounds.every(v=>Array.isArray(v) && v.length===2 && v.every(Number.isFinite))) return summary;
    const side=([lo,hi])=>lo>0?'above':hi<0?'below':'across';
    const [week,family]=bounds.map(side);
    if (week!==family) {
      const wording=side=>side==='across'?'includes zero':'is '+side+' zero';
      return summary+' For the recall change, the week-based 95% interval '+wording(week)
        +' and the family-based interval '+wording(family)+'.';
    }
    return summary+' Both 95% intervals for the change in recall '+
      (week==='across'?'include zero.':'are '+week+' zero.');
  }

  function recallPanel(report) {
    const root = $('recall-results');
    root.innerHTML=`<div class="hierarchy-heading"><h2>How much committee work did alerts catch?</h2>
      <a class="secondary" href="/api/committee-recall" download="committee-recall.json">${icon('download')}Study JSON</a></div>
      <p>Each Sunday, rank eligible bills for a hearing, markup, consideration or order to report
      in the following week. A referral alone does not count. This retrospective test measures
      committee activity. It cannot tell whether a bill will pass.</p>
      <div class="consumer-form hierarchy-filters">
        <label>Evaluation sample<select id="recall-sample">
          ${options(samples,['119_unscored','119','118','117'])}
        </select></label>
        <label>Weekly review rule<select id="recall-rule">
          ${options(rules,['top20','top5','top10','top50','p50','p25','p10'])}
        </select></label>
      </div>
      <p id="recall-status" role="status"></p>
      <p id="recall-takeaway"></p>
      <p id="recall-budget" class="consumer-muted"></p>
      <div id="recall-main"></div>
      <details class="research-tools"><summary>Changes and uncertainty</summary>
        <p>Changes are the pooled rate minus the baseline rate in percentage points. A higher
        alert rate means more review work. Positive Brier gain means less probability error.
        Each 95% interval groups the same cases either by week or by bill family.
        Neither accounts for both sources of dependence at once.</p>
        <div id="recall-contrasts"></div>
      </details>
      <details class="research-tools"><summary>Probability quality across all eligible weeks</summary>
        <p>These scores use every eligible bill-week and stay the same when the review rule changes.
        Lower Brier loss, log loss and calibration error are better. Calibration error is the
        average absolute gap between estimated and observed rates across probability bands,
        weighted by band size.</p>
        <div id="recall-quality"></div>
      </details>
      <details class="research-tools"><summary>What changed and what to watch for</summary>
        <p>The baseline uses the earlier expanded agenda model trained on the 108th–116th Congresses.
        For bills named in advance notices, the second model shares evidence across notice types,
        chambers, prior committee activity and bill ages. Estimates without a named notice are
        unchanged. Missing notices can reflect gaps in the archive.</p>
        <p>The smaller 119th sample excludes bills on earlier stage-test and research lists.
        It overlaps the full 119th sample. The expanded study has since scored those bills, so
        their outcomes were available during design. Each sample gets its own review budget.</p>
        <p>Eligible bills can recur from the first Sunday on or after introduction until floor
        consideration or passage. Each following week must fit within the term and end by
        December 10, 2026. The inherited sample excludes same-day advances, late introductions
        without a full 90-day window and families used for training.</p>
        <p>The primary comparison is recall for 20 alerts per week in the smaller 119th sample.
        Other rules are descriptive. Reviewing several thresholds does not select one for live use.
        No alerts are issued by this page.</p>
      </details>`;
    const sample=$('recall-sample'), rule=$('recall-rule');
    function show() {
      const g=report.groups[sample.value], r=g.rules[rule.value];
      const primary=sample.value===report.primary.group && rule.value===report.primary.rule;
      const capped=rule.value.startsWith('top');
      const label=primary?'Primary comparison':'Descriptive comparison';
      $('recall-status').textContent=`${label} · ${count(g.events)} events in ${count(g.n)} bill-weeks · ${count(g.weeks)} weeks · ${count(g.families)} families.`;
      $('recall-takeaway').textContent=g.events?resultLine(r):'';
      $('recall-budget').textContent=capped
        ? `Review up to ${rule.value.slice(3)} bills each Sunday. If fewer qualify, review all of them. Bill ID breaks equal scores at the cutoff.`
        : 'Review every estimate at or above the threshold. There is no weekly cap, and some weeks can have no alerts.';
      const a=r.expanded108, b=r.pooled;
      const metric=(name,field,format=count)=>`<tr><th scope="row">${name}</th>
        <td>${format(a[field])}</td><td>${format(b[field])}</td></tr>`;
      let rows=metric('Recall','recall',rate)+metric('Precision','precision',rate)
        +metric('Alerts per week','per_week',v=>Number.isFinite(v)?decimal(v,2):'—')
        +metric('Events caught','tp')+metric('Events missed','fn')+metric('False alarms','fp')
        +metric('Total alerts','alerts')+metric('Alert rate','alert_rate',rate)
        +metric('Correct negatives','tn')+metric('Accuracy','accuracy',rate);
      if (capped) rows+=metric('Weeks tied at cutoff','tied_weeks');
      const empty=!g.n?'No eligible bill-weeks in this sample.'
        : !g.events?'No observed events. Recall is undefined.'
        : !a.alerts && !b.alerts?'Neither model issued alerts under this rule. Precision is undefined.'
        : !a.alerts || !b.alerts?'A model with no alerts has no measurable precision.':'';
      $('recall-main').innerHTML=`${empty?`<p class="stage-caution">${empty}</p>`:''}
        ${table('Recall and review workload',['Measure','Baseline','Pooled'],rows)}
        <p class="consumer-muted">Recall is the share of events caught. Precision is the share of alerts
        followed by an event. A dash indicates that a rate or estimate was unavailable.</p>`;
      $('recall-contrasts').innerHTML=table('Paired changes for the weekly alert rule',
        ['Measure','Change','Weeks · 95%','Families · 95%'],
        contrast(r.delta.recall,'Recall')+contrast(r.delta.precision,'Precision')
        +contrast(r.delta.alert_rate,'Alert rate')+contrast(g.brier_gain,'Brier gain',signed));
      const quality=['expanded108','pooled'].map((name,i)=>{
        const m=g.arms[name] || {};
        return `<tr><th scope="row">${i?'Pooled':'Baseline'}</th><td>${percent(m.mean_p,4)}</td>
          <td>${percent(g.prevalence,4)}</td><td>${decimal(m.brier,8)}</td>
          <td>${decimal(m.logloss,8)}</td><td>${percent(m.ece,4)}</td></tr>`;
      }).join('');
      $('recall-quality').innerHTML=table('Committee probability quality',
        ['Model','Mean estimate','Observed','Brier loss','Log loss','Calibration error'],quality);
    }
    sample.onchange=rule.onchange=show;
    show();
  }

  function billLink(id) {
    const match=/^(hr|s)([1-9]\d*)-(\d{3})$/.exec(id);
    if (!match) return esc(id);
    const [,type,n,term]=match;
    const house=type==='hr', ordinal=term.endsWith('11') || term.endsWith('12') || term.endsWith('13')
      ? 'th' : ({1:'st',2:'nd',3:'rd'}[term.slice(-1)] || 'th');
    const path=`${term}${ordinal}-congress/${house?'house':'senate'}-bill/${n}`;
    return `<a href="https://www.congress.gov/bill/${path}" target="_blank" rel="noopener noreferrer">
      ${house?'H.R.':'S.'} ${n} · ${term}${ordinal}</a>`;
  }

  function freezePanel(report) {
    const results=$('freeze-records');
    const error=report.last_error?`<p class="stage-caution">${esc(report.last_error)}</p>`:'';
    const active=report.enabled?'Scheduled checks enabled':'Scheduled checks disabled';
    $('freeze-status').textContent=`${active} · Last scan ${moment(report.last_scan)}`;
    if (report.integrity!=='verified') {
      results.innerHTML=report.integrity==='failed'
        ? `<p role="alert" class="stage-caution">The freeze ledger failed verification. Counts and estimates are hidden.</p>${error}`
        : `<p>No verified freeze ledger yet. The first scan establishes which bills already exist.</p>${error}`;
      return;
    }
    const fields=[['baseline','Previously seen bills'],['discovered','Newly discovered'],['frozen','Frozen bills'],
      ['prospective','Prospective'],['catchup','Catch-up'],['pending','Pending'],['blocked','Blocked']];
    const totals=fields.map(([k,label])=>`<div><dt>${label}</dt><dd>${count(report[k])}</dd></div>`).join('');
    const states={prospective:'Prospective',catchup:'Catch-up',blocked:'Blocked'};
    const rows=report.recent.map(r=>{
      const values=['committee_7','advance_90','passage_90'].map(k=>{
        const v=r.probabilities?.[k];
        return `<td>${Number.isFinite(v)?percent(v):'No estimate'}</td>`;
      }).join('');
      return `<tr><th scope="row">${billLink(r.id)}</th><td>${states[r.classification]}</td>
        <td>${esc(r.intro || '—')}</td><td>${moment(r.issued_at)}</td>${values}
        <td class="freeze-reason">${esc(r.reason || '—')}</td></tr>`;
    }).join('');
    results.innerHTML=`${error}
      <p class="consumer-muted">Activated ${moment(report.activated_at)} · Verified local ledger ·
        Scan interval ${count(report.interval_hours)} hours</p>
      <dl class="freeze-totals">${totals}</dl>
      <p>Each newly discovered bill counts once. Frozen bills have at least one estimate. Those
      introduced after the activation date are prospective. The rest are catch-up records.
      Pending bills await usable XML. Blocked bills have no eligible open target.</p>
      <h3>Recent records</h3>
      <p>Each window starts the day after the record is saved, in Eastern time, and ends no later
      than the last full day of Congress. The 7-day target is first substantive committee work by
      the first floor or passage date. The 90-day targets are first advancement (committee work,
      floor action or passage) and passage in the chamber of origin. A missing estimate differs from 0%.</p>
      ${rows?table('Recent official bill freezes',['Bill','Record','Introduced','Saved','Committee · 7d',
        'Advance · 90d','Passage · 90d','Reason'],rows):'<p>No recent bill records to display.</p>'}`;
  }

  async function loadStudy() {
    const root=$('recall-results');
    root.innerHTML='<p role="status">Loading the weekly study…</p>';
    try {
      const report=await api('committee-recall');
      if (current()) recallPanel(report);
    } catch (error) {
      if (!current()) return;
      root.innerHTML=`<p role="alert">${esc(error.message)}</p><button type="button" class="secondary">Retry study</button>`;
      root.querySelector('button').onclick=loadStudy;
    }
  }
  study.ontoggle=()=>{
    if (!study.open || !current()) return;
    study.ontoggle=null;
    loadStudy();
  };

  const refresh=$('freeze-refresh');
  let request=0;
  async function reload() {
    if (!current() || !freezes.open) return;
    const token=++request;
    refresh.disabled=true;
    $('freeze-status').textContent='Reading current official status…';
    try {
      const report=await api('bill-freeze?dataset=official');
      if (current() && token===request) freezePanel(report);
    } catch (error) {
      if (!current() || token!==request) return;
      $('freeze-status').textContent='Current status unavailable.';
      $('freeze-records').innerHTML=`<p role="alert">${esc(error.message)}</p>`;
    } finally {
      if (current() && token===request) refresh.disabled=false;
    }
  }
  freezes.ontoggle=()=>{
    if (freezes.open) reload();
    else ++request;
  };
  refresh.onclick=reload;
}
