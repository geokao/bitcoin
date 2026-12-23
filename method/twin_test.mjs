// twin_test.mjs — the page's maths (docs/forecaster.js) must equal the Python reference (live_reference.py) on the same data.
// Run: node twin_test.mjs   (exit 1 on any failure). Needs python3 with numpy + scipy (test_planc_trend.py imports them).
// 1. every model id at every horizon, on the last close and with the live price as today's close: |Δlog10| <= 1e-9, relative <= 1e-9,
//    same rounded dollars, same undefined pattern; near-term ranges (point, low, high, both ends of the 50% range, jumpiness), 6-month and 1-year ranges and RW pools the same way.
// 2. planted control: the last close nudged by 1e-6 in the JS input must FAIL the same check.
// 3. C_ENS on the last close = a stored forecast log's midpoints (data_through 2026-12-19) to the dollar. The log is private:
//    SKIPPED when data/forecast-log.jsonl is absent (as in the public repository).
// 4. with the real docs/params.json, the page's forecast and range for each of the 9 lengths of time on the last close equal,
//    to the dollar, the figures the tests printed (data/params-nearterm.json ranges_end, data/params-horizons.json
//    today_reference for 5 and 10 years, range_robust.json "final" for 6 months and 1 year where rule 18 of build_params.py is in
//    use, data/y20/results.json for 20 years); the 50% range equals range_test.json / range_robust.json; those figures are also checked against the literal values below.
//    Planted control: the last close × (1 + 1e-4) must FAIL it.
// 5. the price's gap to the trend line the chart draws (forecaster.js trendPast) on the last close = the gap build_params.py
//    computed in Python from the tests' own fits (params.json gap_at_data_end), to 1e-9, at every length whose method uses a
//    trend; the trend line ahead (trendAhead) = the C_LINE / B_LINE points. Planted control: the last close × (1 + 1e-4) must
//    FAIL it. The highlighted note the page once showed about that gap was removed on 2026-12-22: no part of it may be left in
//    docs/. Planted control: each of its old lines, put back, must FAIL.
// 6. 20 years (build_params.py rule 11): B_LINE at 7,305 days with params.json's y20 band on the last close = data/y20/results.json
//    point, low and high (|Δlog10| <= 1e-9 and to the dollar), and forecaster.js y20Slots = its matched middle (to the dollar) and
//    gold multiple (relative 1e-9). Planted controls: a results point $1 off, a band 1e-6 lower and a matched-middle multiplier
//    1e-6 higher must each FAIL the same comparison.
// 7. RW_TERM (1 and 3 months, near_update.py): everything in 1 also on four past dates, with only the days known then; the stored
//    quantiles = the JS pool; and a slow window of 364 or 366 days, or a 1,460-day pool, must each FAIL.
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
const LAM = 0.94, SLOW = 365, CYCLE = 1461, TEST_ZQ = [-1.2, 0.0, 1.3], TEST_HALF = [-0.45, 0.55], TEST_ERR = { type: 'error', log10: [-0.19, 0.14], half: [-0.12, 0.08] }, LONG4 = [180, 365], QS = [0.1, 0.5, 0.9, 0.25, 0.75], TOL = 1e-9;
const fails = [];
const check = (ok, msg) => { console.log((ok ? 'PASS ' : 'FAIL ') + msg); if (!ok) fails.push(msg); };

function py(live, end) {
  const args = [join(HERE, 'live_reference.py'), '--data', DATA, '--json'];
  if (live) args.push('--spot', String(live.spot), '--date', live.date, '--height', String(live.height));
  if (end) args.push('--end', end);
  return JSON.parse(execFileSync('python3', args, { encoding: 'utf8', maxBuffer: 64 << 20 }));
}

function js(rows, live, slow = SLOW, cycle = CYCLE) {
  let r, prov = false, gap = 0;
  if (live) { const w = F.withProvisional(rows, live.spot, live.date, live.height); r = w.rows; prov = w.provisional; gap = w.gap; }
  else r = F.completeDays(rows);
  const D = F.build(r), t = D.m - 1, tc = prov ? t - gap : t, c = F.context(D, t, tc);
  const out = { t_date: F.iso(F.dayAt(D, t)), tc_date: F.iso(F.dayAt(D, tc)), provisional: prov, price: D.P[t], height: D.height[t],
    s0: F.iso(F.dayAt(D, c.s0)), points: {}, ranges: {}, pools: {} };
  for (const id of F.POINT_IDS) { out.points[id] = {}; for (const h of HZ) out.points[id][h] = F.point(c, id, h); }
  const qs = {};
  for (const h of NEAR) {
    qs['RW_VOL' + h] = F.quantiles(F.pool(D, 'z', h, tc, LAM), QS);
    qs['RW_PLAIN' + h] = F.quantiles(F.pool(D, 'return', h, tc, LAM), QS);
    qs['RW_TERM' + h] = F.quantiles(F.termPool(D, h, tc, LAM, slow, cycle), QS);
    out.pools[h] = { RW_VOL: qs['RW_VOL' + h], RW_PLAIN: qs['RW_PLAIN' + h], RW_TERM: qs['RW_TERM' + h] };
  }
  for (const id of F.RANGE_IDS) {
    out.ranges[id] = {};
    for (const h of NEAR) {
      const band = id === 'RW_VOL' ? { type: 'z', q: qs['RW_VOL' + h] } : id === 'RW_PLAIN' ? { type: 'return', q: qs['RW_PLAIN' + h] } : id === 'RW_TERM' ? { type: 'term', q: qs['RW_TERM' + h], slow } : { type: 'z', q: TEST_ZQ };
      band.half = qs[id + h] ? qs[id + h].slice(3) : TEST_HALF;
      out.ranges[id][h] = F.forecast(c, { model: id, band }, h, LAM);
    }
  }
  out.ranges.B_ENS = Object.fromEntries(LONG4.map(h => [h, F.forecast(c, { model: 'B_ENS', band: TEST_ERR }, h, LAM)]));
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
  for (const id of F.RANGE_IDS) for (const h of NEAR) for (const k of ['point', 'lo', 'hi', 'lo50', 'hi50', 'sigma'])
    one(P.ranges[id][String(h)][k], J.ranges[id][h][k], `${id}@${h}.${k}`, k !== 'sigma');
  for (const h of LONG4) for (const k of ['lo', 'hi', 'lo50', 'hi50']) one(P.ranges.B_ENS[String(h)][k], J.ranges.B_ENS[h][k], `B_ENS@${h}.${k}`, true);
  for (const h of NEAR) for (const id of ['RW_VOL', 'RW_PLAIN', 'RW_TERM']) for (let j = 0; j < 5; j++) one(P.pools[String(h)][id][j], J.pools[h][id][j], `pool ${id}@${h}[${j}]`, false);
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

// 7. past dates: only the days known then
const CUTS = ['2018-12-16', '2020-05-10', '2022-06-19', '2024-09-29'];
for (const end of CUTS) {
  const past = rows.filter(r => r.time.slice(0, 10) <= end), sp = compare(py(null, end), js(past, null), 'past date', true);
  check(sp.bad === 0 && sp.n > 100, `twin, past date ${end}: ${summary(sp)}${sp.first.length ? ' · e.g. ' + sp.first.join(' | ') : ''}`);
}
for (const [s, cyc, what] of [[364, CYCLE, 'slow average over 364 days'], [366, CYCLE, 'slow average over 366 days'], [SLOW, 1460, 'pool of 1,460 days']]) {
  const a = compare(P0, js(rows, null, s, cyc), 'control', true), b = compare(P1, js(rows, LIVE, s, cyc), 'control', true);
  check(a.bad > 0 && b.bad > 0 && a.first.every(x => x.includes('RW_TERM')), `planted control: ${what} fails the twin on the last close (${a.bad} values) and on the live path (${b.bad})`);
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
const Y20 = JSON.parse(readFileSync(join(DATAD, 'y20', 'results.json'), 'utf8'));
const SHOWN = [1, 7, 30, 90, 180, 365, 1826, 3652, 7305];
const LITERAL = { 1: [null, 45018, 49485], 7: [48195, 41203, 55729], 30: [null, 37823, 65339], 90: [null, 34497, 77581],
  180: [86480, 55614, 118517], 365: [142264, 90001, 201909], 1826: [477905, 281858, 1326924], 3652: [1368554, 422064, 1619006],
  7305: [7074770, 2181872, 18280082] };
// the 50% ranges the brief and the test files state; null = no 50% range at that length
const HALF_LITERAL = { 1: null, 7: [44471, 50926], 30: [43462, 54770], 90: [40889, 64189], 180: [65126, 104223], 365: null, 1826: null, 3652: null, 7305: null };
const RT = JSON.parse(readFileSync(join(HERE, 'range_test.json'), 'utf8')), RR = JSON.parse(readFileSync(join(HERE, 'range_robust.json'), 'utf8').replace(/\bNaN\b/g, 'null'));
if (!PJ.ranges.used_at.includes(180)) { LITERAL[180] = [86480, 55663, 186303]; HALF_LITERAL[180] = null; }      // RANGE_4Y = (365,): 6 months keeps the first range
const R4 = PJ.ranges.used_at, rob = h => RR.find(z => z.length === h && z.shift === 0).res;
const NU = JSON.parse(readFileSync(join(HERE, 'near_update.json'), 'utf8'));
function specFor(P, h) {   // = app.js specFor
  const n = P.nearterm.horizons[String(h)], l = P.long.horizons[String(h)], y = P.y20 && P.y20.h === h ? P.y20 : null;
  if (n) return { lam: P.nearterm.ewma_lambda, spec: { model: n.model, band: { type: n.q_kind === 'term' ? 'term' : n.q_kind === 'return' ? 'return' : 'z', q: n.q, slow: P.nearterm.term && P.nearterm.term.slow, half: n.half && n.half.q } } };
  if (l) return { lam: null, spec: { model: l.model, band: { type: 'error', log10: l.band_log10, half: l.half && l.half.log10 } } };
  return { lam: null, spec: { model: y.model, band: { type: 'error', log10: y.band_log10 } } };
}
const tested = h => { if (h <= 90) { const r = PN.ranges_end[String(h)], u = NU.lengths[String(h)]; return u.adopted ? [r.point, ...u.range_now.map(v => Math.round(v))] : [r.point, r.low, r.high]; }
  if (h === 7305) return [Y20.point, Y20.lo, Y20.hi].map(v => Math.round(v));
  const r = PH.horizons[String(h)].today_reference; if (R4.includes(h)) return [r.point, ...rob(h).final.now].map(v => Math.round(v)); return [r.point, r.lo, r.hi].map(v => Math.round(v)); };
const halfTested = h => { const v = R4.includes(h) ? rob(h)['half 4y'] : (RT.half.find(x => x.length === h) || {})['50%']; return v && v.held >= 0.45 && v.held <= 0.55 ? v.now.map(x => Math.round(x)) : null; };
check(PJ.schema === 14 && !('mock' in PJ) && JSON.stringify(PJ.show) === JSON.stringify(SHOWN.map(String)) && PJ.y20 && PJ.y20.h === 7305,
  `docs/params.json is the real one (schema ${PJ.schema}) with exactly the 9 shown lengths (${PJ.show}), the 20-year row from data/y20/results.json`);
check(SHOWN.every(h => LITERAL[h].every((v, j) => v === null || v === tested(h)[j])),
  `the tests' printed figures equal the literal list: ${SHOWN.map(h => h + 'd ' + tested(h).join('/')).join(' · ')}`);
function pageFigures(rowsIn) {
  const D = F.build(F.completeDays(rowsIn)), t = D.m - 1, c = F.context(D, t, t), out = {};
  for (const h of SHOWN) { const s = specFor(PJ, h), f = F.forecast(c, s.spec, h, s.lam); out[h] = [f.point, f.lo, f.hi].map(v => v === null ? null : F.dollars(v)); }
  return out;
}
const halfFigures = P => Object.fromEntries(SHOWN.map(h => { const D = F.build(F.completeDays(rows)), t = D.m - 1, s = specFor(P, h), f = F.forecast(F.context(D, t, t), s.spec, h, s.lam); return [h, f.lo50 === null ? null : [F.dollars(f.lo50), F.dollars(f.hi50)]]; }));
const sameHalf = got => SHOWN.every(h => JSON.stringify(got[h]) === JSON.stringify(halfTested(h)));
const h0 = halfFigures(PJ);
check(sameHalf(h0) && JSON.stringify(h0) === JSON.stringify(HALF_LITERAL), `the page's 50% range on the last close = range_test.json / range_robust.json, and the literal list: ${SHOWN.map(h => h + 'd ' + (h0[h] ? h0[h].join('–') : 'none')).join(' · ')}`);
for (const [name, bend] of [['1 month: 75th percentile + 0.001', P => { P.nearterm.horizons['30'].half.q[1] += 0.001; }], ['1 year: a 50% range added', P => { P.long.horizons['365'].half = { log10: [-0.0955, 0.0547] }; }]]) {
  const w = JSON.parse(JSON.stringify(PJ)); bend(w); check(!sameHalf(halfFigures(w)), `planted control: ${name} fails the 50% check`);
}
const sameAsTests = got => SHOWN.every(h => tested(h).every((v, j) => got[h][j] === v));
const pg = pageFigures(rows);
check(sameAsTests(pg), `the page's figures on the last close (2026-12-19) with the real params = the tests' figures to the dollar: ${SHOWN.map(h => `${h}d ${pg[h][0]} (${pg[h][1]}–${pg[h][2]})`).join(' · ')}`);
for (const s of [364, 366]) {
  const wrong = JSON.parse(JSON.stringify(PJ)); wrong.nearterm.term.slow = s;
  const D = F.build(F.completeDays(rows)), c = F.context(D, D.m - 1, D.m - 1), bad = [30, 90].filter(h => { const x = specFor(wrong, h), f = F.forecast(c, x.spec, h, x.lam); return F.dollars(f.lo) !== tested(h)[1] || F.dollars(f.hi) !== tested(h)[2]; });
  check(bad.length === 2, `planted control: params.json with a ${s}-day slow average fails the dollar check at ${bad.join(' and ')} d`);
}
const qd = Math.max(...[30, 90].map(h => Math.max(...[0, 1, 2].map(j => Math.abs(PJ.nearterm.horizons[String(h)].q[j] - J0.pools[h].RW_TERM[j])))));
check(PJ.nearterm.term.slow === SLOW && PJ.nearterm.term.cycle === CYCLE && qd <= 1e-12, `RW_TERM's stored quantiles (near_update.py) = the JS pool on the last close, max |diff| ${qd.toExponential(2)}`);
const qh = Math.max(...[30, 90].map(h => Math.max(...[0, 1].map(j => Math.abs(PJ.nearterm.horizons[String(h)].half.q[j] - J0.pools[h].RW_TERM[3 + j])))));
check(qh <= 1e-12, `RW_TERM's stored 50% quantiles = the JS pool on the last close, max |diff| ${qh.toExponential(2)}`);
const bent2 = rows.map(r => ({ ...r })); bent2[li].PriceUSD = String(Number(bent2[li].PriceUSD) * (1 + 1e-4));
const pgc = pageFigures(bent2), nbad = SHOWN.reduce((k, h) => k + tested(h).filter((v, j) => pgc[h][j] !== v).length, 0);
check(!sameAsTests(pgc), `planted control: last close × (1 + 1e-4) makes the dollar check fail (${nbad} of ${SHOWN.length * 3} figures differ)`);

// 5. trend gap on the last close: JS = Python (build_params.py)
const entry = h => PJ.nearterm.horizons[String(h)] || PJ.long.horizons[String(h)] || (PJ.y20.h === h ? PJ.y20 : undefined);
const TRENDED = SHOWN.filter(h => entry(h).trend);
function gaps(rowsIn) {
  const D = F.build(F.completeDays(rowsIn)), t = D.m - 1, c = F.context(D, t, t);
  return Object.fromEntries(TRENDED.map(h => [h, D.y[t] - F.trendPast(c, entry(h).trend, t)]));
}
const g0 = gaps(rows), gdiff = Math.max(...TRENDED.map(h => Math.abs(g0[h] - entry(h).gap_at_data_end)));
check(TRENDED.join(',') === '7,180,365,1826,3652,7305' && gdiff <= TOL,
  `trend gap on the last close, JS = Python at ${TRENDED.join(', ')} d: max |diff| ${gdiff.toExponential(2)} (${TRENDED.map(h => h + 'd ' + entry(h).trend + ' ' + g0[h].toFixed(4)).join(' · ')})`);
const D0 = F.build(F.completeDays(rows)), c0 = F.context(D0, D0.m - 1, D0.m - 1);
const ldiff = Math.max(...[1, 30, 365, 3652].map(s => Math.max(Math.abs(F.trendAhead(c0, 'block', s) - F.point(c0, 'B_LINE', s)), Math.abs(F.trendAhead(c0, 'calendar', s) - F.point(c0, 'C_LINE', s)))),
  Math.abs(F.trendPast(c0, 'block', D0.m - 1) + c0._b.e[c0.t] - D0.y[D0.m - 1]), Math.abs(F.trendPast(c0, 'calendar', D0.m - 1) + c0.e[c0.t] - D0.y[D0.m - 1]));
check(ldiff <= 1e-12, `trend line: ahead = C_LINE / B_LINE, and today's trend + the fit's own miss = today's price (max |diff| ${ldiff.toExponential(2)})`);
const g1 = gaps(bent2), gdc = Math.max(...TRENDED.map(h => Math.abs(g1[h] - entry(h).gap_at_data_end)));
check(gdc > TOL, `planted control: last close × (1 + 1e-4) makes the trend-gap check fail (max |diff| ${gdc.toExponential(2)})`);
const NOTE = [/trendGap/, /["'.]caveat\b/, /\bcaveats\(/, /dataset\.gap/, /than on any of our test dates since/], noteIn = s => NOTE.filter(x => x.test(s)).map(String);
const DOCSRC = ['index.html', 'app.js', 'forecaster.js'].map(f => readFileSync(join(DOCS, f), 'utf8')).join('\n');
const OLD = ['.card .caveat{font-size:15px}', '<p class="caveat" id="caveat" hidden></p>', "show('caveat', caveats(e, z, C));", 'F.trendGap(C.c, e.trend)', "card.dataset.gap = '';", "', further ' + dir + ' than on any of our test dates since '"], caught = OLD.filter(x => noteIn(DOCSRC + x).length).length;
check(!noteIn(DOCSRC).length && caught === OLD.length, `the highlighted growth-curve note is gone from docs/ (left: ${noteIn(DOCSRC).join(', ') || 'nothing'}); planted control: ${caught} of its ${OLD.length} old pieces, put back one at a time, are caught`);

// 6. 20 years: the page's figures on the last close = data/y20/results.json (y20.py, the Python side)
function y20Figures(Y, want) {
  const s = specFor({ nearterm: { horizons: {} }, long: { horizons: {} }, y20: Y }, 7305), f = F.forecast(c0, s.spec, 7305, null), sl = F.y20Slots(f.point, Y);
  const got = { point: f.point, lo: f.lo, hi: f.hi, mid: Math.log10(sl.mid), k: sl.k };
  const ref = { point: Math.log10(want.point), lo: Math.log10(want.lo), hi: Math.log10(want.hi), mid: Math.log10(want.matched_middle.value), k: want.gold_multiple.point };
  const dl = Math.max(...['point', 'lo', 'hi', 'mid'].map(k => Math.abs(got[k] - ref[k]))), dk = Math.abs(got.k / ref.k - 1);
  const dol = ['point', 'lo', 'hi', 'mid'].map(k => [F.dollars(got[k]), Math.round(Math.pow(10, ref[k]))]);
  return { ok: dl <= TOL && dk <= TOL && dol.every(([a, b]) => a === b), dl, dk, dol, k: got.k };
}
const y0 = y20Figures(PJ.y20, Y20);
check(y0.ok && Y20.data_end === '2026-12-19' && Y20.h === 7305,
  `20 years on the last close: JS = data/y20/results.json, max |Δlog10| ${y0.dl.toExponential(2)}, gold multiple relative ${y0.dk.toExponential(2)} (×${y0.k.toFixed(4)}); dollars JS/results point ${y0.dol[0].join('/')} · low ${y0.dol[1].join('/')} · high ${y0.dol[2].join('/')} · matched middle ${y0.dol[3].join('/')}`);
const az = PJ.y20.at_data_end;
check(Math.round(az.point) === Math.round(Y20.point) && Math.round(az.lo) === Math.round(Y20.lo) && Math.round(az.hi) === Math.round(Y20.hi) && Math.round(az.matched_middle) === Math.round(Y20.matched_middle.value),
  `params.json y20.at_data_end = results.json (${Math.round(az.point)} · ${Math.round(az.lo)}–${Math.round(az.hi)} · middle ${Math.round(az.matched_middle)})`);
const yc1 = y20Figures(PJ.y20, { ...Y20, point: Y20.point + 1 });
const yc2 = y20Figures({ ...PJ.y20, band_log10: [PJ.y20.band_log10[0] - 1e-6, PJ.y20.band_log10[1]] }, Y20);
const yc3 = y20Figures({ ...PJ.y20, mid_log10: PJ.y20.mid_log10 + 1e-6 }, Y20);
check(!yc1.ok && !yc2.ok && !yc3.ok, `planted controls: results point +$1 (${yc1.dol[0].join(' vs ')}), band 1e-6 lower (low ${yc2.dol[1].join(' vs ')}), middle multiplier 1e-6 higher (${yc3.dol[3].join(' vs ')}) each fail the 20-year check`);

console.log(fails.length ? `\n${fails.length} FAILED` : '\nALL PASS');
process.exit(fails.length ? 1 : 0);
