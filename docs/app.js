/* app.js — fetching, picker, card, scorecard and chart for the live bitcoin forecaster. All model maths is in forecaster.js.
   Sources: Coin Metrics community API (daily price + block count), Coinbase spot (backup: Kraken), mempool.space tip height
   (backup: last height + 144 per day). If the price history does not load, or ends more than 3 days ago, no forecast is shown.
   No keys, no cookies, no analytics: the growth calculator's inputs stay in the page and are never stored. All dates are UTC.
   The Light/Dark buttons, shared with the other page and remembered in this browser, are in suite.js. */
(function () {
  'use strict';
  var F = window.BTCF, DAY = F.DAY, HOUR = 3600000;
  // start 2009-01-03, not 2010-07-18: block height = running total of daily block counts from the first block, so the
  // rows before the first price are needed (core.Data in the method folder does the same)
  var CM = 'https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=PriceUSD,BlkCnt&frequency=1d&page_size=10000&start_time=2009-01-03';
  var COINBASE = 'https://api.coinbase.com/v2/prices/BTC-USD/spot', KRAKEN = 'https://api.kraken.com/0/public/Ticker?pair=XBTUSD';
  var TIP = 'https://mempool.space/api/blocks/tip/height';
  var HZ = [{ d: 1, label: '1 day', hist: 90 }, { d: 7, label: '1 week', hist: 90 }, { d: 30, label: '1 month', hist: 365 },
    { d: 90, label: '3 months', hist: 365 }, { d: 180, label: '6 months', hist: 1096 }, { d: 365, label: '1 year', hist: 1096 },
    { d: 1826, label: '5 years', hist: 2192 }, { d: 3652, label: '10 years', hist: 2922 }, { d: 7305, label: '20 years', hist: 4383 }];
  var YEAR = 365;                     // growth over at least this many days is shown per year, over fewer as the plain change
  var LEAD = 1826;                    // from 5 years on, the card leads with the trend line's value and the chart shows the trend line
  // where the method's middle is today's price (point NAIVE, read from params via RANGE_POINT), and at 1 week, the card leads with a range: the 50% range where
  // build_params.py rule 18 stores one (entry.half), else the 80% range.
  // The card and the short sections say little; every detail behind them is in the fold-out fine print (renderFull, renderRebuild)
  var STAYS = 'The forecast is today’s price. The range comes from past price swings, sized to how jumpy the price has been lately.';
  var FADES = 'The forecast is today’s price. The ranges come from past price swings, sized to how jumpy the price has been lately and over the past year.';
  var KEPT = 'This page’s method stays, by the rule set before the tests.';
  // true only while DVOL is the one counted rival that scored lower and its interval includes zero (renderZoo checks it)
  var KEPT_DVOL = 'Its lead is too small to call, and its data terms don’t allow a public page to use it.';
  // true only while every counted rival that scored lower has an interval that includes zero (renderZoo checks it)
  var KEPT_ONE = 'Its lead is too small to call.', KEPT_TWO = 'Both leads are too small to call.';
  // the card and scorecard sentences that depend on the length, in one place (a method swap edits its row here).
  // range: what the range is built from when the middle is today's price (fine print) · kept: after the rivals that scored lower (fine print) · plain: the card's own line
  var LINES = {
    1: { range: STAYS, kept: KEPT_TWO }, 7: { kept: KEPT_ONE }, 30: { range: FADES, kept: KEPT_DVOL }, 90: { range: FADES, kept: KEPT_DVOL }, 3652: { kept: KEPT },
    7305: { plain: 'Bitcoin has no 20-year record to test this on yet, so this extends the 10-year forecast’s growth curve.' }
  };
  function line(h, k) { return (LINES[h] && LINES[h][k]) || ''; }
  /* the card's method line, in plain words, per method (NAMES below has the longer wording, for the fine print) */
  var BLOCKS = ' Time is counted in bitcoin blocks (about 144 a day), because bitcoin’s halvings are set by block count, not by the calendar.';
  var CURVE = 'bitcoin’s long-run growth curve, whose yearly growth slows as bitcoin gets older.' + BLOCKS;
  var LATELY = ' wider when the price has been jumpy lately and narrower when it has been calm.';
  var METHOD = {
    RW_VOL: function (z) { return 'the range comes from bitcoin’s past ' + moves(z) + '. It gets' + LATELY; },
    PULL_VOL: function () { return 'the forecast moves today’s price part of the way back toward bitcoin’s long-run trend line, at the pace it has moved back before. The range gets' + LATELY; },
    RW_TERM: function (z) { return 'the range comes from the last four years of ' + moves(z) + '. It gets wider when the price has been jumpy, lately and over the past year, and narrower when it has been calm.'; },
    // gap_left (build_params.py rule 19): below zero, past gaps have on average ended on the other side of the curve after this long
    B_ENS: function (z) {
      var past = S.P.front.replay[String(z.d)].gap_left < 0;
      return (z.d === 365 ? 'a blend of two top signals that beat all 52 public models we tested. One ' : 'chosen from 52 public models we tested — a blend of two top signals that matched or beat all 52. One ') + (past ? 'expects today’s gap from bitcoin’s long-run growth curve to close within ' + (z.d === 365 ? 'a year' : z.label) + ', as past gaps have on average.'
        : 'moves today’s price back toward bitcoin’s long-run growth curve, at the pace it has moved back before.') + ' The other replays the last four years, with milder swings.' + BLOCKS;
    },
    B_LINE: function () { return CURVE; }
  };
  function moves(z) { return (z.d === 1 ? 'one-day' : unit(z)) + ' moves'; }
  /* [the card's method line, the rest of it (folded away under “How this forecast works”)] */
  function methodParts(m, z) { var t = methodText(m, z), i = t.indexOf('. '); return i < 0 ? [t, ''] : [t.slice(0, i + 1), t.slice(i + 2)]; }
  function methodText(m, z) { return METHOD[m] ? METHOD[m](z) : NAMES[m].charAt(0).toLowerCase() + NAMES[m].slice(1); }
  var NAMES = {
    NAIVE: 'Price stays put: today’s price is the forecast.',
    CYCLE_REPEAT: 'Cycle Repeat: the last four years of price moves, replayed from today.',
    C_LINE: 'Long-run trend line: where bitcoin’s long-run growth curve over calendar time puts the price.',
    C_PULL: 'Trend pull: the long-run trend line, with today’s gap to it closing at the pace such gaps have closed before.',
    C_ENS: 'Trend pull and cycle echo, averaged: the gap to the long-run trend closes at its past pace, blended with a replay of the last four years, scaled down as the swings of recent cycles have grown milder.',
    C_K75: 'Cautious trend line: the long-run trend line growing at three-quarters of its usual pace.',
    B_LINE: 'Block-clock trend line: the long-run growth curve, with time counted in bitcoin blocks (about 144 a day) instead of calendar days.',
    B_PULL: 'Block-clock trend pull: the long-run growth curve with time counted in bitcoin blocks (about 144 a day) instead of calendar days, and today’s gap to it closing at the pace such gaps have closed before.',
    B_ENS: 'Block-clock pull and cycle echo, averaged: time is counted in bitcoin blocks (about 144 a day) instead of calendar days; today’s gap to that long-run curve closes at its past pace, blended with a replay of the last four years, scaled down as the swings of recent cycles have grown milder.',
    RW_VOL: 'Price stays put, with a range sized to how jumpy the price has been lately.',
    RW_TERM: 'Price stays put, with a range built from the last four years of price swings. It is sized to recent jumpiness, fading toward the one-year average.',
    RW_PLAIN: 'Price stays put, with a range taken from all past moves over the same length of time.',
    ENS_VOL: 'Trend pull and cycle echo, averaged, with a range sized to how jumpy the price has been lately.',
    PULL_VOL: 'Trend pull: the long-run trend line, with today’s gap to it closing at the pace such gaps have closed before; the range is sized to how jumpy the price has been lately.'
  };
  var ROWNAME = { NAIVE: 'Price stays put', CYCLE_REPEAT: 'Cycle Repeat (replay the last four years)', C_LINE: 'Long-run trend line',
    C_PULL: 'Trend pull', C_ENS: 'Trend pull and cycle echo', C_K75: 'Cautious trend line', B_LINE: 'Block-clock trend line',
    B_PULL: 'Block-clock trend pull', B_ENS: 'Block-clock pull and cycle echo', RW_VOL: 'Price stays put, range from recent jumpiness',
    RW_TERM: 'Price stays put, range from recent and one-year jumpiness', RW_PLAIN: 'Price stays put, range from all past moves', ENS_VOL: 'Trend pull and cycle echo, jumpiness range', PULL_VOL: 'Trend pull, jumpiness range' };
  var ECHO = { C_ENS: 1, B_ENS: 1, ENS_VOL: 1 };                 // methods with a replay of the last four years in them
  var TREND = { block: 'Long-run growth curve', calendar: 'Long-run trend line' };      // the line's name in the legend
  // rival models (build_params.py rule 13, from the model zoo's results): the three bins in plain words
  var BIN = { 'clearly worse': 'clearly worse', tied: 'too close to call', lower: 'lower' };
  var FIRST_PRICE = '2010-07-18';
  var MSG = {
    price: 'Enter the average price you paid, in US dollars.',
    priceBad: 'The price should be a number above zero, like 30000 or 30,000.',
    date: 'Pick the date to start counting from.',
    early: 'Pick a date on or after Jul 18, 2010, the first day with a bitcoin price.',
    late: function (d) { return 'Pick a date before ' + d + ', the date of today’s price.'; },
    noPrice: 'Today’s price has not loaded yet, so there is nothing to compare with.',
    useDate: 'Pick a date first, then press the button.',
    useHist: 'The price history has not loaded, so the page cannot look up that date’s price.',
    useNone: function (a, b) { return 'There is no daily price for that date. The price history runs from ' + a + ' to ' + b + '.'; }
  };
  var S = { P: null, rows: null, histSrc: '', histAt: null, histTry: 0, spot: null, spotSrc: '', spotAt: null, tip: null, tipSrc: '',
    h: 365, calc: null, why: '', lastDay: null, key: '', last: null, cuse: '', own: null, now: false, dating: false };
  var $ = function (id) { return document.getElementById(id); };

  function get(url, type, fresh) {
    var ac = new AbortController(), tm = setTimeout(function () { ac.abort(); }, 25000);
    return fetch(url, { signal: ac.signal, cache: fresh ? 'no-store' : 'default' }).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return type === 'text' ? r.text() : r.json();
    }).finally(function () { clearTimeout(tm); });
  }
  function utcToday() { return new Date().toISOString().slice(0, 10); }
  function fmtDate(ms) { return new Date(ms).toLocaleDateString('en-US', { timeZone: 'UTC', month: 'short', day: 'numeric', year: 'numeric' }); }
  function monthYear(d) { return new Date(F.parse(d)).toLocaleDateString('en-US', { timeZone: 'UTC', month: 'long', year: 'numeric' }); }
  function whole(v) { return '$' + Math.round(v).toLocaleString('en-US'); }
  function money(v, sig) {
    if (v >= 1e6) return '$' + Number((v / 1e6).toPrecision(3)).toLocaleString('en-US') + ' million';
    return '$' + Number(v.toPrecision(sig)).toLocaleString('en-US');
  }
  function short(v) {
    if (v >= 1e6) return '$' + Number((v / 1e6).toPrecision(3)) + 'M';
    if (v >= 1e3) return '$' + Number((v / 1e3).toPrecision(3)) + 'K';
    return '$' + Number(v.toPrecision(3));
  }
  function big(v) {        // 3 significant figures in millions, billions or trillions; whole dollars below a million
    var u = [[1e12, ' trillion'], [1e9, ' billion'], [1e6, ' million']].filter(function (x) { return v >= x[0]; })[0];
    return u ? '$' + Number((v / u[0]).toPrecision(3)).toLocaleString('en-US') + u[1] : whole(v);
  }
  function cap(t) { return t.charAt(0).toUpperCase() + t.slice(1); }
  function and(xs) { return xs.length < 2 ? xs.join('') : xs.slice(0, -1).join(', ') + ' and ' + xs[xs.length - 1]; }
  /* a paragraph of text and links: parts = strings or {a: text, href: url}; every link opens in a new tab */
  function rich(id, parts) {
    var x = $(id); x.textContent = '';
    parts.forEach(function (p) {
      if (typeof p === 'string') { x.appendChild(document.createTextNode(p)); return; }
      var a = document.createElement('a'); a.href = p.href; a.target = '_blank'; a.rel = 'noopener'; a.textContent = p.a; x.appendChild(a);
    });
    x.hidden = !parts.length;
  }
  function pct(v) { return Math.round(v * 100) + '%'; }
  function p1(x) { return Math.abs(x).toLocaleString('en-US', { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + '%'; }
  function pc1(v) { var x = Math.round(v * 1000) / 10; return x ? (x < 0 ? '−' : '') + p1(x) : '0%'; }                       // 12.3%, −4.5%, 0%
  function pcs(v) { var x = Math.round(v * 1000) / 10; return x ? (x > 0 ? '+' : '−') + p1(x) : '0%'; }      // +12.3%, −4.5%, 0%
  function vs(v) { var x = Math.round(Math.abs(v) * 1000) / 10; return x ? p1(x) + (v < 0 ? ' below' : ' above') : '0%'; }      // 4.2% below, 4.9% above
  function pc0(v, plus) { var x = Math.round(v * 100); return (x < 0 ? '−' : plus && x > 0 ? '+' : '') + Math.abs(x).toLocaleString('en-US') + '%'; }      // 12%, −4%, +5%
  function yearly(end, start, days) { return Math.pow(end / start, 365.25 / days) - 1; }   // compound growth per year
  /* growth from a starting price, for one forecast or the two ends of a range: yearly growth over YEAR days or more; over fewer the
     plain change (a yearly rate from a day or a month would mislead). Always with its sign. whole: rounded to a whole percent */
  function growth(list, start, days, whole) {
    var y = days >= YEAR;
    return list.map(function (v) { var g = y ? yearly(v, start, days) : v / start - 1; return whole ? pc0(g, true) : pcs(g); }).join(' to ');
  }
  function unit(z) { return z.label.replace(/s$/, '').replace(' ', '-'); }
  /* fewest decimals (lo..hi) at which values that differ never print the same */
  function places(vals, lo, hi) {
    for (var d = lo; d < hi; d++) {
      var ok = true;
      for (var i = 0; i < vals.length && ok; i++) for (var j = i + 1; j < vals.length && ok; j++)
        if (Math.abs(vals[i] - vals[j]) > 1e-12 && vals[i].toFixed(d) === vals[j].toFixed(d)) ok = false;
      if (ok) return d;
    }
    return hi;
  }

  /* ---------- data ---------- */
  function loadHistory() {
    var all = [];
    S.histTry = Date.now();
    function page(url, n) {
      return get(url, 'json').then(function (j) {
        all = all.concat(j.data || []);
        if (j.next_page_url && n < 5) return page(j.next_page_url, n + 1);
        return all;
      });
    }
    return page(CM, 0).then(function (rows) {
      rows = F.completeDays(rows);
      if (rows.length < 5000) throw new Error('too few rows');
      S.rows = rows; S.histSrc = 'Coin Metrics'; S.histAt = utcToday();
    });
  }
  /* the live price is dropped when its last success is over 10 minutes old or from an earlier UTC day; the forecast then follows
     the no-live-price rule (last complete close, or none). Returns true when it dropped one. */
  var SPOT_MAX = 10 * 60000;
  function dropOldSpot() {
    if (!S.spot || (Date.now() - S.spotAt.getTime() <= SPOT_MAX && S.spotAt.toISOString().slice(0, 10) === utcToday())) return false;
    S.spot = null; S.spotSrc = ''; S.spotAt = null; return true;
  }
  function refreshLive() {
    var spot = get(COINBASE, 'json', true).then(function (j) { return { v: Number(j.data.amount), src: 'Coinbase' }; })
      .catch(function () { return get(KRAKEN, 'json', true).then(function (j) { var k = Object.keys(j.result)[0]; return { v: Number(j.result[k].c[0]), src: 'Kraken' }; }); })
      .then(function (r) { if (r.v > 0) { S.spot = r.v; S.spotSrc = r.src; S.spotAt = new Date(); } }).catch(function () {});
    var tip = get(TIP, 'text', true).then(function (t) { var n = parseInt(t, 10); if (n > 0) { S.tip = n; S.tipSrc = 'mempool.space'; } })
      .catch(function () { S.tip = null; S.tipSrc = ''; });
    return Promise.all([spot, tip]).then(dropOldSpot);
  }

  /* ---------- maths ---------- */
  /* No forecast unless it can start from today: history must end at most 3 days ago (the today rule), and without the live
     price the last daily close must be yesterday's. S.why says which condition failed. */
  function recompute() {
    dropOldSpot();                      // also between refreshes: a click or a resize never draws from an old price
    var today = utcToday(), key = [S.rows ? S.rows.length : 0, S.histAt, S.spot, S.tip, today].join('|');
    if (key === S.key) return;
    S.key = key; S.calc = null; S.why = ''; S.lastDay = null;
    if (!S.rows) { S.why = 'none'; return; }
    var last = F.parse(S.rows[S.rows.length - 1].time), g = Math.round((F.parse(today) - last) / DAY);
    S.lastDay = last;
    if (g > F.MAX_GAP) { S.why = 'stale'; return; }
    var w = F.withProvisional(S.rows, S.spot, today, S.tip);
    if (!w.provisional && g > 1) { S.why = 'nolive'; return; }
    var D = F.build(w.rows), t = D.m - 1, tc = w.provisional ? t - w.gap : t;
    S.calc = { w: w, D: D, t: t, tc: tc, c: F.context(D, t, tc), today: today };
  }
  function specFor(h) {
    var k = String(h), P = S.P, n = P.nearterm && P.nearterm.horizons && P.nearterm.horizons[k], l = P.long && P.long.horizons && P.long.horizons[k];
    if (n) return { entry: n, lam: P.nearterm.ewma_lambda, spec: { model: n.model, band: n.q ? { type: n.q_kind === 'term' ? 'term' : n.q_kind === 'return' ? 'return' : 'z', q: n.q, slow: P.nearterm.term.slow, half: n.half && n.half.q } : null } };
    if (l) return { entry: l, lam: null, spec: { model: l.model, band: l.band_log10 ? { type: 'error', log10: l.band_log10, half: l.half && l.half.log10 } : null } };
    var y = P.y20;                      // the untested 20-year row (build_params.py rule 11)
    if (y && y.h === h) return { entry: y, lam: null, spec: { model: y.model, band: { type: 'error', log10: y.band_log10 } } };
    return null;
  }
  /* the forecast at one length from today's starting point, worked out once per price (S.calc is rebuilt when the price or the day changes) */
  function ahead(h) {
    var A = S.calc.ahead || (S.calc.ahead = {}), sp = specFor(h);
    return A[h] || (A[h] = F.forecast(S.calc.c, sp.spec, h, sp.lam));
  }
  /* the dollars the card leads with: the 50% range at 1 week to 3 months; the whole range where the middle is today's price and there
     is no 50% range (1 day); else the forecast */
  function leads(h) {
    var f = ahead(h), m = specFor(h).spec.model, usd = function (v) { return Math.pow(10, v); };
    if (f.point === null) return null;
    if (h <= 90 && f.lo50 !== null) return [usd(f.lo50), usd(f.hi50)];
    if ((F.RANGE_POINT[m] || m) === 'NAIVE' && f.lo !== null) return [usd(f.lo), usd(f.hi)];
    return [usd(f.point)];
  }
  /* the dollars behind the small figures under a length button, low end first: the range the card leads with; where it leads with one price,
     the range on its growth line; the price alone where no range was tested */
  function lowHigh(h) {
    var f = ahead(h), v = leads(h);
    return !v || v.length > 1 || f.lo === null ? v : [Math.pow(10, f.lo), Math.pow(10, f.hi)];
  }
  function pathFor(c, model, h) {
    var pid = F.RANGE_POINT[model] || model, opt = F.RANGE_POINT[model] ? { pairRule: false } : undefined, out = [], n = h <= 90 ? h : 80, s, prev = 0;
    for (var j = 1; j <= n; j++) {
      s = Math.round(h * j / n); if (s === prev) continue; prev = s;
      var v = F.point(c, pid, s, opt); if (v !== null) out.push([s, v]);
    }
    return out;
  }

  /* ---------- render ---------- */
  function renderButtons() {
    var box = $('hz'), show = S.P.show || HZ.map(function (z) { return String(z.d); });
    box.textContent = '';
    HZ.filter(function (z) { return show.indexOf(String(z.d)) >= 0; }).forEach(function (z) {
      var b = document.createElement('button'); b.type = 'button'; b.dataset.h = z.d;
      [['l', z.label], ['g', '\u00a0'], ['u', '\u00a0']].forEach(function (x) { var t = document.createElement('span'); t.className = x[0]; t.textContent = x[1]; b.appendChild(t); });
      b.setAttribute('aria-pressed', String(z.d === S.h));
      b.addEventListener('click', function () { S.h = z.d; history.replaceState(null, '', '#' + z.d); safeRender(); });
      box.appendChild(b);
    });
  }
  function renderSpot() {
    if (S.spot) {
      $('spot').textContent = whole(S.spot);
      $('spotmeta').textContent = 'live from ' + S.spotSrc + ', ' + S.spotAt.toISOString().slice(11, 16) + ' UTC';
    } else if (S.calc) {
      var D = S.calc.D; $('spot').textContent = whole(D.P[S.calc.tc]);
      $('spotmeta').textContent = 'last daily close (' + fmtDate(F.dayAt(D, S.calc.tc)) + ', UTC); the live price did not load';
    } else { $('spot').textContent = '—'; $('spotmeta').textContent = 'the live price did not load'; }
  }
  function show(id, text) { $(id).textContent = text || ''; $(id).hidden = !text; }
  function legend(lead, kind, lab, half, stays) {
    var box = $('legend'); box.textContent = '';
    function item(cls, text, id) {
      var s = document.createElement('span'), i = document.createElement('i'), t = document.createElement('span');
      i.className = cls; t.textContent = text; if (id) t.id = id; s.appendChild(i); s.appendChild(t); box.appendChild(s);
    }
    item('p', 'Price');
    if (lead) { item('t', TREND[kind || 'block']); item('d', 'Forecast'); item('w', lab, 'lgr'); }
    else { item('f', stays ? 'Today’s price' : 'Forecast'); if (half) item('h', '50% range', 'lgh'); item('r', lab, 'lgr'); }
  }
  /* the wide range's name inside a sentence: named where the card shows two ranges, plain “range” where it shows one */
  /* the card's range: its name, its dollars, and its growth (filled in by renderGrowth, which knows the starting price) */
  function rangeBlock(lab, usd) { $('rg').hidden = !usd; $('rglab').textContent = usd ? lab : ''; $('rgusd').textContent = usd || ''; $('rgpct').textContent = ''; }
  function wide(e) { var lab = e.range_label || 'Likely range'; return !e.half ? 'range' : lab === '80% range' ? lab : lab.toLowerCase(); }
  function render() {
    [].forEach.call($('hz').children, function (b) { b.setAttribute('aria-pressed', String(+b.dataset.h === S.h)); });
    recompute(); renderSpot(); $('err').hidden = true; S.last = null; ['range', 'range2', 'held', 'mid', 'limit', 'why', 'echo'].forEach(function (id) { show(id, ''); }); rangeBlock();
    var z = HZ.filter(function (q) { return q.d === S.h; })[0], sp = specFor(S.h), C = S.calc;
    if (!sp) { $('fc').textContent = '—'; return; }
    if (!NAMES[sp.spec.model]) { showErr('Unknown method in the page settings: ' + sp.spec.model); return; }
    var e = sp.entry, pid = F.RANGE_POINT[sp.spec.model] || sp.spec.model, lead = S.h >= LEAD, lab = e.range_label || 'Likely range';
    renderTests(sp, z); renderTable(sp, z, pid); renderFull(e, z, pid, null);
    var how = methodParts(sp.spec.model, z);
    $('method').textContent = 'Method: ' + how[0]; show('methodmore', how[1]); crossLink(z);
    legend(lead, e.trend, lab, e.half, pid === 'NAIVE');
    if (!C) { noForecast(); return; }
    var D = C.D, origin = F.dayAt(D, C.t), target = origin + S.h * DAY, f = ahead(S.h), top = leads(S.h), sig = S.h <= 90 ? 4 : 3;
    var led = !top || top.length < 2 ? '' : f.lo50 === null ? lab.toLowerCase() : '50% range';      // the range the card leads with, if it leads with one
    $('when').textContent = 'In ' + z.label + ' · ' + fmtDate(target) + ' (UTC)' + (led ? ' · ' + led : '');
    $('fc').className = top && top.length > 1 ? 'price rng' : 'price';
    if (f.point === null) {
      $('fc').textContent = '—'; show('range', 'This method cannot reach that far from today.');
    } else {
      var p = Math.pow(10, f.point), rng = f.lo === null ? '' : money(Math.pow(10, f.lo), sig) + ' to ' + money(Math.pow(10, f.hi), sig);
      var r50 = f.lo50 === null ? '' : money(Math.pow(10, f.lo50), sig) + ' to ' + money(Math.pow(10, f.hi50), sig);
      var base = Math.pow(10, D.y[C.t]), lo = f.lo === null ? null : Math.pow(10, f.lo), hi = f.hi === null ? null : Math.pow(10, f.hi);
      $('fc').textContent = top.map(function (v) { return money(v, sig); }).join(' to ');
      // the card leads with a range (its record under it) or with one price; the wide range follows in its own block, unless it is the one the card leads with
      if (led) show('range', 'This ' + led + ' held in ' + pct(r50 ? e.half.held : e.coverage) + ' of past ' + unit(z) + ' tests.');
      if (!led || r50) rangeBlock(lab, rng);
      if (!rng) show('held', 'No tested range for this length of time.');
      else if (lead) show('held', e.text ? '' : 'Based on how far off our test forecasts were.' + leanText(e, z));
      else if (led) show('held', r50 ? 'It held in ' + pct(e.coverage) + ' of those tests.' : '');
      else show('held', e.coverage_kind === 'measured' ? 'This range held in ' + pct(e.coverage) + ' of past ' + unit(z) + ' tests.' : '');
      if (!led && !lead && r50) show('range2', '50% range: ' + r50 + '. It held in ' + pct(e.half.held) + ' of those tests.');
      if (S.h <= 90 && pid === 'NAIVE') show('why', whyText(S.h));
      else if (S.h <= 90) show('mid', 'Middle forecast: ' + money(p, sig) + ', ' + (vs(p / base - 1) === '0%' ? 'level with' : vs(p / base - 1)) + ' today’s price.');
      renderFull(e, z, pid, { p: p, lo: lo, hi: hi, base: base });
      S.last = { p: p, lo: lo, hi: hi, lead: top, half: !!r50, target: target, label: z.label, wide: lab.toLowerCase(), stays: pid === 'NAIVE', mid: pid === 'NAIVE' && !lead ? whole(p) : money(p, sig) };
    }
    show('recent', recentLine(e, wide(e)));
    show('limit', line(S.h, 'plain'));       // 20 years: what limits this forecast stays on the card
    show('plain', goldText(e, f));
    show('others', S.h === (S.P.y20 && S.P.y20.h) ? othersLine() : '');
    var notes = [];
    if (!C.w.provisional && !S.spot) notes.push('The live price did not load, so this forecast starts from the last daily close.');
    if (ECHO[sp.spec.model]) show('echo', 'Part of this method replays the last four years, so the forecast updates each day as those four years roll forward.');
    if (e.ran_high && !leanText(e, z)) notes.push('In past ' + unit(z) + ' tests, the price ended below this forecast ' + pct(e.high) + ' of the time.');      // at 5 and 10 years the range line says it
    show('note', notes.join(' '));
    show('chartnote', 'Log scale: equal steps up are equal percentage moves.' + (f.lo === null ? '' : lead ? ' The orange bar is the range on ' + fmtDate(target) + '.' : ' The orange bar is the tested range on ' + fmtDate(target) + '; the shading before it is a guide.'));
    $('hist').textContent = 'Prices are daily closes from ' + S.histSrc + ' through ' + fmtDate(F.dayAt(D, C.tc)) + (C.w.provisional ? ', plus today’s live price' : '') + '. ' + CHECKS;
    drawChart(C, sp, f, z, target, lead);
  }
  /* the link to the other page opens it at the length chosen here, where it has that length */
  function crossLink(z) {
    var n = { 365: 1, 1826: 5, 3652: 10, 7305: 20 }[z.d];
    $('cross').href = './calc/' + (n ? '?years=' + n : '');
    $('crosst').textContent = 'Compare Bitcoin with other assets' + (n ? ' over ' + z.label : '');
  }
  var CHECKS = 'The page checks the live price every minute and updates the forecast. All dates are UTC.';
  /* 1 day, 1 month, 3 months: why the card gives a range around today's price (shares from build_params.py rule 19) */
  function whyText(h) {
    var U = S.P.front.updown, x = U.lengths[String(h)], up = Math.round(x.up * 100);
    return 'Since ' + U.from.slice(0, 4) + ', bitcoin has been higher ' + (h === 1 ? 'a day' : h === 30 ? 'a month' : labelOf(h)) + ' later ' + up + '% of the time and lower ' + (100 - up) +
      '%. In our tests, guessing the direction didn’t reliably improve the forecast, so this one is a range around today’s price.';
  }
  /* 20 years, on the card: the lowest and highest of the other models' values, and the growth curves among them (the full list is in the fine print) */
  function othersLine() {
    var Y = S.P.zoo && S.P.zoo.y2046;
    if (!Y) return '';
    var all = [].concat.apply([], Y.groups.map(function (g) { return g.usd; })), g = Y.groups.filter(function (x) { return x.key === 'trend'; })[0], v = g.usd;
    return 'Other published models for ' + fmtDate(F.parse(Y.date)) + ' run from ' + big(Math.min.apply(null, all)) + ' to ' + big(Math.max.apply(null, all)) + '. The ' + v.length + ' ' + g.many + ' among them: ' + big(v[0]) + ' to ' + big(v[v.length - 1]) + '.';
  }
  /* 20 years: what other public models give for the same date, from the same close (report only; build_params.py rule 13) */
  function othersText() {
    var Y = S.P.zoo && S.P.zoo.y2046;
    if (!Y) return '';
    var gs = Y.groups.map(function (g) {
      var v = g.usd, n = v.length, amt = n === 1 ? big(v[0]) : n === 2 ? big(v[0]) + ' and ' + big(v[1]) : big(v[0]) + ' to ' + big(v[n - 1]);
      return (n === 1 ? g.one : n + ' ' + g.many) + ', ' + amt;
    });
    return 'Other public models, extended from the ' + fmtDate(F.parse(S.P.data_end)) + ' close to ' + fmtDate(F.parse(Y.date)) + ': ' + gs.join('; ') +
      '. This page’s trend line from the same close: ' + money(Y.ours, 3) + '.';
  }
  /* the growth figures: beside the card's price and, rounded and from low to high, under every length (lowHigh). They count from today's price,
     or from the price and date in the calculator once both are valid (S.own), unless the reader switched back to today's price (S.now, the link
     on the card). Called by renderCalc, so also on every change there. The signs are always shown: +77% to +297% */
  function renderGrowth() {
    var own = S.now ? null : S.own, b = S.calc && (own || calcBase()), L = b && S.last, origin = b && F.dayAt(S.calc.D, S.calc.t), n, unit_ = document.createElement('small');
    var name = own ? 'your average price of ' + paidText(own.v) + ' on ' + fmtDate(own.day) : 'today’s price', days = function (ms) { return Math.round((ms - b.day) / DAY); };
    [].forEach.call($('hz').children, function (x) {
      var h = +x.dataset.h, v = b && lowHigh(h), k = v && days(origin + h * DAY);
      x.children[1].textContent = v ? growth(v, b.v, k, true) : '\u00a0';
      x.children[2].textContent = v ? (k >= YEAR ? 'a year' : 'in total') : '\u00a0';
    });
    show('hzcap', b ? 'Growth from ' + (own ? 'your price' : 'today’s price') + ', by the model we trust most.' : '');
    show('gv', L ? growth(L.lead, b.v, n = days(L.target)) : '');
    var per = n >= YEAR ? ' a year' : ' in total';
    if (L) { unit_.textContent = per; $('gv').appendChild(unit_); }
    $('rgpct').textContent = L && L.lo !== null ? growth([L.lo, L.hi], b.v, n) + per : '';
    // counting from the reader's own price: said on the card, with the way back; otherwise the button under it offers to
    $('own').hidden = !(L && own); $('owntext').textContent = own ? 'Growth counted from ' + name + '.' : '';
    $('gl').hidden = !L || !!own; $('growth').textContent = L ? 'Growth is counted from ' + name + '.' : '';
    $('calcsub').textContent = S.own ? 'From ' + paidText(S.own.v) + ' on ' + fmtDate(S.own.day) : 'Work it out from the price you paid';
  }
  function paidText(v) { return v >= 1000 || v % 1 === 0 ? whole(v) : '$' + v.toLocaleString('en-US', v < 0.01 ? { maximumSignificantDigits: 2 } : { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
  function changeText(p, lo, hi, base, name) {
    var c = function (v) { return pcs(v / base - 1); };
    return 'Change from today’s price: ' + c(p) + (lo !== null ? ' (' + name + ': ' + c(lo) + ' to ' + c(hi) + ')' : '');
  }
  /* a rival named on the page: ID, plain name, and, for a rival whose data starts later, the dates it was compared on */
  function rival(x) { return x.id + ', ' + x.name + (x.own_dates ? ', on its dates from ' + x.start.slice(0, 4) + ' on' : ''); }
  function rivals(lo) { return lo.length < 2 ? lo.map(rival).join('') : lo.slice(0, -1).map(rival).join('; ') + '; and ' + rival(lo[lo.length - 1]); }
  function labelOf(h) { return HZ.filter(function (z) { return String(z.d) === String(h); })[0].label; }
  /* the three numbers in the box above the past tests (build_params.py rule 20; the fine print says exactly what each one counts) */
  function renderProof() {
    var Q = S.P.front.proof, box = $('proof'); box.textContent = '';
    [[Q.prices, 'daily bitcoin prices since ' + monthYear(Q.from)], [Q.models, 'other models and indicators tested'], [Q.forecasts, 'test forecasts checked against the real price']].forEach(function (x) {
      var li = document.createElement('li'), b = document.createElement('b'), t = document.createElement('span');
      b.textContent = x[0].toLocaleString('en-US'); t.textContent = x[1]; li.appendChild(b); li.appendChild(t); box.appendChild(li);
    });
    box.hidden = false;
  }
  function renderCase() {
    var c = S.P.case, ch = S.P.challenges, Z = S.P.zoo, hd = Z && c && Z.lengths[String(c.h)], FC = S.P.front.counts;
    if (hd && hd.counted) {
      var lab = labelOf(c.h), x1 = FC[String(c.h)], nl = x1.lower.length;          // the counts hold outside models and indicators only (build_params.py rule 19)
      var first = nl ? 'At ' + lab + ', ' + nl + ' of the ' + x1.of + ' bitcoin price models and indicators we scored beat this page’s forecast.'
        : 'At ' + lab + ', none of the ' + x1.of + ' bitcoin price models and indicators we scored beat this page’s forecast.';
      var second = hd.worse === hd.counted ? 'The ' + hd.counted + ' we rebuilt and matched to a figure their own source published all did clearly worse.'
        : 'Of the ' + hd.counted + ' we rebuilt and matched to a figure their own source published, ' + hd.worse + ' did clearly worse.';
      // the lengths whose method was updated: every one scored there against the new method
      var ups = HZ.filter(function (q) { return S.P.update && S.P.update.lengths[String(q.d)]; }).map(function (q) { var x = FC[String(q.d)]; return [q.label, x.clear, x.of, x.better]; });
      var same = ups.every(function (x) { return x[1] === ups[0][1] && x[2] === ups[0][2] && x[3] === ups[0][3]; });
      if (ups.length) second += ' At ' + (same ? and(ups.map(function (x) { return x[0]; })) + ', ' + ups[0][1] + ' of the ' + ups[0][2] + ' we scored did clearly worse.'
        : ups.map(function (x, i) { return x[0] + ', ' + x[1] + ' of the ' + x[2] + (i ? '' : ' we scored') + ' did clearly worse'; }).join('; at ') + '.');
      var u1 = lab.replace(' ', '-');
      show('casetext', 'Our ' + u1 + ' forecast, backtested, has been more accurate than ' + x1.better + ' other bitcoin price models and indicators we studied. Our ' +
        and(ups.map(function (x) { return x[0].replace(' month', '-month').replace('months', 'month'); })) + ' forecasts are more accurate than ' + ups[0][3] + ' of the models we studied.');
      // joins the count in the box's first line to the ones in the sentence above
      rich('caselist', [x1.of + ' of the ' + S.P.front.proof.models + ' could be tested at ' + lab + ', and ' + ups[0][2] + ' at ' + and(ups.map(function (x) { return x[0]; })) + '. See ', { a: 'the full list and results', href: Z.results_url }, '.']);
      show('fcase', first + ' ' + second + ' The ' + u1 + ' forecast’s typical miss: ×' + c.this.miss.toFixed(2) + '.');
      rich('flist', [Z.listed + ' models listed: ', { a: 'the full list and results', href: Z.results_url }, ' · ', { a: 'why ' + Z.untestable + ' couldn’t be tested', href: Z.untestable_url }]);
    }
    if (ch && typeof ch.successful === 'number') show('casecount', 'Successful challenges so far: ' + ch.successful + ' (as of ' + fmtDate(F.parse(ch.as_of)) + ')');
  }

  /* ---------- realized-price table (build_params.py rule 12; report only, frozen to the data the choices used) ---------- */
  var NUMW = ['No', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten'];
  function renderRealized() {
    var R = S.P.realized;
    if (!R || !R.bears || !R.bears.length) { $('rp').hidden = true; return; }
    var T = R.today, end = fmtDate(F.parse(R.data_end)), n = T.days, ks = R.rule.after, tb = $('rptbl');
    var d = function (x) { return x ? fmtDate(F.parse(x)) : '—'; }, two = function (v) { return typeof v === 'number' ? v.toFixed(2) : '—'; };
    var since = function (a, b) { return Math.round((F.parse(b) - F.parse(a)) / DAY); };
    var now = n ? 'Through ' + end + ', the price had been below it for ' + n + (n === 1 ? ' day' : ' days') + ', since ' + d(T.start) +
      (T.last !== R.data_end ? ' (the last day below was ' + d(T.last) + ')' : '') + '.' : 'On ' + end + ', the price was above it.';
    show('rpintro', 'The realized price is the average of what each bitcoin was worth when it was last sent. ' + now);
    renderBears(R, n, end);
    var heads = ['Bear', 'First day below', 'Last day below', 'Days below', 'Lowest price ÷ realized price', 'Days to that low']
      .concat(ks.map(function (k) { return k + ' days later'; }));
    tb.textContent = '';
    var hr = tb.createTHead().insertRow(), body = tb.createTBody();
    heads.forEach(function (h, i) { var x = document.createElement('th'); x.textContent = h; if (i >= 3) x.className = 'n'; hr.appendChild(x); });
    function row(cells, me) {
      var tr = body.insertRow(); if (me) tr.className = 'me';
      cells.forEach(function (v, i) { var td = tr.insertCell(); td.textContent = v; td.dataset.l = heads[i]; if (i >= 3) td.className = 'n'; });
    }
    R.bears.forEach(function (b) {
      row([b.name, d(b.first), d(b.last), String(b.days), two(b.low) + ' (' + d(b.low_date) + ')', String(b.to_low)]
        .concat(ks.map(function (k) { var v = b.after[String(k)]; return typeof v === 'number' ? '×' + v.toFixed(2) : '—'; })));
    });
    if (n) row(['Now', d(T.start), T.last === R.data_end ? 'still below' : d(T.last), n + ' so far', two(T.low) + ' (' + d(T.low_date) + ')',
      String(since(T.start, T.low_date))].concat(ks.map(function () { return '—'; })), true);
    show('rpcols', n ? 'The ' + (NUMW[ks.length] || String(ks.length)).toLowerCase() + ' “days later” figures: each bear’s price ' + ks.slice(0, -1).join(', ') + ' and ' + ks[ks.length - 1] +
      ' days after its ' + n + (n === 1 ? 'st' : n === 2 ? 'nd' : n === 3 ? 'rd' : 'th') + ' day below (today’s count), as a multiple of the price that day; ×0.74 means 26% lower.' : '');
    var notes = R.bears.filter(function (b) { return b.gap >= R.rule.note_gap; }).map(function (b) {
      return b.name + ' includes ' + b.gap_then + ' days from ' + d(b.gap_from) + ', ' + b.gap + ' days after the previous day below; without them it had ' + (b.days - b.gap_then) + '.';
    });
    notes.push(R.short.length ? 'Shorter stretches below (under ' + R.rule.bear + ' days): ' + R.short.map(function (x) { return d(x.first) + ' (' + x.days + (x.days === 1 ? ' day' : ' days') + ')'; }).join('; ') + '.'
      : 'No shorter stretch below it (under ' + R.rule.bear + ' days) happened outside these.');
    show('rpnote', 'Counted on daily closes from Coin Metrics through ' + end + ': a day counts when the close is under the realized price; days below that are less than ' +
      R.rule.gap + ' days apart form one stretch, and a bear is a stretch with at least ' + R.rule.bear + ' of them. ' + notes.join(' '));
    renderHelp();
  }
  /* the short table on the page; the full one, with every date, is in the fine print. One year later = 365 days after the day matching today's count */
  function renderBears(R, n, end) {
    var off = function (v) { return pct(1 - v) + ' below'; }, y = R.bears.map(function (b) { return b.after['365']; }), W = S.P.front.rp_ways, words = function (k) { return NUMW[k] || String(k); };
    grid('btbl', ['Bear market', 'Days below', 'Lowest point', 'One year later'], R.bears.map(function (b) {
      var v = b.after['365']; return [b.name, String(b.days), off(b.low), typeof v === 'number' ? (v < 1 ? '−' : '+') + pct(Math.abs(v - 1)) : '—'];
    }).concat(n ? [['Now', n + ' so far', off(R.today.low), '—']] : []));
    if (n) $('btbl').tBodies[0].lastChild.className = 'me';
    [].forEach.call($('btbl').rows, function (r) { [].forEach.call(r.cells, function (c, i) { if (i) c.className = 'n'; }); });
    show('bnote', 'Lowest point is measured against the realized price.' + (n ? ' One year later counts from day ' + n + ' of each bear market, where this one stood on ' + end + '.' : '') +
      (y.every(function (v) { return v > 1; }) ? ' Bitcoin was higher a year later in all ' + words(y.length).toLowerCase() + '.' : ''));
    show('bhelp', 'We tested the realized price and MVRV (price ÷ realized price) in ' + W.n + ' ways. ' + 'None earned a place in this page’s forecasts.');
  }
  /* "Does it help forecast?": the MVRV and realized-price entries of the model zoo (shown only, never counted) and R2 (report only) */
  function binsText(b) {        // {"1": "tied", "7": "clearly worse", ...} -> "too close to call at 1 day and 6 months, clearly worse at ..."
    var hs = Object.keys(b).sort(function (x, y) { return x - y; }), by = {}, order = [];
    hs.forEach(function (h) { var k = b[h]; if (!by[k]) { by[k] = []; order.push(k); } by[k].push(labelOf(h)); });
    var name = function (k) { return k === 'lower' ? 'lower than this page' : BIN[k]; };
    if (order.length === 1) return name(order[0]) + ' at every length';
    var big1 = order.filter(function (k) { return by[k].length === hs.length - 1; })[0];
    if (big1) { var o = order.filter(function (k) { return k !== big1; })[0]; return name(big1) + ' at every length except ' + by[o][0] + ' (' + name(o) + ')'; }
    return order.map(function (k) { return name(k) + ' at ' + and(by[k]); }).join('; ');
  }
  /* the 1-year line from the random-price test (build_params.py rule 16), in the fine print */
  function chanceText() {
    var C = S.P.chance;
    return 'Checked against chance: we made ' + C.paths.toLocaleString('en-US') + ' random price histories with bitcoin’s growth and swings, but no pull back to trend and no four-year cycle. Of those, ' + C.card.count + ' gave a ' + labelOf(C.card.h).replace(' ', '-') + ' lead this large over steady growth from today’s price.';
  }
  function renderHelp() {
    var Z = S.P.zoo;
    if (!Z || !Z.mvrv || !Z.mvrv.length) { $('rphh').hidden = true; show('rphelp', ''); show('rpr2', ''); return; }
    var hs = Object.keys(Z.mvrv[0].bins).sort(function (x, y) { return x - y; }), r = Z.r2, y1 = r.y1, k = Z.head;
    var worse = Z.mvrv.every(function (g) { return Object.keys(g.bins).every(function (h) { return g.bins[h] !== 'lower'; }); });
    $('rphh').hidden = false;
    show('rphelp', (worse ? 'MVRV: no. ' : '') + 'MVRV is the price ÷ the realized price. On this page’s weekly tests, ' + labelOf(hs[0]) + ' to ' + labelOf(hs[hs.length - 1]) + ': ' +
      Z.mvrv.map(function (g) { return g.label + ': ' + binsText(g.bins) + '.'; }).join(' '));
    var lo = Object.keys(r.bins).filter(function (h) { return r.bins[h] === 'lower'; }).sort(function (x, y) { return x - y; }), at = function (l) { return and(l.map(labelOf)); };
    var small = lo.filter(function (h) { return r.ci90[h][1] >= 0; }), clear = lo.filter(function (h) { return r.ci90[h][1] < 0; }), rest = [];
    ['clearly worse', 'tied'].forEach(function (b) { var l = Object.keys(r.bins).filter(function (h) { return r.bins[h] === b; }).sort(function (x, y) { return x - y; }); if (l.length) rest.push(BIN[b] + ' at ' + at(l)); });
    var said = [];
    if (small.length) said.push('it scored lower than this page’s method at ' + at(small) + ' (lower is better), by too little to call');
    if (clear.length) said.push('it scored clearly lower than this page’s method at ' + at(clear) + ' (lower is better)');
    if (rest.length) said.push((lo.length ? 'It' : 'it') + ' was ' + and(rest));
    show('rpr2', 'One rule of this project’s own works from days below the realized price: from today’s price, it applies the middle change seen that many days after past days below, with a range from the same changes. ' +
      'On its ' + r.n[0] + ' to ' + r.n[1] + ' weekly test dates below the realized price, ' + said.join('. ') + '. ' + (r.active ? 'Today the price is below the realized price (MVRV ' + r.mvrv.toFixed(3) + '), so the rule applies: its ' + labelOf(k).replace(' ', '-') +
      ' forecast from the ' + fmtDate(F.parse(r.origin)) + ' close is ' + whole(y1.point) + ' (range ' + whole(y1.low) + ' to ' + whole(y1.high) + '), shown for comparison and not this page’s method.'
      : 'Today the price is above the realized price (MVRV ' + r.mvrv.toFixed(3) + '), so the rule does not apply.'));
    var R1 = S.P.front.rp_ways.r1, k1 = Object.keys(R1).sort(function (x, y) { return x - y; }), pick = function (f) { return k1.filter(f); }, ns = k1.map(function (h) { return R1[h].n; }), eb = k1.map(function (h) { return R1[h].eff_blocks; });
    var cl = pick(function (h) { return R1[h].bin === 'lower' && R1[h].ci90[1] < 0; }), sm = pick(function (h) { return R1[h].bin === 'lower' && R1[h].ci90[1] >= 0; }), ti = pick(function (h) { return R1[h].bin === 'tied'; }), wo = pick(function (h) { return R1[h].bin === 'clearly worse'; }), o1 = [];
    if (cl.length) o1.push('clearly lower than this page’s method at ' + cl.map(function (h) { return labelOf(h) + ' (D ' + d4(R1[h].diff) + ', 90% interval ' + ci4(R1[h].ci90) + ', ' + R1[h].n + ' tests)'; }).join(', '));
    if (sm.length) o1.push('lower by too little to call at ' + at(sm)); if (ti.length) o1.push('too close to call at ' + at(ti)); if (wo.length) o1.push('clearly worse at ' + at(wo));
    show('fr1', 'A second rule of this project’s own, R1, keeps today’s price as the middle and takes its range from past days on the same side of the realized price. On its ' + Math.min.apply(null, ns) + ' to ' + Math.max.apply(null, ns) +
      ' weekly test dates below the realized price it scored ' + o1.join('; ') + ' (lower is better). Those dates make ' + num(Math.min.apply(null, eb)) + ' to ' + num(Math.max.apply(null, eb)) +
      ' separate blocks, too few to decide, and both rules were written after their outcomes were known, so neither ever counts. The ' + S.P.front.rp_ways.n + ' ways on the page: ' + S.P.front.rp_ways.ids.join(', ') + '.');
  }

  /* ---------- "Rebuild or improve this": the method lines come from params.json, so they cannot drift from what the page runs.
     Every rule here was read from forecaster.js / core.py / test_planc_trend.py / test_horizons.py / y20.py / build_params.py. ---------- */
  function full(v) { return (v < 0 ? '-' : '+') + String(Math.abs(v)); }            // full precision, ASCII sign (copyable)
  function num(v) { return String(v); }
  var DEFS = [
    ['Calendar line (C)', 'T_t(i) = a + n·log10 D(i), with a and n from least squares of y_i on log10 D(i) over i = 0 … t; ahead: T_t(t + h) = a + n·log10(D(t) + h). Residuals e_i = y_i − T_t(i), i = 0 … t.'],
    ['Block-clock line (B)', 'L_t(H) = a + b·log10 H, with a and b from least squares of y_i on log10 H_i over i = 0 … t; the height h days ahead = H_t + 144·h; ahead: L_t(H_t + 144·h). Residuals e_i = y_i − L_t(H_i), i = 0 … t.'],
    ['Pull ratio', 'ρ_h = (Σ e_i·e_(i+h)) ÷ (Σ e_i²), both sums over the same i = 0 … t − h (i = 0 is 2010-07-18), so t − h + 1 pairs; ρ_h = 0 if the lower sum is 0. A C method uses the calendar residuals, a B method the block-clock ones. Pull = line ahead + e_t·ρ_h. The C-PULL and B-PULL methods are undefined when t − h + 1 < 365 pairs; the near-term ENS-VOL and PULL-VOL use the pull without that rule.'],
    ['Replay start s', 's = 1 + the last day i ≤ t with H_i ≤ H_t − 210,000, i.e. the first day with H_s > H_t − 210,000 (strictly greater). On the 2026-12-19 data, s = 2023-01-07. Replay length R = t − s. Before 2014-01-06 a full 210,000-block replay does not exist, so no day i qualifies and the code starts the replay at the first price (s = 1, i.e. 2010-07-19, the first day with a daily change). That affects only the “Since 2013” column of the score tables.'],
    ['Echo and k', 'echo = line ahead + e_t + k·(e_(s+h) − e_s), defined only for h ≤ R. Halving cycles are fixed calendar spans, each halving day starting the next one: [2010-07-18, 2012-11-28), [2012-11-28, 2016-07-09), [2016-07-09, 2020-05-11), [2020-05-11, 2024-04-20); a cycle is finished when its end day is at or before t. k = (largest minus smallest e_i over the days of the last finished cycle) ÷ (the same over the cycle before), then kept within 0.25 to 1; k = 1 with fewer than two finished cycles. e and k come from the same line as the method (calendar for C, block clock for B), fitted at t.'],
    ['Average (ENS)', 'middle = (pull + echo) ÷ 2. No fallback: if the pull is undefined (fewer than 365 pairs) or h > R, the method is undefined and the page shows no forecast at that length. At today’s start neither binds (on 2026-12-19 there are 5,819 pairs at 6 months and R = 1,442 days).'],
    ['Jumpiness σ', 'r_i = y_i − y_(i−1). Seed at i = 30 (2010-08-17): v_30 = (1/30)·Σ (r_i − r̄)² over i = 1 … 30, the population variance (divided by 30, mean r̄ removed). Then v_i = λ·v_(i−1) + (1 − λ)·r_i² for i ≥ 31, and σ_i = √v_i, taken at day c.'],
    ['Jumpiness s (1 month and 3 months)', 's_i = √(h·w_i), w_i = slow_i + k·(σ_i² − slow_i), slow_i = the mean of r_j² over the 365 days j = i − 364 … i (mean not removed), k = (1 − λ^h) ÷ (h·(1 − λ)), λ = 0.94, σ_i as above; defined from i = 365, taken at day c. k is an assumption, not a forecast: the variance is taken to move from σ_i² toward slow_i by a factor of λ a day, the same constant that smooths σ_i.']
  ];
  function middleText(id) {
    switch (id) {
      case 'NAIVE': case 'RW_VOL': case 'RW_PLAIN': case 'RW_TERM': return 'middle = y_t (today’s price).';
      case 'CYCLE_REPEAT': return 'middle = y_t + (y_(s+h) − y_s), defined for h ≤ R.';
      case 'C_LINE': return 'middle = T_t(t + h).';
      case 'C_PULL': return 'middle = the calendar pull, T_t(t + h) + e_t·ρ_h (365-pair rule applies).';
      case 'PULL_VOL': return 'middle = the calendar pull, T_t(t + h) + e_t·ρ_h (no pair rule).';
      case 'C_ENS': return 'middle = (calendar pull + calendar echo) ÷ 2 (365-pair rule applies).';
      case 'ENS_VOL': return 'middle = (calendar pull + calendar echo) ÷ 2 (no pair rule).';
      case 'C_K75': return 'middle = T_t(t) + 0.75·(T_t(t + h) − T_t(t)).';
      case 'B_LINE': return 'middle = L_t(H_t + 144·h).';
      case 'B_PULL': return 'middle = the block-clock pull, L_t(H_t + 144·h) + e_t·ρ_h (365-pair rule applies).';
      case 'B_ENS': return 'middle = (block-clock pull + block-clock echo) ÷ 2 (365-pair rule applies; no fallback).';
    }
    return '';
  }
  function rangeText(e, P) {
    var t = wideText(e, P), H = e.half;
    if (!H) return t;
    if (H.log10) return t + ' 50% range = [middle ' + full(H.log10[0]) + ', middle ' + full(H.log10[1]) + '] in log10 = Q_0.25 and Q_0.75 of the same errors from the last ' + P.ranges.window.toLocaleString('en-US') + ' days.';
    return t + ' 50% range: the same with Q_0.25 = ' + full(H.q[0]) + ' and Q_0.75 = ' + full(H.q[1]) + ' in place of q10 and q90.';
  }
  function wideText(e, P) {
    var N = P.nearterm, q10 = e.q && e.q[0], q90 = e.q && e.q[2];
    if (e.q_kind === 'return') return 'range = [y_t + q10, y_t + q90] with q10 = ' + full(q10) + ', q90 = ' + full(q90) + ' = Q_0.1 and Q_0.9 of y_(u+h) − y_u over the N = ' +
      e.q_n.toLocaleString('en-US') + ' days u from ' + N.pool_start + ' with u + h ≤ c.';
    if (e.q_kind === 'term') {
      var U = P.update.lengths, hh = Object.keys(U).filter(function (k) { return P.nearterm.horizons[k] === e; })[0];
      return 'range = [y_t + s_c·q10, y_t + s_c·q90], s_c = the jumpiness s at day c, k = ' + num(U[hh].k) + ', q10 = ' + full(q10) + ', q90 = ' + full(q90) + ' = Q_0.1 and Q_0.9 of z_u = (y_(u+h) − y_u) ÷ s_u over the N = ' +
        e.q_n.toLocaleString('en-US') + ' days u from max(' + N.pool_start + ', E − ' + N.term.cycle.toLocaleString('en-US') + ' days) to E − h, with E = ' + P.data_end + ' (kept until the next data refresh); fewer than 365 of them: no range.';
    }
    if (e.q_kind === 'z') {
      var own = e.model === 'RW_VOL' ? 'y_u' : 'its own middle made at day u';
      return 'range = [middle + σ_c·√h·q10, middle + σ_c·√h·q90], λ = ' + num(N.ewma_lambda) + ', q10 = ' + full(q10) + ', q90 = ' + full(q90) + ' = Q_0.1 and Q_0.9 of z_u = (y_(u+h) − ' +
        own + ') ÷ (σ_u·√h) over the N = ' + e.q_n.toLocaleString('en-US') + ' days u from ' + N.pool_start + ' with u + h ≤ c.';
    }
    if (e.adopted_range) {
      var L = P.ranges.lengths[Object.keys(P.ranges.lengths).filter(function (k) { return P.long.horizons[k] === e; })[0]];
      return 'range = [middle ' + full(e.band_log10[0]) + ', middle ' + full(e.band_log10[1]) + '] in log10. With errors = actual − forecast: upper end = Q_0.9 of the ' + L.final.pool + ' finished weekly test dates in the last ' + P.ranges.window.toLocaleString('en-US') +
        ' days before ' + P.data_end + '; lower end = the lower of their Q_0.1 and Q_0.1 of the ' + e.chosen_origins.toLocaleString('en-US') + ' weekly test dates since ' + e.chosen_on + '.';
    }
    return 'range = [middle ' + full(e.band_log10[0]) + ', middle ' + full(e.band_log10[1]) + '] in log10 = [middle − Q_0.9(err), middle − Q_0.1(err)]' +
      (e.text ? ' (see 20 years below).' : ', err over the ' + e.chosen_origins.toLocaleString('en-US') + ' weekly test dates since ' + e.chosen_on + '.');
  }
  function testedText(e, near) {
    if (e.text) return 'Untested: no 20-year outcome exists (see 20 years and Limits of the tests below).';
    var held = e.coverage_kind === 'measured' ? 'the range held in ' + pct(e.coverage) + ' of ' + e.coverage_n.toLocaleString('en-US') + ' checks' : 'the share of tests the range held cannot be measured yet';
    if (e.first_method) return 'Adopted ' + e.adopted + ', after the first results (see the update below); ' + held + ' (“' + e.range_label + '”).';
    return near ? 'Picked on the mean interval score over ' + e.coverage_n.toLocaleString('en-US') + ' weekly tests since ' + e.chosen_on + '; ' + held + ' (“' + e.range_label + '”).'
      : 'Picked on the median |log10 error| over ' + e.chosen_origins.toLocaleString('en-US') + ' weekly tests since ' + e.chosen_on + '; ' + held + ' (“' + e.range_label + '”).' + (e.adopted_range ? ' The range was adopted ' + e.adopted_range + ', after the first results (Tighter ranges below).' : '');
  }
  function items(id, list) {
    var ul = $(id); ul.textContent = '';
    list.forEach(function (x) {
      var li = document.createElement('li');
      if (Array.isArray(x)) { var b = document.createElement('strong'); b.textContent = x[0] + ': '; li.appendChild(b); li.appendChild(document.createTextNode(x[1])); }
      else li.textContent = x;
      ul.appendChild(li);
    });
    ul.hidden = !list.length;
  }
  /* the 20-year card's gold multiple, stated as a fact from the live trend line (k to two significant figures) */
  function goldText(e, f) {
    if (!e.text || f.point === null) return '';
    var k = F.y20Slots(f.point, e).k, k2 = k < 100 ? Number(k.toPrecision(2)) : Math.round(k);
    return 'At that price, all bitcoin would be worth ' + k2 + ' times today’s value of all the gold above ground.';
  }
  /* PREREG-20y section 6, verbatim: params.y20.text with its two slots filled from the given middle and multiple */
  function y20Sentences(t, mid, k) {
    var k1 = k < 10 ? Number(k.toPrecision(1)) : Math.round(k);
    return ['label', 'range', 'bias', 'scale', 'failure'].map(function (key) {
      return t[key].replace('{matched middle}', money(mid, 3)).replace('{k}', String(k1));
    }).join(' ');
  }
  function overlapText(e, z) {
    var s = e.stretches, k = Math.round(s), u = unit(z);
    var amt = s < 0.5 ? 'less than half of one separate ' + u + ' stretch' : s < 1 ? 'less than one separate ' + u + ' stretch'
      : 'only about ' + k + ' separate ' + u + (k === 1 ? ' stretch' : ' stretches');
    return 'These past tests overlap: together they cover ' + amt + ' of history, so treat the scores as rough (separate stretches: ' + num(s) + ').';
  }
  /* "Limits of the tests": every caveat the card leaves out, per length, plus the ones that hold for several lengths */
  function renderLimits(P) {
    var out = [], Z = P.zoo, R = P.realized;
    var y1 = P.long.horizons[String(P.case.h)].tails;
    out.push(['Overlapping tests', 'weekly tests longer than a week overlap, so they say less than their number suggests: the ' + y1.n + ' tests at ' + labelOf(P.case.h) + ' cover about ' + Math.round(y1.separate) + ' separate years. Below, separate stretches of the checked tests = N × 7 ÷ h, never more than N.']);
    HZ.forEach(function (z) {
      var h = String(z.d), e = P.nearterm.horizons[h] || P.long.horizons[h], L = Z && Z.lengths[h], t = [];
      if (!e) return;
      var q = e.tails;
      if (q) t.push('The price ended below the range in ' + q.below + ' of ' + q.n + ' tests (' + pc1(q.below / q.n) + ') and above it in ' + q.above + ' (' + pc1(q.above / q.n) + '). Those tests cover ' + num(Math.round(q.separate * 10) / 10) + ' separate stretches.');
      if (e.half) t.push('The 50% range held in ' + pc1(e.half.held) + ' of ' + e.half.n + ' tests, with ' + e.half.below + ' below it and ' + e.half.above + ' above.');
      if (e.coverage_kind === 'measured' && e.range_label !== '80% range')
        t.push('This range held in ' + pct(e.coverage) + ' of past tests (' + e.coverage_n.toLocaleString('en-US') + ' tests), outside 75% to 85%, so the page calls it a likely range rather than an 80% range.');
      if (e.coverage_kind !== 'measured') t.push('Too few past ' + unit(z) + ' outcomes to measure how often this range holds, so the page labels it “Range” rather than an 80% range.');
      if (e.few_stretches) t.push(overlapText(e, z));
      if (L && !L.decided) t.push('Too few separate stretches to decide the comparison with other public models: it is shown, never decided (PROTOCOL.md § 7.2), and this page gives only how many scored worse or lower.');
      if (t.length) out.push([z.label, t.join(' ')]);
    });
    out.push(['What was known before', 'the selection rules were written down before the scoring runs they decide (2026-12-20), but not blind for 6 months and longer: earlier tests of the block-clock and calendar trend lines had already been seen. 1 day was added after the first 1-week to 3-month results, under the same rules. The 1-year result (' + '×' + P.selection.miss.toFixed(2) + ') was already known when that length’s rule was frozen. Its lead over the calendar version of the same method (' + P.selection.other.replace(/_/g, '-') + ', ×' + P.selection.other_miss.toFixed(2) + ') is ' + P.selection.lead.toFixed(4) + ' in log10, with a 90% interval of ' +
      P.selection.ci90.map(function (v) { return (v < 0 ? '−' : '+') + Math.abs(v).toFixed(4); }).join(' to ') + ', which includes zero. The methods at 1 month and 3 months were chosen after the first results, on the same history.']);
    if (P.y20) out.push(['20 years', 'untested: no 20-year forecast has ever been checked. The frozen spec’s own wording, with its range, bias, scale and failure sentences, is under 20 years below.']);
    var ent = function (z) { return P.nearterm.horizons[String(z.d)] || P.long.horizons[String(z.d)] || (P.y20 && P.y20.h === z.d ? P.y20 : null); }, lbl = function (z) { return z.label; };
    var tl = HZ.filter(function (z) { var e = ent(z); return e && e.trend && e.gap_tested; }), far = tl.filter(function (z) { var e = ent(z); return e.gap_at_data_end < e.gap_tested.min || e.gap_at_data_end > e.gap_tested.max; });
    out.push(['Trend lines', 'each method built on a trend line (' + and(tl.map(lbl)) + ') has a lowest and a highest gap between the price and that line (log10 price − line) on the test dates behind it. On the ' + P.data_end + ' close the gap lay ' +
      (far.length ? 'outside them at ' + and(far.map(lbl)) + ': this method has never been tested from there on those dates.' : 'between them at each of these lengths.') + ' The dates start in July 2016, or January 2013 at 10 and 20 years: on ' + P.deep_past.date + ' the price was ' + Math.round(100 * (1 - Math.pow(10, P.deep_past.gap))) + '% below the block-clock line.']);
    if (R && R.bears) out.push(['Realized-price tables', (NUMW[R.bears.length] || String(R.bears.length)) + ' past bears are too few to forecast from: the tables are a record of what happened, not a forecast.']);
    if (Z && Z.r2) out.push(['R2', 'its record rests on only ' + Z.r2.n[0] + ' to ' + Z.r2.n[1] + ' weekly test dates (about ' + Math.round(Z.r2.eff_blocks[0]) + ' to ' + Math.round(Z.r2.eff_blocks[1]) +
      ' separate stretches: ' + num(Z.r2.eff_blocks[0]) + ' to ' + num(Z.r2.eff_blocks[1]) + ' test dates per block), too few to decide; and as a family R rule, written after its outcomes were known, it never counts.']);
    items('rblim', out);
  }
  /* "Rival tests in full": what the case box and the per-length lines leave out (build_params.py rules 13 and 14) */
  var WHY = { 'ours at this length': 'part of this page’s method at this length', 'A-fixed': 'fixed published coefficients (A-fixed)',
    'family B': 'a public indicator run through this project’s correction rule (family B)', 'family R': 'this project’s own regime rule (family R)',
    'unverified reimplementation (no check)': 'rebuilt, with no figure its source published to check it against',
    'unverified reimplementation (check failed)': 'rebuilt, but it did not reproduce the figure its source published' };
  function s3(v) { return (v < 0 ? '−' : '') + String(Number(Math.abs(v).toPrecision(3))); }          // 3 significant figures
  function d4(v) { return (v > 0 ? '+' : '') + s3(v); }
  function ci4(c) { return '[' + c.map(s3).join(', ') + ']'; }
  function byWhy(list, fmt) {
    var by = {}, order = [];
    list.forEach(function (x) { if (!by[x.why]) { by[x.why] = []; order.push(x.why); } by[x.why].push(fmt(x)); });
    return order.map(function (w) { return (WHY[w] || w) + ': ' + by[w].join(', '); }).join('; ');
  }
  function renderZooNotes(P) {
    var Z = P.zoo; if (!Z) { items('rbzd', []); return; }
    var one = function (h) { var L = Z.lengths[h]; return L.first ? Object.assign({}, L, L.first) : L; };      // the first run's view: 1 and 3 months against the first method
    var c = P.case, k = String(Z.head), hd = Z.lengths[k], lab = labelOf(k), G = Z.gate, out = [];
    // this page's counts hold outside entries only: the published tables also carry this project's rules and this page's own method (build_params.py rule 19)
    var FR = P.front, x1 = FR.counts[k], LO = FR.proof.left_out, own = Object.keys(LO.method), three = LO.rules.concat(own), gone = function (x) { return three.indexOf(x.id) >= 0; }, not = function (f) { return function (x) { return !f(x); }; };
    var upd = HZ.filter(function (z) { return P.update.lengths[String(z.d)]; }), upl = and(upd.map(function (z) { return z.label; }));
    var dec = HZ.filter(function (z) { var L = Z.lengths[String(z.d)]; return L && L.decided; }), und = HZ.filter(function (z) { var L = Z.lengths[String(z.d)]; return L && !L.decided; });
    out.push(['Listed', Z.listed + ' models listed: ' + Z.registered + ' rebuilt and run here, and ' + Z.untestable + ' that could not be (untestable.json gives each one’s reason). At ' + lab + ', ' + hd.scored + ' of the ' + Z.registered +
      ' give a forecast: the ' + x1.of + ' outside models and indicators behind this page’s numbers, and ' + and(FR.left_out[k].map(function (x) { return x.id; })) + ', which those numbers leave out. ' + and(LO.rules) + ' are this project’s own regime rules (family R), and ' +
      own.map(function (i) { return i + ' is this page’s own method at ' + and(LO.method[i].map(labelOf)); }).join('; ') + '. The outside ones are published models, and public indicators run through this project’s correction rule (family B); in the lines below, only published models rebuilt and checked against a figure their source published, and the implied-volatility rule, count.']);
    var close = hd.tied_all.filter(not(gone));
    out.push(['At ' + lab, x1.of + ' scored: ' + x1.clear + ' clearly worse, ' + x1.close + ' too close to call, ' + x1.lower.length + ' lower. The ' + hd.counted + ' that count: ' + hd.worse + ' clearly worse, ' + hd.tied + ' too close to call. The ' +
      close.length + ' too close to call do not count: ' + byWhy(close, function (x) { return x.id + (x.decidable ? '' : ' (also too few dates of its own to decide)'); }) + '. Left out of these numbers: ' +
      FR.left_out[k].map(function (x) { return x.id + ', ' + BIN[x.bin]; }).join('; ') + '.']);
    out.push(['Scored lower, not counted', dec.concat(und).filter(function (z) { return Z.lengths[String(z.d)].lower_other.length; }).map(function (z) {
      return z.label + ': ' + byWhy(Z.lengths[String(z.d)].lower_other, function (x) { return x.id + ' ' + d4(x.diff) + ' ' + ci4(x.ci90); });
    }).join('. ') + '. Each figure is D = the rival’s score − this method’s, with its 90% interval; an interval entirely below zero is a lead that held in at least 95% of the bootstrap draws, with no allowance for how many rows were tested. At ' + upl + ' the comparison is with the method adopted on ' + P.update.date + '.']);
    out.push(['Scored lower, counted', dec.concat(und).filter(function (z) { return Z.lengths[String(z.d)].lower.length; }).map(function (z) {
      return z.label + ': ' + Z.lengths[String(z.d)].lower.map(function (x) { return x.id + ' ' + d4(x.diff) + ' ' + ci4(x.ci90) + ' on ' + x.n + ' tests from ' + x.start; }).join(', ');
    }).join('. ') + '.']);
    out.push(['The first run at ' + upl, 'compared the rivals with the first method (RW-VOL), used on this page until ' + P.update.date + '. Those results stand as published in RESULTS.md, whose tables also carry ' + and(three) + ' (' + and(upd.map(function (z) { return one(String(z.d)).scored + ' scored at ' + z.label; })) + '). Without those ' + (three.length === 3 ? 'three' : three.length) + ': ' + upd.map(function (z) {
      var L = one(String(z.d)), b = FR.first[String(z.d)], f = function (x) { return x.id + ' ' + d4(x.diff) + ' ' + ci4(x.ci90); }, mine = L.lower_other.filter(gone);
      return 'at ' + z.label + ', ' + b.of + ' scored: ' + b.clear + ' clearly worse, ' + b.close + ' too close to call, ' + b.lower.length + ' lower. Counted: ' + L.lower.map(f).join(', ') + '. Not counted: ' + byWhy(L.lower_other.filter(not(gone)), f) +
        (mine.length ? '. Lower too, but left out of the ' + b.of + ': ' + mine.map(f).join(', ') : '');
    }).join('. ') + '.']);
    out.push(['Weekday starts, first run', weekdayText(Z, dec, one).trim()]);
    var who = {}, order = [];
    HZ.forEach(function (z) { var L = Z.lengths[String(z.d)]; if (L) L.lower.forEach(function (x) { if (!who[x.id]) { who[x.id] = []; order.push(x.id); } who[x.id].push(z.label); }); });
    out.push(['The case box', 'PROTOCOL.md § 7.3 places a rival that scored lower in the case box. On 2026-12-21, at the owner’s request, the box covers ' + lab + ' and, since the update, ' + upl + ' (there: how many scored worse, close calls included). At ' + lab + ', ' + (x1.lower.length || 'none') +
      ' scored lower; the counted rivals that scored lower elsewhere are named under “Past tests at this length, in full” and here: ' + and(order.map(function (id) { return id + ' at ' + and(who[id]); })) + '.']);
    if (und.length) out.push([and(und.map(function (z) { return z.label; })), 'never decided, so this page gives only how many scored worse (D above zero) or lower (D below zero), without the bins: with ' +
      und.map(function (z) { var L = Z.lengths[String(z.d)]; return num(L.eff_blocks) + ' test dates per block at ' + z.label; }).join(' and ') + ', the 90% intervals mean little (' +
      und.map(function (z) { var L = Z.lengths[String(z.d)]; return L.zero_width + ' of the ' + L.counted + ' at ' + z.label + ' have zero width'; }).join('; ') + '). The bins are in RESULTS.md.']);
    if (G) {
      var gl = dec.map(function (z) { return [z, G.lengths[String(z.d)]]; }).filter(function (x) { return x[1]; });
      var ps = gl.map(function (x) { return x[1].p_full; }), cant = gl.filter(function (x) { return x[1].lead_needed > x[1].shipped; }).map(function (x) { return x[0].label; });
      var lowL = gl.filter(function (x) { return one(String(x[0].d)).lower.length; }), idsF = []; lowL.forEach(function (x) { one(String(x[0].d)).lower.forEach(function (r) { if (idsF.indexOf(r.id) < 0) idsF.push(r.id); }); });
      var best = lowL.reduce(function (a, x) { return !a || x[1].stud < a[1].stud ? x : a; }, null);
      var solo = idsF.filter(function (id) { return lowL.some(function (x) { return x[1].solo[id] !== undefined; }); }).map(function (id) { return id + ' ' + lowL.filter(function (x) { return x[1].solo[id] !== undefined; }).map(function (x) { return num(x[1].solo[id]) + ' at ' + x[0].label; }).join(', '); });
      var self = []; gl.forEach(function (x) { x[1].c_self_2019.forEach(function (id) { if (self.indexOf(id) < 0) self.push(id); }); });
      out.push(['How strict the first run’s bar was', 'every figure here is from the first run, against the first method at ' + upl + '. The reality check takes the largest lead over every counted rival, so far-worse rivals widen the luck draw and raise p: a check that is not studentized is diluted by weak candidates. Over all counted rivals, p was ' +
        num(Math.min.apply(null, ps)) + ' to ' + num(Math.max.apply(null, ps)) + ' at ' + labelOf(dec[0].d) + ' to ' + labelOf(dec[dec.length - 1].d) + '. For p < 0.05, a rival scored on every test date needs a lead of at least ' +
        gl.map(function (x) { return x[1].lead_needed.toFixed(4) + ' at ' + x[0].label; }).join(', ') + ' (the 95th percentile of the luck draws ÷ √n, numpy’s “higher” rule). This page’s own whole score is ' +
        gl.map(function (x) { return x[1].shipped.toFixed(4) + ' at ' + x[0].label; }).join(', ') + ', and a perfect forecast scores 0, so at ' + and(cant) + ' no rival could pass, even a perfect one. The planted perfect forecast (ORACLE) that shows the bar can pass was scored beside ' +
        and(G.planted_ids.filter(function (id) { return id !== 'ORACLE'; })) + ' only, never inside the real counted set. ' +
        (self.length ? and(self) + (self.length === 1 ? ' is' : ' are') + ' scored from 2022 on, so the “same sign from 2019” check compares ' + (self.length === 1 ? 'it' : 'each') + ' with itself. ' : '') +
        'Alone, the reality check gives ' + solo.join('; ') + '. A studentized version (each rival’s lead divided by the spread of its own bootstrap leads) gives p = ' + gl.map(function (x) { return num(x[1].stud) + ' at ' + x[0].label; }).join(', ') +
        (best ? '; at ' + best[0].label + ' that is ' + num(best[1].stud) + ', or ' + num(Math.round(best[1].stud * dec.length * 1000) / 1000) + ' after a Bonferroni correction over all ' + dec.length + ' decided lengths' : '') +
        '. Under that rule no rival replaced a method in the first run. This weakness was found after the scoring, by an independent review on 2026-12-21; gate_audit.py in the method folder recomputes every number here from the zoo’s own per-date losses. CHALLENGE-RULES.md replaced that bar the same day.']);
    }
    out.push(['A challenge', 'succeeds only when it meets all seven rules of CHALLENGE-RULES.md (listed above) at a decided length, ' + labelOf(dec[0].d) + ' to ' + labelOf(dec[dec.length - 1].d) +
      '. The deciding p is the one challenge_gate.py prints for the model; the reality-check p that run.py prints belongs to the first run’s bar.']);
    items('rbzd', out);
  }
  /* the leads whose sign or interval does not hold up (gate_audit.json weekday): stated for every length a rule-C rival scored lower */
  function weekdayText(Z, dec, one) {
    var G = Z.gate, by = {}, ids = [], flips = [], t = '';
    if (!G) return '';
    dec.forEach(function (z) { var w = G.lengths[String(z.d)] && G.lengths[String(z.d)].weekday; Object.keys(w || {}).forEach(function (id) {
      var v = w[id], lo = Math.min.apply(null, v), hi = Math.max.apply(null, v), L = one(String(z.d)).lower.filter(function (x) { return x.id === id; })[0];
      if (!by[id]) { by[id] = []; ids.push(id); }
      by[id].push(d4(lo) + ' to ' + d4(hi) + ' at ' + z.label);
      if (hi > 0) flips.push('At ' + z.label + ' the sign of ' + id + '’s lead changes with the weekday' + (L && L.ci90[1] >= 0 ? ' and its 90% interval reaches zero' : '') + ', so that lower score is not an established lead.');
    }); });
    ids.forEach(function (id) { t += ' The weekly tests start on Sundays. Started on each of the other six weekdays, ' + id + '’s D is ' + by[id].join(', ') + '.'; });
    return t + (flips.length ? ' ' + flips.join(' ') : '');
  }
  /* which matched set gives each end of the 20-year range (the union's max Q_0.9 and min Q_0.1 of err) */
  var SETN = { S_e: 'reach set', S_dx: 'step set', S_r: 'ratio set', S_10: '10-year set' };
  function ends20(Y, P) {
    var ks = Object.keys(Y.sets), lo = ks.reduce(function (a, b) { return Y.sets[b].q90 > Y.sets[a].q90 ? b : a; }), hi = ks.reduce(function (a, b) { return Y.sets[b].q10 < Y.sets[a].q10 ? b : a; });
    var st = P.long.horizons['3652'] && P.long.horizons['3652'].stretches;
    return 'The low end, middle ' + full(Y.band_log10[0]) + ', is −Q_0.9 of the ' + SETN[lo] + '’s errors alone' + (lo === 'S_10' && st !== undefined ? ', the full 10-year record, included so that the range can’t be narrower than at 10 years. Those ' + Y.sets.S_10.n + ' ten-year forecasts cover ' + num(st) + ' separate 10-year stretches' : '') +
      '; the high end, middle ' + full(Y.band_log10[1]) + ', is −Q_0.1 of the ' + SETN[hi] + '’s.';
  }
  /* "Update of December 21, 2026: 1 month and 3 months" (build_params.py rule 15; the rule itself is in the method lines) */
  function renderUpdate(P) {
    var U = P.update, T = P.nearterm.term, hs = HZ.filter(function (z) { return U.lengths[String(z.d)]; }), g = function (v) { return (v < 0 ? '−' : '+') + Math.abs(v).toFixed(4); };
    var each = function (f) { return hs.map(function (z) { return z.label + ': ' + f(U.lengths[String(z.d)], P.nearterm.horizons[String(z.d)], z); }).join(' '); };
    $('rbuph').textContent = 'Update of ' + new Date(F.parse(U.date)).toLocaleDateString('en-US', { timeZone: 'UTC', month: 'long', day: 'numeric', year: 'numeric' }) + ': ' + and(hs.map(function (z) { return z.label; }));
    items('rbup', [
      ['What changed', 'the method at these two lengths went from RW-VOL (the first method) to RW-TERM. The middle is today’s price in both. The other lengths did not change.'],
      ['When it was chosen', 'after the first results and the rival tests, on the same price history. Reviewers found that RW-VOL’s range leaned high, because it used swings since 2011, and that it treated today’s jumpiness as if it lasted the whole length. The reviewer who wrote the RW-TERM rule had seen no result for it.'],
      ['RW-TERM, in full', 'y_i, r_i, σ_i, c, t and Q_p as above; λ = ' + num(T.phi) + '. (1) fast_i = σ_i². (2) slow_i = (1/' + T.slow + ')·Σ r_j² over j = i − ' + (T.slow - 1) + ' … i. (3) k = (1 − λ^h) ÷ (h·(1 − λ)), an assumed fade at the same constant λ that smooths fast. (4) s_i = √(h·(slow_i + k·(fast_i − slow_i))). (5) z_u = (y_(u+h) − y_u) ÷ s_u for every day u from max(' + P.nearterm.pool_start + ', E − ' +
        T.cycle.toLocaleString('en-US') + ' days) to E − h, where E is the data end; in a past test E is the test date. (6) range = [y_t + s_c·Q_0.1(z), y_t + s_c·Q_0.9(z)]. Fewer than 365 values of z: no range.'],
      ['RW-TERM’s numbers', each(function (u, e) { return 'k = ' + num(u.k) + ', q10 = ' + full(e.q[0]) + ', q90 = ' + full(e.q[2]) + ' (N = ' + e.q_n.toLocaleString('en-US') + '), s on ' + P.data_end + ' = ' + num(u.s_now) + ', range from that close ' + whole(u.range_now[0]) + ' to ' + whole(u.range_now[1]) + '.'; })],
      ['RW-VOL, the first method', 'range = [y_t + σ_c·√h·q10, y_t + σ_c·√h·q90], with q10 and q90 = Q_0.1 and Q_0.9 of (y_(u+h) − y_u) ÷ (σ_u·√h) over every day u from ' + P.nearterm.pool_start + ' to E − h. ' + each(function (u) { return 'q10 = ' + full(u.first_q[0]) + ', q90 = ' + full(u.first_q[2]) + ' (N = ' + u.first_q_n.toLocaleString('en-US') + '), range from the ' + P.data_end + ' close ' + whole(u.first_range_now[0]) + ' to ' + whole(u.first_range_now[1]) + '.'; })],
      ['The record', 'mean 80% interval score on the weekly tests from ' + hs.map(function (z) { return P.nearterm.horizons[String(z.d)].chosen_on; })[0] + ', lower is better. ' + each(function (u) { return u.score.toFixed(4) + ' against ' + u.first_score.toFixed(4) + ' on ' + u.n + ' tests, difference ' + g(u.diff) + ' [' + u.ci90.map(g).join(', ') + ']; the range held in ' + pc1(u.held) + ' (first method ' + pc1(u.first_held) + '). From January 2019 the difference is ' + g(u.windows.W19.diff) + ', from January 2022 ' + g(u.windows.W22.diff) + '.'; })],
      ['Weekday starts', 'the weekly tests start on Sundays. Over all seven weekday starts, ' + hs.map(function (z) { var w = U.lengths[String(z.d)].weekdays, d = w.map(function (x) { return x.diff; }), k = w.map(function (x) { return x.held; }); return 'at ' + z.label + ' the difference runs from ' + g(Math.max.apply(null, d)) + ' to ' + g(Math.min.apply(null, d)) + ' and the range held in ' + pc1(Math.min.apply(null, k)) + ' to ' + pc1(Math.max.apply(null, k)) + ', ' + pc1(P.grid[String(z.d)].held7) + ' on average (Sunday tests alone: ' + pc1(U.lengths[String(z.d)].held) + ')'; }).join('; ') + '.'],
      ['Every other version tried', U.lengths[String(hs[0].d)].tried.map(function (x, i) { return x.name + ' ' + hs.map(function (z) { return g(U.lengths[String(z.d)].tried[i].diff); }).join(' / '); }).join('; ') + ' (difference from the first method at ' + hs.map(function (z) { return z.label; }).join(' / ') + ').'],
      ['Settings', each(function (u, e, z) { var g_ = P.grid[String(z.d)]; return (g_.better === g_.settings ? 'all ' + g_.settings : g_.better + ' of ' + g_.settings) + ' settings of the same rule beat the first method, by ' + Math.abs(g_.diff[1]).toFixed(4) + ' to ' + Math.abs(g_.diff[0]).toFixed(4) + '; the adopted one ranks ' + g_.rank + '; with three years of swings the range held in ' + pc1(g_.three[0]) + ' to ' + pc1(g_.three[1]) + '.'; }) + ' The one-year average does most of the work (near_grid.py).'],
      ['As a challenger', 'RW-TERM meets rules 3 to 6 of CHALLENGE-RULES.md and fails rule 7: it wasn’t registered before it was scored.'],
      ['The check from here', 'both methods are scored at every data refresh on test dates after ' + P.data_end + '. Once 26 weekly tests have finished at a length, the first method returns if its average score there is better.']
    ]);
  }
  function curveRows(P, h) { return P.curves.filter(function (r) { return r.model !== 'metcalfe' && (!h || r.length === h); }); }
  function grid(id, head, rows) {
    var t = $(id), h, b; t.textContent = ''; h = t.createTHead().insertRow(); b = t.createTBody();
    head.forEach(function (x) { var c = document.createElement('th'); c.textContent = x; h.appendChild(c); });
    rows.forEach(function (r) { var tr = b.insertRow(); r.forEach(function (x) { tr.insertCell().textContent = x; }); });
  }
  /* rule 18 of build_params.py: the table and the sentences are written there, once, for this section and the README */
  function renderRanges(P) {
    var R = P.ranges;
    grid('rbrgtbl', R.table[0], R.table.slice(1));
    items('rbrg', R.notes);
  }
  /* rule 16 of build_params.py: the random-price test and the curves that level off */
  function renderChecks(P) {
    var C = P.chance, hs = Object.keys(C.lengths).sort(function (x, y) { return x - y; }), L = C.lengths, m = function (v) { return '×' + (v >= 10 ? v.toFixed(0) : v.toFixed(2)); }, p = function (v) { return v === null ? '—' : v.toFixed(4); };
    var row = function (n, f) { return [n].concat(hs.map(function (h) { return f(L[h]); })); }, q = C.r2_random, a = L['180'], b = L['365'], c = L['1826'], d = L['3652'], g = function (v) { return (v < 0 ? '−' : '+') + Math.abs(v).toFixed(4); };
    $('rbchintro').textContent = C.paths.toLocaleString('en-US') + ' simulated prices keep bitcoin’s own fading growth (the block-clock line fitted to all the data) and the real size of every daily move around that line. A fair coin flips the direction of each ' + C.block +
      '-day block of moves, so drops and rallies last, nothing pulls the price back to the line, and the four-year cycle is gone. Each one goes through this page’s own weekly tests. p = the share of simulated prices that give a lead at least as large as the real one; lead = the comparison’s typical miss − the method’s, in log10.';
    grid('rbchtbl', [''].concat(hs.map(labelOf)), [row('Weekly tests', function (r) { return String(r.n); }), row('Typical miss, this method', function (r) { return m(r.miss); }), row('Price stays put', function (r) { return m(r.stays_put); }), row('Steady growth, no pull', function (r) { return m(r.growth); }),
      row('p against price stays put', function (r) { return p(r.p_stay); }), row('p against steady growth', function (r) { return p(r.p_growth); }), row('p against price stays put, best of 8', function (r) { return p(r.best_stay); }), row('p against steady growth, best of 8', function (r) { return p(r.best_growth); })]);
    items('rbch', [
      [labelOf(C.card.h), chanceText()],
      ['The two comparisons', 'price stays put; and steady growth, the line’s own growth added to the price on the test date, with no pull.'],
      ['Best of 8', 'each simulated price also picks its best of 8 methods: the calendar and block-clock versions of the line, the pull, the echo and their average. Six of those 8 are among the nine candidates this page’s own pick chose from. This comparison was added after the first run.'],
      ['6 months and 1 year', 'the lead over steady growth is hard to get by chance (' + p(a.best_growth) + ' and ' + p(b.best_growth) + ' with the best-of-8 pick). Against “price stays put” it is ' + p(a.best_stay) + ' and ' + p(b.best_stay) + '.'],
      ['5 and 10 years', 'a price with no pull at all gives leads this big fairly often (p ' + p(c.p_growth) + ' and ' + p(d.p_growth) + ' against steady growth, ' + p(c.p_stay) + ' and ' + p(d.p_stay) + ' against “price stays put”), so those records don’t show a pull back to the line.'],
      ['A weak test', 'when a real pull with a one-year half-life was built in, the test saw it at most ' + pct(C.sees_pull_max) + ' of the time. So a high p isn’t evidence against a pull.'],
      ['Fit', 'a straight line in log time fits these random prices almost as well (R² median ' + q.p50.toFixed(3) + ', 5th to 95th percentile ' + q.p5.toFixed(3) + ' to ' + q.p95.toFixed(3) + ') as the real one (' + C.r2.toFixed(3) + '). A good fit alone proves little.']
    ]);
    var G = curveRows(P), one = curveRows(P, 365), cap = function (s) { return s.charAt(0).toUpperCase() + s.slice(1); }, M = P.curves.filter(function (r) { return r.model === 'metcalfe'; });
    grid('rbcutbl', ['Curve', 'Typical miss', 'This method', 'Difference in log10 [90% interval]', 'Tests too low'], G.map(function (r) {
      return [cap(r.model) + ', ' + labelOf(r.length), m(r.miss), m(r.page_miss), g(r.diff) + (r.interval_ok ? ' [' + r.ci90.map(g).join(', ') + ']' : ' (no usable interval)'), pct(r.too_low)]; }));
    items('rbcu', [
      ['Intervals', 'at 5 and 10 years the tests cover under two separate stretches, too few for a bootstrap interval.'],
      ['Where they level off', 'refitted on the data through ' + P.data_end + ', at about ' + and(one.map(function (r) { return whole(Math.round(r.ceiling / 1000) * 1000) + ' (' + cap(r.model) + ')'; })) + '. In 20 years they give about ' + and(one.map(function (r) { return whole(Math.round(r.in_20_years / 1000) * 1000); })) + ', against ' + whole(P.y20.at_data_end.point) + ' on this page’s 20-year trend line. The fits are loosely pinned: an independent refit of the Gompertz curve levelled off between $184,000 and $193,000.'],
      ['What to take from them', 'they forecast far too low in past tests. They remain the clearest way the 5-, 10- and 20-year figures could be far too high.']
    ]);
    $('rbmet').textContent = 'Scored on test dates after its publication (2019-06-05), with addresses held flat, its typical miss is ' + M.map(function (r) { return m(r.miss) + ' at ' + labelOf(r.length); }).join(' and ') + ', against ' + M.map(function (r) { return m(r.page_miss); }).join(' and ') + ' for this page’s methods on the same dates.';
  }
  /* what “matching or beating” and “more accurate than 100% of them at 1 year” in the box above the past tests mean; build_params.py rule 19 stops the build when either is not true.
     dvol_long: the lengths where DVOL did clearly better on every weekly date it has a value for (dvol_blend_test.json), and what a test on every day gives (dvol_weekday_check.json) */
  function matchText(P, cz) {
    var C = P.front.counts, L = P.zoo.lengths, y = C[String(P.case.h)], n = function (z) { return C[String(z.d)].lower.length; }, low = cz.filter(n), few = low.filter(function (z) { return !L[String(z.d)].decided; });
    return '“Matching or beating”: on the test dates used here, no outside model did clearly better than ours at any length up to 1 year. The ones in the last column scored better by a margin too close to call: ' +
      and(low.filter(function (z) { return few.indexOf(z) < 0; }).map(function (z) { return n(z) + ' at ' + z.label; })) + '. ' +
      P.front.dvol_long.map(function (x) { var a = x.all_days; return 'The closest is DVOL at ' + labelOf(x.h) + ', which counts here from 2022 on. Counted from its first value, in ' + monthYear(x.from) + ', it did clearly better (a score ' +
        s3(-x.diff) + ' lower, 90% interval ' + s3(-x.ci90[1]) + ' to ' + s3(-x.ci90[0]) + ', ' + x.n + ' tests). With a test starting every day since then, not only on Sundays, it did ' +
        (a.diff > 0 ? 'worse (' + s3(a.diff) + ' higher, ' : 'better (' + s3(-a.diff) + ' lower, ') + a.n.toLocaleString('en-US') + ' tests). '; }).join('') +
      few.map(function (z) { return 'At ' + z.label + ', ' + n(z) + ' of the ' + C[String(z.d)].of + ' scored better, on tests that cover less than one separate ' + unit(z) + ' stretch, so they can’t show which is best. '; }).join('').trim();
  }
  /* the sweep at 1 year, and what tests starting on other days than Sunday give (sweep_weekday_check.py) */
  function sweepText(P) {
    var y = P.front.counts[String(P.case.h)], S = P.front.sweep_days, pc = function (v) { return (100 * v).toFixed(1) + '%'; };
    return '“More accurate than 100% of them at ' + labelOf(P.case.h) + '”: ours scored better than all ' + y.of + ', ' + y.clear + ' of them clearly, in tests that start on Sundays. With a test starting every day, it also beat the ' + S.run +
      ' we reran, the closest (' + S.closest.id + ') by ' + pc(S.closest.share) + '; the other ' + S.rest + ' need a new fit for every date.' +
      (S.ahead.length ? ' On some single weekdays, though, ' + and(S.ahead) + (S.ahead.length > 1 ? ' each' : '') + ' scored better, by up to ' + pc(S.ahead_max) + '.' : '');
  }
  /* rule 20 of build_params.py: exactly what each of the three numbers above the past tests counts, and what it leaves out */
  function proofNotes(P) {
    var Q = P.front.proof, n = function (v) { return v.toLocaleString('en-US'); }, id = function (x) { return x.replace(/_/g, '-'); }, by = [];
    var LO = Q.left_out, own = Object.keys(LO.method);
    HZ.forEach(function (z) {           // lengths with the same count share one entry: “53 at 1 day and 1 week”
      var c = Q.scored[String(z.d)], g = by[by.length - 1];
      if (c && g && g[0] === c) g[1].push(z.label); else if (c) by.push([c, [z.label]]);
    });
    return [
      [n(Q.prices) + ' daily bitcoin prices', 'one closing price a day (PriceUSD, UTC) from ' + Q.from + ', the first day with a price, through ' + Q.to + ', with no day missing. The methods were built and tested on these; the live page also uses every day since. Not in this number: the ' +
        n(Q.blocks) + ' daily block counts since ' + Q.blocks_from + ', which the block-clock methods use as well.'],
      [n(Q.models) + ' other models and indicators tested', 'every outside one that gave a scored forecast at one length or more: ' + and(by.map(function (g) { return g[0] + ' at ' + and(g[1]); })) + '. They are versions of ' + Q.ideas + ' separate ideas. The calendar power law (C-LINE) and Cycle Repeat are among them: public models that some of this page’s methods also use as parts. ' +
        (Q.thin.ids.length ? and(Q.thin.ids) + (Q.thin.ids.length === 1 ? ' is' : ' are') + ' so recent that only ' + Q.thin.n.join(' or ') + ' test dates exist for ' + (Q.thin.ids.length === 1 ? 'it' : 'each') + ' so far. ' : '') +
        'Left out: ' + and(LO.rules) + ', rules this project wrote; ' + own.map(function (i) { return id(i) + ', this page’s own method at ' + and(LO.method[i].map(labelOf)); }).join('; ') + '; and the other versions this project tried of its own methods. The full list also carries ' + and(LO.rules.concat(own.map(id))) + ', with their results.'],
      [n(Q.forecasts) + ' test forecasts', 'each of the ' + n(Q.models) + ', at every length it can forecast, on every weekly test date it has data for: one forecast made from the data known that day, then compared with the real price at its target date. At lengths above 1 week those tests overlap, so this counts comparisons made, not separate stretches of history (Limits of the tests, below, has those).']
    ];
  }
  function renderRebuild() {
    var P = S.P, Y = P.y20, R = P.realized;
    [].forEach.call(document.querySelectorAll('#rebuild [data-p]'), function (x) { var v = P[x.dataset.p]; x.textContent = v === undefined || v === null ? '—' : String(v); });
    items('rbdef', DEFS);
    $('fchosen').textContent = chosenText();
    var FR = P.front, cz = HZ.filter(function (z) { return FR.counts[String(z.d)]; });
    grid('fcnt', ['Length', 'Others scored', 'Our score was better than', 'Of those, clearly', 'Scored lower'], cz.map(function (z) { var c = FR.counts[String(z.d)]; return [z.label, String(c.of), c.better + ' (' + pct(c.better / c.of) + ')', String(c.clear), String(c.lower.length)]; }));
    show('fmatch', matchText(P, cz));
    show('fsweep', sweepText(P));
    items('rbtop', proofNotes(P));
    if (P.zoo) $('rbeb').textContent = HZ.filter(function (z) { return P.zoo.lengths[String(z.d)]; }).map(function (z) { return z.label + ' ' + num(P.zoo.lengths[String(z.d)].eff_blocks); }).join(', ');
    var nz = HZ.filter(function (z) { return P.nearterm.horizons[String(z.d)]; }), mz = HZ.filter(function (z) { var e = P.long.horizons[String(z.d)]; return e && e.coverage_n; }), tz = mz.filter(function (z) { return P.long.horizons[String(z.d)].adopted_range; }), lz = mz.filter(function (z) { return !P.long.horizons[String(z.d)].adopted_range; }),
      uz = HZ.filter(function (z) { var e = P.long.horizons[String(z.d)]; return e && !e.coverage_n; });
    var w16 = function (e) { return e.scorecard.periods.filter(function (q) { return q.window === 'W16'; })[0].tests; };
    var y1t = P.long.horizons[String(P.case.h)].tails, cnt = function (l) { return l.map(function (z) { var e = P.long.horizons[String(z.d)]; return z.label + ' ' + e.coverage_n + ' of ' + w16(e); }).join(', '); };
    var over = ' Weekly tests overlap, so at ' + labelOf(P.case.h) + ' the ' + y1t.n + ' tests cover about ' + Math.round(y1t.separate) + ' separate years (' + num(Math.round(y1t.separate * 10) / 10) + ').';
    items('rbcov', [
      [and(nz.map(function (z) { return z.label; })), 'at each weekly test date t from 2016-07-10 with t + h on or before ' + P.data_end + ', build the method’s range [L, U] (log10) from days 0 … t only, exactly as above (its percentiles too: E = t, c = t). The test held when L ≤ y_(t+h) ≤ U, ends included. X = held ÷ N, rounded to a whole percent; N = those test dates (' +
        nz.map(function (z) { return z.label + ' ' + P.nearterm.horizons[String(z.d)].coverage_n; }).join(', ') + ').'],
      tz.length ? [and(tz.map(function (z) { return z.label; })), 'take the method’s errors e_s = actual − forecast (log10) at the weekly test dates s from 2013-01-06 with s + h on or before ' + P.data_end + '. For a test date t from 2016-07-10, pool A = the finished ones (s + h ≤ t, in days) with s from 2016-07-10, pool B = the finished ones with t − s ≤ ' + P.ranges.window.toLocaleString('en-US') +
        ' days. t is checked only when each pool has at least ' + P.ranges.min_tests + '; it held when the lower of Q_0.1(A) and Q_0.1(B) ≤ e_t ≤ Q_0.9(B), ends included. N = checked dates (' + cnt(tz) + '); X = held ÷ N, rounded to a whole percent.' + over] : null,
      lz.length ? [and(lz.map(function (z) { return z.label; })), 'take the method’s errors e_s = forecast − actual (log10) at the weekly test dates s from 2016-07-10 with s + h on or before ' + P.data_end +
        '. A test date t is checked only when at least 30 earlier test dates s have finished (s + h ≤ t, in days); it held when Q_0.1 ≤ e_t ≤ Q_0.9 of those finished errors, ends included. N = checked dates (' + cnt(lz) + '); X = held ÷ N, rounded to a whole percent.' + (tz.length ? '' : over)] : null,
      ['The 50% range', 'the same test dates and the same past errors, with Q_0.25 and Q_0.75 in place of Q_0.1 and Q_0.9' + (tz.some(function (z) { return P.long.horizons[String(z.d)].half; }) ? ' (at ' + and(tz.filter(function (z) { return P.long.horizons[String(z.d)].half; }).map(function (z) { return z.label; })) + ', of pool B)' : '') + '. “It held in X% of N weekly tests on past dates” counts, at each test date, the 50% range built on that date.'],
      [and(uz.map(function (z) { return z.label; })), 'no test date has 30 finished earlier ones, so it is not measured; the card says instead that the range comes from the misses in past tests: it spans the middle 80% of the method’s errors there (the range rule above), and Limits of the tests below says why.']
    ].filter(Boolean));
    renderLimits(P);
    renderZooNotes(P);
    renderUpdate(P);
    renderRanges(P);
    renderChecks(P);
    $('rbst').textContent = HZ.filter(function (z) { return P.long.horizons[String(z.d)]; }).map(function (z) { return z.label + ' ' + num(P.long.horizons[String(z.d)].stretches); }).join(', ') + ' on data through ' + P.data_end;
    items('rbm', HZ.filter(function (z) { return (P.show || []).indexOf(String(z.d)) >= 0 && specFor(z.d); }).map(function (z) {
      var e = specFor(z.d).entry, near = !!(P.nearterm.horizons[String(z.d)]);
      return [z.label + ' (h = ' + z.d.toLocaleString('en-US') + (z.d === 1 ? ' day), ' : ' days), ') + e.model.replace(/_/g, '-'), middleText(e.model) + ' ' + rangeText(e, P) + ' ' + testedText(e, near)];
    }));
    if (Y) {
      var A = Y.at_data_end, M = Y.matched, k10 = Y.sets && Y.sets.S_10;
      items('rb20', [
        ['Middle (the card’s forecast)', 'B-LINE at h = ' + Y.h.toLocaleString('en-US') + ' days, L_t(H_t + 144·' + Y.h.toLocaleString('en-US') + '): the plain block-clock line, no correction.'],
        ['Range', '[middle ' + full(Y.band_log10[0]) + ', middle ' + full(Y.band_log10[1]) + '] in log10 = [middle − max Q_0.9(err), middle − min Q_0.1(err)], the maximum and minimum taken over the surviving sets below.'],
        ['Past forecasts', 'B-LINE forecasts made on test dates u every 7 days from 2013-01-06, at lengths h = ' + Y.lengths.join(', ') + ' days, kept when u + h ≤ ' + P.data_end + '; err = L_u(H_u + 144·h) − y_(u+h), each line fitted on days 0 … u.'],
        ['Three measures', 'reach = log10((H_u + 144·h) ÷ H_u) ÷ log10(H_u ÷ H_0); step = log10((H_u + 144·h) ÷ H_u); ratio = h ÷ (days from 2010-07-18 to u); H_0 = H on 2010-07-18. Today’s values (h = ' +
          Y.h.toLocaleString('en-US') + ' on ' + P.data_end + '): reach ' + num(Y.ref.reach) + ', step ' + num(Y.ref.step) + ', ratio ' + num(Y.ref.ratio) + '.'],
        ['Sets', 'three matched sets keep the forecasts whose reach, step or ratio is between 0.70 and 1.30 times today’s value, inclusive; the fourth set is every 10-year (3,652-day) forecast.' +
          (Y.sets ? ' Sizes (forecasts / distinct test dates): reach ' + Y.sets.S_e.n + ' / ' + Y.sets.S_e.origins + ', step ' + Y.sets.S_dx.n + ' / ' + Y.sets.S_dx.origins + ', ratio ' + Y.sets.S_r.n + ' / ' + Y.sets.S_r.origins + ', 10-year ' + k10.n + ' / ' + k10.origins + '.' : '')],
        ['Drop rule', 'applies to the three matched sets only, never to the 10-year set: a matched set is dropped if it has fewer than 104 distinct test dates, or if its outcome dates (u + h) span fewer days than its longest h. None was dropped.'],
        ['Matched middle', 'middle × 10^(-m), where m = Q_0.5 of err over the union of the three matched sets, each distinct (test date, length) forecast counted once (N = ' + M.n.toLocaleString('en-US') +
          '); the multiplier 10^(-m) is 10^(' + full(Y.mid_log10) + '). “Ended above” = the share of those N errors above 0 (' + pct(Y.high) + ').'],
        ['Separate stretches', '(last outcome date − first test date, in days) ÷ the median length of those N forecasts (statistical median: the mean of the two middle values when N is even) = ' + num(M.stretches) + ', shown rounded to a whole number.'],
        ['Gold multiple', 'k = 10^middle × S ÷ G; the card shows k to two significant figures from the live trend line, the spec’s sentence below to one significant figure below 10 and as a whole number from 10 up. S = ' + num(Y.supply) + ' bitcoin: the total the subsidy schedule reaches at height ' + num(Y.target_height) + ' = H on ' + P.data_end + ' + 144 × ' +
          Y.h.toLocaleString('en-US') + ' (50 per block for the first 210,000 blocks, halving every 210,000 blocks, no rounding to whole satoshis), kept fixed on the live page. G = $' + num(Y.gold_usd) +
          ' = US$30.0 trillion, the World Gold Council’s value of all above-ground gold at the end of Q3 2026 (224,200 tonnes; page dated 2026-11-03).'],
        ['At the ' + P.data_end + ' close', 'middle ' + whole(A.point) + ', range ' + whole(A.lo) + ' to ' + whole(A.hi) + ', matched middle ' + whole(A.matched_middle) + ', k = ' + num(A.k) + '.'],
        ['The spec’s card wording (PREREG-20y § 6, verbatim, filled at the ' + P.data_end + ' close)', y20Sentences(Y.text, A.matched_middle, A.k)],
        ['Card wording', 'at the owner’s request on 2026-12-21, the card gives the forecast, the range (labelled “Range”), the yearly growth and the gold multiple, says in one line that bitcoin has no 20-year record to test on yet, and leaves the § 6 sentences above to these notes; the spec file is unedited.'],
        ['Stretches and the two ends', '“about ' + Math.round(M.stretches) + ' separate stretches” in § 6 is PREREG-20y § 5’s measure, (last outcome date − first test date) ÷ the median length, = ' + num(M.stretches) + ' over the matched forecasts. ' + ends20(Y, P)],
        ['A correction to the § 6 wording', 'the spec says the past forecasts behind the range were chosen because they stretched about as far as this one. That is true of the three matched sets and the matched middle, not of the 10-year set: ' + Y.ten_year.match_none + ' of its ' + Y.ten_year.n + ' forecasts match today on none of the three measures (on reach alone, ' + Y.ten_year.miss_reach + ' miss).'],
        ['Growth that levels off', 'refitted on the same prices, a Gompertz and a logistic curve give about ' + and(curveRows(P, 365).map(function (r) { return whole(Math.round(r.in_20_years / 1000) * 1000); })) + ' in 20 years, against ' + whole(A.point) + ' on this trend line: the clearest way this figure could be far too high (section below).'],
        ['Other models in 2046', 'a listing only, each extended from the same close and never scored: none of these has a tested 20-year record either. The two LPPL curves are the boom-and-bust cycle curves.']
      ]);
    }
    if (R) items('rbrp', [
      ['Below', 'realized price = PriceUSD ÷ CapMVRVCur, so day i is below when CapMVRVCur_i < 1 (days carrying both values, through ' + R.data_end + ').'],
      ['Stretches', 'walk the below-days in date order; a below-day less than ' + R.rule.gap + ' calendar days after the previous below-day joins its stretch, ' + R.rule.gap + ' or more starts a new one.'],
      ['Finished or not', 'the last stretch is today’s run, not a bear, while its last below-day is less than ' + R.rule.gap + ' days before the data’s last day; every other stretch is finished.'],
      ['Bear', 'a finished stretch with at least ' + R.rule.bear + ' below-days; finished stretches with fewer are listed under the table (' + (R.short.length ? R.short.length : 'none so far') + ').'],
      ['Columns', 'days below = the number of below-days, not the calendar span; lowest = the smallest CapMVRVCur in the stretch (the first date on a tie); days to that low = calendar days from the first below-day.'],
      ['Later price', 'n = the number of below-days in today’s run (' + R.today.days + '); d = the bear’s n-th below-day; “' + R.rule.after.join(', ') + ' days later” = PriceUSD(d + k) ÷ PriceUSD(d) with k in calendar days. Blank (—) when n = 0, when the bear has fewer than n below-days, or when d + k is after ' + R.data_end + '.'],
      ['Notes', 'a gap of ' + R.rule.note_gap + ' days or more between two below-days inside a bear is named under the table. In the “Now” row, days so far = n and days to the low = calendar days from the run’s first below-day (rule 12 in build_params.py).']
    ].concat(R.bears.filter(function (b) { return b.gap >= R.rule.note_gap; }).map(function (b) {
      return ['Joining rule', 'the zoo’s rules file (PROTOCOL.md, its realized-price line) joins stretches less than 120 days apart, which counts ' + (b.days - b.gap_then) + ' days for the bear this table calls ' + b.name + '; this table joins those less than ' +
        R.rule.gap + ' days apart, which gives ' + b.days + ' (it adds the ' + b.gap_then + ' days from ' + b.gap_from + ').'];
    })));
  }

  /* ---------- growth calculator (inputs never leave the page: no URL, no storage, no requests). Valid inputs also become the starting point
     of every growth figure on the page (S.own, renderGrowth) ---------- */
  function parsePrice(v) { var t = String(v).replace(/[\s$,]/g, ''); if (!/^(\d+\.?\d*|\.\d+)$/.test(t)) return NaN; var x = parseFloat(t); return x > 0 ? x : NaN; }
  function calcBase() {     // today's price as the forecast uses it: the live price, or the last daily close it starts from
    if (S.calc) return { v: Math.pow(10, S.calc.D.y[S.calc.t]), day: F.dayAt(S.calc.D, S.calc.t) };
    if (S.spot) return { v: S.spot, day: F.parse(utcToday()) };
    return null;
  }
  function spanText(end, paid, days) {
    var tot = pcs(end / paid - 1), yr = pcs(yearly(end, paid, days));
    if (days >= YEAR) return tot + ' in total, or ' + yr + ' a year.';
    return tot + ' in total over ' + days + (days === 1 ? ' day' : ' days') + '. As a yearly rate, that pace would come to ' + yr + ' a year.';
  }
  function renderCalc() { S.own = null; calcText(); renderGrowth(); }
  function calcText() {
    var box = $('cdate'), inside = S.dating || document.activeElement === box, today = utcToday(), ps = $('cprice').value, ds = box.value, msg = S.cuse, paid = parsePrice(ps), base = null, start = null;
    /* Chrome redraws a date box whenever its max is written, even with the same day, and a half-typed year is lost (typing 10, 11, 2025 used to
       fail). So max is written only when the UTC day has changed, and never while the reader is in the box (S.dating, because for the instant
       Chrome hops from the month to the day, or to the year, no element has the focus) */
    if (!inside && box.max !== today) box.max = today;
    $('cclear').hidden = !ps && !ds;
    $('cuse').disabled = !/^[1-9]\d{3}-\d\d-\d\d$/.test(ds);      // it needs a date first
    if (inside && ds.charAt(0) === '0') ds = '';      // the year is being typed (after "20" the box holds the year 20): no date yet, and nothing to say about it
    if (!msg && !ps.trim() && !ds) { show('cmsg', ''); $('cout').hidden = true; return; }
    if (!msg) {
      if (!ps.trim()) msg = MSG.price;
      else if (isNaN(paid)) msg = MSG.priceBad;
      else if (!/^\d{4}-\d\d-\d\d$/.test(ds)) msg = MSG.date;
      else if (ds < FIRST_PRICE) msg = MSG.early;
      else if (!(base = calcBase())) msg = MSG.noPrice;
      else if ((start = F.parse(ds)) >= base.day) msg = MSG.late(fmtDate(base.day));
    }
    show('cmsg', msg); $('cout').hidden = !!msg;
    if (msg) return;
    S.own = { v: paid, day: start };          // from here on the growth figures count from these (renderGrowth)
    var days = Math.round((base.day - start) / DAY), L = S.last, fut;
    $('cnow').textContent = 'From ' + fmtDate(start) + ' to today’s price (' + whole(base.v) + ' on ' + fmtDate(base.day) + '): ' + spanText(base.v, paid, days);
    if (L && S.calc && !(L.stays && L.lo === null)) {
      var fd = Math.round((L.target - start) / DAY), yr = function (v) { return pcs(yearly(v, paid, fd)); }, ch = function (v) { return pcs(v / paid - 1); };
      var head = 'If the forecast comes true (' + L.mid + ' on ' + fmtDate(L.target) + '): ';
      if (L.stays) fut = 'If bitcoin lands in the ' + (L.half ? '50% range' : 'forecast range') + ' on ' + fmtDate(L.target) + ': ' + growth(L.lead, paid, fd) + (fd >= YEAR ? ' a year' : ' in total over ' + fd + ' days') + ' from ' + fmtDate(start) +
        (L.half ? ' (' + L.wide + ': ' + growth([L.lo, L.hi], paid, fd) + (fd >= YEAR ? ' a year' : '') + ')' : '') + '.';
      else if (fd >= YEAR) fut = head + yr(L.p) + ' a year from ' + fmtDate(start) + (L.lo !== null ? ' (' + L.wide + ': ' + yr(L.lo) + ' to ' + yr(L.hi) + ' a year).' : '.');
      else fut = head + ch(L.p) + ' in total over ' + fd + ' days from ' + fmtDate(start) + (L.lo !== null ? ' (' + L.wide + ': ' + ch(L.lo) + ' to ' + ch(L.hi) + ')' : '') +
        '. As a yearly rate, that pace would come to ' + yr(L.p) + ' a year.';
    } else fut = 'There is no forecast for this length of time right now, so there is no growth rate to its target date.';
    $('cfut').textContent = fut;
  }
  function usePrice() {
    var ds = $('cdate').value, row = null, i;
    S.cuse = ''; S.now = false;
    if (!/^\d{4}-\d\d-\d\d$/.test(ds)) S.cuse = MSG.useDate;
    else if (!S.rows) S.cuse = MSG.useHist;
    else {
      for (i = S.rows.length - 1; i >= 0; i--) if (S.rows[i].time.slice(0, 10) === ds) { row = S.rows[i]; break; }
      var v = row ? Number(row.PriceUSD) : NaN;
      if (v > 0) $('cprice').value = v.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
      else S.cuse = MSG.useNone(fmtDate(F.parse(FIRST_PRICE)), fmtDate(F.parse(S.rows[S.rows.length - 1].time.slice(0, 10))));
    }
    renderCalc();
  }
  function setupCalc() {
    [['cprice', 'input'], ['cdate', 'input'], ['cdate', 'change']].forEach(function (x) { $(x[0]).addEventListener(x[1], function () { S.cuse = ''; S.now = false; if (dropOldSpot()) safeRender(); else renderCalc(); }); });
    $('cdate').addEventListener('focus', function () { S.dating = true; });
    // the box was left, perhaps with the year unfinished: the message under it then says what is needed. A moment later, so the message can't push "Clear them" away mid-click
    $('cdate').addEventListener('blur', function () { S.dating = false; setTimeout(renderCalc, 250); });
    $('cuse').addEventListener('click', usePrice);
    $('cclear').addEventListener('click', clearCalc);
    $('gbtn').addEventListener('click', function () {      // under the card: count from the reader's own price again, or open the calculator at its first empty box
      if (S.own) { S.now = false; renderGrowth(); $('ownbtn').focus({ preventScroll: true }); return; }
      $('calc').open = true;
      var x = $(isNaN(parsePrice($('cprice').value)) ? 'cprice' : 'cdate');
      x.focus({ preventScroll: true }); $('calc').scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
    $('ownbtn').addEventListener('click', function () { S.now = true; renderGrowth(); $('gbtn').focus({ preventScroll: true }); });
  }
  function clearCalc() { $('cprice').value = ''; $('cdate').value = ''; S.cuse = ''; S.now = false; renderCalc(); }
  function chosenText() { return 'The methods and test scores were chosen using prices through ' + fmtDate(F.parse(S.P.data_end)) + ' (UTC).'; }
  function noForecast() {
    var nolive = S.why === 'nolive', ends = S.lastDay ? fmtDate(S.lastDay) + ' (UTC)' : '';
    $('when').textContent = nolive ? 'No forecast right now' : 'Price history unavailable right now';
    $('fc').textContent = '—'; $('fc').className = 'price';
    show('range', (nolive ? 'The live price did not load and the daily price history ends ' + ends + ', so there is no forecast to show.'
      : 'There is no forecast until it loads' + (S.why === 'stale' ? ' (the latest daily data ends ' + ends + ')' : '') + '.') + ' The page keeps trying.');
    ['held', 'recent', 'plain', 'note', 'others'].forEach(function (id) { show(id, ''); });
    $('hist').textContent = (S.rows ? 'Price history from ' + S.histSrc + ' ends ' + ends + '. ' : 'The price history did not load from Coin Metrics. ') + CHECKS;
    $('chart').textContent = ''; $('chart').dataset.w = ''; CH = null; show('chartnote', '');
  }
  /* the 20-year row: the frozen sentences of its spec (params.y20.text, slots filled by build_params.py), with the two live
     slots filled from today's trend line: {matched middle} in dollars, {k} to one significant figure ("about 5") */
  /* the card's short record line: the same rule at every length, weak or strong */
  function recentLine(e, name) {
    var r = e.recent, s = S.P.front.since;
    if (!r || !r.n) return '';
    var t = 'Recent record: the ' + name + ' held in ' + pct(r.kind === 'last' ? r.held / r.n : r.held) + ' of the cases';
    return t + (r.kind === 'last' ? '.' : ' since ' + fmtDate(F.parse(r.from)) + (s.from === r.from && s.change < 0 ? ', as bitcoin fell ' + pct(-s.change) : '') + '.');
  }
  /* fine print, "Past tests at this length, in full": what the card and the short table leave out, for the chosen length (v = today's figures, null without a forecast) */
  function renderFull(e, z, pid, v) {
    var h = String(z.d), FR = S.P.front, c = FR.counts[h], L = S.P.zoo && S.P.zoo.lengths[h], U = FR.updown.lengths[h], id = function (i) { return i.replace(/_/g, '-'); };
    $('fh').textContent = 'Past tests at this length, in full: ' + z.label;
    if (c) {
      var low = c.lower, LO = FR.proof.left_out, out = FR.left_out[h], ol = out.filter(function (x) { return x.bin === 'lower'; }), on = ol.map(function (x) { return x.n; }).filter(function (n, i, a) { return a.indexOf(n) === i; }),
        mine = L.parts.filter(function (x) { return PART[x.id] && !out.concat([{ id: L.shipped }]).some(function (y) { return y.id === x.id; }); }).map(function (x) { return PART[x.id]; });      // public models in the count that this method also uses
      show('fcount', 'How the count works: ' + c.of + ' other models and indicators gave a forecast at ' + z.label + ', and this method’s score was better than ' + c.better + ' of theirs, close calls included: ' + c.clear + ' did clearly worse' +
        (c.close ? ' and ' + c.close + (c.close === 1 ? ' was' : ' were') + ' too close to call' : '') + '. ' + (low.length ? low.length + ' scored lower (better): ' + and(low) + '. ' : 'None scored lower (better). ') +
        'Each is compared on the test dates it shares with this method, so one with shorter data has fewer. The count holds published models, and public indicators run through this project’s correction rule' + (mine.length ? '; ' + (mine.length === 1 ? 'one published model in it, ' : 'some published models in it, ') + and(mine) + (mine.length === 1 ? ', is also a part' : ', are also parts') + ' of this method' : '') + '. It leaves out ' + and(LO.rules) + ', rules this project wrote, and ' +
        Object.keys(LO.method).map(function (i) { return id(i) + ', this page’s own method at ' + and(LO.method[i].map(labelOf)); }).join('; ') +
        (!out.length ? '' : ol.length ? '. Of these, ' + and(ol.map(function (x) { return id(x.id); })) + ' scored lower (better) here, on ' + on.join(' and ') + ' test dates' + (ol.length > 1 ? ' each' : '') : '. None of these scored lower here') + '.' +
        (!L.decided ? ' No comparison is decided at this length: the tests cover too few separate stretches (' + num(L.eff_blocks) + ' blocks of test dates, and 8 are needed)' + (low.length ? ', so the method stays, by the rule set before the tests' : '') + '.' : ''));
    } else show('fcount', e.text ? 'No 20-year test exists. The short section above gives the count for this same method at 10 years.' : '');
    show('fmid', pid === 'NAIVE' ? (line(z.d, 'range') || STAYS) + (U ? ' The close was higher ' + z.label + ' later on ' + pc1(U.up) + ' of days and lower on ' + pc1(U.down) + ', over ' + U.n.toLocaleString('en-US') + ' start days since ' + fmtDate(F.parse(S.P.front.updown.from)) +
      ' (about ' + Math.round(U.separate).toLocaleString('en-US') + ' separate stretches; close to close). The middle stays at today’s price because no method that moved it scored better by enough to pass the rule in use when the method was chosen.' : '') : '');
    show('fchg', v && z.d <= 90 ? changeText(v.p, v.lo, v.hi, v.base, wide(e)) + '.' : '');
    show('fheld', heldText(e, z));
    show('frec', recentText(e, wide(e)) || (e.text || e.coverage_kind !== 'measured' ? '' : 'Recent record: no ' + unit(z) + ' test started since ' + fmtDate(F.parse(S.P.front.since.from)) + ' had finished by ' + fmtDate(F.parse(S.P.data_end)) + '.'));
    var G = S.P.front.replay[String(z.d)], over = G && e.model === 'B_ENS' && G.gap_left < 0;   // rule 19: past gaps ended on the other side of the curve
    show('fmeth', 'The method in one line: ' + NAMES[e.model] + (over ? ' At ' + z.label + ', past gaps have on average ended on the other side of the curve, by ' + pct(-G.gap_left) + ' of their size, so that half of the forecast goes past the curve by the same share.' : ''));
    show('foth', z.d === (S.P.y20 && S.P.y20.h) ? othersText() : '');
  }
  function heldText(e, z) {
    if (e.text) return '';
    if (e.coverage_kind === 'measured' && typeof e.coverage === 'number') {
      var q = e.tails, m = q ? q.below + q.above : 0, side = m >= 10 && q.below >= 0.9 * m ? 'below' : m >= 10 && q.above >= 0.9 * m ? 'above' : '';
      return (e.half ? 'The ' + wide(e) : 'This range') + ' held in ' + pct(e.coverage) + ' of ' + e.coverage_n.toLocaleString('en-US') + ' weekly tests on past dates.' +
        (side ? ' The misses were ' + (q[side] === m ? 'all' : 'nearly all') + ' prices ' + side + ' the range (' + q[side] + ' of ' + m + ').' : '');
    }
    return 'This range spans the middle 80% of this method’s errors on ' + e.chosen_origins.toLocaleString('en-US') + ' past ' + unit(z) + ' tests.';
  }
  function recentText(e, name) {
    var r = e.recent;
    if (!r || !r.n) return '';
    if (r.kind === 'last') {
      var m = r.n - r.held, tail = '';
      if (m > 0 && r.below === m) tail = m === 1 ? '; the miss was a price below the range' : '; the ' + m + ' misses were prices below the range';
      else if (m > 0 && r.above === m) tail = m === 1 ? '; the miss was a price above the range' : '; the ' + m + ' misses were prices above the range';
      else if (m > 0) tail = '; ' + r.below + ' missed below and ' + r.above + ' above';
      return 'Recent record: of the last ' + r.n + ' finished tests (started ' + fmtDate(F.parse(r.first)) + ' to ' + fmtDate(F.parse(r.last)) +
        '), the ' + name + ' held in ' + r.held + tail + '. The forecast came in above the real price in ' + r.high + ' of the ' + r.n + '.';
    }
    var miss = r.n - Math.round(r.held * r.n), t2 = '';
    if (miss > 0 && r.below === miss) t2 = '; in the rest, prices fell below the range';
    else if (miss > 0 && r.above === miss) t2 = '; in the rest, prices rose above the range';
    else if (miss > 0 && r.below * 3 >= miss * 2) t2 = '; most misses were prices falling below the range';
    else if (miss > 0 && r.above * 3 >= miss * 2) t2 = '; most misses were prices rising above the range';
    return 'Recent record since ' + fmtDate(F.parse(r.from)) + ': ' + (name === 'range' ? '' : 'the ' + name + ' ') + 'held in ' + pct(r.held) + ' of ' + r.n + ' tests' + t2 + '.';
  }
  /* 5 and 10 years: why the range reaches further one way than the other (its ends come from this forecast's own past misses) */
  function leanText(e, z) {
    if (S.h < LEAD || e.text) return '';
    var lo = -e.band_log10[0], hi = e.band_log10[1];
    if (e.ran_high && lo > hi) return ' The range reaches lower because the price ended below this forecast in ' + pct(e.high) + ' of past ' + unit(z) + ' tests.';
    if (!e.ran_high && hi > 1.5 * lo) return ' The range reaches higher because, in past ' + unit(z) + ' tests, bitcoin’s biggest surprises were on the upside.';
    return '';
  }
  /* rival models at this length (build_params.py rule 13): counts, bins, the rivals that scored lower (named), parts of ours */
  var PART = { B_LINE: 'the block-clock trend line', C_LINE: 'the long-run trend line', CYCLE_REPEAT: 'Cycle Repeat' };
  function renderZoo(z) {
    var Z = S.P.zoo, L = Z && Z.lengths[String(z.d)];
    if (!L) { rich('tblzoo', []); return; }
    var kept = line(z.d, 'kept') || KEPT;
    if (kept === KEPT_DVOL && !(L.lower.length === 1 && L.lower[0].id === 'DVOL' && L.lower[0].ci90[1] > 0)) throw new Error('the rival line no longer fits the results at ' + z.label);
    if ((kept === KEPT_ONE || kept === KEPT_TWO) && !(L.lower.length === (kept === KEPT_ONE ? 1 : 2) && L.lower.every(function (r) { return r.ci90[1] > 0; }))) throw new Error('the rival line no longer fits the results at ' + z.label);
    var lo = L.lower, n = lo.length, t = 'Against other public models at this length: ' +
      (L.decided ? L.counted + ' counted, ' + L.worse + ' clearly worse, ' + L.tied + ' too close to call, and ' : (L.worse + L.tied) + ' scored worse and ') +
      (n ? n + ' scored lower: ' + rivals(lo) + '. ' + kept : 'none scored lower.');
    var parts = L.parts.filter(function (x) { return PART[x.id] && x.id !== L.shipped; });   // not the method itself (5 and 10 years: B-LINE)
    if (parts.length) t += ' Parts of this method, scored alone and not counted: ' + and(parts.map(function (x) { return PART[x.id] + ' (' + BIN[x.bin] + ')'; })) + '.';
    rich('tblzoo', [t + ' Full results: ', { a: 'method/zoo/RESULTS.md', href: Z.results_url }, '.']);
  }
  /* the short section on the page: one sentence, at most three rows, one line on how to read the score */
  function renderTests(sp, z) {
    var e = sp.entry, sc = e.scorecard, h = String(z.d), c = S.P.front.counts[h], tb = $('stbl');
    var said = function (x, noun) { return (x.better === x.of ? 'all ' + x.of : x.better + ' of the ' + x.of) + ' other ' + noun; };
    tb.textContent = ''; tb.hidden = !sc;
    if (!sc) {
      show('sline', 'Bitcoin is too young for a 20-year test. At 10 years, this method was more accurate than ' + said(S.P.front.counts['3652'], 'models we tested.')); show('snote', '');
      if (S.P.long.horizons['3652'].model !== e.model) throw new Error('the 20-year method is not the 10-year one');
      return;
    }
    var K = S.P.front.known[h], n = sc.kind === 'near' ? sc.tests : K.n;
    show('sline', 'We went back to ' + n.toLocaleString('en-US') + ' past dates and made a ' + unit(z) + ' forecast from each one, without looking at any later prices. Then we checked the real price ' + z.label + ' later. This page’s forecast ' +
      (sc.kind === 'near' ? 'scored better' : 'was more accurate') + ' than ' + said(c, 'models and indicators we tested this way.'));
    if (sc.kind === 'near') {                       // how much worse each comparison's score is than this method's
      var me = sc.rows[0], rs = [['RW_PLAIN', 'Range from all past ' + unit(z) + ' moves'], ['CYCLE_REPEAT', KNOWN.CYCLE_REPEAT]].map(function (x) {
        return [sc.rows.filter(function (r) { return r !== me && r.id === x[0]; })[0], x[1]]; }).filter(function (x) { return x[0]; });
      if (rs.some(function (x) { return x[0].score <= me.score; })) throw new Error('a comparison scores better than this method');
      grid('stbl', ['Model', 'Score compared with ours'], rs.map(function (x) { return [x[1], pct(x[0].score / me.score - 1) + ' worse']; }));
      show('snote', 'A good range is narrow and still catches the real price. The score counts both.');
    } else {                                        // 6 months to 10 years: the typical miss as a percentage, best first
      var off = function (m) { return Math.round(100 * (m - 1)).toLocaleString('en-US') + '%'; };
      grid('stbl', ['Model', 'Typically off by'], [['This page’s forecast', off(K.ours)]].concat(K.rows.map(function (r) { return [KNOWN[r.id], off(r.miss)]; })));
      show('snote', 'Smaller is better. “Off by ' + off(K.ours) + '” means that in half of the tests, the forecast and the real price were ' + off(K.ours) + ' apart or less.');
      var me1 = tb.tBodies[0].rows[0]; me1.className = 'me';
      // the badge needs both: no tested model had a lower error (front.counts covers all of them, not only the rows shown), and no row shown beats ours
      if (c.lower.length === 0 && c.better === c.of && K.rows.every(function (r) { return K.ours <= r.miss; })) {
        var best = document.createElement('span'); best.className = 'best'; best.textContent = 'Most accurate';
        me1.cells[0].append(' ', best);
      }
    }
    [].forEach.call(tb.rows, function (r) { [].forEach.call(r.cells, function (x, j) { if (j) x.className = 'n'; }); });
  }
  var KNOWN = { C_LINE: 'Power law', CYCLE_REPEAT: 'Cycle Repeat (replays the last four years)', RAINBOW_2014: 'Rainbow chart (2014 original)' };
  function renderTable(sp, z, pid) {
    var tb = $('tbl'), sc = sp.entry.scorecard, e = sp.entry, notes = [];
    tb.textContent = '';
    renderZoo(z);
    if (!sc || !sc.rows || !sc.rows.length) {
      tb.insertRow().insertCell().textContent = 'No test scores for this length of time.';
      ['tblcap', 'tblnote', 'tblpick'].forEach(function (id) { show(id, ''); });
      $('tblmiss').hidden = true;                 // the typical-miss explainer only where there are scores
      return;
    }
    $('tblmiss').hidden = false;
    var head = tb.createTHead().insertRow(), body = tb.createTBody();
    function th(text, cls) { var x = document.createElement('th'); x.textContent = text; if (cls) x.className = cls; head.appendChild(x); }
    function name(r, i) {
      if (sc.kind === 'near' ? i === 0 : r.role === 'this') return 'This method' + (F.RANGE_POINT[r.id] === 'NAIVE' ? ' (price stays put)' : '');
      if (e.first_method === r.id) return 'First method (until ' + fmtDate(F.parse(e.adopted)) + ')';
      return (r.role === 'runner_up' ? 'Runner-up: ' : '') + ROWNAME[r.id];
    }
    function mult(v, d) { return typeof v === 'number' ? '×' + (v >= 10 ? v.toFixed(0) : v.toFixed(d)) : '—'; }
    th('');
    if (sc.kind === 'near') {
      th('Range score', 'n'); th('Range held', 'n'); th('Typical miss', 'n');
      var ds = places(sc.rows.map(function (r) { return r.score; }), 3, 4), dm = places(sc.rows.map(function (r) { return r.miss; }), 2, 4);
      sc.rows.forEach(function (r, i) {
        var tr = body.insertRow(); if (i === 0) tr.className = 'me';
        tr.insertCell().textContent = name(r, i);
        [r.score.toFixed(ds), pct(r.held), mult(r.miss, dm)].forEach(function (v) { var td = tr.insertCell(); td.className = 'n'; td.textContent = v; });
      });
      show('tblcap', 'All on the ' + sc.tests.toLocaleString('en-US') + ' weekly tests since ' + fmtDate(F.parse(sc.from)) +
        '. Range score: how wide the range was, plus a heavy charge whenever the price ended up outside it; lower is better.');
      var U = S.P.update && S.P.update.lengths[String(z.d)];
      if (U) show('tblpick', 'This method replaced the first one on ' + fmtDate(F.parse(e.adopted)) + ': on the same tests, its range score is ' + pc1(-U.share) + ' better.');
      else show('tblpick', 'The method for this length of time was picked on the range score, using the tests since ' + sc.from.slice(0, 4) +
        '. “' + ROWNAME.RW_VOL + '” is the default, and another method in this table replaces it when it scores better by more than chance would explain.');
    } else {
      sc.periods.forEach(function (p) { th('Since ' + p.from.slice(0, 4), 'n'); });
      var all = []; sc.rows.forEach(function (r) { r.miss.forEach(function (v) { if (typeof v === 'number' && v < 10) all.push(v); }); });
      var d = places(all, 2, 3);
      sc.rows.forEach(function (r, i) {
        var tr = body.insertRow(); if (r.role === 'this') tr.className = 'me';
        tr.insertCell().textContent = name(r, i);
        r.miss.forEach(function (v) { var td = tr.insertCell(); td.className = 'n'; td.textContent = mult(v, d); });
      });
      if (sc.rows.some(function (r) { return r.miss.some(function (v) { return typeof v !== 'number'; }); })) notes.push('— not tested in that period.');
      if (!sc.rows.some(function (r) { return r.id === 'CYCLE_REPEAT'; })) notes.push('Cycle Repeat is left out: it replays the last halving cycle, which is shorter than this length.');
      (e.excluded_better || []).forEach(function (x) {
        notes.push(ROWNAME[x.id] + ' scored ×' + x.miss.toFixed(2) + ' against this method’s ×' + x.winner_miss.toFixed(2) + ' on ' + x.n + ' of the ' + x.of +
          ' test dates, but it could not be used: the rule fixed before the tests requires a method to work on every test date, and it lacked enough history on ' +
          (x.of - x.n === 1 ? 'one (' + fmtDate(F.parse(x.missing_from)) + ')' : (x.of - x.n) + ' of them') + '.');
      });
      show('tblcap', '');
      show('tblpick', 'The method for this length of time was picked on the typical miss, using the tests since ' + e.chosen_on.slice(0, 4) + '.');
    }
    show('tblnote', notes.join(' '));
  }

  /* ---------- chart (inline SVG, price on a ratio scale so equal steps are equal % moves) ---------- */
  var NS = 'http://www.w3.org/2000/svg';
  function el(tag, attrs, parent, text) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text !== undefined) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function yTicks(lo, hi) {
    var sets = [[1], [1, 3], [1, 2, 5], [1, 1.5, 2, 3, 5, 7], [1, 1.2, 1.4, 1.6, 1.8, 2, 2.5, 3, 3.5, 4, 4.5, 5, 6, 7, 8, 9]], out = [];
    for (var s = 0; s < sets.length; s++) {
      out = [];
      for (var k = Math.floor(lo) - 1; k <= Math.ceil(hi); k++) sets[s].forEach(function (m) { var v = Math.log10(m) + k; if (v >= lo && v <= hi) out.push(v); });
      if (out.length >= 3) break;
    }
    return out;
  }
  function xTicks(x0, x1, maxN) {
    var span = (x1 - x0) / DAY, out = [], d0 = new Date(x0), y, m, step, ms;
    if (span > 700) {
      var steps = [1, 2, 5, 10];
      for (var i = 0; i < steps.length; i++) { step = steps[i]; if (span / 365.25 / step <= maxN) break; }
      for (y = d0.getUTCFullYear() + 1; (ms = Date.UTC(y, 0, 1)) <= x1; y++) if (y % step === 0) out.push([ms, String(y)]);
    } else {
      var ms_ = [1, 2, 3, 6];
      for (var j = 0; j < ms_.length; j++) { step = ms_[j]; if (span / 30.4 / step <= maxN) break; }
      y = d0.getUTCFullYear(); m = d0.getUTCMonth() + 1;
      for (; (ms = Date.UTC(y, m, 1)) <= x1; m++) {
        var dt = new Date(ms), mm = dt.getUTCMonth();
        if (mm % step === 0) out.push([ms, mm === 0 ? String(dt.getUTCFullYear()) : dt.toLocaleDateString('en-US', { month: 'short', timeZone: 'UTC' })]);
      }
    }
    return out;
  }
  /* lead (5 and 10 years): the trend line as its own series through past and future, and only the dot and whisker at the target
     date (no path from today's price, no wedge). Otherwise: the dashed forecast path and, around it, the shaded range from today's price. */
  function drawChart(C, sp, f, z, target, lead) {
    var box = $('chart'), W = Math.max(280, Math.round(box.clientWidth || 600)), H = W < 520 ? 226 : Math.min(420, Math.round(W * 0.54));
    var L = W < 520 ? 44 : 50, R = f.lo === null ? 14 : 56, T = 20, B = 26, D = C.D, t = C.t, origin = F.dayAt(D, t), kind = sp.entry.trend;
    var i0 = Math.max(0, t - z.hist), fut = Math.max(S.h, 0.08 * z.hist), x0 = F.dayAt(D, i0), x1 = origin + fut * 1.04 * DAY;
    var path = f.point === null || lead ? [] : pathFor(C.c, sp.spec.model, S.h);
    var step = Math.max(1, Math.floor((t - i0) / (W * 1.5))), trend = [], lo = Infinity, hi = -Infinity, i, j;
    if (lead && kind) {
      for (i = i0; i <= t; i += step) trend.push([F.dayAt(D, i), F.trendPast(C.c, kind, i)]);
      var sEnd = Math.round(fut * 1.04);
      for (j = 0; j <= 80; j++) { var s = Math.round(sEnd * j / 80), v = F.trendAhead(C.c, kind, s); if (v !== null) trend.push([origin + s * DAY, v]); }
    }
    for (i = i0; i <= t; i++) { if (D.y[i] < lo) lo = D.y[i]; if (D.y[i] > hi) hi = D.y[i]; }
    path.concat(trend).forEach(function (p) { lo = Math.min(lo, p[1]); hi = Math.max(hi, p[1]); });
    if (f.lo !== null) { lo = Math.min(lo, f.lo); hi = Math.max(hi, f.hi); }
    /* the shaded ranges: the tested ends at the target date, closing in on today's price along the forecast line (the gap to the line grows with the square root of time) */
    var way = [[0, D.y[t]]].concat(path), edge = function (end) { return way.map(function (p) { return [origin + p[0] * DAY, p[1] + (end - f.point) * Math.sqrt(p[0] / S.h)]; }); };
    var fans = lead || f.lo === null ? [] : [['g-band', f.lo, f.hi]].concat(f.lo50 === null ? [] : [['g-band2', f.lo50, f.hi50]]).map(function (b) { return { cls: b[0], pts: edge(b[2]).concat(edge(b[1]).reverse()) }; });
    fans.forEach(function (b) { b.pts.forEach(function (p) { lo = Math.min(lo, p[1]); hi = Math.max(hi, p[1]); }); });
    var pad = Math.max(0.02, (hi - lo) * 0.06); lo -= pad; hi += pad;
    var X = function (ms) { return L + (ms - x0) / (x1 - x0) * (W - L - R); }, Y = function (v) { return T + (hi - v) / (hi - lo) * (H - T - B); };
    var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, role: 'img', 'aria-label': 'Bitcoin price on a log scale, and the forecast for ' + z.label + ', ' + fmtDate(target) +
      (f.point === null ? '' : ': ' + money(Math.pow(10, f.point), 3)) + (f.lo === null ? '' : ', range ' + money(Math.pow(10, f.lo), 3) + ' to ' + money(Math.pow(10, f.hi), 3)) });
    yTicks(lo, hi).forEach(function (v) {
      el('line', { x1: L, x2: W - R, y1: Y(v).toFixed(1), y2: Y(v).toFixed(1), 'class': 'g-grid' }, svg);
      el('text', { x: L - 6, y: (Y(v) + 4).toFixed(1), 'text-anchor': 'end' }, svg, short(Math.pow(10, v)));
    });
    xTicks(x0, x1, W < 520 ? 5 : 8).forEach(function (q) {
      var x = X(q[0]); if (x < L + 14 || x > W - 14) return;
      el('line', { x1: x.toFixed(1), x2: x.toFixed(1), y1: H - B, y2: H - B + 4, 'class': 'g-grid' }, svg);
      el('text', { x: x.toFixed(1), y: H - 8, 'text-anchor': 'middle' }, svg, q[1]);
    });
    var tx = X(origin), tgx = X(target), pt = function (q) { return X(q[0]).toFixed(1) + ',' + Y(q[1]).toFixed(1); };
    el('line', { x1: tx.toFixed(1), x2: tx.toFixed(1), y1: T - 6, y2: H - B, 'class': 'g-today' }, svg);
    el('text', { x: (tx - 4).toFixed(1), y: T - 8 + 12, 'text-anchor': 'end' }, svg, 'Today');
    fans.forEach(function (b) { el('polygon', { points: b.pts.map(pt).join(' '), 'class': b.cls }, svg); });
    if (trend.length) el('polyline', { points: trend.map(pt).join(' '), 'class': 'g-trend' }, svg);
    var pts = [];
    for (i = i0; i <= t; i += step) pts.push(pt([F.dayAt(D, i), D.y[i]]));
    if ((t - i0) % step) pts.push(pt([origin, D.y[t]]));
    el('polyline', { points: pts.join(' '), 'class': 'g-price' }, svg);
    if (path.length) el('polyline', { points: [pt([origin, D.y[t]])].concat(path.map(function (p) { return pt([origin + p[0] * DAY, p[1]]); })).join(' '), 'class': 'g-fc' }, svg);
    if (f.lo !== null) {
      el('line', { x1: tgx.toFixed(1), x2: tgx.toFixed(1), y1: Y(f.hi).toFixed(1), y2: Y(f.lo).toFixed(1), 'class': 'g-whisk' }, svg);
      [f.lo, f.hi].forEach(function (v) { el('line', { x1: (tgx - 5).toFixed(1), x2: (tgx + 5).toFixed(1), y1: Y(v).toFixed(1), y2: Y(v).toFixed(1), 'class': 'g-whisk' }, svg); });
    }
    if (f.point !== null && F.RANGE_POINT[sp.spec.model] !== 'NAIVE') el('circle', { cx: tgx.toFixed(1), cy: Y(f.point).toFixed(1), r: 5, 'class': 'g-dot' }, svg);
    endLabels(svg, sp, f, tgx + 9, Y, T + 4, H - B - 2);
    box.textContent = ''; box.appendChild(svg); box.dataset.w = W;
    CH = { svg: svg, X: X, Y: Y, W: W, T: T, L: L, base: H - B, x0: x0, x1: x1, origin: origin, target: target, i0: i0, t: t, D: D, f: f, path: [[0, D.y[t]]].concat(path), kind: lead ? kind : '',
      c: C.c, lab: sp.entry.range_label || 'Likely range', stays: F.RANGE_POINT[sp.spec.model] === 'NAIVE', at: null };
  }
  /* the prices at the target date, printed at the end of the chart: top and bottom of the range, the forecast, and the 50% range where there is one.
     Labels that would touch are moved apart; none leaves the plot */
  function endLabels(svg, sp, f, x, Y, top, bottom) {
    if (f.lo === null) return;
    var ls = [[f.hi, ''], [f.lo, '']];
    if (F.RANGE_POINT[sp.spec.model] !== 'NAIVE') ls.push([f.point, ' m']);
    if (f.lo50 !== null) ls.push([f.hi50, ' q'], [f.lo50, ' q']);
    ls = ls.map(function (l) { return { y: Y(l[0]), v: l[0], c: l[1] }; }).sort(function (a, b) { return a.y - b.y; });
    var gap = 14, i;
    for (i = 1; i < ls.length; i++) ls[i].y = Math.max(ls[i].y, ls[i - 1].y + gap);
    for (i = ls.length - 1; i >= 0; i--) ls[i].y = Math.min(ls[i].y, i === ls.length - 1 ? bottom : ls[i + 1].y - gap);
    for (i = 0; i < ls.length; i++) ls[i].y = Math.max(ls[i].y, i ? ls[i - 1].y + gap : top);
    ls.forEach(function (l) { el('text', { x: x.toFixed(1), y: (l.y + 4).toFixed(1), 'class': 'g-end' + l.c }, svg, short(Math.pow(10, l.v))); });
  }

  /* hover, tap or arrow keys: the date and price under the pointer. It reads what drawChart drew; it computes no forecast of its own */
  var CH = null;
  function probeRead(ms) {
    var c = CH, usd = function (v) { return money(Math.pow(10, v), 3); };
    if (ms <= c.origin) {
      var i = Math.max(c.i0, Math.min(c.t, Math.round(c.t - (c.origin - ms) / DAY)));
      return { ms: F.dayAt(c.D, i), y: c.D.y[i], rows: [i === c.t ? 'Today ' + whole(Math.pow(10, c.D.y[i])) : whole(Math.pow(10, c.D.y[i]))] };
    }
    if (c.f.point === null) return null;
    if (ms > c.target || c.X(c.target) - c.X(ms) < 9) return { ms: c.target, y: c.f.point, rows: [(c.stays ? 'Today’s price ' : 'Forecast ') + usd(c.f.point)].concat(c.f.lo === null ? [] : [c.lab + ': ' + usd(c.f.lo) + ' to ' + usd(c.f.hi)]) };
    var s = (ms - c.origin) / DAY, v = null, k;
    if (c.kind) v = F.trendAhead(c.c, c.kind, Math.round(s));
    else for (k = 1; k < c.path.length; k++) if (c.path[k][0] >= s) { var a = c.path[k - 1], b = c.path[k]; v = a[1] + (b[1] - a[1]) * (s - a[0]) / (b[0] - a[0]); break; }
    return v === null ? null : { ms: ms, y: v, rows: [(c.kind ? 'Growth curve ' : c.stays ? 'Today’s price ' : 'Forecast line ') + usd(v)] };
  }
  function probe(ms) {
    probeOff();
    var q = CH && probeRead(ms); if (!q) return;
    var c = CH, x = c.X(q.ms), g = el('g', {}, c.svg), tip = document.createElement('div'), box = $('chart');
    el('line', { x1: x.toFixed(1), x2: x.toFixed(1), y1: c.T, y2: c.base, 'class': 'g-probe' }, g); el('circle', { cx: x.toFixed(1), cy: c.Y(q.y).toFixed(1), r: 4.5, 'class': 'g-dot' }, g);
    tip.className = 'tip'; tip.setAttribute('role', 'status');
    [fmtDate(q.ms)].concat(q.rows).forEach(function (t, i) { var d = document.createElement('div'); d.className = i ? '' : 'td'; d.textContent = t; tip.appendChild(d); });
    box.appendChild(tip); c.at = q.ms; c.g = g; c.tip = tip;
    var w = tip.offsetWidth, l = x > c.W / 2 ? x - 12 - w : x + 12;
    tip.style.left = Math.max(0, Math.min(c.W - w, l)) + 'px'; tip.style.top = Math.max(0, Math.min(c.base - tip.offsetHeight, c.Y(q.y) - tip.offsetHeight - 12)) + 'px';
  }
  function probeOff() { if (CH && CH.g) { CH.g.remove(); CH.tip.remove(); CH.g = CH.tip = CH.at = null; } }
  function setupProbe() {
    var box = $('chart'), down = null, msAt = function (ev) { var r = box.getBoundingClientRect(); return CH.x0 + (ev.clientX - r.left - CH.L) / (CH.X(CH.x1) - CH.L) * (CH.x1 - CH.x0); };
    box.addEventListener('pointerdown', function (ev) { down = { x: ev.clientX, y: ev.clientY, type: ev.pointerType, had: !!(CH && CH.g) }; });
    box.addEventListener('pointermove', function (ev) {      // on a touch screen only a sideways drag reads the chart, so scrolling past it stays quiet
      if (!CH || (ev.pointerType !== 'mouse' && !(down && Math.abs(ev.clientX - down.x) > 6 && Math.abs(ev.clientX - down.x) > Math.abs(ev.clientY - down.y)))) return;
      if (down) down.drag = true;
      probe(msAt(ev));
    });
    box.addEventListener('click', function (ev) { if (!CH || !down || down.type === 'mouse' || down.drag) return; if (down.had) probeOff(); else probe(msAt(ev)); });
    box.addEventListener('pointerleave', function (ev) { if (ev.pointerType === 'mouse') probeOff(); });
    box.addEventListener('focus', function () { if (CH && box.matches(':focus-visible')) probe(CH.target); });
    box.addEventListener('blur', probeOff);
    box.addEventListener('keydown', function (ev) {
      var d = ev.key === 'ArrowLeft' ? -1 : ev.key === 'ArrowRight' ? 1 : 0;
      if (!CH || !d) return;
      ev.preventDefault();
      var step = Math.max(DAY, (CH.x1 - CH.x0) / 60);
      probe(Math.max(CH.x0, Math.min(CH.target, (CH.at || CH.target) + d * step - (d < 0 && CH.at === CH.target ? 9 / (CH.X(CH.x1) - CH.L) * (CH.x1 - CH.x0) : 0))));
    });
    document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') probeOff(); });
    document.addEventListener('pointerdown', function (ev) { if (!box.contains(ev.target)) probeOff(); });
  }
  function showErr(msg) { $('err').textContent = msg; $('err').hidden = false; }
  function safeRender() {
    try { render(); renderCalc(); }
    catch (x) { showErr('Something went wrong while drawing the forecast. Please reload the page.'); if (window.console) console.error(x); }
  }

  /* ---------- start ---------- */
  function fromHash() { var h = parseInt(location.hash.slice(1), 10); return HZ.some(function (z) { return z.d === h; }) ? h : null; }
  function tick() {   // every minute: live price; price history again after an hour (5 minutes while it is missing) or a new UTC day
    if (dropOldSpot()) safeRender();
    refreshLive().then(function () {
      var due = !S.rows ? Date.now() - S.histTry >= 5 * 60000 : (Date.now() - S.histTry >= HOUR || S.histAt !== utcToday());
      return due ? loadHistory().catch(function () {}) : null;
    }).then(safeRender);
  }
  function start() {
    setupCalc(); setupProbe();
    get('params.json', 'json').then(function (P) { S.P = P; }, function () { showErr('The page settings (params.json) did not load. Please try again later.'); })
      .then(function () {
        if (!S.P) return;
        var hh = fromHash(), shown = S.P.show || [];
        if (hh && (!shown.length || shown.indexOf(String(hh)) >= 0)) S.h = hh;
        renderButtons(); renderProof(); renderCase(); renderRealized(); renderRebuild();
        return Promise.all([loadHistory().catch(function () {}), refreshLive()]).then(function () {
          safeRender();
          setInterval(tick, 60000);
          document.addEventListener('visibilitychange', function () { if (!document.hidden) tick(); });   // back from sleep or another tab: refresh at once
          addEventListener('hashchange', function () { var h2 = fromHash(); if (h2) { S.h = h2; safeRender(); } });
          if (window.ResizeObserver) new ResizeObserver(function () { var b = $('chart'); if (S.calc && Math.round(b.clientWidth) !== +b.dataset.w) safeRender(); }).observe($('chart'));
          document.body.dataset.ready = '1';
        });
      });
  }
  start();
})();
