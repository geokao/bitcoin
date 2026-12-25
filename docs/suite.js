/* suite.js — shared by both pages (Bitcoin Price Forecaster and Bitcoin vs other assets).
   Loaded in <head> without defer, so the saved colors are set before the first paint (no flash).
   One localStorage key, btc-suite-theme ("light" or "dark"), carries the choice between the pages; unset or unreadable = dark.
   Nothing else is stored. */
(function () {
  'use strict';
  var KEY = 'btc-suite-theme', root = document.documentElement, BAR = { light: '#ffffff', dark: '#0d1418' };
  function saved() {
    try { var t = localStorage.getItem(KEY); return t === 'light' || t === 'dark' ? t : 'dark'; } catch (e) { return 'dark'; }
  }
  function buttons() { return [].slice.call(document.querySelectorAll('#theme button')); }
  function apply(t) {
    root.dataset.theme = t;
    var m = document.querySelector('meta[name=theme-color]'); if (m) m.content = BAR[t];
    buttons().forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.t === t)); });
  }
  apply(saved());
  document.addEventListener('DOMContentLoaded', function () {
    apply(root.dataset.theme);
    buttons().forEach(function (b) {
      b.addEventListener('click', function () { try { localStorage.setItem(KEY, b.dataset.t); } catch (e) {} apply(b.dataset.t); });
    });
  });
  // the other page, open in another tab, changed it; or the browser's Back button brought this page back as it was left
  addEventListener('storage', function (e) { if (e.key === KEY || e.key === null) apply(saved()); });
  addEventListener('pageshow', function (e) { if (e.persisted) apply(saved()); });
})();
