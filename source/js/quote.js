/* Rough-price estimator on the Custom parts page.
   Reads an STL in the browser (binary or ASCII) or takes a typed size, and works out a
   ballpark from the numbers in prices.json (embedded as #fp-prices). Nothing is uploaded
   until the person sends the request form, and then only if they pressed "Add this to my request".
   Customers see weight, print time and the price lines, never the filament cost per kg. */
(function () {
  'use strict';
  var FP = window.FP = window.FP || {};
  function byId(id) { return document.getElementById(id); }
  var root = byId('estimate'), cfgEl = byId('fp-prices');
  if (!root || !cfgEl) return;
  var CFG; try { CFG = (FP.prices && FP.prices.get() || JSON.parse(cfgEl.textContent)).estimator; } catch (e) { return; }
  var forms = FP.forms || {};
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function gbp(n) { return '£' + (Math.round(n * 100) / 100).toFixed(2).replace(/\.00$/, ''); }
  function r1(n) { return (Math.round(n * 10) / 10).toString(); }
  function hm(h) { var m = Math.max(1, Math.round(h * 60)); return m < 60 ? m + ' min' : Math.floor(m / 60) + 'h' + String(m % 60).padStart(2, '0'); }
  var MAX_ATTACH = 5 * 1024 * 1024;

  /* ---------------------------------------------------------------- STL reader */
  function Acc() { this.min = [Infinity, Infinity, Infinity]; this.max = [-Infinity, -Infinity, -Infinity]; this.v6 = 0; this.a2 = 0; this.n = 0; }
  Acc.prototype.add = function (ax, ay, az, bx, by, bz, cx, cy, cz) {
    var p = [ax, ay, az, bx, by, bz, cx, cy, cz];
    for (var i = 0; i < 9; i++) { var k = i % 3; if (p[i] < this.min[k]) this.min[k] = p[i]; if (p[i] > this.max[k]) this.max[k] = p[i]; }
    this.v6 += ax * (by * cz - bz * cy) - ay * (bx * cz - bz * cx) + az * (bx * cy - by * cx);
    var ux = bx - ax, uy = by - ay, uz = bz - az, vx = cx - ax, vy = cy - ay, vz = cz - az;
    var nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    this.a2 += Math.sqrt(nx * nx + ny * ny + nz * nz); this.n++;
  };
  Acc.prototype.result = function (format) {
    if (!this.n) throw new Error('There are no triangles in this file.');
    var all = this.min.concat(this.max, [this.v6, this.a2]);
    if (!all.every(isFinite)) throw new Error('This file has broken coordinates. Try exporting it again.');
    var size = [this.max[0] - this.min[0], this.max[1] - this.min[1], this.max[2] - this.min[2]];
    var vol = Math.abs(this.v6 / 6), box = size[0] * size[1] * size[2];
    return { format: format, triangles: this.n, size: size, volume: vol, area: this.a2 / 2, closed: box > 0 && vol > box * 0.001 && vol <= box * 1.001 };
  };
  function parseStl(buf) {
    var dv = new DataView(buf), n = buf.byteLength >= 84 ? dv.getUint32(80, true) : 0, acc = new Acc(), o, i;
    var binary = n > 0 && 84 + n * 50 === buf.byteLength;
    if (!binary) {
      var head = new TextDecoder().decode(buf.slice(0, Math.min(buf.byteLength, 1024)));
      if (/^\s*solid/i.test(head) && /facet/i.test(head)) {
        var text = new TextDecoder().decode(buf), re = /vertex\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)/g, v = [], m;
        while ((m = re.exec(text)) !== null) v.push(+m[1], +m[2], +m[3]);
        if (v.length < 9) throw new Error("Couldn't read this STL.");
        for (i = 0; i + 8 < v.length; i += 9) acc.add(v[i], v[i + 1], v[i + 2], v[i + 3], v[i + 4], v[i + 5], v[i + 6], v[i + 7], v[i + 8]);
        return acc.result('ascii');
      }
      if (!(n > 0 && 84 + n * 50 <= buf.byteLength)) throw new Error("That doesn't look like an STL file.");
    }
    o = 84;
    for (i = 0; i < n; i++) {
      o += 12;
      acc.add(dv.getFloat32(o, true), dv.getFloat32(o + 4, true), dv.getFloat32(o + 8, true),
        dv.getFloat32(o + 12, true), dv.getFloat32(o + 16, true), dv.getFloat32(o + 20, true),
        dv.getFloat32(o + 24, true), dv.getFloat32(o + 28, true), dv.getFloat32(o + 32, true));
      o += 38;
    }
    return acc.result('binary');
  }

  /* ---------------------------------------------------------------- pricing */
  function find(list, id) { for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i]; return list[0]; }
  function discountFor(q) { var r = 0; CFG.quantityDiscounts.forEach(function (t) { if (q >= t.minQty) r = t.rate; }); return r; }
  function checkFit(size) {
    var b = CFG.printer.buildVolume, part = size.slice().sort(function (a, c) { return c - a; }), bed = b.slice().sort(function (a, c) { return c - a; });
    if (size[0] <= b[0] && size[1] <= b[1] && size[2] <= b[2]) return { ok: true, text: 'Fits the printer in one piece.' };
    if (part.every(function (d, i) { return d <= bed[i]; })) return { ok: true, text: 'Fits the printer in one piece once it’s turned on the plate.' };
    var pieces = part.reduce(function (n, d, i) { return n * Math.ceil(d / bed[i]); }, 1);
    return { ok: false, text: 'Too big to print in one go (' + b.join(' × ') + ' mm). I can split it into about ' + pieces + ' pieces that pin or bolt together. The price below doesn’t include joining.' };
  }
  function perPlate(size) {
    var p = CFG.printer, s = size.slice().sort(function (a, c) { return c - a; });
    return Math.max(1, Math.floor(p.buildVolume[0] * p.buildVolume[1] * p.plateUsableFraction / ((s[0] + p.partGapMm) * (s[1] + p.partGapMm))));
  }
  function price(geo, o, q) {
    var mat = find(CFG.materials, o.mat), str = find(CFG.strengths, o.str), des = find(CFG.design, o.design), pr = CFG.printer;
    var shell = Math.min(geo.volume, geo.area * str.walls * pr.lineWidthMm);
    var cm3 = (shell + Math.max(0, geo.volume - shell) * str.infill) / 1000;
    var grams = cm3 * mat.density * CFG.wasteFactor;
    var hours = cm3 / (pr.volumeRateCm3PerHour * mat.speedFactor);
    var plates = Math.ceil(q / perPlate(geo.size));
    var totalHours = hours * q + plates * pr.plateOverheadHours;
    // Josh's rule: filament cost × markup + print hours × the material's hourly rate
    var printing = grams * q * mat.pricePerKg / 1000 * CFG.filamentMarkup + totalHours * (mat.hourlyRate || 2.5);
    var rate = discountFor(q), discount = printing * rate, design = des.hours * CFG.designRatePerHour;
    var sub = printing - discount + CFG.setupFee + design;
    return { mat: mat, str: str, des: des, grams: grams, hours: hours, plates: plates, totalHours: totalHours, printing: printing, rate: rate, discount: discount, design: design, sub: sub };
  }
  function estimate(geo, o) {
    var q = Math.max(1, Math.min(CFG.maxQuantity, Math.round(o.qty) || 1)), p = price(geo, o, q);
    var lines = [['Printing', q + ' × about ' + Math.round(p.grams) + ' g, ' + hm(p.hours) + ' each', p.printing]];
    if (p.discount > 0) lines.push(['Quantity discount', Math.round(p.rate * 100) + '% off printing for ' + q + ' or more', -p.discount]);
    lines.push(['Setup', 'Slicing, plate prep and packing, once per order', CFG.setupFee]);
    if (p.design > 0) lines.push(['Design work', p.des.label + ', about ' + r1(p.des.hours) + ' h', p.design]);
    var below = p.sub < CFG.minimumOrder, charged = Math.max(p.sub, CFG.minimumOrder);
    var nextQty = null;
    if (below) for (var n = q + 1; n <= Math.min(CFG.maxQuantity, q + 200); n++) if (price(geo, o, n).sub >= CFG.minimumOrder) { nextQty = n; break; }
    if (below) lines.push(['Minimum order top-up', 'Orders start at ' + gbp(CFG.minimumOrder) + ' before postage', CFG.minimumOrder - p.sub]);
    lines.push(['UK postage', 'Tracked', CFG.postageUk]);
    return { q: q, p: p, lines: lines, total: charged + CFG.postageUk, below: below, nextQty: nextQty, fit: checkFit(geo.size) };
  }
  FP.estimate = estimate; // used by the tests

  /* ---------------------------------------------------------------- UI */
  var mode = 'stl', stl = null, stlFile = null, units = 'mm', last = null, attached = false;
  var matSel = byId('est-mat'), strSel = byId('est-str'), desSel = byId('est-design'), qty = byId('est-qty');
  var fileIn = byId('est-file'), drop = byId('est-drop'), fileStatus = byId('est-file-status');
  function opt(sel, list, chosen) {
    list.forEach(function (m) { if (m.offered === false) return; var o = el('option', null, m.label); o.value = m.id; if (m.id === chosen) o.selected = true; sel.appendChild(o); });
  }
  function fillSelects() {
    var keep = [matSel.value || 'PETG', strSel.value || 'functional', desSel.value || 'none'];
    [matSel, strSel, desSel].forEach(function (s) { s.textContent = ''; });
    opt(matSel, CFG.materials, keep[0]); opt(strSel, CFG.strengths, keep[1]); opt(desSel, CFG.design, keep[2]);
  }
  fillSelects();
  function notes() {
    byId('est-mat-note').textContent = find(CFG.materials, matSel.value).note;
    byId('est-str-note').textContent = find(CFG.strengths, strSel.value).note;
  }

  function geometry() {
    if (mode === 'stl') {
      if (!stl) return null;
      var k = units === 'in' ? 25.4 : 1;
      return { size: stl.size.map(function (d) { return d * k; }), volume: stl.volume * k * k * k, area: stl.area * k * k, label: stlFile ? stlFile.name : 'STL' };
    }
    var l = parseFloat(byId('est-l').value), w = parseFloat(byId('est-w').value), h = parseFloat(byId('est-z').value);
    if (![l, w, h].every(function (n) { return isFinite(n) && n > 0 && n <= 2000; })) return null;
    var f = (parseFloat(byId('est-solid').value) || 40) / 100;
    return { size: [l, w, h], volume: l * w * h * f, area: 2 * (l * w + l * h + w * h) * (0.6 + 0.4 * f), label: 'typed size, ' + Math.round(f * 100) + '% solid' };
  }

  function draw() {
    notes();
    byId('est-solid-v').textContent = byId('est-solid').value + '%';
    var geo = geometry(), res = byId('est-result');
    byId('est-empty').hidden = !!geo; res.hidden = !geo;
    if (!geo) { last = null; return; }
    var e = estimate(geo, { mat: matSel.value, str: strSel.value, design: desSel.value, qty: parseFloat(qty.value) });
    last = { geo: geo, e: e };
    var fit = byId('est-fit'); fit.textContent = geo.size.map(function (d) { return r1(d); }).join(' × ') + ' mm. ' + e.fit.text; fit.className = 'est-fit' + (e.fit.ok ? '' : ' warn');
    var dl = byId('est-lines'); dl.textContent = '';
    e.lines.forEach(function (l) {
      var row = el('div', 'est-line');
      var dt = el('dt'); dt.appendChild(el('b', null, l[0])); dt.appendChild(el('span', null, l[1]));
      row.appendChild(dt); row.appendChild(el('dd', null, (l[2] < 0 ? '−' : '') + gbp(Math.abs(l[2])))); dl.appendChild(row);
    });
    byId('est-total').textContent = gbp(e.total);
    byId('est-time').textContent = 'About ' + hm(e.p.totalHours) + ' of printer time' + (e.p.plates > 1 ? ' over ' + e.p.plates + ' plates' : '') + ', ' + Math.round(e.p.grams * e.q) + ' g in all.';
    byId('est-min').textContent = e.below ? 'Small job, so it’s topped up to the ' + gbp(CFG.minimumOrder) + ' minimum.' + (e.nextQty && e.nextQty - 1 > e.q ? ' Up to ' + (e.nextQty - 1) + ' of them cost the same.' : '') : '';
    byId('est-min').hidden = !e.below;
    var thin = mode === 'stl' && stl && units === 'mm' && Math.max.apply(null, stl.size) < 6;
    byId('est-units-hint').hidden = !thin;
    if (attached) attach(); // keep the attached summary in step with changes
  }

  function summary() {
    var e = last.e, g = last.geo;
    return e.q + ' × ' + g.size.map(function (d) { return r1(d); }).join('×') + ' mm (' + g.label + ') in ' + e.p.mat.label + ', ' + e.p.str.label.toLowerCase() +
      (e.p.des.hours ? ', design: ' + e.p.des.label.toLowerCase() : '') + '. About ' + Math.round(e.p.grams * e.q) + ' g, ' + hm(e.p.totalHours) +
      '. Estimate ' + gbp(e.total) + ' incl. UK post' + (e.fit.ok ? '' : ', needs splitting');
  }
  function attach() {
    if (!last) return;
    attached = true;
    byId('quote_estimate').value = summary();
    byId('est-attached-text').textContent = 'Estimate added: ' + summary() + '.' + (stlFile && mode === 'stl' ? (stlFile.size <= MAX_ATTACH ? ' Your STL goes with the request.' : ' Your STL is too big to send here, so I’ll reply with a link to upload it.') : '');
    byId('est-attached').hidden = false;
  }
  function detach() { attached = false; byId('quote_estimate').value = ''; byId('est-attached').hidden = true; }

  function load(file) {
    if (!file) return;
    if (file.size > 80 * 1024 * 1024) { fileStatus.textContent = 'That file is over 80 MB. Type the size instead, or send it after I reply.'; fileStatus.className = 'status err'; return; }
    fileStatus.className = 'status'; fileStatus.textContent = 'Reading ' + file.name + '…';
    file.arrayBuffer().then(function (buf) {
      stl = parseStl(buf); stlFile = file;
      fileStatus.textContent = file.name + ': ' + stl.triangles.toLocaleString('en-GB') + ' triangles' + (stl.closed ? '.' : '. It looks like the mesh has gaps, so the price is rougher than usual.');
      byId('est-units-wrap').hidden = false; drop.classList.add('has');
      byId('est-drop-t').textContent = 'Change file';
      draw();
    }).catch(function (err) {
      stl = null; stlFile = null; fileStatus.textContent = err.message || "Couldn't read that file."; fileStatus.className = 'status err'; draw();
    });
  }
  fileIn.addEventListener('change', function () { load(fileIn.files[0]); });
  ['dragenter', 'dragover'].forEach(function (t) { drop.addEventListener(t, function (e) { e.preventDefault(); drop.classList.add('over'); }); });
  ['dragleave', 'drop'].forEach(function (t) { drop.addEventListener(t, function (e) { e.preventDefault(); drop.classList.remove('over'); }); });
  drop.addEventListener('drop', function (e) { var f = e.dataTransfer && e.dataTransfer.files[0]; if (f) load(f); });

  root.querySelectorAll('input[name=est-mode]').forEach(function (r) {
    r.addEventListener('change', function () { mode = r.value; byId('est-stl').hidden = mode !== 'stl'; byId('est-size').hidden = mode !== 'size'; draw(); });
  });
  root.querySelectorAll('input[name=est-units]').forEach(function (r) { r.addEventListener('change', function () { units = r.value; draw(); }); });
  root.addEventListener('input', function (e) { if (e.target.id !== 'est-file') draw(); });
  root.addEventListener('change', function (e) { if (e.target.tagName === 'SELECT') draw(); });
  byId('est-use').addEventListener('click', function () {
    attach();
    var req = byId('request'); if (req) req.scrollIntoView({ behavior: forms.reduceMotion ? 'auto' : 'smooth', block: 'start' });
    var d = byId('details'); if (d && !d.value.trim()) setTimeout(function () { d.focus({ preventScroll: true }); }, 400);
  });
  byId('est-remove').addEventListener('click', detach);
  draw();
  // Prices saved on the staff page arrive a moment after the page loads.
  if (FP.prices) FP.prices.on(function (p) { if (p && p.estimator) { CFG = p.estimator; fillSelects(); draw(); } });

  FP.quote = {
    attachment: function () { return attached && mode === 'stl' && stlFile && stlFile.size <= MAX_ATTACH ? stlFile : null; },
    reset: detach
  };
})();
