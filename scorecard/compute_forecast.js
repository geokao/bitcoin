#!/usr/bin/env node
// scorecard/compute_forecast.js
// Computes the weekly scorecard forecasts with the live Forecaster's own code (docs/forecaster.js + docs/params.json).
// Usage: node scorecard/compute_forecast.js <spot_usd> <block_tip_height> <coinmetrics.json> [today_utc YYYY-MM-DD]
// Prints one JSON object. Dollar figures use forecaster.js dollars() (nearest whole dollar), the same rounding
// that produced method/forecast-log.csv. Growth uses the live page's app.js rule:
//   365 days or more: CAGR = (forecast / today's price) ^ (365.25 / days) - 1
//   under 365 days:   plain change = forecast / today's price - 1
'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const ROOT = path.resolve(__dirname, '..');
const F = require(path.join(ROOT, 'docs', 'forecaster.js'));
const paramsPath = path.join(ROOT, 'docs', 'params.json');
const enginePath = path.join(ROOT, 'docs', 'forecaster.js');
const P = JSON.parse(fs.readFileSync(paramsPath, 'utf8'));

const spot = Number(process.argv[2]);
const tip = process.argv[3] === '' || process.argv[3] === undefined ? null : Number(process.argv[3]);
const cm = JSON.parse(fs.readFileSync(process.argv[4], 'utf8'));
const today = process.argv[5] || new Date().toISOString().slice(0, 10);
if (!(spot > 0)) { console.error('spot price missing'); process.exit(2); }

const rows = cm.data;
const base = F.completeDays(rows);
const w = F.withProvisional(base, spot, today, tip);
const D = F.build(w.rows), t = D.m - 1, tc = w.provisional ? t - w.gap : t;
const c = F.context(D, t, tc);

function specFor(h) {
  const k = String(h), n = P.nearterm.horizons[k], l = P.long.horizons[k];
  if (n) return { entry: n, lam: P.nearterm.ewma_lambda, spec: { model: n.model, band: n.q ? { type: n.q_kind === 'term' ? 'term' : n.q_kind === 'return' ? 'return' : 'z', q: n.q, slow: P.nearterm.term.slow, half: n.half && n.half.q } : null } };
  if (l) return { entry: l, lam: null, spec: { model: l.model, band: l.band_log10 ? { type: 'error', log10: l.band_log10, half: l.half && l.half.log10 } : null } };
  return null;
}
const start = Math.pow(10, D.y[t]);
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const last = base[base.length - 1];
const out = {
  today,
  spot,
  start_price: start,
  provisional: !!w.provisional,
  last_close_date: last.time.slice(0, 10),
  last_close_usd: Number(last.PriceUSD),
  params_schema: P.schema,
  params_data_end: P.data_end,
  engine_sha256: sha(enginePath),
  params_sha256: sha(paramsPath),
  horizons: {}
};
const names = { 30: '1m', 90: '3m', 180: '6m', 365: '1y' };
for (const h of [30, 90, 180, 365]) {
  const sp = specFor(h);
  const f = F.forecast(c, sp.spec, h, sp.lam);
  const p = Math.pow(10, f.point), lo = Math.pow(10, f.lo), hi = Math.pow(10, f.hi);
  const g = v => h >= 365 ? Math.pow(v / start, 365.25 / h) - 1 : v / start - 1;
  out.horizons[names[h]] = {
    days: h,
    target: F.iso(F.parse(today) + h * F.DAY),
    method: sp.spec.model,
    mid: F.dollars(f.point),
    low: F.dollars(f.lo),
    high: F.dollars(f.hi),
    label: sp.entry.range_label || 'Likely range',
    growth_kind: h >= 365 ? 'CAGR' : 'change',
    growth_mid: g(p),
    growth_low: g(lo),
    growth_high: g(hi)
  };
}
console.log(JSON.stringify(out, null, 2));
