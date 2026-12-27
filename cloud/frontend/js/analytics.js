const API = window.AGRISMART_CONFIG?.API_BASE_URL || 'http://localhost:5001';
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
const query = () => `hours=${$('range').value}&field=${encodeURIComponent($('field').value)}`;
const card = (title, body) => `<article class="ui-card an-card"><h2>${title}</h2>${body || '<p>No data yet.</p>'}</article>`;
const list = obj => Object.entries(obj).map(([k, v]) => `<p>${esc(k)}: <b>${v}</b></p>`).join('');
const line = values => `<svg viewBox="0 0 300 100"><polyline fill="none" stroke="#15803D" stroke-width="2" points="${values.map((v, i) => `${i * 300 / Math.max(1, values.length - 1)},${100 - v}`).join(' ')}"/></svg>`;

async function load() {
    const d = await (await fetch(`${API}/api/analytics?${query()}`)).json();
    if ($('field').options.length === 1) d.fields.forEach(n => $('field').add(new Option(n, n)));
    $('kpis').innerHTML =
        card('Average moisture', `<strong>${d.average ?? '–'}%</strong>`) +
        card('Peak temperature', `<strong>${d.peakTemp ?? '–'} °C</strong>`) +
        card('Events', `<strong>${Object.values(d.events).reduce((a, b) => a + b, 0)}</strong>`);
    $('charts').innerHTML =
        Object.entries(d.moisture).map(([n, v]) => card(`${esc(n)} moisture: ${d.latest[n]}%`, line(v))).join('') +
        card('Events by category', list(d.events)) +
        card('Device status', list(d.devices)) +
        card('Irrigation minutes per day', list(d.irrigation));
}
$('emptyBtn').hidden = true;
$('range').onchange = $('field').onchange = load;
$('exportBtn').onclick = () => { location.href = `${API}/api/analytics/export?${query()}`; };
load();
setInterval(load, 10000);
