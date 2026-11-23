const $ = id => document.getElementById(id);
const state = {files: {datasets: [], outputs: [], reports: []}, rows: [], selected: 0};

async function api(path, options = {}) {
  const response = await fetch(path, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || `Request failed: ${response.status}`);
  return data;
}
function notice(message, error = false) {
  const el = $('notice'); el.hidden = false; el.textContent = message; el.classList.toggle('error', error);
  clearTimeout(notice.timer); notice.timer = setTimeout(() => el.hidden = true, 8000);
}
function optionList(el, paths, preferred) {
  const current = preferred || el.value;
  el.replaceChildren();
  if (!paths.length) { const o = new Option('No files found', ''); el.add(o); return; }
  paths.forEach(path => el.add(new Option(path, path)));
  if (paths.includes(current)) el.value = current;
}
function label(s) { return s.replaceAll('_', ' '); }
function short(s, n = 118) { return s.length > n ? `${s.slice(0, n).trim()}…` : s; }
function make(tag, cls, content) { const el = document.createElement(tag); if (cls) el.className = cls; if (content !== undefined) el.textContent = content; return el; }

async function refreshFiles(keep = true) {
  const before = keep ? $('dataset-select').value : '';
  state.files = await api('/api/files');
  const datasets = state.files.datasets;
  const defaultDataset = datasets.find(p => p.endsWith('req2test-smoke.json')) || datasets.find(p => p.endsWith('req2test.parquet')) || datasets[0];
  optionList($('dataset-select'), datasets, before || defaultDataset);
  optionList($('generate-dataset'), datasets, $('generate-dataset').value || defaultDataset);
  optionList($('corpus'), datasets);
  optionList($('output-select'), state.files.outputs);
  for (const id of ['report-select', 'compare-a', 'compare-b']) optionList($(id), state.files.reports);
  if (state.files.reports.length > 1 && !$('compare-b').value) $('compare-b').selectedIndex = 1;
  if ($('dataset-select').value) await loadDataset();
}
async function loadDataset() {
  const path = $('dataset-select').value;
  if (!path) return;
  $('requirement-list').replaceChildren(make('p', 'empty', 'Loading records…'));
  try {
    const data = await api(`/api/dataset?path=${encodeURIComponent(path)}`);
    state.rows = data.rows; state.selected = 0;
    $('dataset-count').textContent = `${data.preview_count} record${data.preview_count === 1 ? '' : 's'} shown`;
    renderList(); renderDetail();
  } catch (error) { notice(error.message, true); $('requirement-list').replaceChildren(make('p', 'empty', error.message)); }
}
function renderList() {
  const list = $('requirement-list'); list.replaceChildren();
  const term = $('search').value.toLowerCase();
  let shown = 0;
  state.rows.forEach((row, index) => {
    if (!`${row.id} ${row.requirement}`.toLowerCase().includes(term)) return;
    const button = make('button', `req-row${index === state.selected ? ' active' : ''}`);
    button.type = 'button'; button.append(make('strong', '', row.id), make('span', '', short(row.requirement)));
    button.addEventListener('click', () => { state.selected = index; renderList(); renderDetail(); });
    list.append(button); shown++;
  });
  if (!shown) list.append(make('p', 'empty', state.rows.length ? 'No matching requirements.' : 'No records found.'));
}
function renderDetail() {
  const row = state.rows[state.selected], target = $('detail'); target.replaceChildren();
  $('detail-id').textContent = row ? row.id : '';
  if (!row) return target.append(make('p', 'empty', 'Select a requirement on the left.'));
  const body = make('div', 'detail-body');
  body.append(make('div', 'field-title', 'Requirement text'), make('p', 'requirement-text', row.requirement));
  const meta = make('div', 'detail-meta'); meta.append(make('div', 'field-title', 'Available fields'));
  row.fields.forEach(field => meta.append(make('span', '', field)));
  body.append(meta); target.append(body);
}
function showView(name) {
  document.querySelectorAll('.nav').forEach(el => el.classList.toggle('active', el.dataset.view === name));
  document.querySelectorAll('.view').forEach(el => el.classList.toggle('active', el.id === name));
  const title = {requirements: 'Requirements', generate: 'Generate', evaluation: 'Evaluation'}[name];
  $('breadcrumb').textContent = title; $('page-title').textContent = title;
}
function metricText(value) {
  if (typeof value !== 'number') return String(value);
  return Number.isInteger(value) ? String(value) : value.toFixed(3);
}
async function openReport(path = $('report-select').value) {
  if (!path) return;
  try {
    const report = await api(`/api/report?path=${encodeURIComponent(path)}`);
    $('report-name').textContent = path.split('/').pop();
    const target = $('report-content'); target.replaceChildren();
    const metrics = make('div', 'metric-grid');
    for (const key of ['n', 'schema_valid_rate', 'assertion_rate', 'traceability', 'evidence_support', 'reference_token_f1']) {
      if (!(key in report.summary)) continue;
      const value = key === 'n' ? metricText(report.summary[key]) : `${(100 * report.summary[key]).toFixed(1)}%`;
      const title = {n: 'Requirements', schema_valid_rate: 'Schema valid', assertion_rate: 'With assertion', traceability: 'ID trace', evidence_support: 'Evidence support', reference_token_f1: 'Reference token F1'}[key];
      const card = make('div', 'metric'); card.append(make('strong', '', value), make('span', '', title)); metrics.append(card);
    }
    target.append(metrics);
    if (report.items.length) {
      const table = make('table', 'report-table');
      const head = make('tr'); ['ID', 'Requirement', 'Schema valid', 'Assertion'].forEach(s => head.append(make('th', '', s)));
      table.append(head);
      report.items.slice(0, 12).forEach(item => {
        const tr = make('tr');
        [item.id || '', short(item.requirement || '', 75), metricText(item.metrics.schema_valid_rate ?? '—'), metricText(item.metrics.assertion_rate ?? '—')].forEach(s => tr.append(make('td', '', s)));
        table.append(tr);
      }); target.append(table);
    }
  } catch (error) { notice(error.message, true); }
}
async function openOutput(path) {
  const data = await api(`/api/output?path=${encodeURIComponent(path)}`);
  const item = data.items[0];
  if (!item) return;
  $('generation-result').hidden = false;
  $('generated-requirement').textContent = `${item.id}: ${short(item.requirement, 180)}`;
  let source = item.raw_output;
  try { source = JSON.stringify(JSON.parse(source), null, 2); } catch (_) { /* Preserve unstructured output. */ }
  $('generated-code').textContent = source;
}
async function openComparison(path) {
  const data = await api(`/api/comparison?path=${encodeURIComponent(path)}`);
  const target = $('comparison-result'); target.replaceChildren(); target.hidden = false;
  target.append(make('h3', '', `Paired comparison · ${data.paired_n} requirements`));
  const table = make('table', 'report-table');
  const head = make('tr'); ['Metric', 'B minus A', '95% interval'].forEach(s => head.append(make('th', '', s))); table.append(head);
  Object.entries(data.metrics || {}).forEach(([name, value]) => {
    const tr = make('tr');
    [label(name), metricText(value.mean_difference_b_minus_a), (value.bootstrap_95_ci || []).map(metricText).join(' to ')].forEach(s => tr.append(make('td', '', s)));
    table.append(tr);
  }); target.append(table);
}
async function startJob(data) {
  try {
    const {job} = await api('/api/run', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)});
    $('job-strip').hidden = false; $('job-title').textContent = `${label(data.action)} run`;
    $('job-message').textContent = 'Processing with ReqTest…'; $('job-state').textContent = 'Running';
    pollJob(job);
  } catch (error) { notice(error.message, true); }
}
async function pollJob(id) {
  try {
    const job = await api(`/api/jobs/${id}`);
    $('job-state').textContent = job.status;
    if (job.status === 'running' || job.status === 'queued') return setTimeout(() => pollJob(id), 1400);
    if (job.status === 'failed') { $('job-message').textContent = job.stderr || job.stdout || 'Run failed'; notice('Run failed. See the status panel.', true); return; }
    $('job-message').textContent = `Saved ${job.output}`;
    await refreshFiles();
    if (job.output.endsWith('.evaluation.json')) { showView('evaluation'); $('report-select').value = job.output; await openReport(job.output); }
    if (job.output.endsWith('.jsonl')) { showView('generate'); await openOutput(job.output); }
    if (job.output.includes('/comparison-')) { showView('evaluation'); await openComparison(job.output); }
    notice(`Run complete: ${job.output}`);
  } catch (error) { notice(error.message, true); }
}
document.querySelectorAll('.nav').forEach(el => el.addEventListener('click', () => showView(el.dataset.view)));
$('refresh-files').addEventListener('click', () => refreshFiles().catch(e => notice(e.message, true)));
$('dataset-select').addEventListener('change', loadDataset);
$('search').addEventListener('input', renderList);
$('strategy').addEventListener('change', () => $('corpus-field').hidden = $('strategy').value !== 'rag');
$('generate-form').addEventListener('submit', event => { event.preventDefault(); startJob({action: 'generate', ...Object.fromEntries(new FormData(event.target).entries())}); });
$('evaluate-form').addEventListener('submit', event => { event.preventDefault(); startJob({action: 'evaluate', outputs: $('output-select').value}); });
$('compare-form').addEventListener('submit', event => { event.preventDefault(); startJob({action: 'compare', report_a: $('compare-a').value, report_b: $('compare-b').value}); });
$('open-report').addEventListener('click', () => openReport());
refreshFiles(false).then(async () => {
  const params = new URLSearchParams(location.search);
  const view = params.get('view');
  if (['requirements', 'generate', 'evaluation'].includes(view)) showView(view);
  const report = params.get('report');
  if (view === 'evaluation' && state.files.reports.includes(report)) {
    $('report-select').value = report;
    await openReport(report);
  }
}).catch(error => notice(error.message, true));
