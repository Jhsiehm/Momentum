import {icon} from './icons.js';

const count = n => Number.isInteger(n) ? n.toLocaleString('en-US') : 'Unavailable';
const decimal = (n, digits = 5) => Number.isFinite(n) ? n.toFixed(digits) : 'Unavailable';
const change = (n, digits = 5) => {
  if (!Number.isFinite(n)) return 'Unavailable';
  if (n === 0) return decimal(0, digits);
  const value = Math.abs(n).toFixed(digits);
  return (n > 0 ? '+' : '−') + (Number(value) === 0 ? Math.abs(n).toPrecision(2) : value);
};
const percent = n => Number.isFinite(n) ? change(100 * n, 2) + '%' : 'Unavailable';
const interval = ci => Array.isArray(ci) && ci.length === 2 && ci.every(Number.isFinite)
  ? change(ci[0]) + ' to ' + change(ci[1]) : 'Unavailable';
const caution = s => s.single_class ? 'Only one outcome in at least one Congress'
  : s.sparse ? 'Fewer than 10 examples of one outcome in at least one Congress' : '';

function table(label, headings, rows) {
  return `<div class="table-wrap" role="region" aria-label="${label}" tabindex="0">
    <table><caption class="sr-only">${label}</caption>
    <thead><tr>${headings.map(h => `<th scope="col">${h}</th>`).join('')}</tr></thead>
    <tbody>${rows}</tbody></table></div>`;
}

export function createStageBacktest({api, $, esc, state, switchPage}) {
  function comparisons(current) {
    const panel = $('stage-categories');
    panel.ontoggle = () => {
      if (!panel.open || !current()) return;
      panel.ontoggle = null;
      panel.querySelector('div').innerHTML = `
        <p>These historical rates follow bills introduced in the 115th–118th Congresses through the
        end of their own Congress, including bills signed after adjournment. They describe recorded
        outcomes, separate from the 90-day forecasts. Subject and referral groups overlap.</p>
        <p class="consumer-muted">Industry, sector and bill type are inferred from metadata. Official subject
        coverage was selective. Only 7 of the 16,602 bills without subject labels passed their first chamber.</p>
        <div class="consumer-form atlas-filters">
          <label>Group by<select id="atlas-dimension">
            <option value="policy">Policy area</option><option value="bill_type">Bill type</option>
            <option value="industry">Industry or public domain</option><option value="sector">Sector within industry</option>
            <option value="topic">Official subject</option><option value="referral">Initial committee code</option>
            <option value="policy_type">Bill type within policy</option><option value="policy_topic">Subject within policy</option>
          </select></label>
          <label>Outcome<select id="atlas-event">
            <option value="movement">Committee work or further</option><option value="origin">Passed first chamber</option>
            <option value="both">Passed both chambers</option><option value="law" selected>Became law</option>
          </select></label>
          <label>Sort by rate<select id="atlas-order"><option value="high">Highest first</option>
            <option value="low">Lowest first</option></select></label>
          <label>Search groups<input id="atlas-query" type="search" placeholder="Name or code"></label>
          <label class="consumer-check"><input id="atlas-all" type="checkbox">Include smaller and fallback groups</label>
        </div>
        <p class="consumer-muted">By default, groups need 200 bills overall, 30 per Congress and 100 bill families.
        Fallback labels are excluded. Each gap compares the group’s rate with the rate for all bills
        weighted to match its Congress, chamber and introduction quarter. Gaps are in percentage points.</p>
        <div class="atlas-paging"><span role="status" id="atlas-status"></span>
          <button type="button" class="secondary" id="atlas-previous" disabled>Previous</button>
          <button type="button" class="secondary" id="atlas-next" disabled>Next</button></div>
        <div id="atlas-rows"></div>
        <p class="consumer-muted">Each 95% Wilson interval describes one group. It does not adjust for related
        bills or multiple comparisons. Official policy and subject labels may have been added later.</p>`;
      const dimension = $('atlas-dimension'), event = $('atlas-event'), order = $('atlas-order');
      const search = $('atlas-query'), all = $('atlas-all'), status = $('atlas-status'), result = $('atlas-rows');
      const previous = $('atlas-previous'), next = $('atlas-next'), pageSize = 12;
      let request = 0, records = null, offset = 0;
      const rate = value => (100 * Number(value)).toFixed(2) + '%';
      function draw(start = 0) {
        if (!records) return;
        offset = start;
        const key = event.value, query = search.value.trim().toLowerCase();
        const direction = order.value === 'low' ? 1 : -1;
        const hits = records.filter(r => (all.checked || r.rankable === '1') &&
          (r.parent + ' ' + r.category).toLowerCase().includes(query));
        hits.sort((a, b) => direction * (a[key + '_rate'] - b[key + '_rate']));
        const end = Math.min(hits.length, offset + pageSize);
        previous.disabled = offset === 0;
        next.disabled = end === hits.length;
        status.textContent = hits.length ? `Groups ${count(offset + 1)}–${count(end)} of ${count(hits.length)}`
          : 'No matching groups. Change the search or include smaller groups.';
        const rows = hits.slice(offset, end).map(r => `<tr>
          <th scope="row">${r.parent ? `<small>${esc(r.parent)}</small>` : ''}${esc(r.category)}
            ${r.rankable !== '1' ? '<small class="stage-caution">Outside ranking rules</small>' : ''}</th>
          <td>${count(Number(r[key + '_events']))} / ${count(Number(r.n))}</td><td>${rate(r[key + '_rate'])}</td>
          <td>${rate(r[key + '_low'])} to ${rate(r[key + '_high'])}</td>
          <td>${change(100 * Number(r[key + '_gap']), 2)} pp</td><td>${count(Number(r.families))}</td></tr>`).join('');
        result.innerHTML = rows ? table('Historical rates by group',
          ['Group', 'Events / bills', 'Rate', '95% Wilson interval', 'Gap', 'Families'], rows) : '';
      }
      async function load() {
        const id = ++request, name = dimension.value;
        records = null;
        previous.disabled = next.disabled = true;
        result.replaceChildren();
        status.textContent = 'Loading historical comparisons…';
        try {
          const data = await api('stage-categories?dimension=' + encodeURIComponent(name));
          if (!current() || id !== request) return;
          if (data.dimension !== name || !Array.isArray(data.rows)) throw new Error('Unexpected comparison data.');
          records = data.rows;
          draw();
        } catch (error) {
          if (!current() || id !== request) return;
          status.textContent = '';
          result.innerHTML = `<p role="alert">${esc(error.message)}</p><button type="button" class="secondary">Try again</button>`;
          result.querySelector('button').onclick = load;
        }
      }
      dimension.onchange = load;
      event.onchange = order.onchange = all.onchange = search.oninput = () => draw();
      previous.onclick = () => draw(offset - pageSize);
      next.onclick = () => draw(offset + pageSize);
      load();
    };
  }

  function overview(stages) {
    const rows = stages.map((s, index) => `<tr>
      <th scope="row"><button type="button" data-stage-index="${index}" aria-pressed="${index === 0}"
        aria-controls="stage-detail"><span>${esc(s.label)}<small>${esc(s.target)}</small>
        ${caution(s) ? `<small class="stage-caution">${caution(s)}</small>` : ''}</span>${icon('chevron')}</button></th>
      <td>${decimal(s.baseline_brier)}</td><td>${decimal(s.model_brier)}</td>
      <td>${percent(s.skill)}</td><td>${interval(s.ci)}</td></tr>`).join('');
    return table('Brier loss by legislative stage',
      ['Stage and target', 'Baseline', 'Model', 'Relative gain', '95% interval for difference'], rows);
  }

  function scores(periods) {
    const rows = periods.map(p => ['baseline', 'model'].map(method => {
      const m = p[method];
      return `<tr><th scope="row">${count(p.congress)}th · ${method === 'baseline' ? 'Baseline' : 'Model'}</th>
        <td>${count(p.events)} / ${count(p.n)}</td><td>${decimal(m?.expected, 1)}</td>
        <td>${decimal(m?.brier)}</td><td>${decimal(m?.log_loss)}</td>
        <td>${count(m?.top_hits)} / ${count(m?.top_n)}</td></tr>`;
    }).join('')).join('');
    return table('Evaluation results by Congress and model',
      ['Congress and method', 'Events / bills', 'Expected events', 'Brier', 'Log loss', 'Top hits / ranked'], rows);
  }

  function threshold(pooled) {
    if (!pooled?.baseline || !pooled?.model) return '';
    const rate = n => Number.isFinite(n) ? (100 * n).toFixed(2) + '%' : 'Unavailable';
    // The saved recall field describes the top 20. Threshold recall uses the confusion counts.
    const recall = m => Number.isInteger(m.tp) && Number.isInteger(m.fn) && m.tp + m.fn > 0
      ? rate(m.tp / (m.tp + m.fn)) : 'Unavailable';
    const metrics = [
      ['Accuracy', m => rate(m.accuracy)], ['Recall', recall],
      ['True positives', m => count(m.tp)], ['Misses', m => count(m.fn)],
      ['False alarms', m => count(m.fp)], ['True negatives', m => count(m.tn)]
    ];
    const rows = metrics.map(([label, format]) => `<tr><th scope="row">${label}</th>
      <td>${format(pooled.baseline)}</td><td>${format(pooled.model)}</td></tr>`).join('');
    return `<section class="stage-threshold"><h3>Accuracy at a 50% threshold</h3>
      <p>Across both evaluation Congresses, ${count(pooled.events)} of ${count(pooled.n)} bills reached the target.
      A probability of 50% or higher counts as a prediction that the event will occur.</p>
      ${table('Pooled results at a 50% threshold', ['Measure', 'Baseline', 'Model'], rows)}
      <p class="consumer-muted">Accuracy counts all correct calls. When events are rare, predicting no events can
      score high accuracy and miss every one. Recall shows the share of actual events correctly predicted.</p></section>`;
  }

  function omissions(s, evaluation) {
    const withIntervals = s.ablation.some(a => Array.isArray(a.ci));
    const rows = s.ablation.map(a => `<tr><th scope="row">${esc(a.label)}</th>
      ${evaluation.map((_, i) => `<td>${change(a.periods?.[i], 6)}</td>`).join('')}
      <td>${change(a.delta, 6)}</td>${withIntervals ? `<td>${interval(a.ci)}</td>` : ''}</tr>`).join('');
    return `<h3>Which inputs helped?</h3>
      <p>Each row compares a model that leaves out one group of inputs with the full model.
      A positive change means including those inputs reduced Brier loss.
      These comparisons cannot identify the cause of a bill’s success.</p>
      ${table('Change in Brier loss when inputs are omitted',
        ['Inputs left out', ...evaluation.map(c => count(c) + 'th'), 'Mean change',
          ...(withIntervals ? ['95% interval'] : [])], rows)}`;
  }

  function detail(s, evaluation) {
    return `<h2 tabindex="-1">${esc(s.label)}</h2>
      <p><strong>Target</strong> · ${esc(s.target)}</p>
      ${caution(s) ? `<p class="stage-caution">${caution(s)}. Interpret this comparison cautiously.</p>` : ''}
      <p>Training data included ${count(s.train_events)} events among ${count(s.train_n)} bills.</p>
      ${typeof s.practical_screen === 'boolean' ? `<details class="research-tools">
        <summary>Exploratory benchmark · ${s.practical_screen ? 'Met' : 'Not met'}</summary>
        <p>The study required at least 2% lower mean Brier loss. The upper 95% bound for model loss
        minus 98% of baseline loss also had to fall below zero. In each Congress both outcomes had to
        occur, Brier loss had to improve and log loss could be no worse. At least 9,000 of 10,000
        family resamples had to be usable. Meeting this benchmark does not validate live predictions.</p>
      </details>` : ''}
      ${scores(s.periods)}
      <p class="consumer-muted">Expected events equal the sum of predicted probabilities. Top hits count events among the
      20 highest ranked bills, or all bills when fewer than 20 qualified. Lower log loss is better.</p>
      ${threshold(s.pooled)}
      ${s.ablation?.length ? omissions(s, evaluation) : ''}
      ${Number.isFinite(s.policy_delta) ? `<p class="consumer-note"><strong>Policy sensitivity</strong> · ${change(s.policy_delta, 6)}.
        This compares the main model’s Brier loss with the loss after adding the current policy label.
        A positive number favors adding it. The label may have been assigned after the prediction date.</p>` : ''}
      <button type="button" class="secondary" id="stage-return">${icon('arrowLeft')}Back to stages</button>`;
  }

  async function show() {
    switchPage('stage-backtest', 'Stage backtest');
    const generation = state.generation;
    const current = () => state.page === 'stage-backtest' && state.generation === generation;
    const root = $('content-page');
    root.scrollTop = 0;
    root.innerHTML = '<p class="page-empty" role="status">Loading the saved stage backtest…</p>';
    try {
      const {training, evaluation, stages, version} = await api('stage-backtest');
      if (!current()) return;
      if (!stages.length) {
        root.innerHTML = '<div class="page-empty" role="status"><h1>Stage backtest</h1><p>No stage results were saved.</p></div>';
        return;
      }
      const congresses = values => values.map(c => count(c) + 'th').join(' and ');
      root.innerHTML = `<div class="consumer-page research-page stage-backtest">
        <header class="consumer-heading"><div>
          <h1 tabindex="-1">Stage backtest</h1>
          <p>This retrospective test uses reconstructed events from the ${congresses(training)}
          Congresses for training. The ${congresses(evaluation)} Congresses were held out of model fitting.
          Researchers had already examined their outcomes during development.</p>
        </div><a class="secondary" href="/api/stage-backtest" download="stage-backtest.json">${icon('download')}Save JSON</a></header>
        <section class="consumer-section">
          <h2>Prediction error over the next 90 days</h2>
          <p>Each row tests a different starting point or target. Lower Brier loss is better.
          A positive relative gain means the model reduced error compared with the baseline.
          Each Congress counts equally.</p>
          <p class="consumer-muted">Choose a target to see its results by Congress and compare model inputs.
          <span class="stage-scroll-tip">Scroll across the tables for more columns.</span></p>
          ${overview(stages)}
          <details class="research-tools"><summary>How to read the comparison</summary>
            <p>Origin passage means the bill passed the chamber where it was introduced. Day 30 measures
            from 30 days after introduction and excludes events on either boundary of its 90-day window.
            Bills may appear in more than one row.</p>
            <p>The baseline smooths historical event rates by legislative stage, chamber and time left in
            Congress. At day 30 the baseline also accounts for committee reporting.
            The model uses regularized logistic regression. Brier loss averages the squared
            difference between each probability and its observed outcome.</p>
            <p>The descriptive 95% interval measures model loss minus baseline loss. Negative values favor
            the model. An interval spanning zero includes both directions. The study resampled whole
            bill families and made no adjustment for multiple comparisons.</p>
            <p>These retrospective results do not establish performance on future bills. Viewing this report
            leaves saved forecasts and the live model unchanged.</p>
            <p class="consumer-muted">Report version · ${esc(version)}</p>
          </details>
          <details class="research-tools" id="stage-categories">
            <summary>Policy and topic comparisons</summary><div></div>
          </details>
        </section>
        <section class="consumer-section" id="stage-detail"></section>
      </div>`;
      const buttons = root.querySelectorAll('[data-stage-index]');
      const target = $('stage-detail');
      function select(index, moveFocus) {
        buttons.forEach((b, i) => b.setAttribute('aria-pressed', String(i === index)));
        target.innerHTML = detail(stages[index], evaluation);
        $('stage-return').onclick = () => buttons[index].focus();
        if (moveFocus) {
          target.querySelector('h2').focus({preventScroll: true});
          target.scrollIntoView({block: 'start'});
        }
      }
      buttons.forEach((b, i) => b.onclick = () => select(i, true));
      comparisons(current);
      select(0, false);
      root.querySelector('h1').focus({preventScroll: true});
    } catch (error) {
      if (!current()) return;
      root.innerHTML = `<div class="page-empty"><h1>Stage backtest</h1>
        <p role="alert">Could not load the historical report. ${esc(error.message)}</p>
        <button type="button" class="secondary" id="stage-retry">Try again</button></div>`;
      $('stage-retry').onclick = show;
    }
  }
  return {show};
}
