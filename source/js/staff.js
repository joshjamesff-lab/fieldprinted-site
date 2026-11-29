/* Staff page and orders board. Everything private comes from /api/staff/* (a Netlify
   Function) after sign-in: no passwords or tokens are in this file.
   The session is an HttpOnly cookie, so this script never sees it either. */
(function () {
  'use strict';
  var FP = window.FP || {};
  var device = FP.device || { isPhone: function () { return false; }, on: function () {} };
  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }

  var me = null, staff = [], stages = [], orders = [], show = 'open', timer = 0, editing = {}, known = null, soundOn = false, audio = null, lastOk = 0;

  function api(path, opts) {
    opts = opts || {};
    return fetch('/api/staff/' + path, {
      method: opts.method || 'GET',
      credentials: 'same-origin',
      cache: 'no-store',
      headers: opts.body ? { 'Content-Type': 'application/json' } : {},
      body: opts.body ? JSON.stringify(opts.body) : undefined
    }).then(function (r) {
      return r.text().then(function (t) {
        var data = null; try { data = t ? JSON.parse(t) : null; } catch (e) { data = null; }
        return { status: r.status, ok: r.ok, data: data || {} };
      });
    });
  }

  function ago(t) {
    if (!t) return '';
    var ms = typeof t === 'number' ? t : Date.parse(t); if (isNaN(ms)) return '';
    var s = Math.max(0, (Date.now() - ms) / 1000);
    if (s < 60) return 'just now';
    if (s < 3600) return Math.round(s / 60) + ' min ago';
    if (s < 86400) return Math.round(s / 3600) + ' h ago';
    var d = new Date(ms);
    return d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }) + ' ' + d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
  }

  /* ---------------------------------------------------------------- views */
  function missing(msg) { var m = $('st-missing'); m.textContent = msg; m.hidden = false; $('st-login').hidden = true; $('st-app').hidden = true; }
  function showLogin(msg) {
    stop(); me = null;
    $('st-app').hidden = true; $('st-login').hidden = false; $('st-intro').textContent = 'Sign in to see incoming orders and hand jobs over.';
    $('st-status').textContent = msg || ''; $('st-status').className = 'status' + (msg ? ' err' : '');
    if (!device.isPhone()) $('st-user-in').focus();
  }
  function showApp(d) {
    me = d.user; staff = d.staff || []; stages = d.stages || [];
    $('st-login').hidden = true; $('st-app').hidden = false; $('st-missing').hidden = true;
    $('st-me').textContent = me.name;
    $('st-intro').textContent = 'Every order and request from the website, who has it and where it\u2019s up to.';
    loadOrders(); start();
  }
  // New orders show up within about 30 seconds while the page is open.
  function start() { stop(); timer = setInterval(function () { if (!document.hidden) loadOrders(); else tickChecked(); }, 30000); }
  document.addEventListener('visibilitychange', function () { if (!document.hidden && me) loadOrders(); });
  function stop() { if (timer) clearInterval(timer); timer = 0; }

  /* ---------------------------------------------------------------- session */
  function boot() {
    api('session').then(function (r) {
      if (r.status === 404) return missing('Staff sign-in isn’t switched on for this copy of the site. It needs the Netlify Functions deploy (see DEPLOY.txt), not a drag-and-drop deploy.');
      if (r.status === 503) return missing('Staff sign-in is deployed but not set up yet. Missing in Netlify: ' + (r.data.missing || []).join(', ') + '.');
      if (r.ok) return showApp(r.data);
      showLogin('');
    }).catch(function () { missing('Couldn’t reach the server. Check your connection and reload.'); });
  }

  $('st-form').addEventListener('submit', function (e) {
    e.preventDefault();
    var u = $('st-user-in'), p = $('st-pass'), st = $('st-status'), go = $('st-go');
    st.className = 'status'; st.textContent = '';
    if (!u.value.trim() || !p.value) { st.textContent = 'Enter your name and password.'; st.className = 'status err'; (u.value.trim() ? p : u).focus(); return; }
    go.disabled = true; go.textContent = 'Signing in…';
    api('login', { method: 'POST', body: { username: u.value.trim(), password: p.value } }).then(function (r) {
      go.disabled = false; go.textContent = 'Sign in';
      if (r.ok) { p.value = ''; return showApp(r.data); }
      p.value = ''; p.focus();
      st.className = 'status err';
      st.textContent = r.status === 429 ? 'Too many tries. Wait 15 minutes and try again.'
        : r.status === 503 ? 'Staff sign-in isn’t set up yet.'
        : 'That name and password don’t match.';
    }).catch(function () { go.disabled = false; go.textContent = 'Sign in'; st.className = 'status err'; st.textContent = 'Couldn’t reach the server. Try again.'; });
  });
  $('st-out').addEventListener('click', function () { api('logout', { method: 'POST', body: {} }).then(function () { showLogin(''); }); });

  /* ---------------------------------------------------------------- orders and handoff */
  function closed(o) { return o.handoff.stage === 'done' || o.handoff.stage === 'posted'; }
  function isNew(o) { return !closed(o) && !o.handoff.assignee && Date.now() - Date.parse(o.created_at) < 48 * 3600 * 1000; }
  function stageLabel(v) { var s = stages.filter(function (x) { return x.value === v; })[0]; return s ? s.label : v; }
  function tickChecked() {
    if (!lastOk) return;
    var s = Math.round((Date.now() - lastOk) / 1000);
    $('ord-checked').textContent = 'Checked ' + (s < 10 ? 'just now' : s < 90 ? s + ' s ago' : Math.round(s / 60) + ' min ago');
  }
  setInterval(tickChecked, 10000);
  function loadOrders() {
    return api('orders').then(function (r) {
      if (r.status === 401) return showLogin('Signed out. Sign in again.');
      var err = $('ord-err');
      if (!r.ok) { err.hidden = false; err.textContent = r.data.message || 'Couldn\u2019t load orders from Netlify.'; $('ord-dot').className = 'dot bad'; return; }
      err.hidden = true; $('ord-dot').className = 'dot ok';
      orders = r.data.orders || [];
      var ids = orders.map(function (o) { return o.id; });
      if (known && ids.some(function (id) { return known.indexOf(id) < 0; })) beep();
      known = ids;
      lastOk = Date.now(); tickChecked();
      draw();
    }).catch(function () { var err = $('ord-err'); err.hidden = false; err.textContent = 'Couldn\u2019t reach the server. It will try again in 30 seconds.'; $('ord-dot').className = 'dot bad'; });
  }
  $('ord-refresh').addEventListener('click', loadOrders);
  function money(n) { return '\u00A3' + (n % 1 ? n.toFixed(2) : n); }
  function draw() {
    var open = orders.filter(function (o) { return !closed(o); });
    var done = orders.filter(closed);
    var mine = open.filter(function (o) { return o.handoff.assignee === me.id; });
    var value = open.reduce(function (sum, o) { return sum + (o.kind === 'Order' ? parseFloat((o.price || '').replace(/[^0-9.]/g, '')) || 0 : 0); }, 0);
    $('n-open').textContent = open.length; $('n-done').textContent = done.length; $('n-mine').textContent = mine.length;
    $('n-value').textContent = money(value);
    var list = show === 'all' ? orders : show === 'mine' ? mine : show === 'done' ? done : open;
    var box = $('ord-list');
    // Don't redraw a card someone is part way through editing.
    var keep = {};
    Object.keys(editing).forEach(function (id) { var c = box.querySelector('[data-id="' + id + '"]'); if (c) keep[id] = c; });
    box.textContent = '';
    list.forEach(function (o) { box.appendChild(keep[o.id] || card(o)); });
    var empty = $('ord-empty'); empty.hidden = list.length > 0;
    empty.textContent = show === 'open' ? 'No open orders. New ones appear here within about 30 seconds of being sent.' : show === 'mine' ? 'Nothing is with you right now.' : show === 'done' ? 'Nothing marked done yet.' : 'No orders or requests yet.';
    document.title = (open.length ? '(' + open.length + ') ' : '') + 'Orders | Field Printed';
  }
  function beep() {
    if (!soundOn || !audio) return;
    [0, 0.18].forEach(function (at) {
      var o = audio.createOscillator(), g = audio.createGain();
      o.type = 'square'; o.frequency.value = 880; g.gain.value = 0.06;
      o.connect(g); g.connect(audio.destination); o.start(audio.currentTime + at); o.stop(audio.currentTime + at + 0.12);
    });
  }
  $('sound').addEventListener('click', function () {
    soundOn = !soundOn;
    if (soundOn && !audio) { try { audio = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { soundOn = false; } }
    this.setAttribute('aria-pressed', soundOn ? 'true' : 'false'); this.textContent = soundOn ? 'Sound on' : 'Sound off';
    beep();
  });
  document.querySelectorAll('.st-tools .tabs button').forEach(function (b) {
    b.addEventListener('click', function () {
      show = b.getAttribute('data-show');
      document.querySelectorAll('.st-tools .tabs button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      draw();
    });
  });

  var uid = 0;
  function field(label, input) { var f = el('div', 'field'), id = 'h' + (++uid); input.id = id; var l = el('label', null, label); l.htmlFor = id; f.appendChild(l); f.appendChild(input); return f; }
  function card(o) {
    var c = el('article', 'oc' + (closed(o) ? ' is-closed' : isNew(o) ? ' is-new' : '')); c.setAttribute('data-id', o.id);
    var top = el('div', 'oc-top');
    top.appendChild(el('span', 'badge ' + o.kind.toLowerCase(), o.kind));
    if (isNew(o)) top.appendChild(el('span', 'badge new', 'New'));
    if (o.handoff.stage && o.handoff.stage !== 'new') top.appendChild(el('span', 'badge stage', stageLabel(o.handoff.stage)));
    if (o.category) top.appendChild(el('span', 'badge', o.category));
    top.appendChild(el('span', 'oc-when', ago(o.created_at)));
    c.appendChild(top);
    c.appendChild(el('h3', null, o.title));
    if (o.price) c.appendChild(el('p', 'price', o.price));
    var who = el('p', 'who'); who.appendChild(document.createTextNode(o.name || 'No name'));
    if (o.email) { who.appendChild(el('span', null, ' · ')); var a = el('a', null, o.email); a.href = 'mailto:' + o.email; who.appendChild(a); }
    c.appendChild(who);
    if (o.extra && o.extra.length) { var dl = el('dl'); o.extra.forEach(function (p) { dl.appendChild(el('dt', null, p[0])); dl.appendChild(el('dd', null, p[1])); }); c.appendChild(dl); }
    if (o.details) {
      var d = el('p', 'details clamp', o.details); c.appendChild(d);
      if (device.isPhone() && o.details.split('\n').length > 4) {
        var mb = el('button', 'more-btn', 'Show all'); mb.type = 'button';
        mb.addEventListener('click', function () { d.classList.toggle('clamp'); mb.textContent = d.classList.contains('clamp') ? 'Show all' : 'Show less'; });
        c.appendChild(mb);
      }
    }
    if ((o.photos && o.photos.length) || (o.files && o.files.length)) {
      var ph = el('div', 'acts photos');
      (o.photos || []).forEach(function (u, i) { if (!/^https:\/\//.test(u)) return; var a2 = el('a', null, 'Photo ' + (i + 1)); a2.href = u; a2.target = '_blank'; a2.rel = 'noopener noreferrer'; ph.appendChild(a2); });
      (o.files || []).forEach(function (u) { if (!/^https:\/\//.test(u)) return; var a3 = el('a', null, '3D file'); a3.href = u; a3.target = '_blank'; a3.rel = 'noopener noreferrer'; ph.appendChild(a3); });
      c.appendChild(ph);
    }

    // Handoff: who has it, what stage, a short note for the next person.
    var h = el('div', 'handoff');
    var who2 = document.createElement('select');
    who2.appendChild(new Option('Nobody yet', ''));
    staff.forEach(function (s) { who2.appendChild(new Option(s.name + (s.id === me.id ? ' (me)' : ''), s.id)); });
    who2.value = o.handoff.assignee || '';
    var stg = document.createElement('select');
    stages.forEach(function (s) { stg.appendChild(new Option(s.label, s.value)); });
    stg.value = o.handoff.stage || 'new';
    var note = document.createElement('input'); note.type = 'text'; note.maxLength = 280; note.value = o.handoff.note || ''; note.placeholder = 'e.g. CAD done, needs printing in grey';
    h.appendChild(field('Who has it', who2)); h.appendChild(field('Stage', stg));
    var nf = field('Note for the next person', note); nf.classList.add('wide'); h.appendChild(nf);
    var row = el('div', 'row'), save = el('button', 'act buy', 'Save'), saved = el('span', 'saved');
    save.type = 'button';
    if (o.handoff.updatedBy) saved.textContent = 'Last change by ' + o.handoff.updatedByName + ', ' + ago(o.handoff.updatedAt);
    var take = null;
    if (!o.handoff.assignee) { take = el('button', 'act', 'Take it'); take.type = 'button'; take.addEventListener('click', function () { who2.value = me.id; if (stg.value === 'new') stg.value = stages[1] ? stages[1].value : stg.value; commit(); }); }
    row.appendChild(save); if (take) row.appendChild(take); row.appendChild(saved);
    h.appendChild(row);
    [who2, stg, note].forEach(function (i) { i.addEventListener('input', function () { editing[o.id] = true; }); });
    var doneBtn = el('button', 'done-btn', closed(o) ? 'Reopen' : 'Mark done'); doneBtn.type = 'button';
    doneBtn.addEventListener('click', function () {
      if (closed(o)) stg.value = o.handoff.assignee ? 'printing' : 'new'; else stg.value = 'done';
      doneBtn.disabled = true; commit();
    });
    function commit() {
      save.disabled = true; saved.textContent = 'Saving…';
      api('orders/' + encodeURIComponent(o.id), { method: 'POST', body: { assignee: who2.value, stage: stg.value, note: note.value } }).then(function (r) {
        save.disabled = false; doneBtn.disabled = false;
        if (r.status === 401) return showLogin('Signed out. Sign in again.');
        if (!r.ok) { saved.textContent = r.data.message || 'Couldn’t save. Try again.'; return; }
        delete editing[o.id];
        o.handoff = r.data.handoff;
        draw();
        var s2 = $('ord-list').querySelector('[data-id="' + o.id + '"] .saved'); if (s2) s2.textContent = 'Saved';
      }).catch(function () { save.disabled = false; doneBtn.disabled = false; saved.textContent = 'Couldn’t save. Try again.'; });
    }
    save.addEventListener('click', commit);
    c.appendChild(h);
    c.appendChild(doneBtn);
    return c;
  }

  /* ---------------------------------------------------------------- prices
     Edits the live price list (/api/staff/prices). The form is built from the price list
     itself, so new items added to source/prices.json show up here after a deploy. */
  var prices = null, priceDefaults = null, priceDirty = false;
  function pget(o, path) { return path.split('.').reduce(function (x, k) { return x == null ? x : x[k]; }, o); }
  function pset(o, path, v) { var ks = path.split('.'), last = ks.pop(); ks.reduce(function (x, k) { return x[k]; }, o)[last] = v; }
  function gbp(n) { return '£' + (Math.round(n * 100) / 100).toFixed(2).replace(/\.00$/, ''); }
  function num(path, label, unit, opts) {
    opts = opts || {};
    var f = el('label', 'pr-field'); f.appendChild(el('span', null, label));
    var w = el('span', 'pr-unit'), i = document.createElement('input');
    i.type = 'number'; i.min = '0'; i.step = opts.step || 'any'; i.inputMode = 'decimal'; i.setAttribute('data-path', path);
    if (opts.scale) i.setAttribute('data-scale', opts.scale);
    var v = pget(prices, path); i.value = String(opts.scale ? Math.round(v * opts.scale * 100) / 100 : v);
    if (unit && unit.charAt(0) === '£') { w.appendChild(el('span', null, '£')); unit = unit.slice(1); }
    w.appendChild(i); if (unit) w.appendChild(el('span', null, unit)); f.appendChild(w);
    return f;
  }
  function cellInput(path, opts) {
    opts = opts || {};
    var i = document.createElement('input'); i.setAttribute('data-path', path);
    var v = pget(prices, path);
    if (typeof v === 'boolean') { i.type = 'checkbox'; i.checked = v; }
    else { i.type = 'number'; i.min = '0'; i.step = 'any'; i.inputMode = 'decimal'; if (opts.scale) i.setAttribute('data-scale', opts.scale); i.value = String(opts.scale ? Math.round(v * opts.scale * 100) / 100 : v); }
    if (opts.label) i.setAttribute('aria-label', opts.label);
    var td = el('td'); td.appendChild(i); return td;
  }
  function group(title, hint) { var g = el('fieldset', 'pr-group'); var h = el('h3', null, title); g.appendChild(h); if (hint) g.appendChild(el('p', 'hint', hint)); return g; }
  function grid(fields) { var d = el('div', 'pr-grid'); fields.forEach(function (f) { d.appendChild(f); }); return d; }
  function wrapped(t) { var w = el('div', 'scroll-x'); w.appendChild(t); return w; }
  function table(head) { var t = el('table', 'pr-table'), th = el('thead'), tr = el('tr'); head.forEach(function (h) { tr.appendChild(el('th', null, h)); }); th.appendChild(tr); t.appendChild(th); t.appendChild(el('tbody')); return t; }

  // Josh's rule: filament cost × markup + hours × hourly rate + setup. Luke gets a share of the profit
  // (price − postage − filament, and − machine time if ticked), so the suggestion leaves Josh his rule price.
  function costsFor(o, all) {
    var e = all.estimator, sh = all.shop;
    var m = e.materials.filter(function (x) { return x.id === o.material; })[0]; if (!m) return null;
    var fil = o.grams / 1000 * m.pricePerKg, mt = o.hours * m.hourlyRate;
    return { rule: fil * e.filamentMarkup + mt + e.setupFee, costs: fil + (sh.shareCountsMachineTime ? mt : 0), s: sh.designerSharePct / 100, post: sh.postage };
  }
  function ruleFor(o) {
    var c = costsFor(o, readForm()); if (!c || c.s >= 1) return null;
    return Math.ceil(Math.round(((c.rule - c.s * c.costs) / (1 - c.s) + c.post) * 100) / 100);
  }
  function shareFor(o) {
    var c = costsFor(o, readForm()); if (!c) return null;
    return Math.max(0, c.s * (o.price - c.post - c.costs));
  }
  function drawRules() {
    Array.prototype.forEach.call(document.querySelectorAll('[data-rule]'), function (span) {
      var path = span.getAttribute('data-rule'), o = pget(readForm(), path), r = ruleFor(o);
      span.firstChild.textContent = r == null ? '' : 'Rule: ' + gbp(r);
      span.classList.toggle('diff', r != null && r !== o.price);
      span.lastChild.hidden = r == null || r === o.price;
    });
    Array.prototype.forEach.call(document.querySelectorAll('[data-share]'), function (td) {
      var v = shareFor(pget(readForm(), td.getAttribute('data-share')));
      td.textContent = v == null ? '' : '£' + v.toFixed(2);
    });
  }

  function buildPriceForm() {
    var f = $('pr-form'); f.textContent = '';
    var g = group('Pricing rule', 'Every print: filament cost × markup + print hours × the material’s hourly rate + setup, never under the minimum. Then design work and postage.');
    g.appendChild(grid([num('estimator.filamentMarkup', 'Filament markup', '×'), num('estimator.setupFee', 'Setup per order', '£'), num('estimator.minimumOrder', 'Minimum before postage', '£'),
      num('estimator.postageUk', 'UK postage on estimates', '£'), num('estimator.designRatePerHour', 'Design work', '£/hour'), num('estimator.wasteFactor', 'Filament waste allowance', '×')]));
    f.appendChild(g);

    g = group('Materials', 'Untick a material to take it off the rough-price estimator.');
    var t = table(['Material', '£ per kg', '£ per hour', 'Offered']);
    prices.estimator.materials.forEach(function (m, i) {
      var tr = el('tr'); tr.appendChild(el('th', null, m.label));
      tr.appendChild(cellInput('estimator.materials.' + i + '.pricePerKg', { label: m.label + ' price per kg' }));
      tr.appendChild(cellInput('estimator.materials.' + i + '.hourlyRate', { label: m.label + ' price per hour' }));
      tr.appendChild(cellInput('estimator.materials.' + i + '.offered', { label: m.label + ' offered' }));
      t.tBodies[0].appendChild(tr);
    });
    g.appendChild(wrapped(t)); f.appendChild(g);

    g = group('Quantity discounts', 'Off the printing part of an estimate.');
    t = table(['From', 'Discount %']);
    prices.estimator.quantityDiscounts.forEach(function (d, i) {
      var tr = el('tr'); tr.appendChild(el('th', null, d.minQty + ' or more'));
      tr.appendChild(cellInput('estimator.quantityDiscounts.' + i + '.rate', { scale: 100, label: 'Discount for ' + d.minQty + ' or more, percent' }));
      t.tBodies[0].appendChild(tr);
    });
    g.appendChild(wrapped(t)); f.appendChild(g);

    if (prices.shop) {
      g = group('Shop kit', 'Price is what customers pay, with UK postage. Luke gets his share of the profit on each sale: the price less postage and filament. "Rule" is the price that still leaves you your normal rule price after his share; press Use to take it.');
      g.appendChild(grid([num('shop.designerSharePct', 'Luke’s share of profit', '%'), num('shop.postage', 'Postage in shop prices', '£')]));
      var mtw = el('label', 'check'), mtc = el('input'); mtc.type = 'checkbox'; mtc.setAttribute('data-path', 'shop.shareCountsMachineTime');
      mtc.checked = !!pget(prices, 'shop.shareCountsMachineTime'); mtw.appendChild(mtc); mtw.appendChild(el('span', null, 'Count machine time as a cost too (smaller profit, so a smaller share for Luke)'));
      g.appendChild(mtw);
      t = table(['Item', 'Grams', 'Hours', 'Price', 'Luke gets', '']);
      prices.shop.items.forEach(function (it, i) {
        it.options.forEach(function (o, j) {
          var base = 'shop.items.' + i + '.options.' + j, tr = el('tr');
          tr.appendChild(el('th', null, it.name + ', ' + o.label.replace(/, black or grey$/, '')));
          tr.appendChild(cellInput(base + '.grams', { label: it.name + ' ' + o.label + ' grams' }));
          tr.appendChild(cellInput(base + '.hours', { label: it.name + ' ' + o.label + ' hours' }));
          tr.appendChild(cellInput(base + '.price', { label: it.name + ' ' + o.label + ' price in pounds' }));
          var sh = el('td', 'pr-share'); sh.setAttribute('data-share', base); tr.appendChild(sh);
          var td = el('td'), span = el('span', 'pr-rule'); span.setAttribute('data-rule', base);
          span.appendChild(document.createTextNode(''));
          var use = el('button', 'act', 'Use'); use.type = 'button';
          use.addEventListener('click', function () { var r = ruleFor(pget(readForm(), base)); if (r != null) { var inp = f.querySelector('[data-path="' + base + '.price"]'); inp.value = String(r); changed(); } });
          span.appendChild(use); td.appendChild(span); tr.appendChild(td);
          t.tBodies[0].appendChild(tr);
        });
      });
      var wrap = el('div', 'scroll-x'); wrap.appendChild(t); g.appendChild(wrap); f.appendChild(g);
    }

    g = group('Fit-slice', 'Test slice prices, credited to the order.');
    g.appendChild(grid(prices.fitSlice.options.map(function (o, i) { return num('fitSlice.options.' + i + '.price', o.label, '£'); }).concat([num('fitSlice.creditDays', 'Credit lasts', 'days', { step: 1 })])));
    f.appendChild(g);

    g = group('Drawer baseplates', 'The baseplate follows the pricing rule in PETG. Bins are fixed prices.');
    g.appendChild(grid([num('drawer.gramsPerCell', 'Filament per cell', 'g'), num('drawer.minutesPerCell', 'Print time per cell', 'min'), num('drawer.postageLargeLetter', 'Large Letter postage', '£'),
      num('drawer.postageParcel', 'Parcel postage', '£'), num('drawer.starterBins', '12 starter bins', '£'), num('drawer.fillBinsMin', 'Fill the drawer, from', '£'), num('drawer.fillBinsMax', 'Fill the drawer, up to', '£'),
      num('drawer.fillBinsBase', 'Fill: base', '£'), num('drawer.fillBinsPerCell', 'Fill: per cell', '£')]));
    f.appendChild(g);

    g = group('Rack faceplates', 'Fixed prices with postage. "Library" means a device already in the list.');
    g.appendChild(grid([num('rack.library1U', '1U, library device', '£'), num('rack.custom1U', '1U, their measurements', '£'), num('rack.library2U', '2U, library device', '£'),
      num('rack.custom2U', '2U, their measurements', '£'), num('rack.panelUnderMm', 'Panel under nominal height', 'mm')]));
    f.appendChild(g);
    drawRules();
  }

  function readForm() {
    var out = JSON.parse(JSON.stringify(prices));
    Array.prototype.forEach.call($('pr-form').querySelectorAll('[data-path]'), function (i) {
      var path = i.getAttribute('data-path');
      if (i.type === 'checkbox') { pset(out, path, i.checked); return; }
      var v = parseFloat(i.value), sc = parseFloat(i.getAttribute('data-scale') || '1');
      if (isFinite(v) && v >= 0) pset(out, path, Math.round(v / sc * 10000) / 10000);
    });
    return out;
  }
  function priceState(d) {
    $('pr-state').textContent = d.live ? 'Live prices, saved ' + ago(d.savedAt) + (d.savedBy ? ' by ' + d.savedBy : '') : 'Using the starting prices from the last deploy';
  }
  function changed() { priceDirty = true; $('pr-status').textContent = 'Not saved yet'; drawRules(); }
  function loadPrices() {
    $('pr-err').hidden = true;
    api('prices').then(function (r) {
      if (r.status === 401) { showLogin('Signed out. Sign in again.'); return; }
      if (!r.ok) { $('pr-err').textContent = 'Couldn’t load the prices. Try again in a minute.'; $('pr-err').hidden = false; return; }
      prices = r.data.prices; priceDefaults = r.data.defaults; priceDirty = false;
      buildPriceForm(); priceState(r.data); $('pr-status').textContent = '';
    });
  }
  $('pr-form').addEventListener('input', changed);
  $('pr-form').addEventListener('change', changed);
  $('pr-save').addEventListener('click', function () {
    if (!prices) return;
    var b = $('pr-save'); b.disabled = true; $('pr-status').textContent = 'Saving…';
    api('prices', { method: 'POST', body: { prices: readForm() } }).then(function (r) {
      b.disabled = false;
      if (r.status === 401) { showLogin('Signed out. Sign in again, then save again.'); return; }
      if (!r.ok) { $('pr-status').textContent = (r.data && r.data.message) || 'Couldn’t save. Try again.'; return; }
      prices = r.data.prices; priceDirty = false; buildPriceForm(); priceState(r.data);
      $('pr-status').textContent = 'Saved. The website picks it up within a minute.';
    });
  });
  $('pr-reset').addEventListener('click', function () {
    if (!window.confirm('Go back to the starting prices from the last deploy? Your saved prices are cleared.')) return;
    api('prices/reset', { method: 'POST', body: {} }).then(function (r) {
      if (!r.ok) { $('pr-status').textContent = 'Couldn’t reset. Try again.'; return; }
      prices = r.data.prices; priceDirty = false; buildPriceForm(); priceState(r.data); $('pr-status').textContent = 'Back to the starting prices.';
    });
  });
  window.addEventListener('beforeunload', function (e) { if (priceDirty) { e.preventDefault(); e.returnValue = ''; } });
  Array.prototype.forEach.call(document.querySelectorAll('.st-views button'), function (b) {
    b.addEventListener('click', function () {
      var v = b.getAttribute('data-view');
      Array.prototype.forEach.call(document.querySelectorAll('.st-views button'), function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      $('ord-view').hidden = v !== 'orders'; $('pr-view').hidden = v !== 'prices';
      if (v === 'prices' && !prices) loadPrices();
    });
  });

  boot();
})();
