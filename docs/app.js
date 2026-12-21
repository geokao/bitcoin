/* app.js — fetching, picker, card, scorecard and chart for the live bitcoin forecaster. All model maths is in forecaster.js.
   Sources: Coin Metrics community API (daily price + block count), Coinbase spot (backup: Kraken), mempool.space tip height
   (backup: last height + 144 per day). If the price history does not load, or ends more than 3 days ago, no forecast is shown.
   No keys, no cookies, no analytics, no storage: the growth calculator's inputs stay in the page. All dates are UTC.
   Dark colors on load whatever the system setting; the Light/Dark buttons switch for this visit only (not saved). */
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
    { d: 1826, label: '5 years', hist: 2192 }, { d: 3652, label: '10 years', hist: 2922 }];
  var LEAD = 1826;                    // from 5 years on, the card leads with the range and the chart shows the trend line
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
    RW_PLAIN: 'Price stays put, with a range taken from all past moves over the same length of time.',
    ENS_VOL: 'Trend pull and cycle echo, averaged, with a range sized to how jumpy the price has been lately.',
    PULL_VOL: 'Trend pull: the long-run trend line, with today’s gap to it closing at the pace such gaps have closed before; the range is sized to how jumpy the price has been lately.'
  };
  var ROWNAME = { NAIVE: 'Price stays put', CYCLE_REPEAT: 'Cycle Repeat (replay the last four years)', C_LINE: 'Long-run trend line',
    C_PULL: 'Trend pull', C_ENS: 'Trend pull and cycle echo', C_K75: 'Cautious trend line', B_LINE: 'Block-clock trend line',
    B_PULL: 'Block-clock trend pull', B_ENS: 'Block-clock pull and cycle echo', RW_VOL: 'Price stays put, range from recent jumpiness',
    RW_PLAIN: 'Price stays put, range from all past moves', ENS_VOL: 'Trend pull and cycle echo, jumpiness range', PULL_VOL: 'Trend pull, jumpiness range' };
  var ECHO = { C_ENS: 1, B_ENS: 1, ENS_VOL: 1 };                 // methods with a replay of the last four years in them
  var TREND = { block: ['the block-clock trend line', 'Block-clock trend line'], calendar: ['the long-run trend line', 'Long-run trend line'] };
  // the case box names the three published models it was tested against (power law = a long-run growth curve)
  var CASE_NAME = { C_LINE: 'the power law (a long-run growth curve) on calendar time', B_LINE: 'the power law on block time', CYCLE_REPEAT: 'Bitbo’s Cycle Repeat' };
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
    h: 365, calc: null, why: '', lastDay: null, key: '', last: null, cuse: '' };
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
  function pct(v) { return Math.round(v * 100) + '%'; }
  function p1(x) { return Math.abs(x).toLocaleString('en-US', { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + '%'; }
  function pc1(v) { var x = Math.round(v * 1000) / 10; return (x < 0 ? '−' : '') + p1(x); }                       // 12.3%, −4.5%
  function pcs(v) { var x = Math.round(v * 1000) / 10; return (x > 0 ? '+' : x < 0 ? '−' : '') + p1(x); }      // +12.3%, −4.5%, 0.0%
  function yearly(end, start, days) { return Math.pow(end / start, 365.25 / days) - 1; }   // compound growth per year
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
  function refreshLive() {
    var spot = get(COINBASE, 'json', true).then(function (j) { return { v: Number(j.data.amount), src: 'Coinbase' }; })
      .catch(function () { return get(KRAKEN, 'json', true).then(function (j) { var k = Object.keys(j.result)[0]; return { v: Number(j.result[k].c[0]), src: 'Kraken' }; }); })
      .then(function (r) { if (r.v > 0) { S.spot = r.v; S.spotSrc = r.src; S.spotAt = new Date(); } }).catch(function () {});
    var tip = get(TIP, 'text', true).then(function (t) { var n = parseInt(t, 10); if (n > 0) { S.tip = n; S.tipSrc = 'mempool.space'; } })
      .catch(function () { S.tip = null; S.tipSrc = ''; });
    return Promise.all([spot, tip]);
  }

  /* ---------- maths ---------- */
  /* No forecast unless it can start from today: history must end at most 3 days ago (the today rule), and without the live
     price the last daily close must be yesterday's. S.why says which condition failed. */
  function recompute() {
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
    if (n) return { entry: n, lam: P.nearterm.ewma_lambda, spec: { model: n.model, band: n.q ? { type: n.q_kind === 'return' ? 'return' : 'z', q: n.q } : null } };
    if (l) return { entry: l, lam: null, spec: { model: l.model, band: l.band_log10 ? { type: 'error', log10: l.band_log10 } : null } };
    return null;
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
      var b = document.createElement('button'); b.type = 'button'; b.textContent = z.label; b.dataset.h = z.d;
      b.setAttribute('aria-pressed', String(z.d === S.h));
      b.addEventListener('click', function () { S.h = z.d; history.replaceState(null, '', '#' + z.d); safeRender(); });
      box.appendChild(b);
    });
  }
  function renderSpot() {
    if (S.spot) {
      $('spot').textContent = whole(S.spot);
      $('spotmeta').textContent = 'live from ' + S.spotSrc + ' · updated ' + S.spotAt.toISOString().slice(11, 16) + ' UTC';
    } else if (S.calc) {
      var D = S.calc.D; $('spot').textContent = whole(D.P[S.calc.tc]);
      $('spotmeta').textContent = 'last daily close (' + fmtDate(F.dayAt(D, S.calc.tc)) + ', UTC); the live price did not load';
    } else { $('spot').textContent = '—'; $('spotmeta').textContent = 'the live price did not load'; }
  }
  function show(id, text) { $(id).textContent = text || ''; $(id).hidden = !text; }
  function legend(lead, kind, lab) {
    var box = $('legend'); box.textContent = '';
    function item(cls, text, id) {
      var s = document.createElement('span'), i = document.createElement('i'), t = document.createElement('span');
      i.className = cls; t.textContent = text; if (id) t.id = id; s.appendChild(i); s.appendChild(t); box.appendChild(s);
    }
    item('p', 'Price');
    if (lead) { item('t', TREND[kind || 'block'][1]); item('d', 'Forecast'); item('w', lab, 'lgr'); }
    else { item('f', 'Forecast'); item('r', lab, 'lgr'); }
  }
  function render() {
    [].forEach.call($('hz').children, function (b) { b.setAttribute('aria-pressed', String(+b.dataset.h === S.h)); });
    recompute(); renderSpot(); $('err').hidden = true; S.last = null; show('growth', '');
    var z = HZ.filter(function (q) { return q.d === S.h; })[0], sp = specFor(S.h), C = S.calc, card = $('card');
    if (!sp) { $('fc').textContent = '—'; return; }
    if (!NAMES[sp.spec.model]) { showErr('Unknown method in the page settings: ' + sp.spec.model); return; }
    var e = sp.entry, pid = F.RANGE_POINT[sp.spec.model] || sp.spec.model, lead = S.h >= LEAD, lab = e.range_label || 'Likely range';
    renderTable(sp, z, pid);
    $('method').textContent = 'Method: ' + NAMES[sp.spec.model];
    card.dataset.gap = ''; card.dataset.gapmin = e.gap_tested ? e.gap_tested.min.toFixed(4) : ''; card.dataset.gapmax = e.gap_tested ? e.gap_tested.max.toFixed(4) : '';
    legend(lead, e.trend, lab);
    if (!C) { noForecast(); return; }
    var D = C.D, origin = F.dayAt(D, C.t), target = origin + S.h * DAY, f = F.forecast(C.c, sp.spec, S.h, sp.lam), sig = S.h <= 90 ? 4 : 3;
    $('when').textContent = 'In ' + z.label + ': ' + fmtDate(target) + ' (UTC)';
    $('fc').className = 'price';
    if (f.point === null) {
      $('fc').textContent = '—'; $('range').textContent = 'This method cannot reach that far from today.'; show('held', '');
    } else {
      var p = Math.pow(10, f.point), rng = f.lo === null ? '' : money(Math.pow(10, f.lo), sig) + ' to ' + money(Math.pow(10, f.hi), sig);
      if (lead && rng) {
        $('fc').textContent = rng; $('fc').className = 'price rng';
        $('range').textContent = lab + '. Middle forecast: ' + money(p, sig) + '.';
      } else {
        $('fc').textContent = pid === 'NAIVE' ? whole(p) : money(p, sig);
        $('range').textContent = rng ? lab + ': ' + rng : 'No tested range for this length of time.';
      }
      show('held', heldText(e, z, f));
      var base = Math.pow(10, D.y[C.t]), lo = f.lo === null ? null : Math.pow(10, f.lo), hi = f.hi === null ? null : Math.pow(10, f.hi);
      show('growth', growthText(p, lo, hi, base));
      S.last = { p: p, lo: lo, hi: hi, target: target, label: z.label, mid: pid === 'NAIVE' && !lead ? whole(p) : money(p, sig) };
    }
    show('recent', recentText(e));
    if (e.trend) card.dataset.gap = F.trendGap(C.c, e.trend).toFixed(4);
    show('caveat', caveats(e, z, C));
    show('plain', e.naive_unbeaten ? 'No method beat simply assuming today’s price by enough to pass the rule fixed before the tests; the useful part here is the range.' : '');
    var notes = [];
    if (!C.w.provisional && !S.spot) notes.push('The live price did not load, so this forecast starts from the last daily close.');
    if (ECHO[sp.spec.model]) notes.push('Part of this method replays the last four years, so the forecast can shift a little from one day to the next.');
    show('note', notes.join(' '));
    $('hist').textContent = 'Price history: complete days through ' + fmtDate(F.dayAt(D, C.tc)) + ' (UTC), from ' + S.histSrc + '. ' +
      (C.w.provisional ? 'Today’s live price stands in for today’s close until that close is published. ' : '') + chosenText();
    drawChart(C, sp, f, z, target, lead);
  }
  /* 1 year and longer: yearly growth, (target / today's price)^(365.25 / days) - 1; shorter: the plain change (a yearly rate
     from a day or a month would mislead) */
  function growthText(p, lo, hi, base) {
    if (S.h >= 365) {
      var g = function (v) { return pc1(yearly(v, base, S.h)); };
      return 'Yearly growth from today’s price: ' + g(p) + ' a year' + (lo !== null ? ' (range: ' + g(lo) + ' to ' + g(hi) + ')' : '');
    }
    var c = function (v) { return pcs(v / base - 1); };
    return 'Change from today’s price: ' + c(p) + (lo !== null ? ' (range ' + c(lo) + ' to ' + c(hi) + ')' : '');
  }
  function renderCase() {
    var c = S.P.case, ch = S.P.challenges, z = c && HZ.filter(function (q) { return q.d === c.h; })[0];
    if (z && c.rivals && c.rivals.length && c.rivals.every(function (r) { return CASE_NAME[r.id] && r.miss > c.this.miss; })) {
      var names = c.rivals.map(function (r) { return CASE_NAME[r.id] + ' (×' + r.miss.toFixed(2) + ')'; });
      var list = names.length > 1 ? names.slice(0, -1).join(', ') + ', and ' + names[names.length - 1] : names[0];
      show('casetext', 'At ' + z.label + ', this forecaster’s typical miss in ' + c.tests.toLocaleString('en-US') + ' weekly tests since ' + c.from.slice(0, 4) +
        ' was ×' + c.this.miss.toFixed(2) + '. That’s smaller than all ' + c.rivals.length + ' published models tested the same way: ' + list + '.');
    }
    if (ch && typeof ch.successful === 'number') show('casecount', 'Successful challenges so far: ' + ch.successful + ' (as of ' + fmtDate(F.parse(ch.as_of)) + ')');
  }

  /* ---------- growth calculator (inputs never leave the page: no URL, no storage, no requests) ---------- */
  function parsePrice(v) { var t = String(v).replace(/[\s$,]/g, ''); if (!/^(\d+\.?\d*|\.\d+)$/.test(t)) return NaN; var x = parseFloat(t); return x > 0 ? x : NaN; }
  function calcBase() {     // today's price as the forecast uses it: the live price, or the last daily close it starts from
    if (S.calc) return { v: Math.pow(10, S.calc.D.y[S.calc.t]), day: F.dayAt(S.calc.D, S.calc.t) };
    if (S.spot) return { v: S.spot, day: F.parse(utcToday()) };
    return null;
  }
  function spanText(end, paid, days) {
    var tot = pcs(end / paid - 1), yr = pc1(yearly(end, paid, days));
    if (days >= 365) return tot + ' in total, or ' + yr + ' a year.';
    return tot + ' in total over ' + days + (days === 1 ? ' day' : ' days') + '. As a yearly rate, that pace would come to ' + yr + ' a year.';
  }
  function renderCalc() {
    var ps = $('cprice').value, ds = $('cdate').value, msg = S.cuse, paid = parsePrice(ps), base = null, start = null;
    $('cdate').max = utcToday();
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
    var days = Math.round((base.day - start) / DAY), L = S.last, fut;
    $('cnow').textContent = 'From ' + fmtDate(start) + ' to today’s price (' + whole(base.v) + ' on ' + fmtDate(base.day) + '): ' + spanText(base.v, paid, days);
    if (L && S.calc) {
      var fd = Math.round((L.target - start) / DAY), yr = function (v) { return pc1(yearly(v, paid, fd)); }, ch = function (v) { return pcs(v / paid - 1); };
      var head = 'In ' + L.label + ', if the forecast’s middle is right (' + L.mid + ' on ' + fmtDate(L.target) + '): ';
      if (fd >= 365) fut = head + yr(L.p) + ' a year from ' + fmtDate(start) + (L.lo !== null ? ' (range ends: ' + yr(L.lo) + ' to ' + yr(L.hi) + ' a year).' : '.');
      else fut = head + ch(L.p) + ' in total over ' + fd + ' days from ' + fmtDate(start) + (L.lo !== null ? ' (range ends: ' + ch(L.lo) + ' to ' + ch(L.hi) + ')' : '') +
        '. As a yearly rate, that pace would come to ' + yr(L.p) + ' a year.';
    } else fut = 'There is no forecast for this length of time right now, so there is no growth rate to its target date.';
    $('cfut').textContent = fut;
  }
  function usePrice() {
    var ds = $('cdate').value, row = null, i;
    S.cuse = '';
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
    ['cprice', 'cdate'].forEach(function (id) { $(id).addEventListener('input', function () { S.cuse = ''; renderCalc(); }); });
    $('cuse').addEventListener('click', usePrice);
  }
  function setupTheme() {      // for this visit only: nothing is saved
    var bs = [].slice.call($('theme').querySelectorAll('button'));
    bs.forEach(function (b) {
      b.addEventListener('click', function () {
        document.documentElement.dataset.theme = b.dataset.t;
        bs.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      });
    });
  }
  function chosenText() { return 'The methods and test scores were chosen using prices through ' + fmtDate(F.parse(S.P.data_end)) + ' (UTC).'; }
  function noForecast() {
    var nolive = S.why === 'nolive', ends = S.lastDay ? fmtDate(S.lastDay) + ' (UTC)' : '';
    $('when').textContent = nolive ? 'No forecast right now' : 'Price history unavailable right now';
    $('fc').textContent = '—'; $('fc').className = 'price';
    $('range').textContent = (nolive ? 'The live price did not load and the daily price history ends ' + ends + ', so there is no forecast to show.'
      : 'There is no forecast until it loads' + (S.why === 'stale' ? ' (the latest daily data ends ' + ends + ')' : '') + '.') + ' The page keeps trying.';
    ['held', 'recent', 'caveat', 'plain', 'note'].forEach(function (id) { show(id, ''); });
    $('hist').textContent = (S.rows ? 'Price history from ' + S.histSrc + ' ends ' + ends + '. ' : 'The price history did not load from Coin Metrics. ') + chosenText();
    $('chart').textContent = ''; $('chart').dataset.w = '';
  }
  function heldText(e, z, f) {
    if (f.lo === null) return '';
    var why = e.range_label === '80% range' ? '' : ', so the page calls it a likely range rather than an 80% range';
    if (e.coverage_kind === 'measured' && typeof e.coverage === 'number')
      return 'This range held in ' + pct(e.coverage) + ' of past tests' + (e.coverage_n ? ' (' + e.coverage_n.toLocaleString('en-US') + ' tests)' : '') + why + '.';
    return 'Too few past ' + unit(z) + ' outcomes to measure how often this range holds' + why + '.';
  }
  function recentText(e) {
    var r = e.recent;
    if (!r || !r.n) return '';
    if (r.kind === 'last') {
      var m = r.n - r.held, tail = '';
      if (m > 0 && r.below === m) tail = m === 1 ? '; the miss was a price below the range' : '; the ' + m + ' misses were prices below the range';
      else if (m > 0 && r.above === m) tail = m === 1 ? '; the miss was a price above the range' : '; the ' + m + ' misses were prices above the range';
      else if (m > 0) tail = '; ' + r.below + ' missed below and ' + r.above + ' above';
      return 'Recent record: of the last ' + r.n + ' finished tests (started ' + fmtDate(F.parse(r.first)) + ' to ' + fmtDate(F.parse(r.last)) +
        '), the range held in ' + r.held + tail + '. The forecast came in above the real price in ' + r.high + ' of the ' + r.n + '.';
    }
    var miss = r.n - Math.round(r.held * r.n), t2 = '';
    if (miss > 0 && r.below === miss) t2 = '; in the rest, prices fell below the range';
    else if (miss > 0 && r.above === miss) t2 = '; in the rest, prices rose above the range';
    else if (miss > 0 && r.below * 3 >= miss * 2) t2 = '; most misses were prices falling below the range';
    else if (miss > 0 && r.above * 3 >= miss * 2) t2 = '; most misses were prices rising above the range';
    return 'Recent record since ' + fmtDate(F.parse(r.from)) + ': held in ' + pct(r.held) + ' of ' + r.n + ' tests' + t2 + '.';
  }
  function caveats(e, z, C) {
    var out = [];
    if (e.trend && e.gap_tested) {
      var g = F.trendGap(C.c, e.trend), name = TREND[e.trend][0];
      if (g < e.gap_tested.min || g > e.gap_tested.max) {
        var n = Math.round(Math.abs(Math.pow(10, g) - 1) * 100), dir = g < 0 ? 'below' : 'above';
        out.push('Today’s price is about ' + n + '% ' + dir + ' ' + name + ', further ' + dir + ' than on any past test date. This method has never been tested from here.');
      }
    }
    if (e.ran_high) out.push('At this distance the forecast usually came in too high: the real price ended up below it in ' + pct(e.high) + ' of past tests.');
    if (e.few_stretches) {
      var s = e.stretches, k = Math.round(s), u = unit(z);
      var amt = s < 0.5 ? 'less than half of one separate ' + u + ' stretch' : s < 1 ? 'less than one separate ' + u + ' stretch'
        : 'only about ' + k + ' separate ' + u + (k === 1 ? ' stretch' : ' stretches');
      out.push('These past tests overlap: together they cover ' + amt + ' of history, so treat the scores as rough.');
    }
    return out.join(' ');
  }
  function renderTable(sp, z, pid) {
    var tb = $('tbl'), sc = sp.entry.scorecard, e = sp.entry, notes = [];
    tb.textContent = '';
    if (!sc || !sc.rows || !sc.rows.length) { tb.insertRow().insertCell().textContent = 'No test scores for this length of time.'; return; }
    var head = tb.createTHead().insertRow(), body = tb.createTBody();
    function th(text, cls) { var x = document.createElement('th'); x.textContent = text; if (cls) x.className = cls; head.appendChild(x); }
    function name(r, i) {
      if (sc.kind === 'near' ? i === 0 : r.role === 'this') return 'This method' + (r.id === 'RW_VOL' || r.id === 'RW_PLAIN' ? ' (price stays put)' : '');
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
      show('tblpick', 'The method for this length of time was picked on the range score, using the tests since ' + sc.from.slice(0, 4) +
        '. “' + ROWNAME.RW_VOL + '” is the default; another method replaces it only if it scores better by more than chance would explain.');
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
      if (!sc.rows.some(function (r) { return r.id === 'CYCLE_REPEAT'; })) notes.push('Cycle Repeat is left out: it only replays about four years.');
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
     date (no path from today's price, no wedge). Otherwise: the dashed forecast path and the range wedge from today's price. */
  function drawChart(C, sp, f, z, target, lead) {
    var box = $('chart'), W = Math.max(280, Math.round(box.clientWidth || 600)), H = W < 520 ? 270 : Math.min(420, Math.round(W * 0.52));
    var L = 50, R = 14, T = 20, B = 26, D = C.D, t = C.t, origin = F.dayAt(D, t), kind = sp.entry.trend;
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
    var pad = Math.max(0.02, (hi - lo) * 0.06); lo -= pad; hi += pad;
    var X = function (ms) { return L + (ms - x0) / (x1 - x0) * (W - L - R); }, Y = function (v) { return T + (hi - v) / (hi - lo) * (H - T - B); };
    var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, role: 'img', 'aria-label': 'Bitcoin price and the forecast for ' + z.label });
    yTicks(lo, hi).forEach(function (v) {
      el('line', { x1: L, x2: W - R, y1: Y(v).toFixed(1), y2: Y(v).toFixed(1), 'class': 'g-grid' }, svg);
      el('text', { x: L - 6, y: (Y(v) + 4).toFixed(1), 'text-anchor': 'end' }, svg, short(Math.pow(10, v)));
    });
    xTicks(x0, x1, W < 520 ? 5 : 8).forEach(function (q) {
      var x = X(q[0]); if (x < L + 14 || x > W - R - 14) return;
      el('line', { x1: x.toFixed(1), x2: x.toFixed(1), y1: H - B, y2: H - B + 4, 'class': 'g-grid' }, svg);
      el('text', { x: x.toFixed(1), y: H - 8, 'text-anchor': 'middle' }, svg, q[1]);
    });
    var tx = X(origin), tgx = X(target), pt = function (q) { return X(q[0]).toFixed(1) + ',' + Y(q[1]).toFixed(1); };
    el('line', { x1: tx.toFixed(1), x2: tx.toFixed(1), y1: T - 6, y2: H - B, 'class': 'g-today' }, svg);
    el('text', { x: (tx - 4).toFixed(1), y: T - 8 + 12, 'text-anchor': 'end' }, svg, 'Today');
    if (f.lo !== null && !lead) {
      el('polygon', { points: [tx, Y(D.y[t]), tgx, Y(f.hi), tgx, Y(f.lo)].map(function (v) { return v.toFixed(1); }).join(' '), 'class': 'g-band' }, svg);
    }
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
    if (f.point !== null) el('circle', { cx: tgx.toFixed(1), cy: Y(f.point).toFixed(1), r: 4, 'class': 'g-dot' }, svg);
    box.textContent = ''; box.appendChild(svg); box.dataset.w = W;
  }
  function showErr(msg) { $('err').textContent = msg; $('err').hidden = false; }
  function safeRender() {
    try { render(); renderCalc(); }
    catch (x) { showErr('Something went wrong while drawing the forecast. Please reload the page.'); if (window.console) console.error(x); }
  }

  /* ---------- start ---------- */
  function fromHash() { var h = parseInt(location.hash.slice(1), 10); return HZ.some(function (z) { return z.d === h; }) ? h : null; }
  function tick() {   // every minute: live price; price history again after an hour (5 minutes while it is missing) or a new UTC day
    refreshLive().then(function () {
      var due = !S.rows ? Date.now() - S.histTry >= 5 * 60000 : (Date.now() - S.histTry >= HOUR || S.histAt !== utcToday());
      return due ? loadHistory().catch(function () {}) : null;
    }).then(safeRender);
  }
  function start() {
    setupTheme(); setupCalc();
    get('params.json', 'json').then(function (P) { S.P = P; }, function () { showErr('The page settings (params.json) did not load. Please try again later.'); })
      .then(function () {
        if (!S.P) return;
        var hh = fromHash(), shown = S.P.show || [];
        if (hh && (!shown.length || shown.indexOf(String(hh)) >= 0)) S.h = hh;
        renderButtons(); renderCase();
        return Promise.all([loadHistory().catch(function () {}), refreshLive()]).then(function () {
          safeRender();
          setInterval(tick, 60000);
          addEventListener('hashchange', function () { var h2 = fromHash(); if (h2) { S.h = h2; safeRender(); } });
          if (window.ResizeObserver) new ResizeObserver(function () { var b = $('chart'); if (S.calc && Math.round(b.clientWidth) !== +b.dataset.w) safeRender(); }).observe($('chart'));
          document.body.dataset.ready = '1';
        });
      });
  }
  start();
})();
