// twin_test.mjs — the page's maths (docs/forecaster.js) must equal the Python reference (live_reference.py) on the same data.
// Run: node twin_test.mjs   (exit 1 on any failure). Needs python3 with numpy + scipy (test_planc_trend.py imports them).
// 1. every model id at every horizon, on the last close and with the live price as today's close: |Δlog10| <= 1e-9, relative <= 1e-9,
//    same rounded dollars, same undefined pattern; near-term ranges (point, low, high, jumpiness) and RW pools the same way.
// 2. planted control: the last close nudged by 1e-6 in the JS input must FAIL the same check.
// 3. C_ENS on the last close = a stored forecast log's midpoints (data_through 2026-12-19) to the dollar. The log is private:
//    SKIPPED when data/forecast-log.jsonl is absent (as in the public repository).
// 4. with the real docs/params.json, the page's forecast and range for each of the 8 lengths of time on the last close equal,
//    to the dollar, the figures the two tests printed (data/params-nearterm.json ranges_end, data/params-horizons.json
//    today_reference); those figures are also checked against the literal values below. Planted control: the last close
//    × (1 + 1e-4) must FAIL it.
// 5. today's gap to the trend (forecaster.js trendGap, which the page's "never been tested from here" note uses) on the last
//    close = the gap build_params.py computed in Python from the tests' own fits (params.json gap_at_data_end), to 1e-9, at
//    every length whose method uses a trend; the trend line ahead (trendAhead) = the C_LINE / B_LINE points. Planted control:
//    the last close × (1 + 1e-4) must FAIL it.
// Layout: private (live-tool/: docs/ here, data/ one level up) or public (method/: docs/ one level up, data/ here).
import { createRequire } from 'module';
import { execFileSync } from 'child_process';
import { readFileSync, existsSync } from 'fs';
import { dirname, join } from 'path';
import { fileURLToPath } from 'url';

const HERE = dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);
const DOCS = existsSync(join(HERE, 'docs', 'forecaster.js')) ? join(HERE, 'docs') : join(HERE, '..', 'docs');
const DATAD = existsSync(join(HERE, 'data', 'coinmetrics-btc-2026-12-19.json')) ? join(HERE, 'data') : join(HERE, '..', 'data');
const F = require(join(DOCS, 'forecaster.js'));
const DATA = join(DATAD, 'coinmetrics-btc-2026-12-19.json');
const LOG = join(DATAD, 'forecast-log.jsonl');
const LIVE = { spot: 46668.50, date: '2026-12-20', height: 980980 };
const HZ = [1, 7, 30, 90, 180, 365, 730, 1095, 1826, 2557, 3652];
const NEAR = [1, 7, 30, 90];
const LAM = 0.94, TEST_ZQ = [-1.2, 0.0, 1.3], TOL = 1e-9;
const fails = [];
const check = (ok, msg) => { console.log((ok ? 'PASS ' : 'FAIL ') + msg); if (!ok) fails.push(msg); };

function py(live) {
  const args = [join(HERE, 'live_reference.py'), '--data', DATA, '--json'];
  if (live) args.push('--spot', String(live.spot), '--date', live.date, '--height', String(live.height));
  return JSON.parse(execFileSync('python3', args, { encoding: 'utf8', maxBuffer: 64 << 20 }));
}

function js(rows, live) {
  let r, prov = false, gap = 0;
  if (live) { const w = F.withProvisional(rows, live.spot, live.date, live.height); r = w.rows; prov = w.provisional; gap = w.gap; }
  else r = F.completeDays(rows);
  const D = F.build(r), t = D.m - 1, tc = prov ? t - gap : t, c = F.context(D, t, tc);
  const out = { t_date: F.iso(F.dayAt(D, t)), tc_date: F.iso(F.dayAt(D, tc)), provisional: prov, price: D.P[t], height: D.height[t],
    s0: F.iso(F.dayAt(D, c.s0)), points: {}, ranges: {}, pools: {} };
  for (const id of F.POINT_IDS) { out.points[id] = {}; for (const h of HZ) out.points[id][h] = F.point(c, id, h); }
  const qs = {};
  for (const h of NEAR) {
    qs['RW_VOL' + h] = F.quantiles(F.pool(D, 'z', h, tc, LAM), [0.1, 0.5, 0.9]);
    qs['RW_PLAIN' + h] = F.quantiles(F.pool(D, 'return', h, tc, LAM), [0.1, 0.5, 0.9]);
    out.pools[h] = { RW_VOL: qs['RW_VOL' + h], RW_PLAIN: qs['RW_PLAIN' + h] };
  }
  for (const id of F.RANGE_IDS) {
    out.ranges[id] = {};
    for (const h of NEAR) {
      const band = id === 'RW_VOL' ? { type: 'z', q: qs['RW_VOL' + h] } : id === 'RW_PLAIN' ? { type: 'return', q: qs['RW_PLAIN' + h] } : { type: 'z', q: TEST_ZQ };
      out.ranges[id][h] = F.forecast(c, { model: id, band }, h, LAM);
    }
  }
  out.sigma = F.ewmaSigmas(D, LAM, tc)[tc];
  out.ctx = c;
  return out;
}

// compare one case; returns {n, bad, maxAbs, maxRel, dollarMismatch, nullMismatch}
function compare(P, J, label, quiet) {
  const s = { n: 0, bad: 0, maxAbs: 0, maxRel: 0, dollars: 0, dollarMis: 0, nullMis: 0, first: [] };
  const one = (a, b, what, money) => {
    if ((a === null) !== (b === null)) { s.nullMis++; s.bad++; s.first.push(what + ' defined in one only'); return; }
    if (a === null) return;
    s.n++;
    const d = Math.abs(a - b), rel = d / Math.max(Math.abs(a), 1e-300);
    if (d > s.maxAbs) s.maxAbs = d; if (rel > s.maxRel) s.maxRel = rel;
    let bad = d > TOL || rel > TOL;
    if (money) { s.dollars++; if (F.dollars(a) !== F.dollars(b)) { s.dollarMis++; bad = true; } }
    if (bad) { s.bad++; if (s.first.length < 4) s.first.push(`${what}: py ${a} js ${b}`); }
  };
  for (const id of F.POINT_IDS) for (const h of HZ) one(P.points[id][String(h)], J.points[id][h], `${id}@${h}`, true);
  for (const id of F.RANGE_IDS) for (const h of NEAR) for (const k of ['point', 'lo', 'hi', 'sigma'])
    one(P.ranges[id][String(h)][k], J.ranges[id][h][k], `${id}@${h}.${k}`, k !== 'sigma');
  for (const h of NEAR) for (const id of ['RW_VOL', 'RW_PLAIN']) for (let j = 0; j < 3; j++) one(P.pools[String(h)][id][j], J.pools[h][id][j], `pool ${id}@${h}[${j}]`, false);
  one(P.sigma, J.sigma, 'jumpiness', false);
  const meta = P.t_date === J.t_date && P.tc_date === J.tc_date && P.provisional === J.provisional && P.height === J.height && P.s0 === J.s0
    && Math.abs(P.price - J.price) === 0;
  if (!meta) { s.bad++; s.first.push(`meta py ${[P.t_date, P.tc_date, P.provisional, P.height, P.s0, P.price]} js ${[J.t_date, J.tc_date, J.provisional, J.height, J.s0, J.price]}`); }
  if (!quiet) console.log(`  ${label}: origin ${J.t_date} (complete through ${J.tc_date}) height ${J.height} replay start ${J.s0} price ${J.price}`);
  return s;
}
const summary = s => `${s.n} values, max |Δlog10| ${s.maxAbs.toExponential(2)}, max relative ${s.maxRel.toExponential(2)}, rounded dollars identical ${s.dollars - s.dollarMis}/${s.dollars}, undefined-pattern mismatches ${s.nullMis}, failing ${s.bad}`;

const rows = JSON.parse(readFileSync(DATA, 'utf8')).data;
const P0 = py(null), P1 = py(LIVE);
const J0 = js(rows, null), J1 = js(rows, LIVE);

const s0 = compare(P0, J0, 'last close');
check(s0.bad === 0 && s0.n > 100, `twin, last close: ${summary(s0)}${s0.first.length ? ' · e.g. ' + s0.first.join(' | ') : ''}`);
const s1 = compare(P1, J1, 'live price as today\'s close');
check(s1.bad === 0 && s1.n > 100 && J1.provisional === true && J1.t_date === LIVE.date && J1.height === LIVE.height,
  `twin, live price as today's close (spot ${LIVE.spot} on ${LIVE.date}, height ${LIVE.height}): ${summary(s1)}${s1.first.length ? ' · e.g. ' + s1.first.join(' | ') : ''}`);
const defined = id => HZ.filter(h => J1.points[id][h] !== null).join(',');
console.log('  defined horizons (provisional case): ' + F.POINT_IDS.map(id => `${id}[${defined(id)}]`).join(' '));

// today-rule edge cases: Coin Metrics 3 days late (two carried-forward gap days, blocks split evenly) and 5 days late (no live row for today)
for (const L of [{ spot: 48000, date: '2026-12-22', height: 981300, prov: true, gap: 3 }, { spot: 48000, date: '2026-12-24', height: 981600, prov: false, gap: 5 }]) {
  const Pg = py(L), Jg = js(rows, L), sg = compare(Pg, Jg, `history ${L.gap} days old`, true), w = F.withProvisional(rows, L.spot, L.date, L.height);
  const tail = w.rows.slice(-3).map(r => `${r.time.slice(0, 10)}:${r.PriceUSD === null ? 'carried' : Math.round(r.PriceUSD)}/${r.BlkCnt}`).join(' ');
  check(sg.bad === 0 && sg.n > 100 && Jg.provisional === L.prov && Pg.provisional === L.prov && (L.prov ? Jg.t_date === L.date && Jg.height === L.height && Jg.tc_date === '2026-12-19' : Jg.t_date === '2026-12-19'),
    `twin, history ${L.gap} days old (today ${L.date}): provisional ${Jg.provisional}, origin ${Jg.t_date}, jumpiness from ${Jg.tc_date}, last rows ${tail} · ${summary(sg)}`);
}

// planted control: nudge the last close by 1e-6 (relative) in the JS input only
const bent = rows.map(r => ({ ...r }));
const li = bent.map(r => !!r.BlkCnt).lastIndexOf(true);
bent[li].PriceUSD = String(Number(bent[li].PriceUSD) * (1 + 1e-6));
const sc = compare(P0, js(bent, null), 'control', true);
check(sc.bad > 0, `planted control (last close ${rows[li].time.slice(0, 10)} × (1 + 1e-6) in the JS input) makes the twin check fail: ${summary(sc)}`);

// stored forecast log's midpoints (private file; SKIPPED when absent)
if (!existsSync(LOG)) console.log('SKIPPED C_ENS vs the stored forecast log: data/forecast-log.jsonl is not in this folder (a private file)');
else {
  const recs = readFileSync(LOG, 'utf8').trim().split('\n').map(l => JSON.parse(l)).filter(r => r.data_through === '2026-12-19');
  const rec = recs[recs.length - 1];
  const want = Object.fromEntries(rec.milestones.filter(m => [180, 365, 730].includes(m.h)).map(m => [m.h, m.mid]));
  const gotJ = Object.fromEntries([180, 365, 730].map(h => [h, F.dollars(J0.points.C_ENS[h])]));
  const gotP = Object.fromEntries([180, 365, 730].map(h => [h, F.dollars(P0.points.C_ENS[String(h)])]));
  check(Object.keys(want).length === 3 && [180, 365, 730].every(h => want[h] === gotJ[h] && want[h] === gotP[h]),
    `C_ENS on the last close = stored forecast log (data_through 2026-12-19, made ${rec.made}): logged ${JSON.stringify(want)} · JS ${JSON.stringify(gotJ)} · Python ${JSON.stringify(gotP)}`);
  const wantC = Object.fromEntries([180, 365, 730].map(h => [h, h === 180 ? want[h] + 1 : want[h]]));
  check(!([180, 365, 730].every(h => wantC[h] === gotJ[h])), `control: the same comparison against a log with one midpoint off by $1 (${JSON.stringify(wantC)}) fails`);
}

// 4. real params: the page's figures on the last close, to the dollar
const PJ = JSON.parse(readFileSync(join(DOCS, 'params.json'), 'utf8'));
const PN = JSON.parse(readFileSync(join(DATAD, 'params-nearterm.json'), 'utf8'));
const PH = JSON.parse(readFileSync(join(DATAD, 'params-horizons.json'), 'utf8'));
const SHOWN = [1, 7, 30, 90, 180, 365, 1826, 3652];
const LITERAL = { 1: [null, 45018, 49485], 7: [48195, 41203, 55729], 30: [null, 35245, 80501], 90: [null, 29131, 156568],
  180: [86480, 55663, 186303], 365: [142264, 90410, 378527], 1826: [477905, 281858, 1326924], 3652: [1368554, 422064, 1619006] };
function specFor(P, h) {   // = app.js specFor
  const n = P.nearterm.horizons[String(h)], l = P.long.horizons[String(h)];
  if (n) return { lam: P.nearterm.ewma_lambda, spec: { model: n.model, band: { type: n.q_kind === 'return' ? 'return' : 'z', q: n.q } } };
  return { lam: null, spec: { model: l.model, band: { type: 'error', log10: l.band_log10 } } };
}
const tested = h => { if (h <= 90) { const r = PN.ranges_end[String(h)]; return [r.point, r.low, r.high]; }
  const r = PH.horizons[String(h)].today_reference; return [r.point, r.lo, r.hi].map(v => Math.round(v)); };
check(PJ.schema === 4 && !('mock' in PJ) && JSON.stringify(PJ.show) === JSON.stringify(SHOWN.map(String)), `docs/params.json is the real one (schema ${PJ.schema}) with exactly the 8 shown lengths (${PJ.show})`);
check(SHOWN.every(h => LITERAL[h].every((v, j) => v === null || v === tested(h)[j])),
  `the tests' printed figures equal the literal list: ${SHOWN.map(h => h + 'd ' + tested(h).join('/')).join(' · ')}`);
function pageFigures(rowsIn) {
  const D = F.build(F.completeDays(rowsIn)), t = D.m - 1, c = F.context(D, t, t), out = {};
  for (const h of SHOWN) { const s = specFor(PJ, h), f = F.forecast(c, s.spec, h, s.lam); out[h] = [f.point, f.lo, f.hi].map(v => v === null ? null : F.dollars(v)); }
  return out;
}
const sameAsTests = got => SHOWN.every(h => tested(h).every((v, j) => got[h][j] === v));
const pg = pageFigures(rows);
check(sameAsTests(pg), `the page's figures on the last close (2026-12-19) with the real params = the tests' figures to the dollar: ${SHOWN.map(h => `${h}d ${pg[h][0]} (${pg[h][1]}–${pg[h][2]})`).join(' · ')}`);
const bent2 = rows.map(r => ({ ...r })); bent2[li].PriceUSD = String(Number(bent2[li].PriceUSD) * (1 + 1e-4));
const pgc = pageFigures(bent2), nbad = SHOWN.reduce((k, h) => k + tested(h).filter((v, j) => pgc[h][j] !== v).length, 0);
check(!sameAsTests(pgc), `planted control: last close × (1 + 1e-4) makes the dollar check fail (${nbad} of 24 figures differ)`);

// 5. trend gap on the last close: JS = Python (build_params.py)
const entry = h => PJ.nearterm.horizons[String(h)] || PJ.long.horizons[String(h)];
const TRENDED = SHOWN.filter(h => entry(h).trend);
function gaps(rowsIn) {
  const D = F.build(F.completeDays(rowsIn)), t = D.m - 1, c = F.context(D, t, t);
  return Object.fromEntries(TRENDED.map(h => [h, F.trendGap(c, entry(h).trend)]));
}
const g0 = gaps(rows), gdiff = Math.max(...TRENDED.map(h => Math.abs(g0[h] - entry(h).gap_at_data_end)));
check(TRENDED.join(',') === '7,180,365,1826,3652' && gdiff <= TOL,
  `trend gap on the last close, JS = Python at ${TRENDED.join(', ')} d: max |diff| ${gdiff.toExponential(2)} (${TRENDED.map(h => h + 'd ' + entry(h).trend + ' ' + g0[h].toFixed(4)).join(' · ')})`);
const D0 = F.build(F.completeDays(rows)), c0 = F.context(D0, D0.m - 1, D0.m - 1);
const ldiff = Math.max(...[1, 30, 365, 3652].map(s => Math.max(Math.abs(F.trendAhead(c0, 'block', s) - F.point(c0, 'B_LINE', s)), Math.abs(F.trendAhead(c0, 'calendar', s) - F.point(c0, 'C_LINE', s)))),
  Math.abs(F.trendPast(c0, 'block', D0.m - 1) + g0[365] - D0.y[D0.m - 1]), Math.abs(F.trendPast(c0, 'calendar', D0.m - 1) + g0[7] - D0.y[D0.m - 1]));
check(ldiff <= 1e-12, `trend line: ahead = C_LINE / B_LINE, and today's trend + gap = today's price (max |diff| ${ldiff.toExponential(2)})`);
const g1 = gaps(bent2), gdc = Math.max(...TRENDED.map(h => Math.abs(g1[h] - entry(h).gap_at_data_end)));
check(gdc > TOL, `planted control: last close × (1 + 1e-4) makes the trend-gap check fail (max |diff| ${gdc.toExponential(2)})`);

console.log(fails.length ? `\n${fails.length} FAILED` : '\nALL PASS');
process.exit(fails.length ? 1 : 0);
