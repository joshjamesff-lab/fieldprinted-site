/* FP.prices: the live price list.
   Pages carry the starting prices (from source/prices.json) in #fp-prices, so they work
   straight away and offline. Then this asks /api/prices for what's been saved on the staff
   page, and tells the price tools to redraw if anything changed. */
(function () {
  'use strict';
  var FP = window.FP = window.FP || {};
  var tag = document.getElementById('fp-prices'), cur = null, subs = [];
  if (tag) { try { cur = JSON.parse(tag.textContent); } catch (e) { cur = null; } }
  // Any element with data-price="rack.library1U" (a path into the price list) shows that price.
  function pick(obj, path) { return path.split('.').reduce(function (o, k) { return o == null ? o : o[k]; }, obj); }
  function money(n) { return '£' + (n % 1 ? n.toFixed(2) : String(n)); }
  function paint(p) {
    Array.prototype.forEach.call(document.querySelectorAll('[data-price]'), function (n) {
      var v = pick(p, n.getAttribute('data-price'));
      if (typeof v === 'number' && isFinite(v)) n.textContent = money(v);
    });
  }
  subs.push(paint);
  FP.prices = {
    get: function () { return cur; },
    on: function (fn) { subs.push(fn); },
    live: false
  };
  if (!tag || !cur || !window.fetch || location.protocol === 'file:' || /claude/i.test(location.hostname || '')) return;
  fetch('/api/prices', { headers: { Accept: 'application/json' } })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (d) {
      if (!d || !d.prices || typeof d.prices !== 'object') return;
      FP.prices.live = !!d.live;
      if (JSON.stringify(d.prices) === JSON.stringify(cur)) return;
      cur = d.prices;
      subs.forEach(function (fn) { try { fn(cur); } catch (e) { /* keep the page working */ } });
    })
    .catch(function () { /* stay on the starting prices */ });
})();
