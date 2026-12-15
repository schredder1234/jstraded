"""Add a Tickets / All picks switch that drives tiles, chart, calculator and table."""
import sys
p = sys.argv[1]
s = open(p).read()
def rep(old, new):
    global s
    n = s.count(old)
    assert n == 1, (n, old[:70])
    s = s.replace(old, new)

# CSS for the segmented switch
rep(".controls{display:flex;", """.seg{display:inline-flex;border:1px solid var(--line);border-radius:999px;background:var(--panel);padding:3px;gap:2px}
.seg button{font:inherit;font-size:13px;font-weight:500;border:0;border-radius:999px;padding:6px 14px;cursor:pointer;background:transparent;color:var(--muted)}
.seg button[aria-pressed=true]{background:var(--fg);color:var(--bg)}
.scopebar{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin:0 0 12px}
.scopebar .note{margin:0;max-width:56ch}
.controls{display:flex;""")

# Switch above the tiles
rep("""  <section class="tiles" aria-label="Headline record">
    <div class="tile"><div class="k">Ticket record</div>""",
"""  <section aria-label="Headline record">
  <div class="scopebar">
    <div class="seg" role="group" aria-label="Which record to show">
      <button type="button" data-scope="tickets" aria-pressed="true">Posted tickets</button>
      <button type="button" data-scope="all" aria-pressed="false">All picks</button>
    </div>
    <p class="note" id="scopenote">Tickets passed every pre-game check and were posted on X before tip-off.</p>
  </div>
  <div class="tiles">
    <div class="tile"><div class="k" id="t-label">Ticket record</div>""")
rep("""<div class="n">current run, most recent first</div></div>
  </section>""", """<div class="n">current run, most recent first</div></div>
  </div>
  </section>""")
rep("""<p class="note">Graded tickets only, in the order they settled. A line going up means the picks are making money.</p>""",
    """<p class="note" id="chartnote">Graded tickets only, in the order they settled. A line going up means the picks are making money.</p>""")
rep("""Slide to yours and see what flat-betting every graded ticket at the posted odds would have returned.""",
    """Slide to yours and see what flat-betting every graded <span id="c-what">ticket</span> at the posted odds would have returned.""")

# Stats: compute per scope
rep("""const graded = rows.filter((r) => r.ticket === 'Ticket' && (r.result === 'Win' || r.result === 'Loss'));
const wins = graded.filter((r) => r.result === 'Win').length;
const units = graded.reduce((a, r) => a + (+r.units || 0), 0);
const all = rows""", """// The switch above the tiles picks the scope: posted tickets (default) or
// every pick incl. Watch. Tiles, chart, calculator and table all follow it.
const isGraded = (r) => r.result === 'Win' || r.result === 'Loss';
const scopeRows = (sc) => rows.filter((r) => isGraded(r) && (sc === 'all' || r.ticket === 'Ticket'));
let scope = /[?&#]view=all\\b/.test(location.search + location.hash) ? 'all' : 'tickets';
let graded, wins, units;
const all = rows""")
rep("""const clvs = graded.map((r) => r.clv_sharp_pct).filter((v) => v !== null && v !== undefined).map(Number);
const clv = clvs.length ? clvs.reduce((a, v) => a + v, 0) / clvs.length : null;

document.getElementById('t-record')""", """function setCls(el, ok) { el.classList.remove('good', 'bad'); if (ok !== null) el.classList.add(ok ? 'good' : 'bad'); }
function renderStats() {
graded = scopeRows(scope);
wins = graded.filter((r) => r.result === 'Win').length;
units = graded.reduce((a, r) => a + (+r.units || 0), 0);
const clvs = graded.map((r) => r.clv_sharp_pct).filter((v) => v !== null && v !== undefined).map(Number);
const clv = clvs.length ? clvs.reduce((a, v) => a + v, 0) / clvs.length : null;
document.getElementById('t-label').textContent = scope === 'all' ? 'All-picks record' : 'Ticket record';

document.getElementById('t-record')""")
rep("""uEl.classList.add(units >= 0 ? 'good' : 'bad');""", """setCls(uEl, units >= 0);""")
rep("""if (clv !== null) cEl.classList.add(clv >= 0 ? 'good' : 'bad');""", """setCls(cEl, clv === null ? null : clv >= 0);""")
rep("""if (roi !== null) rEl.classList.add(roi >= 0 ? 'good' : 'bad');""", """setCls(rEl, roi === null ? null : roi >= 0);""")
rep("""if (kind) stEl.classList.add(kind === 'Win' ? 'good' : 'bad');""", """setCls(stEl, kind ? kind === 'Win' : null);
}
renderStats();""")
rep("""'flat $' + u + ' on each of ' + graded.length + ' tickets';""",
    """'flat $' + u + ' on each of ' + graded.length + (scope === 'all' ? ' picks' : ' tickets');""")

# Equity chart: selected scope solid, the other one faint for comparison
rep("""  const byDate = d3.rollups(
    rows.filter((r) => r.ticket === 'Ticket' && (r.result === 'Win' || r.result === 'Loss')),
    (v) => d3.sum(v, (r) => +r.units || 0), (r) => r.date
  ).sort((a, b) => (a[0] < b[0] ? -1 : 1));
  let run = 0;
  const pts = byDate.map(([date, day]) => ({d: d3.utcParse('%Y-%m-%d')(date), u: +(run += day).toFixed(2)}));
  if (!pts.length) { el.textContent = '—'; return; }""", """  const curve = (sc) => {
    let run = 0;
    return d3.rollups(scopeRows(sc), (v) => d3.sum(v, (r) => +r.units || 0), (r) => r.date)
      .sort((a, b) => (a[0] < b[0] ? -1 : 1))
      .map(([date, day]) => ({d: d3.utcParse('%Y-%m-%d')(date), u: +(run += day).toFixed(2)}));
  };
  const pts = curve(scope);
  const other = curve(scope === 'all' ? 'tickets' : 'all');
  const otherName = scope === 'all' ? 'tickets' : 'all picks';
  if (!pts.length) { el.textContent = '—'; return; }""")
rep("""const y = d3.scaleLinear().domain(d3.extent([0].concat(pts.map((r) => r.u)))).nice();""",
    """const y = d3.scaleLinear().domain(d3.extent([0].concat(pts.map((r) => r.u), other.map((r) => r.u)))).nice();""")
rep("""  const endLabel = yFmt(pts[pts.length - 1].u) + 'u';
  const m = {l: Math.ceil(maxTick) + 12, r: Math.ceil(endLabel.length * 7.5) + 14, t: 14, b: 26};
  const x = d3.scaleUtc().domain(d3.extent(pts, (r) => r.d)).range([m.l, w - m.r]);""",
"""  const endLabel = yFmt(pts[pts.length - 1].u) + 'u';
  const otherLabel = other.length ? otherName + ' ' + yFmt(+other[other.length - 1].u.toFixed(1)) + 'u' : '';
  const m = {l: Math.ceil(maxTick) + 12, r: Math.ceil(Math.max(endLabel.length * 7.5, otherLabel.length * 6.2)) + 14, t: 14, b: 26};
  const x = d3.scaleUtc().domain(d3.extent(pts.concat(other), (r) => r.d)).range([m.l, w - m.r]);""")
rep("""  svg.append('path').datum(pts)
    .attr('d', d3.line()""", """  if (other.length) {
    const ol = other[other.length - 1];
    svg.append('path').datum(other)
      .attr('d', d3.line().x((r) => x(r.d)).y((r) => y(r.u)))
      .attr('fill', 'none').attr('stroke', mutedCol).attr('stroke-width', 1.5)
      .attr('stroke-dasharray', '4 4').attr('opacity', 0.7);
    // keep the faint label clear of the main end label
    const ly = Math.abs(y(ol.u) - y(pts[pts.length - 1].u)) < 16
      ? y(ol.u) + (ol.u < pts[pts.length - 1].u ? 16 : -10) : y(ol.u) + 4;
    svg.append('text').attr('x', x(ol.d) + 8).attr('y', ly).text(otherLabel);
  }
  svg.append('path').datum(pts)
    .attr('d', d3.line()""")
rep("""tip.textContent = d3.utcFormat('%b ')(r.d) + r.d.getUTCDate() + ': ' + yFmt(r.u) + 'u';""",
    """tip.textContent = d3.utcFormat('%b ')(r.d) + r.d.getUTCDate() + ': ' + yFmt(r.u) + 'u' + (scope === 'all' ? ' (all picks)' : '');""")
rep(""".attr('aria-label', 'Running total of units across graded tickets, by date');""",
    """.attr('aria-label', 'Running total of units across graded ' + (scope === 'all' ? 'picks' : 'tickets') + ', by date, with ' + otherName + ' dashed for comparison');""")

# Wire the switch (after the table code so drawTable exists)
rep("""drawTable('tickets');
document.getElementById('scope').onchange = (e) => drawTable(e.target.value);""",
"""const scopeSel = document.getElementById('scope');
scopeSel.onchange = (e) => drawTable(e.target.value);
const NOTES = {
  tickets: ['Tickets passed every pre-game check and were posted on X before tip-off.',
    'Graded tickets only, in the order they settled. Dashed line: all picks, incl. Watch. A line going up means the picks are making money.'],
  all: ['Every pick the model flagged, incl. Watch picks that failed one pre-game check and were tracked but not posted. All 1u flat at the logged odds.',
    'Every graded pick, in the order it settled. Dashed line: posted tickets only. A line going up means the picks are making money.'],
};
function setScope(sc, push) {
  scope = sc;
  document.querySelectorAll('.seg button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.scope === sc)));
  document.getElementById('scopenote').textContent = NOTES[sc][0];
  document.getElementById('chartnote').textContent = NOTES[sc][1];
  document.getElementById('c-what').textContent = sc === 'all' ? 'pick' : 'ticket';
  renderStats(); recalc(); drawEquity();
  scopeSel.value = sc; drawTable(sc);
  if (push) history.replaceState(null, '', sc === 'all' ? '?view=all' + location.hash : location.pathname + location.hash);
}
document.querySelectorAll('.seg button').forEach((b) => b.addEventListener('click', () => setScope(b.dataset.scope, true)));
setScope(scope, false);""")
open(p, 'w').write(s)
print('patched', p)
s = open(p).read()
rep("""sum.append(
  b(graded.length), ' tickets graded""", """const tk = scopeRows('tickets'), tkW = tk.filter((r) => r.result === 'Win').length;
const tkU = tk.reduce((a, r) => a + (+r.units || 0), 0);
sum.append(
  b(tk.length), ' tickets graded""")
rep("""  b(wins + '-' + (graded.length - wins)), ' for ', b(sgn(units) + 'u'),
  '. Counting""", """  b(tkW + '-' + (tk.length - tkW)), ' for ', b(sgn(tkU) + 'u'),
  '. Counting""")
open(p, 'w').write(s)
print('patched summary')
