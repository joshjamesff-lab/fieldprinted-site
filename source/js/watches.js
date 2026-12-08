/* Field Printed — Approved ATAK watches library (flick-through deck + filterable shelf). */
(function () {
  'use strict';
  var dataEl = document.getElementById('watches-data');
  var deck = document.getElementById('wl-deck');
  if (!dataEl || !deck) return;

  var watches = [];
  try { watches = JSON.parse(dataEl.textContent) || []; } catch (e) { watches = []; }
  if (!watches.length) return;

  var byId = function (id) { return document.getElementById(id); };
  var el = function (tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  };

  var shelf = byId('wl-shelf');
  var filters = byId('wl-filters');
  var countEl = byId('wl-count');
  var codeEl = byId('wl-code');
  var posEl = byId('wl-pos');
  var prevBtn = byId('wl-prev');
  var nextBtn = byId('wl-next');
  var copyBtn = byId('wl-copy');
  var copyStatus = byId('wl-copy-status');
  var svgWrap = byId('wl-svg');
  var badgeEl = byId('wl-badge');
  var titleEl = byId('wl-title');
  var priceEl = byId('wl-price');
  var feeEl = byId('wl-fee');
  var battFill = byId('wl-batt-fill');
  var battVal = byId('wl-batt-val');
  var specsEl = byId('wl-specs');
  var featsEl = byId('wl-features');
  var whyEl = byId('wl-why');
  var caveatEl = byId('wl-caveat');
  var askLink = byId('wl-ask');

  var filterKey = 'all';
  var filtered = watches.slice();
  var idx = 0;

  function setHash(id) {
    if (history.replaceState) history.replaceState(null, '', '#watch-' + id);
  }

  function watchSvg(w) {
    var ns = 'http://www.w3.org/2000/svg';
    function node(tag, attrs, parent) {
      var n = document.createElementNS(ns, tag);
      Object.keys(attrs).forEach(function (k) { n.setAttribute(k, String(attrs[k])); });
      if (parent) parent.appendChild(n);
      return n;
    }
    var svg = node('svg', { viewBox: '0 0 180 180', role: 'img', 'aria-label': w.name + ' silhouette' });
    // Straps
    node('rect', { x: 64, y: 8, width: 52, height: 24, rx: 3, fill: '#2B302C', stroke: '#363B37', 'stroke-width': 1.5 }, svg);
    node('rect', { x: 64, y: 148, width: 52, height: 24, rx: 3, fill: '#2B302C', stroke: '#363B37', 'stroke-width': 1.5 }, svg);
    // Outer case
    var r = w.sizeMm >= 47 ? 62 : w.sizeMm >= 46 ? 60 : w.sizeMm >= 45 ? 59 : 57;
    node('circle', { cx: 90, cy: 90, r: r, fill: '#232724', stroke: w.caseTone || '#A9A597', 'stroke-width': 2.5 }, svg);
    // Rotating bezel ticks or raised lip
    if (w.bezel === 'rotating') {
      node('circle', { cx: 90, cy: 90, r: r - 5, fill: 'none', stroke: '#B39B70', 'stroke-width': 3.5, 'stroke-dasharray': '4 5.5' }, svg);
    } else if (w.bezel === 'recessed') {
      node('circle', { cx: 90, cy: 90, r: r - 6, fill: 'none', stroke: '#B39B70', 'stroke-width': 4 }, svg);
    } else {
      node('circle', { cx: 90, cy: 90, r: r - 5, fill: 'none', stroke: '#363B37', 'stroke-width': 1.5 }, svg);
    }
    // Side buttons / crown
    if (w.bezel === 'crown') {
      node('circle', { cx: 90 + r + 4, cy: 70, r: 6.5, fill: '#B39B70', stroke: '#1C1F1D', 'stroke-width': 1.5 }, svg);
      node('rect', { x: 90 + r - 1, y: 102, width: 7, height: 18, rx: 2, fill: '#A9A597' }, svg);
    } else {
      node('rect', { x: 90 + r - 1, y: 60, width: 7, height: 18, rx: 2, fill: '#F4C21B' }, svg);
      node('rect', { x: 90 + r - 1, y: 102, width: 7, height: 18, rx: 2, fill: '#A9A597' }, svg);
    }
    // AMOLED dial screen
    var sr = r - 12;
    node('circle', { cx: 90, cy: 90, r: sr, fill: '#0E100F', stroke: '#363B37', 'stroke-width': 1 }, svg);
    // Minimal MarshalWatch AOD clock + complications preview
    var t = node('text', { x: 90, y: 94, 'text-anchor': 'middle', fill: '#EEE9DD', 'font-family': 'IBM Plex Mono, monospace', 'font-weight': '700', 'font-size': '22' }, svg);
    t.textContent = '14:32';
    var topDot = node('polygon', { points: '90,52 95,60 85,60', fill: '#F4C21B' }, svg);
    var sq = node('text', { x: 67, y: 112, 'text-anchor': 'middle', fill: '#A9A597', 'font-family': 'IBM Plex Mono, monospace', 'font-size': '8.5' }, svg);
    sq.textContent = 'SQD 4';
    var tg = node('text', { x: 113, y: 112, 'text-anchor': 'middle', fill: '#A9A597', 'font-family': 'IBM Plex Mono, monospace', 'font-size': '8.5' }, svg);
    tg.textContent = '120m';
    var sz = node('text', { x: 90, y: 128, 'text-anchor': 'middle', fill: '#B39B70', 'font-family': 'IBM Plex Mono, monospace', 'font-size': '8.5' }, svg);
    sz.textContent = w.sizeMm + 'mm';
    return svg;
  }

  function renderActive(updateHash) {
    if (!filtered.length) return;
    idx = (idx + filtered.length) % filtered.length;
    var w = filtered[idx];

    codeEl.textContent = w.code;
    posEl.textContent = (idx + 1) + ' / ' + filtered.length;
    badgeEl.textContent = w.badge;
    titleEl.textContent = w.name;
    priceEl.textContent = w.allIn || (w.price + ' used');
    feeEl.textContent = w.price + ' used watch + £20 setup & updates';

    var pct = Math.min(100, Math.round((w.batteryMah / 631) * 100));
    battFill.style.width = pct + '%';
    battVal.textContent = w.batteryMah + ' mAh · ' + w.shiftEst;

    svgWrap.textContent = '';
    svgWrap.appendChild(watchSvg(w));

    specsEl.textContent = '';
    [
      ['Glass', w.glass],
      ['Controls', w.controls],
      ['Case', w.caseMat],
      ['Wear OS', w.os],
      ['Display', w.display],
      ['Variant', 'Bluetooth only']
    ].forEach(function (pair) {
      var box = el('div', 'wl-spec');
      box.appendChild(el('dt', null, pair[0]));
      box.appendChild(el('dd', null, pair[1]));
      specsEl.appendChild(box);
    });

    featsEl.textContent = '';
    w.features.forEach(function (f) { featsEl.appendChild(el('li', null, f)); });

    whyEl.textContent = w.why;
    caveatEl.textContent = w.caveat || '';
    caveatEl.hidden = !w.caveat;

    askLink.href = 'request.html#ask-watch-' + w.id;
    askLink.textContent = 'Ask about ' + w.shortName;

    prevBtn.disabled = filtered.length < 2;
    nextBtn.disabled = filtered.length < 2;
    if (copyStatus) copyStatus.textContent = '';

    Array.prototype.forEach.call(shelf.children, function (card, i) {
      var on = i === idx;
      card.setAttribute('aria-current', on ? 'true' : 'false');
      card.classList.toggle('is-active', on);
    });

    if (updateHash) setHash(w.id);
  }

  function renderShelf() {
    shelf.textContent = '';
    filtered.forEach(function (w, i) {
      var btn = el('button', 'wl-item' + (i === idx ? ' is-active' : ''));
      btn.type = 'button';
      btn.setAttribute('aria-current', i === idx ? 'true' : 'false');
      var top = el('div', 'wl-item-top');
      top.appendChild(el('span', 'wl-item-code', w.code));
      top.appendChild(el('span', 'wl-item-badge', w.badge));
      btn.appendChild(top);
      btn.appendChild(el('span', 'wl-item-name', w.name));
      btn.appendChild(el('span', 'wl-item-meta', (w.allIn || w.price) + ' · ' + w.batteryMah + ' mAh · ' + w.controls));
      btn.addEventListener('click', function () {
        idx = i;
        renderActive(true);
        if (window.innerWidth <= 640 && deck.scrollIntoView) {
          deck.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      });
      shelf.appendChild(btn);
    });
    if (countEl) {
      countEl.textContent = filtered.length + (filtered.length === 1 ? ' watch' : ' watches');
    }
  }

  function applyFilter(key, keepId) {
    filterKey = key;
    filtered = watches.filter(function (w) {
      return key === 'all' || (w.tags && w.tags.indexOf(key) >= 0);
    });
    if (!filtered.length) filtered = watches.slice();
    idx = 0;
    if (keepId) {
      for (var i = 0; i < filtered.length; i++) {
        if (filtered[i].id === keepId) { idx = i; break; }
      }
    }
    if (filters) {
      filters.querySelectorAll('button[data-filter]').forEach(function (b) {
        b.setAttribute('aria-pressed', String(b.getAttribute('data-filter') === key));
      });
    }
    renderShelf();
    renderActive(false);
  }

  function step(delta) {
    if (filtered.length < 2) return;
    idx = (idx + delta + filtered.length) % filtered.length;
    renderActive(true);
  }

  prevBtn.addEventListener('click', function () { step(-1); });
  nextBtn.addEventListener('click', function () { step(1); });

  document.addEventListener('keydown', function (e) {
    var tag = (e.target && e.target.tagName) || '';
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
    if (e.key === 'ArrowRight') step(1);
    else if (e.key === 'ArrowLeft') step(-1);
  });

  // Swipe left/right on the active library card on touch devices
  var sx = 0, sy = 0;
  deck.addEventListener('touchstart', function (e) {
    if (!e.touches || !e.touches[0]) return;
    sx = e.touches[0].clientX;
    sy = e.touches[0].clientY;
  }, { passive: true });
  deck.addEventListener('touchend', function (e) {
    if (!e.changedTouches || !e.changedTouches[0]) return;
    var dx = e.changedTouches[0].clientX - sx;
    var dy = e.changedTouches[0].clientY - sy;
    if (Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy) * 1.4) {
      step(dx < 0 ? 1 : -1);
    }
  }, { passive: true });

  if (filters) {
    filters.querySelectorAll('button[data-filter]').forEach(function (b) {
      b.addEventListener('click', function () {
        var curId = filtered[idx] && filtered[idx].id;
        applyFilter(b.getAttribute('data-filter'), curId);
      });
    });
  }

  if (copyBtn) {
    copyBtn.addEventListener('click', function () {
      var w = filtered[idx];
      if (!w) return;
      var url = location.href.split('#')[0] + '#watch-' + w.id;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(function () {
          if (copyStatus) copyStatus.textContent = 'Link copied';
        }).catch(function () {
          if (copyStatus) copyStatus.textContent = url;
        });
      } else if (copyStatus) {
        copyStatus.textContent = url;
      }
    });
  }

  function fromHash() {
    var m = /^#watch-([a-z0-9-]+)$/.exec(location.hash || '');
    if (!m) return;
    var targetId = m[1];
    for (var i = 0; i < watches.length; i++) {
      if (watches[i].id === targetId) {
        applyFilter('all', targetId);
        return;
      }
    }
  }

  applyFilter('all');
  fromHash();
  window.addEventListener('hashchange', fromHash);
})();
