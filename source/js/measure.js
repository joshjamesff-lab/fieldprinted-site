/* Made-to-measure pages: drawer baseplates (Gridfinity-compatible 42 mm grid) and
   10-inch rack faceplates. Works out the layout and price from prices.json (#fp-prices),
   draws a preview, and sends an order to the same Netlify form as the shop, with the
   usual "Order: ..." first line so the staff board reads it. */
(function () {
  'use strict';
  var FP = window.FP = window.FP || {};
  function byId(id) { return document.getElementById(id); }
  var root = byId('measure'), cfgEl = byId('fp-prices');
  if (!root || !cfgEl) return;
  var ALL; try { ALL = (FP.prices && FP.prices.get()) || JSON.parse(cfgEl.textContent); } catch (e) { return; }
  var kind = root.getAttribute('data-measure');
  var forms = FP.forms || {};
  var SVGNS = 'http://www.w3.org/2000/svg';
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function svg(tag, attrs) { var n = document.createElementNS(SVGNS, tag); for (var k in attrs) n.setAttribute(k, attrs[k]); return n; }
  function gbp(n) { return '£' + (Math.round(n * 100) / 100).toFixed(2).replace(/\.00$/, ''); }
  function num(id) { var v = parseFloat(byId(id).value); return isFinite(v) ? v : NaN; }
  function r1(n) { return String(Math.round(n * 10) / 10); }
  function checked(name) { var r = root.querySelector('input[name="' + name + '"]:checked'); return r ? r.value : ''; }

  /* ============================================================== drawer baseplates */
  var DRAWER = { grid: 42, base: 5, unit: 7, maxLong: 8, maxShort: 5, maxLongMm: 340, maxShortMm: 250, perLetter: 4, letterGrams: 700, range: [50, 1200, 10, 300] };
  function distribute(cells, n) {
    var base = Math.floor(cells / n), rem = cells % n, out = [], order = [], i;
    for (i = 0; i < n; i++) { out.push(base); order.push(i); }
    order.sort(function (a, b) { return Math.abs(a - (n - 1) / 2) - Math.abs(b - (n - 1) / 2); });
    for (i = 0; i < rem; i++) out[order[i]] += 1;
    return out;
  }
  function splitAxis(cells, maxCells, maxMm, pad) {
    if (cells <= 0) return [];
    for (var n = Math.ceil(cells / maxCells); ; n++) {
      var parts = distribute(cells, n);
      var ok = parts.every(function (c, i) { return c * DRAWER.grid + (i === 0 ? pad : 0) + (i === parts.length - 1 ? pad : 0) <= maxMm; });
      if (ok || n >= cells) return parts;
    }
  }
  function computeDrawer(w, d, h, clr, padding, bins) {
    var P = ALL.drawer, errors = [], warnings = [], R = DRAWER.range;
    [[w, 'width', R[0], R[1]], [d, 'depth', R[0], R[1]], [h, 'height', R[2], R[3]]].forEach(function (c) {
      if (!isFinite(c[0])) errors.push('Add the drawer ' + c[1] + ' in mm.');
      else if (c[0] < c[2] || c[0] > c[3]) errors.push('The drawer ' + c[1] + ' needs to be between ' + c[2] + ' and ' + c[3] + ' mm.');
    });
    var uw = w - 2 * clr, ud = d - 2 * clr;
    var cx = errors.length ? 0 : Math.max(0, Math.floor(uw / DRAWER.grid)), cy = errors.length ? 0 : Math.max(0, Math.floor(ud / DRAWER.grid));
    var cells = cx * cy;
    if (!errors.length && !cells) errors.push('That drawer is narrower than one 42 mm cell once the clearance is taken off.');
    var mx = cx ? (uw - cx * DRAWER.grid) / 2 : 0, my = cy ? (ud - cy * DRAWER.grid) / 2 : 0;
    var gx = clr + mx, gy = clr + my, px = padding ? mx : 0, py = padding ? my : 0;
    var A = { xs: splitAxis(cx, DRAWER.maxLong, DRAWER.maxLongMm, px), ys: splitAxis(cy, DRAWER.maxShort, DRAWER.maxShortMm, py) };
    var B = { xs: splitAxis(cx, DRAWER.maxShort, DRAWER.maxShortMm, px), ys: splitAxis(cy, DRAWER.maxLong, DRAWER.maxLongMm, py) };
    var L = B.xs.length * B.ys.length < A.xs.length * A.ys.length ? B : A;
    var tiles = [], yy = 0;
    if (cells) L.ys.forEach(function (ny, row) {
      var xx = 0;
      L.xs.forEach(function (nx, col) {
        var left = col === 0 ? px : 0, right = col === L.xs.length - 1 ? px : 0, top = row === 0 ? py : 0, bottom = row === L.ys.length - 1 ? py : 0;
        tiles.push({ id: 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.charAt(row) + (col + 1), x: gx + xx * DRAWER.grid - left, y: gy + yy * DRAWER.grid - top,
          w: nx * DRAWER.grid + left + right, h: ny * DRAWER.grid + top + bottom, nx: nx, ny: ny });
        xx += nx;
      });
      yy += ny;
    });
    var units = Math.max(0, Math.floor((h - DRAWER.base - 1) / DRAWER.unit));
    if (!errors.length) {
      if (units < 2) warnings.push('That drawer is very shallow, so there’s no room for bins on top. The baseplate still works as a tray.');
      if (!padding && (mx > 10 || my > 10)) warnings.push('There’s a ' + Math.round(Math.max(mx, my) * 2) + ' mm gap left over. Turn on edge padding so the base can’t slide about.');
    }
    var grams = cells * P.gramsPerCell;
    var post = tiles.length <= DRAWER.perLetter && grams <= DRAWER.letterGrams ? 'Large Letter' : 'Small parcel';
    var binPrice = bins === 'starter' ? P.starterBins : bins === 'fill' ? Math.min(P.fillBinsMax, Math.max(P.fillBinsMin, Math.round(P.fillBinsBase + cells * P.fillBinsPerCell))) : 0;
    if (bins !== 'none' && units < 2 && !errors.length) binPrice = 0;
    // Same rule as every print (prices.json estimator): filament × markup + hours × PETG rate + setup, then postage
    var E = ALL.estimator, petg = E.materials.filter(function (m) { return m.id === 'PETG'; })[0];
    var printing = grams / 1000 * petg.pricePerKg * E.filamentMarkup + cells * P.minutesPerCell / 60 * petg.hourlyRate + E.setupFee;
    var base = cells ? Math.max(printing, E.minimumOrder) + (post === 'Large Letter' ? P.postageLargeLetter : P.postageParcel) : 0;
    return { errors: errors, warnings: warnings, cx: cx, cy: cy, cells: cells, gx: gx, gy: gy, mx: mx, my: my, tiles: tiles, units: units, grams: grams,
      hours: cells * P.minutesPerCell / 60, post: post, base: Math.round(base * 100) / 100, bins: binPrice, total: Math.round((base + binPrice) * 100) / 100 };
  }

  function drawDrawer(r, w, d, clr) {
    var box = byId('m-svg'); box.textContent = '';
    if (r.errors.length) return;
    var pad = 8, s = svg('svg', { viewBox: (-pad) + ' ' + (-pad) + ' ' + (w + 2 * pad) + ' ' + (d + 2 * pad), role: 'img', 'aria-label': 'Drawer from above: ' + r.cx + ' by ' + r.cy + ' cells in ' + r.tiles.length + ' tile' + (r.tiles.length > 1 ? 's' : '') });
    s.appendChild(svg('rect', { x: 0, y: 0, width: w, height: d, fill: 'none', stroke: '#A9A597', 'stroke-width': Math.max(1, w / 300), 'stroke-dasharray': '6 4', 'vector-effect': 'non-scaling-stroke' }));
    var fills = ['#5A6332', '#4A5229'];
    r.tiles.forEach(function (t, i) {
      var even = (t.id.charCodeAt(0) + parseInt(t.id.slice(1), 10)) % 2;
      s.appendChild(svg('rect', { x: t.x, y: t.y, width: t.w, height: t.h, fill: fills[even], stroke: '#1C1F1D', 'stroke-width': 2, 'vector-effect': 'non-scaling-stroke' }));
    });
    for (var i = 1; i < r.cx; i++) s.appendChild(svg('line', { x1: r.gx + i * 42, y1: r.gy, x2: r.gx + i * 42, y2: r.gy + r.cy * 42, stroke: '#8C9A52', 'stroke-width': 1, 'vector-effect': 'non-scaling-stroke', opacity: .55 }));
    for (var j = 1; j < r.cy; j++) s.appendChild(svg('line', { x1: r.gx, y1: r.gy + j * 42, x2: r.gx + r.cx * 42, y2: r.gy + j * 42, stroke: '#8C9A52', 'stroke-width': 1, 'vector-effect': 'non-scaling-stroke', opacity: .55 }));
    r.tiles.forEach(function (t) {
      var fs = Math.max(10, Math.min(28, Math.min(t.w, t.h) / 4));
      var tx = svg('text', { x: t.x + t.w / 2, y: t.y + t.h / 2 + fs / 3, 'text-anchor': 'middle', 'font-size': fs, fill: '#EEE9DD', 'font-family': 'IBM Plex Mono, monospace', 'font-weight': 700 });
      tx.textContent = t.id; s.appendChild(tx);
    });
    box.appendChild(s);
    byId('m-svg-cap').textContent = 'Looking down into the drawer (' + r1(w) + ' × ' + r1(d) + ' mm). Each square is one 42 mm cell; colours show where one tile ends and the next starts.';
  }

  /* ============================================================== rack faceplates */
  var RACK = { width: 254, u: 44.45, holes: 236.525, holeY: [6.35, 38.1], slot: [10, 6.5], opening: 222.25, frame: 2.5, clr: 0.5, gap: 6 };
  var PRESETS = [
    { id: 'pi-case', label: 'Raspberry Pi in a case', w: 61, h: 28, max: 3, lib: true, note: 'Port end of a Pi 4 or 5 in a typical case, 61 × 28 mm. Measure yours if the case is chunkier.' },
    { id: 'pi', label: 'Raspberry Pi, bare board on a tray', w: 57, h: 22, max: 3, lib: true, note: 'Port end of a bare Pi 4 or 5 (57 × 22 mm), sitting on a printed tray.' },
    { id: 'nuc-slim', label: 'Intel NUC, slim', w: 117, h: 37, max: 1, lib: true, note: 'Front of a slim NUC, 117 × 37 mm.' },
    { id: 'nuc-tall', label: 'Intel NUC, tall', w: 117, h: 54, max: 1, lib: true, note: 'Front of a tall NUC. Needs 2U.' },
    { id: 'sw5', label: '5-port desktop switch', w: 100, h: 27, max: 2, lib: true, note: 'Front of a typical 5-port switch.' },
    { id: 'sw8', label: '8-port desktop switch', w: 158, h: 27, max: 1, lib: true, note: 'Front of a typical 8-port switch, 158 × 27 mm on its feet.' },
    { id: 'keystone', label: 'Keystone patch jacks', w: 14.9, h: 19.3, max: 12, lib: true, exact: true, gap: 2.6, note: 'Standard keystone cut-outs at 17.5 mm pitch. Jacks not included.' },
    { id: 'custom', label: 'Something else (type its size)', w: 120, h: 30, max: 4, lib: false, note: 'Measure the face that shows through the panel, in mm.' }
  ];
  function preset(id) { for (var i = 0; i < PRESETS.length; i++) if (PRESETS[i].id === id) return PRESETS[i]; return PRESETS[PRESETS.length - 1]; }
  function computeRack(units, p, dw, dh, count, vents) {
    var P = ALL.rack, errors = [];
    if (!isFinite(dw) || dw < 5 || dw > 220) errors.push('The device width needs to be between 5 and 220 mm.');
    if (!isFinite(dh) || dh < 5 || dh > 85) errors.push('The device height needs to be between 5 and 85 mm.');
    var ph = units * RACK.u - P.panelUnderMm, usableH = ph - 2 * RACK.frame, extra = p.exact ? 0 : 2 * RACK.clr;
    var cw = (dw || 0) + extra, ch = (dh || 0) + extra, gap = p.gap || RACK.gap, n = Math.max(1, Math.round(count) || 1);
    var total = n * cw + (n - 1) * gap, fitsW = total <= RACK.opening, fitsH = ch <= usableH;
    var fits = !errors.length && fitsW && fitsH;
    var try2U = !errors.length && units === 1 && fitsW && !fitsH && ch <= 2 * RACK.u - P.panelUnderMm - 2 * RACK.frame;
    var sx = (RACK.width - total) / 2, y = (ph - ch) / 2, cuts = [], holes = [], vs = [];
    if (!errors.length) for (var i = 0; i < n; i++) cuts.push({ x: sx + i * (cw + gap), y: y, w: cw, h: ch });
    var hx = [(RACK.width - RACK.holes) / 2, (RACK.width + RACK.holes) / 2];
    for (var u = 0; u < units; u++) RACK.holeY.forEach(function (oy) { hx.forEach(function (x) { holes.push({ x: x, y: u * RACK.u + oy - P.panelUnderMm / 2 }); }); });
    if (vents && fits) {
      var L = (RACK.width - RACK.opening) / 2 + 4, Rr = (RACK.width + RACK.opening) / 2 - 4, vh = Math.min(usableH - 6, Math.max(ch, 16)), vy = (ph - vh) / 2;
      var add = function (a, b) { for (var x = a; x + 3 <= b; x += 7) vs.push({ x: x, y: vy, w: 3, h: vh }); };
      add(L, sx - 6); add(sx + total + 6, Rr);
    }
    var price = units === 1 ? (p.lib ? P.library1U : P.custom1U) : (p.lib ? P.library2U : P.custom2U);
    var msg = '';
    if (!errors.length && !fitsW) msg = n > 1 ? n + ' of these are ' + r1(total) + ' mm wide side by side, and the rack opening is ' + RACK.opening + ' mm. Try fewer.' : 'That’s wider than the ' + RACK.opening + ' mm rack opening.';
    else if (!errors.length && !fitsH) msg = try2U ? 'Too tall for 1U (' + r1(usableH) + ' mm of room). Switch to 2U and it fits.' : 'Too tall for this panel, which has ' + r1(usableH) + ' mm of room.';
    return { errors: errors, ph: ph, usableH: usableH, cw: cw, ch: ch, total: total, cuts: cuts, holes: holes, vents: vs, fits: fits, try2U: try2U, price: price, msg: msg, n: n };
  }
  function drawRack(r) {
    var box = byId('m-svg'); box.textContent = '';
    var pad = 6, s = svg('svg', { viewBox: (-pad) + ' ' + (-pad) + ' ' + (RACK.width + 2 * pad) + ' ' + (r.ph + 2 * pad), role: 'img', 'aria-label': 'Front of the faceplate: ' + r.cuts.length + ' cut-out' + (r.cuts.length === 1 ? '' : 's') });
    s.appendChild(svg('path', { d: 'M4 0H' + (RACK.width - 4) + 'L' + RACK.width + ' 4V' + (r.ph - 4) + 'L' + (RACK.width - 4) + ' ' + r.ph + 'H4L0 ' + (r.ph - 4) + 'V4Z', fill: '#5A6332' }));
    var ox = (RACK.width - RACK.opening) / 2;
    s.appendChild(svg('line', { x1: ox, y1: 0, x2: ox, y2: r.ph, stroke: '#1C1F1D', 'stroke-dasharray': '2 2', 'stroke-width': .6, opacity: .7 }));
    s.appendChild(svg('line', { x1: RACK.width - ox, y1: 0, x2: RACK.width - ox, y2: r.ph, stroke: '#1C1F1D', 'stroke-dasharray': '2 2', 'stroke-width': .6, opacity: .7 }));
    r.holes.forEach(function (h) { s.appendChild(svg('rect', { x: h.x - RACK.slot[0] / 2, y: h.y - RACK.slot[1] / 2, width: RACK.slot[0], height: RACK.slot[1], rx: RACK.slot[1] / 2, fill: '#1C1F1D' })); });
    r.vents.forEach(function (v) { s.appendChild(svg('rect', { x: v.x, y: v.y, width: v.w, height: v.h, rx: 1.5, fill: '#1C1F1D', opacity: .85 })); });
    r.cuts.forEach(function (c) { s.appendChild(svg('rect', { x: c.x, y: c.y, width: c.w, height: c.h, fill: '#1C1F1D', stroke: r.fits ? '#F4C21B' : '#E8705F', 'stroke-width': .8 })); });
    box.appendChild(s);
    byId('m-svg-cap').textContent = 'Front of the panel, 254 × ' + r1(r.ph) + ' mm. Slots either side take M5 screws or M6 cage nuts; dashed lines mark the rack opening.';
  }

  /* ============================================================== shared result + order */
  var current = null;
  function lines(list) {
    var dl = byId('m-lines'); dl.textContent = '';
    list.forEach(function (l) { var row = el('div', 'est-line'), dt = el('dt'); dt.appendChild(el('b', null, l[0])); if (l[1]) dt.appendChild(el('span', null, l[1])); row.appendChild(dt); row.appendChild(el('dd', null, l[2])); dl.appendChild(row); });
  }
  function msgs(errors, warnings) {
    var box = byId('m-msgs'); box.textContent = '';
    errors.forEach(function (t) { box.appendChild(el('p', 'status err', t)); });
    warnings.forEach(function (t) { box.appendChild(el('p', 'note', t)); });
  }
  function result(ok, total) {
    byId('m-total').textContent = ok ? gbp(total) : '–';
    byId('m-order').hidden = !ok;
    var send = byId('mo-send'); if (send && !send.disabled) send.textContent = 'Send order · ' + gbp(total);
  }

  function updateDrawer() {
    var w = num('d-w'), d = num('d-d'), h = num('d-h'), clr = parseFloat(checked('d-clr')) || 1, pad = byId('d-pad').checked, bins = checked('d-bins') || 'none';
    var r = computeDrawer(w, d, h, clr, pad, bins);
    msgs(r.errors, r.warnings); drawDrawer(r, w, d, clr);
    if (r.errors.length) { lines([]); result(false); current = null; return; }
    var big = r.tiles.reduce(function (m, t) { return [Math.max(m[0], Math.max(t.w, t.h)), Math.max(m[1], Math.min(t.w, t.h))]; }, [0, 0]);
    var binLabel = { none: 'Baseplate only', starter: 'Starter bins', fill: 'Fill the drawer' }[bins];
    var list = [
      ['Grid', r.cx + ' × ' + r.cy + ' cells, ' + r.tiles.length + ' tile' + (r.tiles.length > 1 ? 's' : '') + ', biggest ' + Math.round(big[0]) + ' × ' + Math.round(big[1]) + ' mm', r.cells + ' cells'],
      ['Room for bins', r.units >= 2 ? 'Up to ' + r.units + ' units tall (7 mm each) on a 5 mm base' : 'Too shallow for bins', r.units + 'U'],
      ['Baseplate', 'Posts as a ' + r.post + ', postage included', gbp(r.base)]
    ];
    if (bins !== 'none') list.push([binLabel, r.bins ? (bins === 'starter' ? '12 mixed bins sized to your drawer' : 'Mixed bins covering every cell') : 'Not available: the drawer is too shallow', r.bins ? gbp(r.bins) : '–']);
    lines(list); result(true, r.total);
    current = {
      title: 'Drawer baseplate, ' + r.cx + ' × ' + r.cy + ' cells' + (r.bins ? ', ' + binLabel.toLowerCase() : ''),
      item: 'Drawer baseplate', option: r.cx + ' × ' + r.cy + ' cells, ' + binLabel.toLowerCase(), total: r.total,
      lines: ['Drawer inside: ' + r1(w) + ' × ' + r1(d) + ' mm, ' + r1(h) + ' mm deep (W × D × H)', 'Clearance: ' + clr + ' mm per side, edge padding ' + (pad ? 'on' : 'off'),
        'Tiles: ' + r.tiles.map(function (t) { return t.id + ' ' + t.nx + '×' + t.ny + ' (' + Math.round(t.w) + '×' + Math.round(t.h) + ' mm)'; }).join(', '),
        'Bins: ' + binLabel + (r.bins ? ' (' + gbp(r.bins) + ')' : '') + ', room for ' + r.units + 'U', 'Posting: ' + r.post, 'Estimate: about ' + Math.round(r.grams) + ' g, ' + r1(r.hours) + ' h']
    };
  }

  function updateRack() {
    var p = preset(byId('r-dev').value), units = parseInt(checked('r-u'), 10) || 1;
    var custom = p.id === 'custom';
    byId('r-size').hidden = !custom;
    byId('r-dev-note').textContent = p.note;
    var cnt = byId('r-count'); cnt.max = String(p.max); if (+cnt.value > p.max) cnt.value = String(p.max);
    byId('r-count-hint').textContent = 'Up to ' + p.max + ' side by side';
    var dw = custom ? num('r-w') : p.w, dh = custom ? num('r-h') : p.h;
    var r = computeRack(units, p, dw, dh, num('r-count'), byId('r-vents').checked);
    drawRack(r);
    msgs(r.errors.concat(r.msg ? [r.msg] : []), []);
    if (!r.fits) { lines([]); result(false); current = null; return; }
    lines([
      ['Panel', units + 'U, 254 × ' + r1(r.ph) + ' mm, PETG', units + 'U'],
      ['Cut-outs', r.n + ' × ' + r1(r.cw) + ' × ' + r1(r.ch) + ' mm' + (p.exact ? ', standard keystone size' : ', 0.5 mm clearance each side'), String(r.n)],
      ['Faceplate', (p.lib ? 'Device already in my library' : 'New device, designed from your measurements') + '. UK postage included', gbp(r.price)]
    ]);
    result(true, r.price);
    current = {
      title: '10-inch rack faceplate, ' + units + 'U, ' + r.n + ' × ' + p.label.replace(/ \(.*\)$/, '').toLowerCase(),
      item: '10-inch rack faceplate', option: units + 'U, ' + (p.lib ? 'library device' : 'custom device'), total: r.price,
      lines: ['Device: ' + p.label + (custom ? ' ' + r1(dw) + ' × ' + r1(dh) + ' mm' : ''), 'How many: ' + r.n, 'Cut-out: ' + r1(r.cw) + ' × ' + r1(r.ch) + ' mm', 'Vents: ' + (byId('r-vents').checked ? 'yes' : 'no'), 'Panel height: ' + r1(r.ph) + ' mm (' + ALL.rack.panelUnderMm + ' mm under nominal)']
    };
  }

  var update = kind === 'rack' ? updateRack : updateDrawer;
  if (kind === 'rack') {
    var sel = byId('r-dev');
    PRESETS.forEach(function (p) { var o = el('option', null, p.label); o.value = p.id; sel.appendChild(o); });
    sel.value = 'sw8';
    sel.addEventListener('change', function () { var p = preset(sel.value); if (p.id === 'custom') { byId('r-w').value = byId('r-w').value || p.w; byId('r-h').value = byId('r-h').value || p.h; } byId('r-count').value = '1'; if (p.id === 'nuc-tall') byId('r-u2').checked = true; update(); });
  }
  root.querySelector('.m-inputs').addEventListener('input', update);
  root.querySelector('.m-inputs').addEventListener('change', update);
  update();
  if (FP.prices) FP.prices.on(function (p) { if (p && p.drawer && p.rack) { ALL = p; update(); } });

  /* ------------------------------------------------ order */
  var form = byId('mo-form'), status = byId('mo-status'), send = byId('mo-send'), sending = false;
  if (forms.liveClear) forms.liveClear(form);
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (sending || !current) return;
    status.textContent = ''; status.className = 'status';
    if (forms.validate && !forms.validate([byId('mo-name'), byId('mo-email')])) return;
    var colour = byId('mo-colour').value.trim(), notes = byId('mo-notes').value.trim(), price = gbp(current.total);
    var ls = ['Order: ' + current.title + ' (' + price + ')'].concat(current.lines);
    if (colour) ls.push('Colour preference: ' + colour);
    if (notes) ls.push('Notes: ' + notes);
    var p = new URLSearchParams();
    p.set('form-name', 'part-request'); p.set('bot-field', byId('mo-bot').value);
    p.set('category', 'Made to measure'); p.set('details', ls.join('\n')); p.set('quantity', '1');
    p.set('name', byId('mo-name').value.trim()); p.set('email', byId('mo-email').value.trim());
    p.set('order_item', current.item); p.set('order_option', current.option); p.set('order_colour', colour); p.set('order_total', price);
    if (forms.addUtm) forms.addUtm(p);
    if (forms.PREVIEW) { status.textContent = 'This is the preview, so nothing was sent. Ordering works once the site is on Netlify.'; status.className = 'status err'; return; }
    sending = true; send.disabled = true; send.textContent = 'Sending…';
    forms.postForm(p).then(function () {
      var amt = current.total % 1 ? current.total.toFixed(2) : String(current.total);
      var pay = byId('mo-pay'); pay.href = (ALL.paypal || 'https://paypal.me/JoshJamesff') + '/' + amt + 'GBP'; pay.textContent = 'Pay ' + price + ' with PayPal';
      byId('mo-done-text').textContent = 'Thanks, your order for a ' + current.title.charAt(0).toLowerCase() + current.title.slice(1) + ' is in. I check every layout before printing and email you if anything needs changing. In PayPal, choose Goods and services and add your name as the note.';
      form.hidden = true; var d = byId('mo-done'); d.hidden = false; byId('mo-done-h').focus();
    }).catch(function () {
      sending = false; send.disabled = false; send.textContent = 'Send order · ' + price;
      status.textContent = "Couldn't send your order. Check your connection and try again."; status.className = 'status err';
    });
  });
  byId('mo-again').addEventListener('click', function () { sending = false; send.disabled = false; form.hidden = false; byId('mo-done').hidden = true; update(); });

  FP.measure = { computeDrawer: computeDrawer, computeRack: computeRack, preset: preset };
})();
