import {icon} from './icons.js';

const samples = {
  fresh: '119th Congress, July 3–September 11, 2026. These families had no match in older Congresses or the earlier 119th evaluation.',
  returning: 'Later checkpoints during July 3–September 11, 2026 for 119th families already tested. Results can overlap earlier research.',
  prior119: 'Earlier 119th Congress cases used to evaluate the hierarchy study. Researchers have seen these outcomes.',
  historical: 'Reused cases from the 117th and 118th Congresses. Researchers have seen these outcomes.',
  late: 'New 119th Congress families, September 12–November 26, 2026. This shorter window covers only two early targets.',
  autumn: '117th and 118th Congress checkpoints from August 1–December 19 in 2022 and 2024. This shorter window covers only two early targets.'
};
const candidates = [
  ['current','Stage model'], ['hierarchy','Hierarchical'], ['recommended','Core additions'],
  ['seasonal','Core + season'], ['full','Full model']
];
const features = [
  ['priority','Priority'], ['schedule','Recorded activity'], ['coalition','Coalition'],
  ['notices','House notices'], ['season','Season'], ['reciprocity','Reciprocity']
];
const tests = [
  ['recommended','Core vs. hierarchical'], ['full','Full vs. hierarchical'], ['extras','Full vs. core'],
  ['vs_current','Full vs. stage model'], ['recommended_practical','Core vs. 98% of hierarchical loss'],
  ['full_practical','Full vs. 98% of hierarchical loss']
];
const percent = x => Number.isFinite(x) ? (100*x).toFixed(2) + '%' : 'Unavailable';
const constantNotice = s => ['intro', 'intro_next', 'short_intro'].includes(s.id);
const yesNo = x => typeof x === 'boolean' ? (x ? 'Yes' : 'No') : 'Unavailable';
const warning = s => !s.n ? 'No eligible cases' : s.single_class ? 'Only one outcome observed'
  : s.sparse ? 'Fewer than 10 events or non-events' : '';

export function priorityComparison({api, $, esc, current, count, decimal, change, interval, table}) {
  const panel = $('stage-priority'), root = panel.querySelector('div');
  panel.ontoggle = () => {
    if (!panel.open || !current()) return;
    panel.ontoggle = null;
    load();
  };

  async function load() {
    root.innerHTML = '<p role="status">Loading the priority comparison…</p>';
    try {
      const {cohorts} = await api('stage-priority');
      if (!current()) return;
      if (!cohorts.length) {
        root.innerHTML = '<p role="status">No priority results were saved.</p>';
        return;
      }
      root.innerHTML = `
        <div class="hierarchy-heading"><h2>Which signals improved predictions?</h2>
          <a class="secondary" href="/api/stage-priority" download="stage-priority.json">${icon('download')}Priority study JSON</a></div>
        <p>Core additions combine priority, recorded activity, coalition history and House floor notices
        with the hierarchical model. The full model also uses season and reciprocal cosponsorship.
        Cosponsorship is a proxy for support. It cannot establish a vote trade or logrolling.</p>
        <div class="consumer-form hierarchy-filters">
          <label>Evaluation group<select id="priority-cohort">
            ${cohorts.map(g => `<option value="${esc(g.id)}" ${g.id==='fresh'?'selected':''}>${count(g.days)} days · ${esc(g.label)}</option>`).join('')}
          </select></label>
          <label>Compare scores<select id="priority-score">
            <option value="brier">Brier loss</option><option value="log_loss">Log loss</option>
            <option value="accuracy">Accuracy at 50%</option>
          </select></label>
        </div>
        <p id="priority-sample"></p>
        <p role="status" id="priority-status"></p>
        <p class="consumer-muted">The final column lists additions with lower Brier loss, a positive lower
        95% bound on the gain, and at least 10 events and 10 non-events. It excludes notices at
        introduction, which could not vary under the timing rule.
        Select any target for all gains and decision counts. <span class="stage-scroll-tip">Scroll across for more columns.</span></p>
        <div id="priority-overview"></div>
        <details class="research-tools"><summary>Signals, uncertainty and limitations</summary>
          <p>Training used the 115th and 116th Congresses. Brier loss averages squared probability errors.
          Log loss gives a larger penalty to confident errors. Smaller values are better for both.
          The 14-day and 90-day groups answer different questions and should be read separately.</p>
          <p>Priority uses leadership, bill number, party support and companion-bill indicators.
          Recorded activity uses actions already reported, such as hearings, committee work and calendar placement.
          Coalition measures draw on cosponsor activity and member history.</p>
          <p>House notices use individual bill listings published before the checkpoint day. Weekly schedules
          were available for 304 of the 520 Mondays checked. Gaps and later revisions can hide earlier notices.
          These listings cover possible House consideration only. Season uses the calendar, including
          election and fiscal dates. Reciprocity measures cosponsorship in both directions.</p>
          <p>These reconstructed cases can share families or recur across targets. The study resampled
          whole bill families in 10,000 paired draws. Intervals describe each comparison separately and
          do not adjust for testing many targets. Earlier studies examined related data. Neither the screens
          nor the scores authorize release or alter forecasts.</p>
        </details>
        <section id="priority-detail"></section>`;
      const cohort = $('priority-cohort'), metric = $('priority-score'), detail = $('priority-detail');
      let selected = 0;
      function render() {
        const group = cohorts.find(g => g.id === cohort.value);
        const stages = group.stages, accuracy = metric.value === 'accuracy';
        $('priority-sample').textContent = samples[group.id];
        $('priority-status').textContent = `${count(group.days)} days · ${count(group.bills)} bills · ${count(group.cases)} evaluations across targets. `
          + (accuracy ? 'Higher accuracy is better, but rare events can be missed.' : 'Lower loss is better.');
        if (!stages.length) {
          $('priority-overview').textContent = 'This group has no saved targets.';
          detail.replaceChildren();
          return;
        }
        const rows = stages.map((s, i) => {
          const gains = features.filter(([k]) => s.contrasts[k]?.supported && !(k === 'notices' && constantNotice(s)))
            .map(([,label]) => label);
          return `<tr><th scope="row"><button type="button" data-priority-index="${i}"
            aria-pressed="${selected===i}" aria-controls="priority-detail">
            <span>${esc(s.label)}<small>${esc(s.target)}</small>
            ${warning(s)?`<small class="stage-caution">${warning(s)}</small>`:''}</span>${icon('chevron')}</button></th>
            <td>${count(s.events)} / ${count(s.n)}</td>
            ${['hierarchy','recommended','full'].map(k=>{
              const x=s.arms[k]?.[metric.value];
              return `<td>${accuracy ? percent(x) : decimal(x)}</td>`;
            }).join('')}
            <td>${s.n ? gains.join(', ') || 'None' : 'Unavailable'}</td></tr>`;
        }).join('');
        $('priority-overview').innerHTML = table('Stage results and supported feature gains',
          ['Stage and target','Events / cases','Hierarchical','Core additions','Full model','Supported Brier gains'], rows);
        const buttons = root.querySelectorAll('[data-priority-index]');
        function choose(i, focus) {
          selected = i;
          const s = stages[i];
          buttons.forEach((button, j) => button.setAttribute('aria-pressed', String(i===j)));
          detail.innerHTML = `<h3 tabindex="-1">${esc(s.label)} → ${esc(s.target)}</h3>
            <p>${count(group.days)} days · ${count(s.events)} events in ${count(s.n)} evaluations from ${count(s.families)} families.
            Training used ${count(s.train_n)} cases with ${count(s.train_events)} events.</p>
            ${warning(s)?`<p class="stage-caution">${warning(s)}. Interpret this target cautiously.</p>`:''}
            ${s.n ? results(s) : ''}
            <button type="button" class="secondary" id="priority-return">${icon('arrowLeft')}Back to targets</button>`;
          $('priority-return').onclick = () => buttons[i].focus();
          if (focus) {
            detail.querySelector('h3').focus({preventScroll:true});
            detail.scrollIntoView({block:'start'});
          }
        }
        buttons.forEach((button, i) => button.onclick = () => choose(i, true));
        choose(selected, false);
      }
      cohort.onchange = () => { selected = 0; render(); };
      metric.onchange = render;
      render();
    } catch (error) {
      if (!current()) return;
      root.innerHTML = `<p role="alert">${esc(error.message)}</p><button type="button" class="secondary">Retry priority study</button>`;
      root.querySelector('button').onclick = load;
    }
  }

  function results(stage) {
    const contrastRows = pairs => pairs.map(([k,label]) => {
      const contrast = stage.contrasts[k];
      const note = k === 'notices' && constantNotice(stage)
        ? '<small class="stage-caution">No variation at introduction</small>' : '';
      return `<tr><th scope="row">${label}${note}</th><td>${change(contrast?.delta,6)}</td>
        <td>${interval(contrast?.ci)}</td><td>${yesNo(contrast?.supported)}</td></tr>`;
    }).join('');
    const headings = ['Comparison','Brier gain','Paired 95% interval','Raw support'];
    const scores = (label, arms) => table(label, ['Model','Brier loss','Log loss','Accuracy','Hits','Misses','False alarms','Correct negatives'],
      arms.map(([k,name])=>{
        const a=stage.arms[k];
        return `<tr><th scope="row">${name}</th><td>${decimal(a?.brier)}</td><td>${decimal(a?.log_loss)}</td>
          <td>${percent(a?.accuracy)}</td><td>${count(a?.tp)}</td><td>${count(a?.fn)}</td><td>${count(a?.fp)}</td><td>${count(a?.tn)}</td></tr>`;
      }).join(''));
    return `<h4>Gains by signal</h4>
      <p>Positive values mean lower Brier loss with that signal. Each of the first four compares the
      core model with the same model omitting that group. Season is added to the core model.
      Reciprocity is added after season. The last row tests season with reciprocity already present.</p>
      ${table('Changes by feature group',headings,contrastRows([...features,['season_conditional','Season with reciprocity']]))}
      ${constantNotice(stage) ? `<p class="stage-caution">House notices cannot precede the introduction
        checkpoint under this rule. The saved support test can flag rounding differences near
        10⁻¹⁸. Those differences carry no predictive information.</p>` : ''}
      <h4>Scores and decisions</h4>
      <p>Probabilities of 50% or more count as positive. Accuracy may look high even when every event is missed.</p>
      ${scores('Scores and decisions by model', candidates)}
      <details class="research-tools"><summary>Models omitting one group</summary>
        ${scores('Scores when omitting a group', features.slice(0,4).map(([k,label])=>['without_'+k,'Core without '+label.toLowerCase()])
          .concat([['without_season','Full without season']]))}</details>
      <h4>Did the models clear the 2% screen?</h4>
      <p>Core additions · ${yesNo(stage.recommended_screen)}. Full model · ${yesNo(stage.full_screen)}.</p>
      <p>Each needs a supported gain against 98% of the hierarchical model’s Brier loss, positive baseline
      loss and no increase in log loss. The last two rows show the margin beyond this threshold.</p>
      ${table('Model comparisons and practical thresholds',headings,contrastRows(tests))}`;
  }
}
