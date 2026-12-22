/* Field Printed public pages. One script for every page: each part only runs
   when its elements are on the page. Needs FP.device from device.js. */
(function () {
  'use strict';
  var FP = window.FP = window.FP || {};
  var device = FP.device || { isPhone: function () { return false; }, isTouch: function () { return false; }, on: function () {} };
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function byId(id) { return document.getElementById(id); }
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var host = location.hostname || '';
  // Forms only send once the site is on Netlify. In a file preview or a Claude mockup nothing is posted.
  var PREVIEW = location.protocol === 'file:' || host === '' || /claude/i.test(host);
  function store(kind) { try { var s = window[kind]; s.setItem('_t', '1'); s.removeItem('_t'); return s; } catch (e) { return null; } }
  var session = store('sessionStorage');
  function money(n) { return '£' + (n % 1 ? n.toFixed(2) : String(n)); }
  function amount(p) { return parseFloat(String(p || '').replace(/[^0-9.]/g, '')) || 0; }
  function clearHash() { if (location.hash && history.replaceState) history.replaceState(null, '', location.pathname + location.search); }
  function setHash(h) { if (history.replaceState) history.replaceState(null, '', '#' + h); }

  /* ------------------------------------------------ inline field errors
     Replaces the browser's pop-up bubbles with a message under each field. */
  function setErr(inp, msg) {
    var id = inp.id + '-err', m = byId(id);
    if (!m && msg) {
      m = el('p', 'err-msg'); m.id = id;
      var holder = inp.closest('.field') || inp.parentNode; holder.appendChild(m);
    }
    if (m) { m.textContent = msg || ''; m.hidden = !msg; }
    var ids = (inp.getAttribute('aria-describedby') || '').split(' ').filter(function (x) { return x && x !== id; });
    if (msg) ids.push(id);
    if (ids.length) inp.setAttribute('aria-describedby', ids.join(' ')); else inp.removeAttribute('aria-describedby');
    if (msg) inp.setAttribute('aria-invalid', 'true'); else inp.removeAttribute('aria-invalid');
  }
  function message(inp) {
    var v = inp.validity, label = inp.getAttribute('data-name') || 'this';
    if (v.valueMissing) return inp.type === 'radio' ? 'Choose ' + label + '.' : 'Add ' + label + '.';
    if ((v.typeMismatch || v.patternMismatch) && inp.type === 'email') return 'That email address doesn’t look right.';
    if (v.rangeUnderflow || v.rangeOverflow) return 'Choose between ' + inp.min + ' and ' + inp.max + '.';
    return inp.validationMessage || 'Check this.';
  }
  // Checks a list of inputs, shows messages, focuses the first problem. Returns true when all are fine.
  function validate(inputs) {
    var first = null;
    inputs.forEach(function (inp) {
      var bad = !inp.checkValidity();
      setErr(inp, bad ? message(inp) : '');
      if (bad && !first) first = inp;
    });
    if (first) { var box = first.closest('details'); if (box) box.open = true; first.focus({ preventScroll: false }); if (first.scrollIntoView) first.scrollIntoView({ block: 'center', behavior: reduceMotion ? 'auto' : 'smooth' }); }
    return !first;
  }
  function liveClear(form) {
    form.addEventListener('input', function (e) { if (e.target.getAttribute('aria-invalid') && e.target.checkValidity()) setErr(e.target, ''); });
    form.addEventListener('change', function (e) {
      var t = e.target;
      if (t.type === 'radio') { var first = form.querySelector('input[name="' + t.name + '"]'); if (first) setErr(first, ''); }
      else if (t.getAttribute('aria-invalid') && t.checkValidity()) setErr(t, '');
    });
  }
  // Sends a submission to the Netlify form "part-request".
  function postForm(body) {
    return fetch('/', { method: 'POST', body: body }).then(function (r) { if (!r.ok) throw new Error(String(r.status)); });
  }
  // Campaign notes from utm.js, added to every submission.
  function addUtm(body) {
    var u = FP.utm ? FP.utm.fields() : {};
    ['utm_first', 'utm_last'].forEach(function (k) { if (u[k]) body.set(k, u[k]); });
  }
  // Shared with quote.js, reorder.js and measure.js
  FP.forms = { setErr: setErr, validate: validate, liveClear: liveClear, postForm: postForm, addUtm: addUtm, PREVIEW: PREVIEW, money: money, amount: amount, el: el, byId: byId, session: session, reduceMotion: reduceMotion };

  /* ------------------------------------------------ home: empty links show "Soon" */
  document.querySelectorAll('.links a.link, .elsewhere a').forEach(function (a) {
    if (a.getAttribute('href') === '') {
      a.classList.add('soon'); a.removeAttribute('href'); a.setAttribute('aria-disabled', 'true');
      var go = a.querySelector('.go'); if (go) { go.textContent = 'Soon'; go.removeAttribute('aria-hidden'); }
    } else if (/^https?:/.test(a.getAttribute('href'))) {
      a.target = '_blank'; a.rel = 'noopener';
    }
  });

  /* ------------------------------------------------ kit for sale, from the JSON block */
  var items = [];
  var dataEl = byId('approved-data');
  if (dataEl) { try { items = JSON.parse(dataEl.textContent.replace(/^\s*\/\/.*$/mg, '')) || []; } catch (e) { items = []; } }

  /* ------------------------------------------------ photo lightbox (shop cards) */
  var lb = byId('lightbox'), lbImg = byId('lb-img'), lbCount = byId('lb-count');
  var lbSet = null, lbAt = 0;
  function lbShow(i) {
    lbAt = (i + lbSet.photos.length) % lbSet.photos.length; var ph = lbSet.photos[lbAt];
    lbImg.src = ph.src; lbImg.alt = ph.alt || ''; lbCount.textContent = (lbAt + 1) + ' / ' + lbSet.photos.length;
  }
  function openLb(it, i) { lbSet = it; lbShow(i); if (lb.showModal) lb.showModal(); else lb.setAttribute('open', ''); }
  if (lb) {
    byId('lb-prev').addEventListener('click', function () { lbShow(lbAt - 1); });
    byId('lb-next').addEventListener('click', function () { lbShow(lbAt + 1); });
    byId('lb-close').addEventListener('click', function () { lb.close(); });
    lb.addEventListener('click', function (e) { if (e.target === lb) lb.close(); });
    lb.addEventListener('keydown', function (e) { if (e.key === 'ArrowLeft') lbShow(lbAt - 1); if (e.key === 'ArrowRight') lbShow(lbAt + 1); });
  }
  function gallery(it) {
    var g = el('div', 'gal'), track = el('div', 'track'), n = it.photos.length, count = el('span', 'count', '1 / ' + n);
    it.photos.forEach(function (ph, i) {
      var b = el('button', 'shot'); b.type = 'button'; b.setAttribute('aria-label', 'Open photo ' + (i + 1) + ' of ' + n + ' full size');
      var im = document.createElement('img'); im.src = ph.src; im.alt = ph.alt || ''; im.loading = 'lazy'; im.decoding = 'async';
      b.appendChild(im); b.addEventListener('click', function () { if (lb) openLb(it, i); }); track.appendChild(b);
    });
    g.appendChild(track);
    if (n > 1) {
      var go = function (d) { var w = track.clientWidth, i = Math.round(track.scrollLeft / w); track.scrollTo({ left: ((i + d + n) % n) * w, behavior: 'smooth' }); };
      var pv = el('button', 'nav prev', '‹'); pv.type = 'button'; pv.setAttribute('aria-label', 'Previous photo'); pv.addEventListener('click', function () { go(-1); });
      var nx = el('button', 'nav next', '›'); nx.type = 'button'; nx.setAttribute('aria-label', 'Next photo'); nx.addEventListener('click', function () { go(1); });
      track.addEventListener('scroll', function () { count.textContent = (Math.round(track.scrollLeft / track.clientWidth) + 1) + ' / ' + n; }, { passive: true });
      g.appendChild(pv); g.appendChild(nx); g.appendChild(count);
    }
    return g;
  }

  function specPlate(it) {
    var p = el('div', 'spec-plate');
    var top = el('div', 'sp-top');
    top.appendChild(el('span', 'sp-code', it.code || 'FIELD PRINTED'));
    top.appendChild(el('span', 'sp-tag', 'Spec sheet'));
    p.appendChild(top);
    var m = /\b\d+(?:\.\d+)?\s*mm\b/i.exec(it.spec || '');
    var mid = el('div', 'sp-mid');
    mid.appendChild(el('strong', null, m ? m[0].toUpperCase() : (it.category || 'PETG')));
    mid.appendChild(el('span', null, it.spec || it.fits || 'Printed to order'));
    p.appendChild(mid);
    var bot = el('div', 'sp-bot');
    bot.appendChild(el('span', null, it.fits || 'Tested fit'));
    bot.appendChild(el('span', null, 'Photos soon'));
    p.appendChild(bot);
    return p;
  }

  /* ------------------------------------------------ shop page: cards */
  var list = byId('approved-list');
  var openCheckout = null;
  function renderShop() {
    list.textContent = '';
    items.forEach(function (it, idx) {
      var card = el('article', 'item');
      if (it.photos && it.photos.length) card.appendChild(gallery(it));
      else card.appendChild(specPlate(it));
      card.appendChild(el('span', 'pass', it.badge || 'PASSED'));
      var top = el('div', 'top-row'); top.appendChild(el('h3', null, it.name || 'Untitled'));
      var priceEl = el('p', 'price', (it.options && it.options[0] && it.options[0].price) || it.price || '');
      if (it.canSell && priceEl.textContent) top.appendChild(priceEl);
      card.appendChild(top);
      var line = [it.spec, it.fits].filter(Boolean).join(' · ');
      if (line) card.appendChild(el('p', 'fits', line));
      var chosen = 0;
      if (it.canSell && it.options && it.options.length > 1) {
        var fs = el('fieldset', 'mats chips'); fs.appendChild(el('legend', null, 'Material'));
        it.options.forEach(function (o, i) {
          var lab = el('label', 'chip'), r = document.createElement('input');
          r.type = 'radio'; r.name = 'opt-' + idx; r.checked = i === 0;
          r.setAttribute('aria-label', o.label + ', ' + o.price);
          var short = o.label.replace(/, black or grey$/, '').replace(/^Standard PETG$/, 'PETG').replace(/^Carbon-fibre PETG$/, 'Carbon-fibre');
          r.addEventListener('change', function () { chosen = i; priceEl.textContent = o.price; });
          lab.appendChild(r); lab.appendChild(el('span', null, short + ' · ' + o.price)); fs.appendChild(lab);
        });
        card.appendChild(fs);
      }
      if (it.credit || it.code) {
        var meta = el('p', 'meta');
        if (it.credit) meta.appendChild(document.createTextNode(it.credit + (it.code ? ' · ' : '')));
        if (it.code) { meta.appendChild(document.createTextNode('Part code ')); meta.appendChild(el('b', null, it.code)); }
        card.appendChild(meta);
      }
      if (!it.canSell) card.appendChild(el('p', 'note', "The designer's licence doesn't allow selling prints, so grab the file and print it yourself"));
      var acts = el('div', 'acts');
      if (it.canSell) {
        var b = el('button', 'act buy', 'Order and pay'); b.type = 'button';
        b.addEventListener('click', function () { if (openCheckout) openCheckout(idx, chosen, b); else location.href = 'request.html'; });
        acts.appendChild(b);
      }
      [['video', 'Watch the test'], ['file', 'Get the file']].forEach(function (pair) {
        if (it[pair[0]]) { var a = el('a', 'act', pair[1]); a.href = it[pair[0]]; a.target = '_blank'; a.rel = 'noopener'; acts.appendChild(a); }
      });
      card.appendChild(acts);
      list.appendChild(card);
    });
    byId('approved-empty').hidden = items.length > 0;
    list.hidden = items.length === 0;
  }
  // Live shop prices from the staff page (matched by part code, one price per material option)
  function applyShopPrices(p) {
    var cfg = p && p.shop && p.shop.items; if (!cfg) return false;
    var changed = false;
    items.forEach(function (it) {
      var base = String(it.code || '').replace(/-R\d+$/, ''), c = cfg.filter(function (x) { return x.code === base; })[0];
      if (!c || !it.options) return;
      it.options.forEach(function (o, i) { if (c.options[i] && typeof c.options[i].price === 'number') { var m = money(c.options[i].price); if (o.price !== m) { o.price = m; changed = true; } } });
      it.price = it.options[0] && it.options[0].price;
    });
    return changed;
  }
  if (list) {
    applyShopPrices(FP.prices && FP.prices.get());
    renderShop();
    if (FP.prices) FP.prices.on(function (p) { if (applyShopPrices(p)) renderShop(); });
  }

  /* ------------------------------------------------ shop page: checkout panel
     One short form in a side panel (desktop) or bottom sheet (phone).
     It posts to the same Netlify form as the request page, with the same
     "Order: ..." first line, so the orders board reads it as before. */
  var co = byId('checkout');
  if (co && list) (function () {
    var form = byId('co-form'), sum = byId('co-summary'), optsBox = byId('co-opts'), optsWrap = byId('co-opts-wrap');
    var colourCf = byId('co-colour-cf'), colourCfWrap = byId('co-colour-cf-wrap'), colour = byId('co-colour'), colourWrap = byId('co-colour-wrap');
    var qty = byId('co-qty'), total = byId('co-total'), send = byId('co-send'), status = byId('co-status');
    var body = byId('co-body'), done = byId('co-done'), payLink = byId('co-pay'), doneText = byId('co-done-text');
    var idx = -1, opt = 0, opener = null, sending = false;
    var age = byId('co-age'), ageWrap = byId('co-age-wrap');
    function isAirsoft(it) { return !!it && (it.adult === true || it.category === 'Airsoft'); }

    function current() { var it = items[idx]; return { it: it, o: it && it.options ? it.options[opt] || it.options[0] : null }; }
    function unit() { var c = current(); return amount(c.o ? c.o.price : c.it.price); }
    function count() { var n = parseInt(qty.value, 10); return isNaN(n) ? 1 : Math.max(1, Math.min(5, n)); }
    function refresh() {
      var c = current(), t = unit() * count();
      total.textContent = money(t);
      send.textContent = 'Send order · ' + money(t);
      var cf = !!(c.o && c.o.cf);
      colourCfWrap.hidden = !cf; colourCf.required = cf; colourCf.disabled = !cf;
      colourWrap.hidden = cf; colour.disabled = cf;
      var adult = isAirsoft(c.it); ageWrap.hidden = !adult; age.required = adult; age.disabled = !adult;
      byId('co-minus').disabled = count() <= 1; byId('co-plus').disabled = count() >= 5;
    }
    function build() {
      var it = items[idx];
      sum.textContent = '';
      if (it.photos && it.photos.length) { var im = document.createElement('img'); im.src = it.photos[0].src; im.alt = ''; sum.appendChild(im); }
      var t = el('div');
      t.appendChild(el('h2', null, it.name)); t.lastChild.id = 'co-title';
      if (it.spec) t.appendChild(el('p', 'spec', it.spec));
      if (it.fits) t.appendChild(el('p', 'hint', it.fits));
      sum.appendChild(t);
      optsBox.textContent = '';
      var options = it.options || [];
      optsWrap.hidden = options.length < 2;
      options.forEach(function (o, i) {
        var lab = el('label', 'chip'), r = document.createElement('input');
        r.type = 'radio'; r.name = 'co-option'; r.value = String(i); r.checked = i === opt;
        r.addEventListener('change', function () { opt = i; refresh(); });
        lab.appendChild(r); lab.appendChild(el('span', null, o.label + ' · ' + o.price)); optsBox.appendChild(lab);
      });
      var replica = byId('co-replica');
      replica.placeholder = /revolver/i.test(it.name) ? 'e.g. the make and model of your revolver' : 'e.g. the make and model of your replica';
    }
    function showForm() { body.hidden = false; done.hidden = true; byId('co-foot').hidden = false; }
    function focusStart() {
      // On a phone, jumping into a field throws the keyboard over the sheet, so focus the heading instead.
      if (device.isPhone()) { var h = byId('co-title'); h.tabIndex = -1; h.focus(); return; }
      var first = [colourCf, byId('co-replica'), byId('co-name'), byId('co-email')].filter(function (i) { return !i.disabled && !i.value; })[0];
      (first || byId('co-replica')).focus();
    }
    openCheckout = function (i, o, from) {
      var it = items[i]; if (!it || !it.canSell) return;
      if (idx !== i || !done.hidden) { idx = i; form.reset(); qty.value = '1'; showForm(); status.textContent = ''; form.querySelectorAll('[aria-invalid]').forEach(function (x) { setErr(x, ''); }); }
      opt = it.options && it.options[o] ? o : 0;
      opener = from || null;
      build(); refresh();
      if (co.showModal) { if (!co.open) co.showModal(); } else co.setAttribute('open', '');
      setHash('order-' + idx + '-' + opt);
      focusStart();
    };
    byId('co-close').addEventListener('click', function () { co.close(); });
    byId('co-done-close').addEventListener('click', function () { co.close(); });
    co.addEventListener('click', function (e) { if (e.target === co && !sending) co.close(); });
    co.addEventListener('cancel', function (e) { if (sending) e.preventDefault(); });
    co.addEventListener('close', function () { clearHash(); if (opener && opener.focus) opener.focus(); });
    byId('co-minus').addEventListener('click', function () { qty.value = String(count() - 1); refresh(); });
    byId('co-plus').addEventListener('click', function () { qty.value = String(count() + 1); refresh(); });
    qty.addEventListener('input', refresh);
    liveClear(form);

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (sending) return;
      status.textContent = ''; status.className = 'status';
      var fields = [colourCf, byId('co-replica'), qty, byId('co-name'), byId('co-email'), age].filter(function (i) { return !i.disabled; });
      if (!validate(fields)) return;
      var c = current(), n = count(), t = unit() * n, price = money(t);
      var col = (c.o && c.o.cf ? colourCf.value : colour.value).trim();
      var replica = byId('co-replica').value.trim(), notes = byId('co-notes').value.trim();
      var title = (n > 1 ? n + ' × ' : '') + c.it.name + (c.o ? ', ' + c.o.label : '') + ' (' + price + ')';
      var lines = ['Order: ' + title, (c.o && c.o.cf ? 'Colour: ' : 'Colour preference: ') + col, 'Replica model: ' + replica];
      if (c.it.code) lines.push('Part code: ' + c.it.code);
      if (isAirsoft(c.it)) lines.push('Buyer confirmed they are 18 or over');
      if (notes) lines.push('Notes: ' + notes);
      var cats = ['Repair part', 'Airsoft', 'Tabletop', 'Comms and mapping', 'Something else'];
      var p = new URLSearchParams();
      p.set('form-name', 'part-request');
      p.set('bot-field', byId('co-bot').value);
      p.set('category', cats.indexOf(c.it.category) >= 0 ? c.it.category : 'Something else');
      p.set('details', lines.join('\n'));
      p.set('model', replica);
      p.set('quantity', String(n));
      p.set('name', byId('co-name').value.trim());
      p.set('email', byId('co-email').value.trim());
      p.set('order_item', c.it.name);
      p.set('order_option', c.o ? c.o.label : '');
      p.set('order_colour', col);
      p.set('order_total', price);
      if (c.it.code) p.set('part_code', c.it.code);
      if (isAirsoft(c.it)) p.set('age_check', 'Confirmed 18 or over');
      addUtm(p);
      if (PREVIEW) { status.textContent = 'This is the preview, so nothing was sent. Ordering works once the site is on Netlify.'; status.className = 'status err'; return; }
      sending = true; send.disabled = true; send.textContent = 'Sending…';
      postForm(p).then(function () {
        sending = false;
        var amt = t % 1 ? t.toFixed(2) : String(t);
        payLink.href = 'https://paypal.me/JoshJamesff/' + amt + 'GBP';
        payLink.textContent = 'Pay ' + price + ' with PayPal';
        doneText.textContent = 'Thanks, your order for ' + title.replace(/ \(.*\)$/, '') + ' is in. Pay now to get it on the printer. In PayPal, choose Goods and services and add your name as the note.';
        body.hidden = true; byId('co-foot').hidden = true; done.hidden = false;
        var h = byId('co-done-h'); h.tabIndex = -1; h.focus();
        if (session) session.setItem('fp-last-order', JSON.stringify({ href: payLink.href, price: price, at: Date.now() }));
        showPayBar();
      }).catch(function () {
        sending = false; send.disabled = false; refresh();
        status.textContent = "Couldn't send your order. Check your connection and try again."; status.className = 'status err';
      });
    });

    // After ordering, a slim bar keeps the PayPal button handy if they close the panel.
    function showPayBar() {
      var bar = byId('paybar'); if (!bar || !session) return;
      var last = null; try { last = JSON.parse(session.getItem('fp-last-order') || 'null'); } catch (e) { last = null; }
      if (!last || Date.now() - last.at > 6 * 3600 * 1000) { bar.hidden = true; return; }
      var a = byId('paybar-link'); a.href = last.href; a.textContent = 'Pay ' + last.price + ' with PayPal';
      bar.hidden = false;
    }
    byId('paybar-x').addEventListener('click', function () { if (session) session.removeItem('fp-last-order'); byId('paybar').hidden = true; });
    showPayBar();

    FP.openCheckout = openCheckout;
    FP.shopItems = items;
    // Links like shop.html#order-0-1 open the panel with that item and material.
    function fromHash() { var m = /^#order-(\d+)-(\d+)$/.exec(location.hash || ''); if (m) openCheckout(+m[1], +m[2], null); }
    fromHash();
    window.addEventListener('hashchange', fromHash);
  })();

  /* ------------------------------------------------ jobs page: project albums */
  var pdata = byId('projects-data'), album = byId('album');
  if (pdata && album) (function () {
    var projects = []; try { projects = JSON.parse(pdata.textContent) || []; } catch (e) { projects = []; }
    var byKey = {}; projects.forEach(function (p) { byKey[p.id] = p; });
    var track = byId('al-track'), thumbs = byId('al-thumbs'), countEl = byId('al-count'), cap = byId('al-caption');
    var prev = byId('al-prev'), next = byId('al-next');
    var cur = null, at = 0, opener = null, raf = 0;
    var SPEC = [['code', 'Part code'], ['material', 'Material'], ['process', 'Print'], ['design', 'Design'], ['fits', 'Fits']];

    function fill(p) {
      byId('al-group').textContent = p.groupLabel || '';
      byId('al-title').textContent = p.title;
      var s = byId('al-summary'); s.textContent = p.summary || ''; s.hidden = !p.summary;
      var dl = byId('al-spec'); dl.textContent = '';
      SPEC.forEach(function (k) { if (p[k[0]]) { dl.appendChild(el('dt', null, k[1])); dl.appendChild(el('dd', null, p[k[0]])); } });
      dl.hidden = !dl.children.length;
      var notes = byId('al-notes'); notes.textContent = p.notes || ''; notes.hidden = !p.notes;
      var warn = byId('al-airsoft'); if (warn) warn.hidden = p.group !== 'airsoft';
      var like = byId('al-like'); if (like) like.href = 'request.html#like-' + p.id;
      track.textContent = ''; thumbs.textContent = '';
      var n = p.photos.length;
      p.photos.forEach(function (ph, i) {
        var slide = el('figure', 'al-slide');
        slide.setAttribute('role', 'group'); slide.setAttribute('aria-roledescription', 'slide'); slide.setAttribute('aria-label', (i + 1) + ' of ' + n);
        var im = document.createElement('img'); im.src = ph.src; im.alt = ph.alt || ''; im.decoding = 'async';
        im.loading = i === 0 ? 'eager' : 'lazy'; slide.appendChild(im); track.appendChild(slide);
        if (n > 1) {
          var tb = el('button', 'al-thumb'); tb.type = 'button'; tb.setAttribute('aria-label', 'Photo ' + (i + 1) + ': ' + (ph.caption || ph.alt || ''));
          var ti = document.createElement('img'); ti.src = ph.src; ti.alt = ''; ti.loading = 'lazy'; tb.appendChild(ti);
          tb.addEventListener('click', function () { go(i, true); }); thumbs.appendChild(tb);
        }
      });
      thumbs.hidden = n < 2; prev.hidden = next.hidden = n < 2;
      album.classList.toggle('single', n < 2);
    }
    function ui() {
      if (!cur) return;
      var n = cur.photos.length, ph = cur.photos[at];
      countEl.textContent = n > 1 ? (at + 1) + ' / ' + n + (device.isTouch() ? ' · swipe' : '') : '';
      cap.textContent = ph.caption || ''; cap.hidden = !ph.caption;
      prev.disabled = at === 0; next.disabled = at === n - 1;
      Array.prototype.forEach.call(thumbs.children, function (b, i) { if (i === at) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
    }
    function go(i, smooth) {
      if (!cur) return;
      at = Math.max(0, Math.min(cur.photos.length - 1, i));
      track.scrollTo({ left: at * track.clientWidth, behavior: smooth && !reduceMotion ? 'smooth' : 'auto' });
      ui();
    }
    function openAlbum(id, from) {
      var p = byKey[id]; if (!p) return;
      cur = p; at = 0; opener = from || null;
      fill(p);
      if (album.showModal) { if (!album.open) album.showModal(); } else album.setAttribute('open', '');
      track.scrollLeft = 0; ui();
      setHash('album-' + id);
      (p.photos.length > 1 && !device.isTouch() ? next : byId('al-close')).focus();
    }
    track.addEventListener('scroll', function () {
      if (raf) return;
      raf = requestAnimationFrame(function () { raf = 0; if (!cur || !track.clientWidth) return; var i = Math.round(track.scrollLeft / track.clientWidth); if (i !== at) { at = i; ui(); } });
    }, { passive: true });
    prev.addEventListener('click', function () { go(at - 1, true); });
    next.addEventListener('click', function () { go(at + 1, true); });
    byId('al-close').addEventListener('click', function () { album.close(); });
    album.addEventListener('click', function (e) { if (e.target === album) album.close(); });
    album.addEventListener('keydown', function (e) {
      if (e.target.tagName === 'A') return;
      if (e.key === 'ArrowRight') { e.preventDefault(); go(at + 1, true); }
      else if (e.key === 'ArrowLeft') { e.preventDefault(); go(at - 1, true); }
      else if (e.key === 'Home') { e.preventDefault(); go(0, true); }
      else if (e.key === 'End') { e.preventDefault(); go(cur.photos.length - 1, true); }
    });
    album.addEventListener('close', function () { cur = null; clearHash(); if (opener) opener.focus(); });
    window.addEventListener('resize', function () { if (cur) go(at, false); });
    device.on(function () { ui(); });

    document.querySelectorAll('a.proj[data-album]').forEach(function (a) {
      a.addEventListener('click', function (e) { e.preventDefault(); openAlbum(a.getAttribute('data-album'), a); });
    });
    // Filter chips: All, then one per group in GROUPS
    var filters = byId('job-filters');
    if (filters) {
      var btns = filters.querySelectorAll('button[data-group]');
      Array.prototype.forEach.call(btns, function (b) {
        b.addEventListener('click', function () {
          var g = b.getAttribute('data-group');
          Array.prototype.forEach.call(btns, function (x) { x.setAttribute('aria-pressed', String(x === b)); });
          document.querySelectorAll('section[data-group]').forEach(function (sec) { sec.hidden = g !== 'all' && sec.getAttribute('data-group') !== g; });
          var shown = document.querySelectorAll('section[data-group]:not([hidden]) a.proj').length;
          byId('job-count').textContent = shown + (shown === 1 ? ' job' : ' jobs');
        });
      });
    }
    function fromHash() { var m = /^#album-([a-z0-9-]+)$/.exec(location.hash || ''); if (m && (!cur || cur.id !== m[1])) openAlbum(m[1], document.querySelector('a.proj[data-album="' + m[1] + '"]')); }
    fromHash();
    window.addEventListener('hashchange', fromHash);
  })();

  /* ------------------------------------------------ custom parts page: request form */
  var form = byId('req');
  if (!form) return;
  if (PREVIEW) byId('preview-note').hidden = false;

  // Old shop links (request.html#order-0-1) now open the checkout on the shop page.
  if (/^#order-\d+-\d+$/.test(location.hash)) { location.replace('shop.html' + location.hash); return; }

  var status = byId('status'), send = byId('send'), details = byId('details'), note = byId('airsoft-note');
  var DRAFT = 'fp-request-draft', KEEP = ['details', 'model', 'measurements', 'quantity', 'name', 'email', 'file_link'];
  liveClear(form);

  var age = byId('age_check'), ageWrap = byId('age-wrap');
  function airsoftUi() {
    var on = byId('cat-airsoft').checked;
    note.hidden = !on; ageWrap.hidden = !on; age.required = on; age.disabled = !on;
    if (!on) setErr(age, '');
  }
  // Print a file I found: link + licence tick
  var link = byId('file_link'), lic = byId('licence_ok'), linkWrap = byId('link-wrap'), linkSite = byId('link-site');
  var SITES = [[/makerworld\.com/i, 'MakerWorld'], [/cults3d\.com/i, 'Cults3D'], [/printables\.com/i, 'Printables'], [/thingiverse\.com/i, 'Thingiverse']];
  function printUi() {
    var on = byId('cat-print').checked;
    linkWrap.hidden = !on; link.required = on; link.disabled = !on; lic.required = on; lic.disabled = !on;
    if (!on) { setErr(link, ''); setErr(lic, ''); }
  }
  link.addEventListener('input', function () {
    var v = link.value, hit = SITES.filter(function (x) { return x[0].test(v); })[0];
    linkSite.textContent = hit ? hit[1] + ' link. Check the licence on that page before you send.' : 'MakerWorld, Cults3D, Printables or Thingiverse links all work.';
  });

  // Guided 3-path mode switcher (print / custom / comms)
  var flowRoot = byId('flow-root'), estDrawer = byId('est-drawer');
  var flowBtns = flowRoot ? flowRoot.querySelectorAll('[data-flow-btn]') : [];
  var curFlow = 'custom';
  function setFlow(mode, opts) {
    if (!flowRoot) return;
    opts = opts || {};
    curFlow = mode;
    flowRoot.setAttribute('data-flow', mode);
    flowBtns.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-flow-btn') === mode ? 'true' : 'false'); });
    var commsSec = byId('comms'), estSec = byId('estimate'), catField = byId('cat-field'), fitField = byId('fit-slice');
    if (commsSec) commsSec.hidden = mode !== 'comms';
    if (estSec) estSec.hidden = mode === 'comms';
    if (catField) catField.hidden = mode === 'print' || mode === 'comms';
    if (fitField) fitField.hidden = mode === 'comms';
    if (mode === 'print' && !byId('cat-print').checked && !opts.keepCat) pick('cat-print');
    else if (mode === 'comms' && !byId('cat-comms').checked && !opts.keepCat) pick('cat-comms');
    else if (mode === 'custom' && (byId('cat-print').checked || byId('cat-comms').checked) && !opts.keepCat) pick('cat-repair');
    if (opts.openEst && estDrawer) estDrawer.open = true;
    var estModeIn = document.querySelector('input[name=est-mode][value="' + (mode === 'print' ? 'stl' : 'size') + '"]');
    if (opts.syncEst && estModeIn && !estModeIn.checked) { estModeIn.checked = true; estModeIn.dispatchEvent(new Event('change', { bubbles: true })); }
    var reqH = byId('req-h');
    if (reqH) reqH.textContent = mode === 'print' ? 'Print a model you found' : mode === 'comms' ? 'Team comms enquiry' : 'Tell me what you need';
  }
  flowBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      var m = b.getAttribute('data-flow-btn');
      setFlow(m, { syncEst: true });
      if (isTemplate(details.value)) details.value = m === 'print' ? ASK['ask-print'] : '';
    });
  });

  form.querySelectorAll('input[name=category]').forEach(function (r) {
    r.addEventListener('change', function () {
      airsoftUi(); printUi();
      if (flowRoot) {
        if (r.id === 'cat-print' && curFlow !== 'print') setFlow('print', { keepCat: true });
        else if (r.id === 'cat-comms' && curFlow !== 'comms') setFlow('comms', { keepCat: true });
        else if (r.id !== 'cat-print' && r.id !== 'cat-comms' && curFlow !== 'custom') setFlow('custom', { keepCat: true });
      }
    });
  });
  airsoftUi(); printUi();

  // Fill the form in from the link: #ask-meshtastic and #ask-atak from the services above, #ask-minis from the Minis page
  var ASK = {
    'ask-meshtastic': 'Enquiry: Meshtastic nodes\nHow many nodes: \nPhones (Android or iPhone): \nWhere you\'ll use them: ',
    'ask-atak': 'Enquiry: ATAK team setup\nTeam size: \nPhones (Android or iPhone): \nRadios or Meshtastic already in use: ',
    'ask-watch': 'Enquiry: ATAK watch setup\nWatch model (or still choosing): \nAlready bought the watch (yes or no): \nPhone model (Android): ',
    'ask-slice': 'Fit-slice first, please\nWhat it has to fit: \nThe part that matters most (hole, clip, slot): ',
    'ask-print': 'Print request\nHow many: \nColour and material, if you mind: \nAnything to change (size, scale): ',
    'ask-made': 'Made to fit\nWhat it needs to do: \nWhere it goes, or what it has to fit: \nRough size in mm: \nHow many: ',
    'ask-minis': 'Enquiry: Resin miniatures\nModel or file link: \nHow many: \nScale (28 mm, 32 mm or other): \nSupports removed or left on: '
  };
  var WATCH_NAMES = {
    'gw4-44': 'Galaxy Watch 4 (44 mm)',
    'gw4-classic-46': 'Galaxy Watch 4 Classic (46 mm)',
    'gw5-44': 'Galaxy Watch 5 (44 mm)',
    'gw6-classic-47': 'Galaxy Watch 6 Classic (47 mm)',
    'gw5-pro-45': 'Galaxy Watch 5 Pro (45 mm)',
    'oneplus-watch-3': 'OnePlus Watch 3 (46 mm)'
  };
  // #like-<job id> from a Jobs album, #reorder-<part code> from the shop's part-code lookup
  var jobsIndex = {}; try { jobsIndex = JSON.parse((byId('jobs-index') || {}).textContent || '{}'); } catch (e) { jobsIndex = {}; }
  Object.keys(jobsIndex).forEach(function (id) { ASK['like-' + id] = 'Like this job: ' + jobsIndex[id].t + '\nWhat it needs to fit: \nAnything different from the one in the photos: '; });
  function dynamicAsk(h) {
    var m = /^reorder-(FP-[A-Z]{3}-\d{4}(?:-R\d{1,2})?)$/.exec(h);
    if (m) return 'Reorder: ' + m[1] + '\nHow many: \nSame material and colour as last time (yes or say what to change): ';
    var wm = /^ask-watch-([a-z0-9-]+)$/.exec(h);
    if (wm && WATCH_NAMES[wm[1]]) return 'Enquiry: ATAK watch setup\nWatch model: ' + WATCH_NAMES[wm[1]] + '\nAlready bought the watch (yes or no): \nPhone model (Android): ';
    return ASK[h];
  }
  function isTemplate(v) { v = (v || '').trim(); return !v || /^Reorder: FP-[A-Z]{3}-\d{4}(-R\d{1,2})?\nHow many: \nSame material and colour as last time \(yes or say what to change\):$/.test(v) || /^Enquiry: ATAK watch setup\nWatch model: .+\nAlready bought the watch \(yes or no\): \nPhone model \(Android\):$/.test(v) || Object.keys(ASK).some(function (k) { return ASK[k].trim() === v; }); }
  function pick(id) { var r = byId(id); if (r) { r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true })); } }
  function toForm() {
    byId('request').scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
    if (!device.isPhone()) setTimeout(function () { details.focus({ preventScroll: true }); var e = details.value.length; details.setSelectionRange(e, e); }, 400);
  }
  function fromHash() {
    var h = decodeURIComponent((location.hash || '').slice(1));
    if (h === 'estimate') {
      setFlow('print', { openEst: true });
      var est = byId('estimate'); if (est) est.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
      return true;
    }
    if (h === 'comms') {
      setFlow('comms');
      var cm = byId('comms'); if (cm) cm.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
      return true;
    }
    if (h === 'request') {
      setFlow('custom');
      toForm(); return true;
    }
    var text = dynamicAsk(h);
    if (!text) return false;
    // Don't throw away something they've already typed.
    if (isTemplate(details.value)) details.value = text;
    if (h === 'ask-minis') { setFlow('custom', { keepCat: true }); pick('cat-tabletop'); }
    else if (h === 'ask-made') { setFlow('custom', { keepCat: true }); pick('cat-home'); }
    else if (h === 'ask-print') { setFlow('print', { keepCat: true }); pick('cat-print'); }
    else if (h === 'ask-slice') { setFlow('custom', { keepCat: true }); pick('cat-repair'); var fs1 = form.querySelector('input[name=fit_slice]:not([value="No thanks"])'); if (fs1) fs1.checked = true; }
    else if (/^ask-/.test(h)) { setFlow('comms', { keepCat: true }); pick('cat-comms'); }
    else if (/^like-/.test(h)) { var g = (jobsIndex[h.slice(5)] || {}).g; setFlow(g === 'comms' ? 'comms' : 'custom', { keepCat: true }); pick(g === 'airsoft' ? 'cat-airsoft' : g === 'comms' ? 'cat-comms' : g === 'tabletop' ? 'cat-tabletop' : g === 'home' ? 'cat-home' : 'cat-other'); }
    else if (/^reorder-FP-AIR/.test(h)) { setFlow('custom', { keepCat: true }); pick('cat-airsoft'); }
    else if (/^reorder-FP-REP/.test(h)) { setFlow('custom', { keepCat: true }); pick('cat-repair'); }
    else if (/^reorder-FP-TAB/.test(h)) { setFlow('custom', { keepCat: true }); pick('cat-tabletop'); }
    toForm(); return true;
  }

  // Keep a draft for this tab, so a wrong tap or a page reload doesn't lose the message.
  function saveDraft() {
    if (!session) return;
    var d = {}; KEEP.forEach(function (k) { d[k] = byId(k).value; });
    var c = form.querySelector('input[name=category]:checked'); d.category = c ? c.id : '';
    session.setItem(DRAFT, JSON.stringify(d));
  }
  function loadDraft() {
    if (!session) return;
    var d = null; try { d = JSON.parse(session.getItem(DRAFT) || 'null'); } catch (e) { d = null; }
    if (!d) return;
    KEEP.forEach(function (k) { if (d[k] != null && d[k] !== '') byId(k).value = d[k]; });
    if (d.category) pick(d.category);
    if (d.model || d.measurements || (d.quantity && d.quantity !== '1')) form.querySelector('details.extra').open = true;
  }
  form.addEventListener('input', saveDraft);
  form.addEventListener('change', saveDraft);
  loadDraft();
  if (!fromHash()) {
    var checkedCat = form.querySelector('input[name=category]:checked');
    setFlow(checkedCat && checkedCat.id === 'cat-print' ? 'print' : checkedCat && checkedCat.id === 'cat-comms' ? 'comms' : 'custom', { keepCat: true });
  }
  window.addEventListener('hashchange', fromHash);

  // Photos
  var MAX = 3, files = [];
  var wrap = byId('photos'), add = byId('add-photo'), picker = byId('photo-picker');
  add.addEventListener('click', function () { picker.click(); });
  picker.addEventListener('change', function () {
    Array.prototype.slice.call(picker.files).forEach(function (f) {
      if (files.length < MAX && /^image\//.test(f.type || 'image/')) files.push(f);
    });
    picker.value = ''; drawThumbs();
  });
  function drawThumbs() {
    wrap.querySelectorAll('.thumb').forEach(function (t) { var i = t.querySelector('img'); if (i) URL.revokeObjectURL(i.src); t.remove(); });
    files.forEach(function (f, i) {
      var t = el('div', 'thumb');
      var img = document.createElement('img'); img.alt = 'Photo ' + (i + 1); img.src = URL.createObjectURL(f);
      var x = el('button', null, '×'); x.type = 'button';
      x.setAttribute('aria-label', 'Remove photo ' + (i + 1));
      x.addEventListener('click', function () { files.splice(i, 1); drawThumbs(); add.focus(); });
      t.appendChild(img); t.appendChild(x); wrap.insertBefore(t, add);
    });
    add.hidden = files.length >= MAX;
    byId('photo-count').textContent = files.length ? files.length + ' of ' + MAX + ' added' : '';
  }

  // Shrink photos to 1600 px JPEGs so uploads stay small
  function shrink(file) {
    return new Promise(function (resolve) {
      var url = URL.createObjectURL(file), img = new Image();
      img.onload = function () {
        var s = Math.min(1, 1600 / Math.max(img.naturalWidth, img.naturalHeight));
        var c = document.createElement('canvas');
        c.width = Math.round(img.naturalWidth * s); c.height = Math.round(img.naturalHeight * s);
        c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
        URL.revokeObjectURL(url);
        c.toBlob(function (b) { resolve(b || file); }, 'image/jpeg', 0.82);
      };
      img.onerror = function () { URL.revokeObjectURL(url); resolve(file); };
      img.src = url;
    });
  }

  function say(msg, err) { status.textContent = msg; status.className = 'status' + (err ? ' err' : ''); }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    say('', false);
    var cat = form.querySelector('input[name=category]');
    if (!validate([cat].concat(link.disabled ? [] : [link, lic], [details, byId('quantity'), byId('name'), byId('email')], age.disabled ? [] : [age]))) return;
    if (!link.disabled && /^Print request$/m.test(details.value)) details.value = details.value.replace(/^Print request$/m, 'Print request: ' + link.value.trim());
    if (PREVIEW) { say('This is the preview, so nothing was sent. The form works once the site is on Netlify.', true); return; }
    send.disabled = true; send.textContent = files.length ? 'Preparing photos…' : 'Sending…';
    var fd = new FormData(form);
    ['photo1', 'photo2', 'photo3', 'model_file'].forEach(function (n) { fd.delete(n); });
    addUtm(fd);
    var slice = form.querySelector('input[name=fit_slice]:checked'), live = FP.prices && FP.prices.get();
    if (slice && slice.hasAttribute('data-i') && live && live.fitSlice) { var so = live.fitSlice.options[+slice.getAttribute('data-i')]; if (so) fd.set('fit_slice', slice.value + ' (' + money(so.price) + ')'); }
    var model = FP.quote && FP.quote.attachment ? FP.quote.attachment() : null;
    Promise.all(files.map(shrink)).then(function (blobs) {
      send.textContent = 'Sending…';
      blobs.forEach(function (b, i) { fd.append('photo' + (i + 1), b, 'photo' + (i + 1) + '.jpg'); });
      if (model) fd.append('model_file', model, model.name);
      return postForm(fd);
    }).then(function () {
      if (session) session.removeItem(DRAFT);
      form.hidden = true; var d = byId('done');
      d.hidden = false; d.focus();
    }).catch(function () {
      say("Couldn't send your request. Check your connection and try again.", true);
      send.disabled = false; send.textContent = 'Send request';
    });
  });
  byId('again').addEventListener('click', function () {
    form.reset(); files = []; drawThumbs(); airsoftUi(); printUi(); if (FP.quote && FP.quote.reset) FP.quote.reset();
    byId('done').hidden = true; form.hidden = false; send.disabled = false; send.textContent = 'Send request';
    form.querySelector('input[name=category]').focus();
  });
})();
