/* forecaster.js — the model maths of the live bitcoin forecaster. Pure functions, no fetching, no page code.
   Every function mirrors the Python reference (live_reference.py, which imports core.py and test_planc_trend.py);
   twin_test.mjs runs this file under node and asserts both give the same numbers. Prices are handled as log10 values. */
var BTCF = (function () {
  'use strict';
  var DAY = 86400000, GEN = Date.UTC(2009, 0, 3);
  var EPOCH_BLOCKS = 210000;          // core.EPOCH_BLOCKS: one halving epoch, the Cycle Repeat replay length
  var PER_DAY = 144;                  // block-clock future height = height today + 144 per day (test_planc_trend rule "144")
  var K_CONS = 0.75;                  // C_K75: the trend growing at 75% of its pace
  var MIN_PAIRS = 365;                // C_PULL / B_PULL need >= 365 gap pairs at the lag (PREREG-horizons), else undefined
  var MAX_GAP = 3;                    // today rule: the live price stands in for today's close only if history ends <= 3 days ago
  var Z_FROM = '2011-01-01';          // near-term range pools start here (PREREG-nearterm)
  var HALVINGS = ['2012-11-28', '2016-07-09', '2020-05-11', '2024-04-20'];

  function parse(s) { var p = String(s).slice(0, 10).split('-'); return Date.UTC(+p[0], +p[1] - 1, +p[2]); }
  function iso(ms) { return new Date(ms).toISOString().slice(0, 10); }
  function gdays(ms) { return Math.round((ms - GEN) / DAY); }
  function blk(v) {                   // core.Data: int(r["BlkCnt"] or 0)
    var b = Number(v || 0);
    if (!Number.isInteger(b)) throw new Error('block count is not a whole number: ' + v);
    return b;
  }

  /* drop trailing rows whose block count is empty (the unfinished UTC day) */
  function completeDays(rows) {
    var out = rows.slice();
    while (out.length && !out[out.length - 1].BlkCnt) out.pop();
    return out;
  }

  /* THE TODAY RULE (README.md): history = complete UTC days. The live price becomes a provisional extra day at today's UTC
     date with cumulative height = the live tip. Days between the last complete day and today (Coin Metrics running late)
     carry the last close (core.Data forward-fills a missing price) and share the new blocks evenly. History ending more
     than MAX_GAP days ago gets no live row for today. Returns {rows, provisional, gap, tip}. */
  function withProvisional(rows, spot, todayIso, tip) {
    var base = completeDays(rows);
    var last = parse(base[base.length - 1].time), today = parse(todayIso), g = Math.round((today - last) / DAY);
    var cum = 0, i;
    for (i = 0; i < base.length; i++) cum += blk(base[i].BlkCnt);
    if (g < 1 || g > MAX_GAP || !(spot > 0)) return { rows: base, provisional: false, gap: g, tip: cum };
    var top = (tip === null || tip === undefined || !(tip > 0)) ? cum + PER_DAY * g : Math.max(Math.round(tip), cum);
    var B = top - cum, out = base.slice();
    for (var j = 1; j <= g; j++) {
      out.push({ time: iso(last + j * DAY), PriceUSD: j === g ? spot : null,
                 BlkCnt: Math.floor(B * j / g) - Math.floor(B * (j - 1) / g) });
    }
    return { rows: out, provisional: true, gap: g, tip: top };
  }

  /* rows (Coin Metrics order) → series, exactly as core.Data: days from the first to the last priced day, price
     forward-filled, cumulative height from the first row, prefix sums for the calendar trend */
  function build(rows) {
    var cum = 0, cumBy = {}, px = {}, d0 = Infinity, d1 = -Infinity, i;
    for (i = 0; i < rows.length; i++) {
      var r = rows[i], d = parse(r.time);
      cum += blk(r.BlkCnt); cumBy[d] = cum;
      if (r.PriceUSD) { px[d] = Number(r.PriceUSD); if (d < d0) d0 = d; if (d > d1) d1 = d; }
    }
    var m = Math.round((d1 - d0) / DAY) + 1;
    var P = new Float64Array(m), y = new Float64Array(m), X = new Float64Array(m), height = new Float64Array(m);
    var Sx = new Float64Array(m), Sy = new Float64Array(m), Sxx = new Float64Array(m), Sxy = new Float64Array(m);
    var last = null, sx = 0, sy = 0, sxx = 0, sxy = 0;
    for (i = 0; i < m; i++) {
      var day = d0 + i * DAY;
      if (px[day] !== undefined) last = px[day];
      if (cumBy[day] === undefined) throw new Error('no block count for ' + iso(day));
      P[i] = last; y[i] = Math.log10(last); X[i] = Math.log10(gdays(day)); height[i] = cumBy[day];
      sx += X[i]; sy += y[i]; sxx += X[i] * X[i]; sxy += X[i] * y[i];
      Sx[i] = sx; Sy[i] = sy; Sxx[i] = sxx; Sxy[i] = sxy;
    }
    return { day0: d0, m: m, P: P, y: y, X: X, height: height, Sx: Sx, Sy: Sy, Sxx: Sxx, Sxy: Sxy };
  }
  function dayAt(D, i) { return D.day0 + i * DAY; }
  function idx(D, ms) { return Math.round((ms - D.day0) / DAY); }

  /* core.Data.fit: OLS log10 P = a + n log10(days since genesis) on indices 0..t, from prefix sums */
  function fit(D, t) {
    var m = t + 1, sx = D.Sx[t], sy = D.Sy[t], sxx = D.Sxx[t], sxy = D.Sxy[t];
    var n = (m * sxy - sx * sy) / (m * sxx - sx * sx), a = (sy - n * sx) / m;
    return { a: a, n: n };
  }
  function trendAt(D, a, n, t, s) { return a + n * Math.log10(gdays(dayAt(D, t)) + s); }   // core.trend_at

  /* core.Data.window_start: first index after the height 210,000 blocks before t (Bitbo's replay start) */
  function windowStart(D, t) {
    var target = D.height[t] - EPOCH_BLOCKS, lo = 0, hi = t;
    while (lo < hi) { var mid = Math.floor((lo + hi + 1) / 2); if (D.height[mid] <= target) lo = mid; else hi = mid - 1; }
    return lo + 1;
  }
  /* core.epoch_bounds: completed halving epochs [i0, i1) ending at or before t */
  function epochBounds(D, t) {
    var edges = [D.day0].concat(HALVINGS.map(parse)), out = [];
    for (var j = 0; j + 1 < edges.length; j++) {
      var i0 = Math.max(0, idx(D, edges[j])), i1 = idx(D, edges[j + 1]);
      if (i1 <= t) out.push([i0, i1]);
    }
    return out;
  }
  /* shrink k = gap swing (max - min) of the last completed epoch / the one before, clamped to [0.25, 1] */
  function shrink(D, e, t) {
    var ep = epochBounds(D, t);
    if (ep.length < 2) return 1.0;
    function amp(b) { var mx = -Infinity, mn = Infinity; for (var i = b[0]; i < b[1]; i++) { if (e[i] > mx) mx = e[i]; if (e[i] < mn) mn = e[i]; } return mx - mn; }
    var k = amp(ep[ep.length - 1]) / amp(ep[ep.length - 2]);
    return Math.min(1.0, Math.max(0.25, k));
  }
  /* lag-h gap-closing ratio: sum e_i e_{i+h} / sum e_i^2 over i = 0..t-h (core.f_revert; test_planc_trend uses numpy dot) */
  function rho(e, t, h) {
    var num = 0, den = 0, i;
    for (i = 0; i < t + 1 - h; i++) num += e[i] * e[i + h];
    for (i = 0; i < t + 1 - h; i++) den += e[i] * e[i];
    return den ? num / den : 0.0;
  }

  /* everything the models need at origin t, computed once. tc = last COMPLETE day (for the jumpiness measure). */
  function context(D, t, tc) {
    if (tc === undefined) tc = t;
    var f = fit(D, t), e = new Float64Array(t + 1), i;
    for (i = 0; i <= t; i++) e[i] = D.y[i] - (f.a + f.n * D.X[i]);          // core.resid
    var s0 = windowStart(D, t);
    var c = { D: D, t: t, tc: tc, a: f.a, n: f.n, e: e, s0: s0, L: t - s0, k: shrink(D, e, t), rho: {}, brho: {}, _b: null };
    return c;
  }
  /* block clock (test_planc_trend variant T2): OLS log10 price on log10 cumulative block height, indices 0..t */
  function blockPart(c) {
    if (c._b) return c._b;
    var D = c.D, t = c.t, m = t + 1, H = new Float64Array(m), sx = 0, sy = 0, sxx = 0, sxy = 0, i;
    for (i = 0; i < m; i++) H[i] = Math.log10(D.height[i]);
    for (i = 0; i < m; i++) sx += H[i];
    for (i = 0; i < m; i++) sy += D.y[i];
    for (i = 0; i < m; i++) sxx += H[i] * H[i];
    for (i = 0; i < m; i++) sxy += H[i] * D.y[i];
    var b = (m * sxy - sx * sy) / (m * sxx - sx * sx), a = (sy - b * sx) / m, e = new Float64Array(m);
    for (i = 0; i < m; i++) e[i] = D.y[i] - (a + b * H[i]);
    c._b = { a: a, b: b, e: e, k: shrink(D, e, t) };
    return c._b;
  }
  function cRho(c, h) { if (!(h in c.rho)) c.rho[h] = rho(c.e, c.t, h); return c.rho[h]; }
  function bRho(c, h) { if (!(h in c.brho)) c.brho[h] = rho(blockPart(c).e, c.t, h); return c.brho[h]; }

  var POINT_IDS = ['NAIVE', 'CYCLE_REPEAT', 'C_LINE', 'C_PULL', 'C_ENS', 'C_K75', 'B_LINE', 'B_PULL', 'B_ENS'];
  var RANGE_IDS = ['RW_VOL', 'RW_PLAIN', 'RW_TERM', 'ENS_VOL', 'PULL_VOL'];
  var RANGE_POINT = { RW_VOL: 'NAIVE', RW_TERM: 'NAIVE', RW_PLAIN: 'NAIVE', ENS_VOL: 'C_ENS', PULL_VOL: 'C_PULL' };

  /* log10 forecast price h days after origin t, or null where the model is undefined.
     opt.pairRule === false drops the 365-pair rule (the near-term ENS_VOL / PULL_VOL points = core.f_revert as is). */
  function point(c, id, h, opt) {
    var D = c.D, t = c.t, rule = !(opt && opt.pairRule === false), pairsOk = (t + 1 - h) >= MIN_PAIRS, T, echo, pull, B;
    switch (id) {
      case 'NAIVE': return D.y[t];
      case 'CYCLE_REPEAT': return h <= c.L ? D.y[t] + (D.y[c.s0 + h] - D.y[c.s0]) : null;              // core.f_bitbo
      case 'C_LINE': return trendAt(D, c.a, c.n, t, h);                                                  // core.f_trend
      case 'C_PULL': if (rule && !pairsOk) return null;
        return trendAt(D, c.a, c.n, t, h) + c.e[t] * cRho(c, h);                                        // core.f_revert
      case 'C_ENS': if (h > c.L) return null;
        pull = point(c, 'C_PULL', h, opt); if (pull === null) return null;
        echo = trendAt(D, c.a, c.n, t, h) + c.e[t] + c.k * (c.e[c.s0 + h] - c.e[c.s0]);              // core.f_replay(damp=True)
        return (echo + pull) / 2;                                                                       // = test_horizons.py C-ENS
      case 'C_K75': T = trendAt(D, c.a, c.n, t, 0);
        return T + K_CONS * (trendAt(D, c.a, c.n, t, h) - T);                                           // = test_horizons.py C-K75
      case 'B_LINE': B = blockPart(c); return B.a + B.b * Math.log10(D.height[t] + PER_DAY * h);
      case 'B_PULL': if (rule && !pairsOk) return null;
        B = blockPart(c); return B.a + B.b * Math.log10(D.height[t] + PER_DAY * h) + B.e[t] * bRho(c, h);
      case 'B_ENS': if (h > c.L) return null;
        pull = point(c, 'B_PULL', h, opt); if (pull === null) return null;
        B = blockPart(c);
        echo = B.a + B.b * Math.log10(D.height[t] + PER_DAY * h) + B.e[t] + B.k * (B.e[c.s0 + h] - B.e[c.s0]);
        return (pull + echo) / 2;
    }
    throw new Error('unknown model id ' + id);
  }

  /* jumpiness: EWMA of daily log10 returns. Seed = variance (mean removed, divided by 30) of returns 1..30, set at index 30;
     then v_i = lam v_{i-1} + (1 - lam) r_i^2. Returns sigma for every index 0..upto (null before 30). */
  function ewmaSigmas(D, lam, upto) {
    var out = new Array(upto + 1).fill(null), s = 0, v = 0, i, r, dv;
    if (upto < 30) return out;
    for (i = 1; i <= 30; i++) s += D.y[i] - D.y[i - 1];
    var mean = s / 30;
    for (i = 1; i <= 30; i++) { dv = (D.y[i] - D.y[i - 1]) - mean; v += dv * dv; }
    v = v / 30; out[30] = Math.sqrt(v);
    for (i = 31; i <= upto; i++) { r = D.y[i] - D.y[i - 1]; v = lam * v + (1 - lam) * r * r; out[i] = Math.sqrt(v); }
    return out;
  }
  function quantiles(xs, ps) {          // sorted pool, index floor(p (N - 1))
    var a = Float64Array.from(xs).sort();
    return ps.map(function (p) { return a[Math.floor(p * (a.length - 1))]; });
  }
  /* RW_TERM (UPDATE-2026-12-21.md): s_i = sqrt(h v), v = slow + k (fast - slow); slow = mean squared daily return over the last
     `slow` days, fast = the EWMA variance, k = (1 - lam^h) / (h (1 - lam)). Index 0..upto, null before both exist. */
  function termScales(D, h, upto, lam, slow) {
    var sig = ewmaSigmas(D, lam, upto), cs = new Float64Array(upto + 1), k = (1 - Math.pow(lam, h)) / (h * (1 - lam)), out = new Array(upto + 1).fill(null), i, r, v;
    for (i = 1; i <= upto; i++) { r = D.y[i] - D.y[i - 1]; cs[i] = cs[i - 1] + r * r; }
    for (i = slow; i <= upto; i++) { v = (cs[i] - cs[i - slow]) / slow; out[i] = Math.sqrt(h * (v + k * (sig[i] * sig[i] - v))); }
    return out;
  }
  /* its pool: (y[u+h] - y[u]) / s_u for u = tc - cycle .. tc - h (never before 2011). Checks the stored quantiles; not used by the page. */
  function termPool(D, h, tc, lam, slow, cycle) {
    var s = termScales(D, h, tc, lam, slow), out = [];
    for (var u = Math.max(idx(D, parse(Z_FROM)), tc - cycle); u + h <= tc; u++) if (s[u] !== null) out.push((D.y[u + h] - D.y[u]) / s[u]);
    return out;
  }
  /* pools over daily origins u from 2011-01-01 with u + h <= tc. kind 'z': (y[u+h] - y[u]) / (sigma_u sqrt h) (RW_VOL);
     kind 'return': y[u+h] - y[u] (RW_PLAIN). Used to check and rebuild the stored quantiles, not by the page. */
  function pool(D, kind, h, tc, lam) {
    var u0 = idx(D, parse(Z_FROM)), sig = kind === 'z' ? ewmaSigmas(D, lam, tc) : null, out = [];
    for (var u = u0; u + h <= tc; u++) out.push(kind === 'z' ? (D.y[u + h] - D.y[u]) / (sig[u] * Math.sqrt(h)) : D.y[u + h] - D.y[u]);
    return out;
  }

  /* one forecast: spec = {model, band}. band = {type:'error', log10:[lo, hi]} | {type:'z', q:[q10, q50, q90]}
     | {type:'return', q:[...]}
     | {type:'term', q:[...], slow: days} | null; band.half = [25th, 75th percentile] in the same unit, or absent.
     Returns {point, lo, hi, lo50, hi50, sigma} in log10 (lo/hi null without a band, lo50/hi50 null without band.half). */
  function forecast(c, spec, h, lam) {
    var id = spec.model, isRange = RANGE_IDS.indexOf(id) >= 0;
    var p = isRange ? point(c, RANGE_POINT[id], h, { pairRule: false }) : point(c, id, h);
    var out = { point: p, lo: null, hi: null, lo50: null, hi50: null, sigma: null }, u = 1;      // u = the size one unit of the band has in log10
    if (p === null || !spec.band) return out;
    var b = spec.band;
    if (b.type === 'error') { out.lo = p + b.log10[0]; out.hi = p + b.log10[1]; }
    else if (b.type === 'return') { out.lo = p + b.q[0]; out.hi = p + b.q[2]; }
    else if (b.type === 'term') {        // sigma = the one-day equivalent, s / sqrt(h)
      var s = termScales(c.D, h, c.tc, lam, b.slow)[c.tc];
      u = s; out.sigma = s / Math.sqrt(h); out.lo = p + s * b.q[0]; out.hi = p + s * b.q[2];
    }
    else if (b.type === 'z') {
      var sig = ewmaSigmas(c.D, lam, c.tc)[c.tc];
      u = sig * Math.sqrt(h); out.sigma = sig; out.lo = p + sig * Math.sqrt(h) * b.q[0]; out.hi = p + sig * Math.sqrt(h) * b.q[2];
    }
    if (b.half) { out.lo50 = p + u * b.half[0]; out.hi50 = p + u * b.half[1]; }
    return out;
  }
  function dollars(v) { return v === null ? null : Math.floor(Math.pow(10, v) + 0.5); }

  /* the trend a method is built on: 'calendar' (core.Data.fit) or 'block' (test_planc_trend variant T2), both fitted on 0..t.
     trendGap = today's log10 price minus that trend (build_params.py rule 7 stores the tested range of this gap);
     trendPast = the trend at an earlier index i <= t; trendAhead = the trend s days after t (= C_LINE / B_LINE). */
  function trendGap(c, kind) { return kind === 'block' ? blockPart(c).e[c.t] : kind === 'calendar' ? c.e[c.t] : null; }
  function trendPast(c, kind, i) {
    if (kind === 'block') { var B = blockPart(c); return B.a + B.b * Math.log10(c.D.height[i]); }
    return c.a + c.n * c.D.X[i];
  }
  function trendAhead(c, kind, s) { return point(c, kind === 'block' ? 'B_LINE' : 'C_LINE', s); }

  /* the 20-year row's two live text slots (build_params.py rule 11): from the live trend line p (log10 dollars),
     the matched middle = p moved by the frozen multiplier Y.mid_log10, and k = all bitcoin at the trend line (projected supply
     Y.supply) / above-ground gold today (Y.gold_usd). At the data end both equal data/y20/results.json. */
  function y20Slots(p, Y) {
    return { mid: Math.pow(10, p + Y.mid_log10), k: Math.pow(10, p) * Y.supply / Y.gold_usd };
  }

  return { DAY: DAY, parse: parse, iso: iso, gdays: gdays, completeDays: completeDays, withProvisional: withProvisional,
    build: build, dayAt: dayAt, idx: idx, fit: fit, trendAt: trendAt, windowStart: windowStart, epochBounds: epochBounds,
    context: context, point: point, ewmaSigmas: ewmaSigmas, quantiles: quantiles, pool: pool, termScales: termScales, termPool: termPool, forecast: forecast,
    dollars: dollars, trendGap: trendGap, trendPast: trendPast, trendAhead: trendAhead, y20Slots: y20Slots, POINT_IDS: POINT_IDS, RANGE_IDS: RANGE_IDS, RANGE_POINT: RANGE_POINT, MAX_GAP: MAX_GAP, PER_DAY: PER_DAY };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = BTCF;
