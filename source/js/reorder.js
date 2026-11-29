/* Shop page: reorder by part code (format FP-AIR-0001-R1).
   Looks the code up in #parts-data (the shop kit plus any past custom parts listed in
   PARTS in site_build.py). A shop item opens the checkout; anything else fills in the
   request form with "Reorder: <code>". */
(function () {
  'use strict';
  var FP = window.FP = window.FP || {};
  function byId(id) { return document.getElementById(id); }
  var form = byId('code-form'), dataEl = byId('parts-data');
  if (!form || !dataEl) return;
  var parts = []; try { parts = JSON.parse(dataEl.textContent) || []; } catch (e) { parts = []; }
  var RE = /^FP-(AIR|TAB|LAB|REP|PRO)-(\d{4})(?:-R(\d{1,2}))?$/;
  var input = byId('code-in'), out = byId('code-out');
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function norm(v) { return (v || '').toUpperCase().replace(/\s+/g, '').replace(/[_–—]/g, '-').replace(/^FP(?=[A-Z]{3})/, 'FP-').replace(/^(FP-[A-Z]{3})(?=\d)/, '$1-').replace(/(\d{4})R(?=\d)/, '$1-R'); }

  function show(nodes) { out.textContent = ''; nodes.forEach(function (n) { out.appendChild(n); }); out.hidden = !nodes.length; }
  function linkTo(code) { var a = el('a', 'act buy', 'Ask for a reorder'); a.href = 'request.html#reorder-' + code; return a; }

  function lookup() {
    var code = norm(input.value);
    if (!code) { show([]); return; }
    var m = RE.exec(code);
    if (!m) {
      var near = parts.filter(function (p) { return p.base.indexOf(code) === 0; });
      if (near.length && code.length < 12) { show([el('p', 'hint', 'Keep going: ' + near.map(function (p) { return p.base; }).join(', '))]); return; }
      show([el('p', 'status err', 'That isn’t a part code. They look like FP-AIR-0001-R1: letters, a four-digit number and the revision.')]); return;
    }
    var base = 'FP-' + m[1] + '-' + m[2], want = m[3] ? +m[3] : null;
    var part = parts.filter(function (p) { return p.base === base; })[0];
    if (!part) {
      var p0 = el('p', null, code + ' isn’t in the list on this page, but every code I’ve sent is in my records. Send it over and I’ll quote the same again.');
      show([p0, linkTo(code)]); return;
    }
    var latest = part.revisions[part.revisions.length - 1];
    var card = el('div', 'code-hit');
    card.appendChild(el('p', 'label', base + '-R' + latest.rev + (part.shop != null ? ' · in the shop' : '')));
    card.appendChild(el('h3', null, part.name));
    if (part.spec) card.appendChild(el('p', 'spec', part.spec));
    if (want && want !== latest.rev) {
      var old = part.revisions.filter(function (r) { return r.rev === want; })[0];
      card.appendChild(el('p', 'note', old ? 'You have R' + want + '. The current version is R' + latest.rev + ': ' + latest.note + ' Reorders get the current version unless you ask for R' + want + '.' : 'There’s no R' + want + ' of this part. The current version is R' + latest.rev + '.'));
    }
    var revs = el('ul', 'revs');
    part.revisions.slice().reverse().forEach(function (r) { var li = el('li'); li.appendChild(el('b', null, 'R' + r.rev)); li.appendChild(el('span', null, (r.date ? r.date + ' · ' : '') + r.note)); revs.appendChild(li); });
    card.appendChild(revs);
    var acts = el('div', 'acts');
    if (part.shop != null && FP.openCheckout) {
      var b = el('button', 'act buy', 'Order this again'); b.type = 'button';
      b.addEventListener('click', function () { FP.openCheckout(part.shop, 0, b); });
      acts.appendChild(b);
    } else acts.appendChild(linkTo(base + '-R' + (want || latest.rev)));
    card.appendChild(acts);
    show([card]);
  }
  form.addEventListener('submit', function (e) { e.preventDefault(); lookup(); });
  input.addEventListener('input', function () { if (out.childNodes.length) lookup(); });
  // shop.html?code=FP-AIR-0001 or #code-FP-AIR-0001 (handy on a QR sticker)
  var q = null; try { q = new URLSearchParams(location.search).get('code'); } catch (e) { q = null; }
  var h = /^#code-(.+)$/.exec(location.hash || '');
  if (q || h) { input.value = norm(q || decodeURIComponent(h[1])); lookup(); }
})();
