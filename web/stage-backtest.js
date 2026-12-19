import {icon} from './icons.js';
import {priorityComparison} from './stage-priority.js';
import {agendaComparison} from './stage-agenda.js';
import {expandedComparison} from './stage-expanded.js';
import {committeeRecall} from './committee-recall.js';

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

  function categoryScores(current) {
    const panel = $('stage-score-search');
    panel.ontoggle = () => {
      if (!panel.open || !current()) return;
      panel.ontoggle = null;
      panel.querySelector('div').innerHTML = `
        <p>Compare the same 90-day evaluations within groups. Issue, action and geographic tags come from
        introduced titles, separate from the full-text review. A shared title does not establish a country’s
        role or the effect of a proposal. Groups can overlap.</p>
        <div class="consumer-form hierarchy-filters">
          <label>Evaluation group<select id="scores-cohort"><option value="fresh">119th · New families</option>
            <option value="historical">117th–118th · Reused cases</option></select></label>
          <label>Starting stage and target<select id="scores-stage">
            <option value="intro_next">Introduction → Committee work or further</option>
            <option value="committee_next">Committee → Floor or first passage</option>
            <option value="floor">Floor → Origin passage</option>
            <option value="first">One chamber → Both chambers</option>
            <option value="second">Both chambers → Enactment</option>
            <option value="resolve">Resolving differences → Enactment</option>
            <option value="intro">Introduction → Origin passage</option>
            <option value="committee">Committee → Origin passage</option>
            <option value="day30">Day 30 → Origin passage</option>
          </select></label>
          <label>Category<select id="scores-group">
            <option value="all">All bills</option><option value="policy">Policy</option>
            <option value="type">Bill type</option><option value="policy_type">Policy and type</option>
            <option value="issue">Issue</option><option value="action" selected>Action</option>
            <option value="region">Region</option><option value="subregion">Subregion</option>
            <option value="area">Named area</option><option value="country">Country or territory</option>
            <option value="country_action">Country and action</option>
            <option value="policy_type_action">Policy, type and action</option>
          </select></label>
          <label>Search within category<input type="search" id="scores-search" placeholder="e.g. export bans"></label>
          <label class="consumer-check"><input type="checkbox" id="scores-support">Only show groups with enough cases</label>
        </div>
        <p class="consumer-muted">Groups need 100 cases, 50 families and at least 10 events and 10 non-events
        for the sample-size check. Each cell shows Brier loss above accuracy at a 50% threshold.
        Lower loss is better. Open a row for its training counts, observed rate and score differences.</p>
        <div class="atlas-paging"><span role="status" id="scores-status"></span>
          <button type="button" class="secondary" id="scores-prev" disabled>Previous</button>
          <button type="button" class="secondary" id="scores-next" disabled>Next</button></div>
        <div id="scores-rows"></div>`;
      const cohort = $('scores-cohort'), stage = $('scores-stage'), group = $('scores-group');
      const search = $('scores-search'), support = $('scores-support'), status = $('scores-status');
      const prev = $('scores-prev'), next = $('scores-next'), results = $('scores-rows');
      const number = v => v == null || String(v).trim() === '' ? NaN : Number(v);
      const pct = v => Number.isFinite(number(v)) ? (100 * number(v)).toFixed(2) + '%' : 'Unavailable';
      const differences = [
        ['hierarchy_minus_current', 'Hierarchical − current'], ['type_only_minus_current', 'Type only − current'],
        ['hierarchy_minus_type_only', 'Hierarchical − type only'], ['specific_minus_current', 'Detailed title − current'],
        ['specific_minus_hierarchy', 'Detailed title − hierarchical']
      ];
      let request = 0, records = null, offset = 0;
      const pageSize = 8;
      function draw(start = 0) {
        if (!records) return;
        offset = start;
        const words = search.value.trim().toLowerCase().split(/[\s/|,]+/);
        const hits = records.filter(r => (!support.checked || r.supported === '1')
          && words.every(w => r.level.toLowerCase().includes(w)));
        const end = Math.min(offset + pageSize, hits.length);
        prev.disabled = offset === 0;
        next.disabled = end === hits.length;
        status.textContent = hits.length ? `Groups ${count(offset+1)}–${count(end)} of ${count(hits.length)}`
          : 'No matching groups. Try a different category, search or sample-size filter.';
        const rows = hits.slice(offset, end).map((r, i) => {
          const alert = r.n === '0' ? 'No evaluated cases' : r.sparse === '1' ? 'Fewer than 10 events or non-events'
            : r.supported !== '1' ? 'Below sample-size threshold' : '';
          return `<tr><th scope="row"><button type="button" data-score-row="${i}" aria-expanded="false"
            aria-controls="score-more-${i}">${esc(r.level)}</button>
            ${alert ? `<small class="stage-caution">${alert}</small>` : ''}</th>
            <td>${count(number(r.events))} / ${count(number(r.n))}</td>
            ${['current','hierarchy','type_only','specific'].map(k =>
              `<td>${decimal(number(r[k+'_brier']))}<small>${pct(r[k+'_accuracy'])}</small></td>`).join('')}</tr>
            <tr id="score-more-${i}" hidden><td colspan="6"><div class="score-notes">
              <p>Training events / cases · ${count(number(r.train_events))} / ${count(number(r.train_n))}.
              Evaluation families · ${count(number(r.families))}.</p>
              <p>Observed rate · ${pct(r.rate)}. 95% Wilson interval · ${pct(r.wilson_low)} to ${pct(r.wilson_high)}.
              These intervals treat bills separately, even within the same family.</p>
              <p>Detailed model offset in log odds · ${change(number(r.specific_offset))}.
              A missing value means this label has no direct fitted term.</p>
              <p>Negative Brier differences favor the first model in each pair.</p>
              ${differences.map(([key,label])=>`<span>${label} · ${change(number(r[key]),6)}</span>`).join('')}
            </div></td></tr>`;
        }).join('');
        results.innerHTML = rows ? table('Category Brier loss and threshold accuracy',
          ['Group', 'Events / cases', 'Current', 'Hierarchical', 'Type only', 'Detailed title'], rows) : '';
        results.querySelectorAll('[data-score-row]').forEach(button => button.onclick = () => {
          const row = $(button.getAttribute('aria-controls'));
          row.hidden = !row.hidden;
          button.setAttribute('aria-expanded', String(!row.hidden));
        });
      }
      async function load() {
        const id = ++request;
        records = null;
        prev.disabled = next.disabled = true;
        results.replaceChildren();
        status.textContent = 'Loading category scores…';
        try {
          const filters = {cohort:cohort.value, stage:stage.value, group:group.value};
          const data = await api('stage-hierarchy/categories?' + new URLSearchParams(filters));
          if (!current() || id !== request) return;
          if (Object.keys(filters).some(k => data[k] !== filters[k]) || !Array.isArray(data.rows)) {
            throw new Error('Unexpected category score data.');
          }
          records = data.rows.sort((a,b) => number(b.n) - number(a.n) || a.level.localeCompare(b.level, 'en-US'));
          draw();
        } catch (error) {
          if (!current() || id !== request) return;
          status.textContent = '';
          results.innerHTML = `<p role="alert">${esc(error.message)}</p><button type="button" class="secondary">Try again</button>`;
          results.querySelector('button').onclick = load;
        }
      }
      cohort.onchange = stage.onchange = group.onchange = load;
      support.onchange = search.oninput = () => draw();
      prev.onclick = () => draw(offset - pageSize);
      next.onclick = () => draw(offset + pageSize);
      load();
    };
  }

  function bodySearch(current) {
    const panel = $('stage-bodies'), root = panel.querySelector('div');
    const endpoint = 'stage-hierarchy/mentions';
    panel.ontoggle = () => {
      if (!panel.open || !current()) return;
      panel.ontoggle = null;
      open();
    };
    async function open() {
      root.innerHTML = '<p role="status">Loading full-text tags…</p>';
      try {
        const {options} = await api(endpoint);
        if (!current()) return;
        const menu = (key, label) => `<label>${label}<select id="body-${key}"><option value="">Any</option>
          ${options[key].map(v => `<option>${esc(v)}</option>`).join('')}</select></label>`;
        root.innerHTML = `
          <p>Find mentions in the legislative text of House and Senate bills from the 115th–119th Congresses.
          All selected tags must occur in the same published version and session. They may appear in unrelated
          sections. A match alone cannot establish the target or legal effect of a proposal.</p>
          <div class="consumer-form hierarchy-filters">
            ${menu('country','Country or territory')}${menu('action','Action')}${menu('area','Named area')}
            <label class="consumer-check"><input id="body-intro" type="checkbox">Introduced text only</label>
          </div>
          <div class="atlas-paging"><span role="status" id="body-status"></span>
            <button type="button" class="secondary" id="body-prev" disabled>Previous</button>
            <button type="button" class="secondary" id="body-next" disabled>Next</button></div>
          <div id="body-rows"></div>
          <p class="consumer-muted">Exact tag matches from GovInfo XML. Rules can miss mentions or match them in error.
          Of 74,254 records, 392 had no XML, 587 had only later versions and one had an empty body.
          Titles and summaries are excluded here. Bill links open the text page on Congress.gov.
          This review is separate from prediction scores.</p>`;
        const prev = $('body-prev'), next = $('body-next'), status = $('body-status'), results = $('body-rows');
        let page = 1, request = 0;
        async function search(target = 1) {
          const id = ++request;
          prev.disabled = next.disabled = true;
          results.replaceChildren();
          const filters = new URLSearchParams();
          for (const key of ['country','area','action']) {
            const value = $('body-' + key).value;
            if (value) filters.set(key, value);
          }
          if (!filters.toString()) {
            status.textContent = 'Choose one or more tags to find bills.';
            return;
          }
          filters.set('page', target);
          if ($('body-intro').checked) filters.set('introduced', '1');
          status.textContent = 'Looking up bill versions…';
          try {
            const {rows, total, offset, versions} = await api(endpoint + '?' + filters);
            if (!current() || id !== request) return;
            const entries = rows.map(r => {
              const [,kind,n,c] = /^(hr|s)(\d+)-(11[5-9])$/.exec(r.id);
              const chamber = kind === 'hr' ? 'house' : 'senate';
              const url = `https://www.congress.gov/bill/${c}th-congress/${chamber}-bill/${n}/text`;
              const tags = r.versions.map(v => `${esc(v.version.toUpperCase())} (session ${count(v.session)})`);
              return `<tr><th scope="row"><a href="${url}" target="_blank" rel="noopener noreferrer">
                ${kind === 'hr' ? 'H.R.' : 'S.'} ${n} · ${c}th</a></th><td>${tags.join(', ')}</td></tr>`;
            }).join('');
            page = target;
            prev.disabled = page === 1;
            next.disabled = offset + rows.length >= total;
            status.textContent = total
              ? `Bills ${count(offset+1)}–${count(offset+rows.length)} of ${count(total)} · ${count(versions)} matching versions`
              : 'No versions matched all selected tags.';
            results.innerHTML = entries ? table('Matched bill versions', ['Bill and Congress', 'Matching versions'], entries) : '';
          } catch (error) {
            if (!current() || id !== request) return;
            status.textContent = '';
            retry(results, error, () => search(target));
          }
        }
        root.querySelectorAll('select,input').forEach(el => el.onchange = () => search());
        prev.onclick = () => search(page-1);
        next.onclick = () => search(page+1);
        search();
      } catch (error) {
        if (current()) retry(root, error, open);
      }
    }
    function retry(node, error, run) {
      node.innerHTML = `<p role="alert">${esc(error.message)}</p><button type="button" class="secondary">Try again</button>`;
      node.querySelector('button').onclick = run;
    }
  }

  async function hierarchy(current) {
    const section = $('stage-hierarchy');
    const descriptions = {
      fresh: ['119th Congress · New families',
        'Complete 90-day windows through September 30, 2026. These families had no match in the 115th–118th Congresses. Earlier research had already examined some 119th Congress records.'],
      historical: ['117th–118th Congresses · Reused cases',
        'These are the same evaluation cases as in the original study below. Here every case has equal weight. The original study gives each Congress equal weight.'],
      unlisted: ['119th Congress · Additional exclusions',
        'This subset excludes families linked to examples or bills listed in the earlier stage study. The exclusion selects on prior study coverage and can remove bills that advanced.']
    };
    const rate = value => Number.isFinite(value) ? (100 * value).toFixed(2) + '%' : 'Unavailable';
    const warning = s => !s.n ? 'No eligible cases' : s.single_class ? 'Only one outcome observed'
      : s.sparse ? 'Fewer than 10 events or non-events' : '';
    const decision = (s, field) => !s.n || typeof s[field] !== 'boolean' ? 'Unavailable'
      : s[field] ? 'Met' : 'Not met';
    section.innerHTML = '<p role="status">Loading the model comparison…</p>';
    try {
      const {cohorts} = await api('stage-hierarchy');
      if (!current()) return;
      if (!cohorts.length) {
        section.innerHTML = '<p role="status">No model comparison groups were saved.</p>';
        return;
      }
      section.innerHTML = `
        <div class="hierarchy-heading"><h2>Stage model vs. hierarchical model</h2>
          <a class="secondary" href="/api/stage-hierarchy" download="stage-hierarchy.json">${icon('download')}Comparison JSON</a>
        </div>
        <div class="consumer-form hierarchy-filters">
          <label>Evaluation group<select id="hierarchy-cohort">
            ${cohorts.map(c => `<option value="${esc(c.id)}" ${c.id === 'fresh' ? 'selected' : ''}>${esc(descriptions[c.id][0])}</option>`).join('')}
          </select></label>
          <label>Compare scores<select id="hierarchy-score">
            <option value="brier">Brier loss</option><option value="log_loss">Log loss</option>
            <option value="accuracy">Accuracy at 50%</option>
          </select></label>
        </div>
        <p id="hierarchy-description"></p>
        <p class="consumer-muted">The hierarchical model adds bill type, policy and interactions.
          Policy labels may have been assigned later. These results do not establish performance on future bills.</p>
        <p id="hierarchy-status" role="status"></p>
        <small class="consumer-muted stage-scroll-tip">Scroll across the table for more columns.</small>
        <div id="hierarchy-table"></div>
        <details class="research-tools" id="hierarchy-method"><summary>How the 2% screen works</summary>
          <p>The primary comparison is hierarchical versus current. The hierarchical model must reduce
          Brier loss by at least 2%. The upper 95% paired bound
          for its loss minus 98% of the current model’s loss must be negative. Log loss cannot worsen.
          Each outcome needs at least 10 cases, and at least 9,000 resamples must be usable.</p>
          <p>The same 2% test compares the detailed title model with the current model. This descriptive screen stays the same when you switch scores. It cannot authorize model promotion.</p>
        </details>
        <section id="hierarchy-detail"></section>`;
      const cohort = $('hierarchy-cohort'), score = $('hierarchy-score'), target = $('hierarchy-detail');
      let selected = 0;
      function draw() {
        const group = cohorts.find(item => item.id === cohort.value);
        const stages = group.stages, metric = score.value;
        const specific = stages.some(s => Object.hasOwn(s, 'specific'));
        const accuracy = metric === 'accuracy';
        const display = arm => accuracy ? rate(arm?.accuracy) : decimal(arm?.[metric]);
        const excluded = group.id === 'unlisted'
          ? ` Of ${count(stages.length)} targets, ${count(stages.filter(s => !s.n).length)} have no cases and ${count(stages.filter(s => s.n && s.single_class).length)} others show only one outcome. Results here cannot represent all bills.`
          : '';
        $('hierarchy-description').textContent = descriptions[group.id][1] + excluded;
        $('hierarchy-status').textContent = `${count(group.bills)} distinct bills · ${count(group.cases)} evaluations across targets. `
          + (accuracy ? 'Higher accuracy is better, but rare events can be missed.' : 'Lower loss is better.')
          + (specific ? ' The detailed title model is a separate diagnostic.' : '')
          + ' Select a row for details.';
        if (!stages.length) {
          $('hierarchy-table').innerHTML = '<p role="status">No targets were saved for this group.</p>';
          target.replaceChildren();
          return;
        }
        const rows = stages.map((s, index) => `<tr>
          <th scope="row"><button type="button" data-comparison-index="${index}" aria-pressed="${index === selected}"
            aria-controls="hierarchy-detail"><span>${esc(s.label)}<small>${esc(s.target)}</small>
            ${warning(s) ? `<small class="stage-caution">${warning(s)}</small>` : ''}</span>${icon('chevron')}</button></th>
          <td>${display(s.current)}</td><td>${display(s.hierarchy)}</td>
          <td>${count(s.events)} / ${count(s.n)}</td>
          ${metric === 'brier' ? `<td>${percent(s.skill)}</td>` : ''}
          <td>${decision(s, 'practical_screen')}</td>
          ${specific ? `<td>${display(s.specific)}</td><td>${decision(s, 'specific_screen')}</td>` : ''}
        </tr>`).join('');
        $('hierarchy-table').innerHTML = table('Paired model comparison by target',
          ['Stage and target', 'Current', 'Hierarchical', 'Events / cases',
            ...(metric === 'brier' ? ['Brier gain'] : []), 'Hierarchy screen', ...(specific ? ['Detailed title', 'Title screen'] : [])], rows);
        const buttons = section.querySelectorAll('[data-comparison-index]');
        function inspect(index, focus) {
          selected = index;
          buttons.forEach((b, i) => b.setAttribute('aria-pressed', String(i === selected)));
          const s = stages[index];
          const metrics = [
            ['Brier loss', m => decimal(m?.brier)], ['Log loss', m => decimal(m?.log_loss)],
            ['Accuracy at 50%', m => rate(m?.accuracy)], ['Expected events', m => decimal(m?.expected, 1)],
            ['True positives', m => count(m?.tp)], ['Misses', m => count(m?.fn)],
            ['False alarms', m => count(m?.fp)], ['True negatives', m => count(m?.tn)],
            ['Top hits / ranked', m => m ? count(m.top_hits) + ' / ' + count(m.top_n) : 'Unavailable']
          ];
          const values = metrics.map(([label, format]) => `<tr><th scope="row">${label}</th>
            <td>${format(s.current)}</td><td>${format(s.hierarchy)}</td><td>${format(s.type_only)}</td>
            ${specific ? `<td>${format(s.specific)}</td>` : ''}</tr>`).join('');
          target.innerHTML = `<h3 tabindex="-1">${esc(s.label)} → ${esc(s.target)}</h3>
            ${warning(s) ? `<p class="stage-caution">${warning(s)}. Interpret this result cautiously.</p>` : ''}
            <p>Training included ${count(s.train_events)} events among ${count(s.train_n)} cases.
            Evaluation included ${count(s.events)} events among ${count(s.n)} cases from ${count(s.families)} bill families.</p>
            ${s.n ? `${table('Scores and decisions for the selected target',
              ['Measure', 'Current', 'Hierarchical', 'Type only', ...(specific ? ['Detailed title'] : [])], values)}
              <p>Hierarchical 2% screen · ${decision(s, 'practical_screen')}.
              ${specific ? `Detailed title 2% screen · ${decision(s, 'specific_screen')}. Relative Brier gain · ${percent(s.specific_skill)}.` : ''}</p>
              <h4>95% intervals for differences in Brier loss</h4>
              <p>Hierarchical minus current · ${interval(s.ci)}
              ${specific ? `<br>Detailed title minus current · ${interval(s.intervals?.specific_vs_current)}` : ''}</p>
              <p class="consumer-muted">Negative values favor the alternative model. The type-only comparison omits
              policy and interactions. ${specific ? 'The detailed title model adds nested categories drawn from the introduced title alone.' : ''}
              Predictions at or above
              50% count as positive. High accuracy can hide missed events when most bills do not advance.</p>` : ''}
            <button type="button" class="secondary" id="hierarchy-return">${icon('arrowLeft')}Back to comparison</button>`;
          $('hierarchy-return').onclick = () => buttons[index].focus();
          if (focus) {
            target.querySelector('h3').focus({preventScroll: true});
            target.scrollIntoView({block:'start'});
          }
        }
        buttons.forEach((b, i) => b.onclick = () => inspect(i, true));
        inspect(selected, false);
      }
      cohort.onchange = () => { selected = 0; draw(); };
      score.onchange = draw;
      draw();
    } catch (error) {
      if (!current()) return;
      section.innerHTML = `<h2>Stage model vs. hierarchical model</h2>
        <p role="alert">${esc(error.message)}</p><button type="button" class="secondary">Retry comparison</button>`;
      section.querySelector('button').onclick = () => hierarchy(current);
    }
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
    root.innerHTML = `<div class="consumer-page research-page stage-backtest">
      <header class="consumer-heading"><div>
        <h1 tabindex="-1">Stage backtest</h1>
        <p>Compare committee activity and passage estimates over 7, 14 or 90 days. Retrospective tests leave live forecasts unchanged.</p>
      </div><div class="consumer-actions">
        <button type="button" class="secondary" id="show-original">Original study</button>
        <button type="button" class="secondary" id="show-categories">Policy and topics</button>
      </div></header>
      <details class="research-tools" id="committee-recall">
        <summary>Weekly committee alerts · recall, precision and review budgets</summary>
        <div id="recall-results"></div>
      </details>
      <details class="research-tools" id="bill-freeze">
        <summary>New bill estimates · local freeze ledger</summary>
        <div class="hierarchy-heading"><h2>New bills from GovInfo</h2>
          <button type="button" class="secondary" id="freeze-refresh">Refresh status</button></div>
        <p>When enabled, the local service checks all newly seen H.R. and S. bills, including those
        outside your watchlist. A separate research model uses the first usable XML, chamber, bill
        age and time remaining in Congress. These estimates have no release approval.
        Scheduled scans require a running service. Refreshing reads the ledger without starting a scan.</p>
        <p id="freeze-status" role="status"></p>
        <div id="freeze-records"></div>
      </details>
      <details class="research-tools" id="stage-expanded">
        <summary>Expanded committee coverage and longer training history</summary><div></div>
      </details>
      <details class="research-tools" id="stage-agenda">
        <summary>Committee agendas, party margins and elections</summary><div></div>
      </details>
      <details class="research-tools" id="stage-priority">
        <summary>Priority, scheduling and coalition results</summary><div></div>
      </details>
      <details class="research-tools" id="stage-score-search">
        <summary>Search scores by policy, country or action</summary><div></div>
      </details>
      <details class="research-tools" id="stage-bodies">
        <summary>Find bills by mentions in full text</summary><div></div>
      </details>
      <section id="stage-hierarchy" class="consumer-section"></section>
      <section id="stage-original" tabindex="-1"></section>
      <details class="research-tools" id="stage-categories">
        <summary>Policy and topic comparisons</summary><div></div>
      </details>
    </div>`;
    $('show-original').onclick = () => {
      const section = $('stage-original');
      section.focus({preventScroll:true});
      section.scrollIntoView({block:'start'});
    };
    $('show-categories').onclick = () => {
      const panel = $('stage-categories');
      panel.open = true;
      panel.querySelector('summary').focus({preventScroll:true});
      panel.scrollIntoView({block:'start'});
    };
    const studyTools = {api, $, esc, current, count, decimal, change, interval, table};
    committeeRecall(studyTools);
    expandedComparison(studyTools);
    agendaComparison(studyTools);
    priorityComparison(studyTools);
    comparisons(current);
    categoryScores(current);
    bodySearch(current);
    root.querySelector('h1').focus({preventScroll:true});
    await Promise.all([hierarchy(current), original(current)]);
  }

  async function original(current) {
    const root = $('stage-original');
    root.innerHTML = '<p role="status">Loading the original stage backtest…</p>';
    try {
      const {training, evaluation, stages, version} = await api('stage-backtest');
      if (!current()) return;
      if (!stages.length) {
        root.innerHTML = '<p role="status">No stage results were saved.</p>';
        return;
      }
      const congresses = values => values.map(c => count(c) + 'th').join(' and ');
      root.innerHTML = `<header class="consumer-heading"><div>
          <h2>Original study · Stage model vs. baseline</h2>
          <p>This retrospective test uses reconstructed events from the ${congresses(training)}
          Congresses for training. The ${congresses(evaluation)} Congresses were held out of model fitting.
          Researchers had already examined their outcomes during development.</p>
        </div><a class="secondary" href="/api/stage-backtest" download="stage-backtest.json">${icon('download')}Save JSON</a></header>
        <section class="consumer-section">
          <h3>Prediction error over the next 90 days</h3>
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
        </section>
        <section class="consumer-section" id="stage-detail"></section>`;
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
      select(0, false);
    } catch (error) {
      if (!current()) return;
      root.innerHTML = `<div class="page-empty"><h2>Original study</h2>
        <p role="alert">Could not load the historical report. ${esc(error.message)}</p>
        <button type="button" class="secondary" id="stage-retry">Try again</button></div>`;
      $('stage-retry').onclick = () => original(current);
    }
  }
  return {show};
}
