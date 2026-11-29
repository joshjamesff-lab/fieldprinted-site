/* FP.utm: which campaign link brought someone here.
   Runs on every page. When the address has utm_source, utm_medium or utm_campaign
   (e.g. fieldprinted.co.uk/request?utm_source=reddit&utm_medium=post&utm_campaign=fit-slice),
   it keeps two notes in this browser:
     first touch  the first tagged link they ever came in on (kept, never overwritten)
     last touch   the most recent tagged link (overwritten each time)
   Both are dropped after 90 days. Nothing else is stored: no ids, no tracking cookies.
   Forms add them as utm_first and utm_last so you can see which posts bring orders.
   FP.utm.fields() -> { utm_first: "reddit / post / fit-slice · /request · 2026-11-29", utm_last: ... } */
(function () {
  'use strict';
  var FP = window.FP = window.FP || {};
  var KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  var FIRST = 'fp-utm-first', LAST = 'fp-utm-last', MAX_AGE = 90 * 24 * 3600 * 1000;
  var ls = null;
  try { ls = window.localStorage; ls.setItem('_t', '1'); ls.removeItem('_t'); } catch (e) { ls = null; }
  var memory = {};

  function read(k) {
    var raw = null;
    try { raw = ls ? ls.getItem(k) : memory[k]; } catch (e) { raw = memory[k]; }
    if (!raw) return null;
    try {
      var t = JSON.parse(raw);
      if (!t || typeof t.utm_source !== 'string' || typeof t.at !== 'string') return null;
      if (Date.now() - Date.parse(t.at) > MAX_AGE) { try { if (ls) ls.removeItem(k); } catch (e) {} delete memory[k]; return null; }
      return t;
    } catch (e) { return null; }
  }
  function write(k, t) { var s = JSON.stringify(t); memory[k] = s; try { if (ls) ls.setItem(k, s); } catch (e) {} }

  function fromUrl() {
    var p;
    try { p = new URLSearchParams(location.search); } catch (e) { return null; }
    var t = {}, any = false;
    KEYS.forEach(function (k) {
      var v = (p.get(k) || '').trim().replace(/[\u0000-\u001f<>]/g, '').slice(0, 80);
      if (v) { t[k] = v; any = true; }
    });
    if (!any || !(t.utm_source || t.utm_medium || t.utm_campaign)) return null;
    t.utm_source = t.utm_source || '';
    t.landing = location.pathname || '/';
    t.at = new Date().toISOString();
    return t;
  }

  var touch = fromUrl();
  if (touch) {
    if (!read(FIRST)) write(FIRST, touch);
    write(LAST, touch);
  }

  function describe(t) {
    if (!t) return '';
    var parts = [t.utm_source || '-', t.utm_medium || '-', t.utm_campaign || '-'];
    if (t.utm_content) parts.push(t.utm_content);
    if (t.utm_term) parts.push(t.utm_term);
    return parts.join(' / ') + ' · ' + t.landing + ' · ' + t.at.slice(0, 10);
  }

  FP.utm = {
    first: function () { return read(FIRST); },
    last: function () { return read(LAST); },
    fields: function () { return { utm_first: describe(read(FIRST)), utm_last: describe(read(LAST)) }; },
    describe: describe
  };
})();
