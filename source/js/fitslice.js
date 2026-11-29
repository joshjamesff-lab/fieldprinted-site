/* Fit-slice page: credit sums and the "how did it fit?" report.
   The report posts to the same Netlify form with a "Fit report: ..." first line. */
(function () {
  'use strict';
  var FP = window.FP = window.FP || {};
  function byId(id) { return document.getElementById(id); }
  var root = byId('fitslice'), cfgEl = byId('fp-prices');
  if (!root || !cfgEl) return;
  var CFG; try { CFG = ((FP.prices && FP.prices.get()) || JSON.parse(cfgEl.textContent)).fitSlice; } catch (e) { return; }
  var forms = FP.forms || {};
  var MAX_STEP = 0.3, MIN_STEP = 0.1;
  function gbp(n) { return '£' + (Math.round(n * 100) / 100).toFixed(2).replace(/\.00$/, ''); }
  function checked(name) { var r = root.querySelector('input[name="' + name + '"]:checked'); return r ? r.value : ''; }

  /* ---------------- credit sums */
  function sums() {
    var opt = CFG.options.filter(function (o) { return o.id === checked('fs-post'); })[0] || CFG.options[0];
    var total = parseFloat(byId('fs-total').value);
    var out = byId('fs-sums');
    if (!isFinite(total) || total <= 0) { out.textContent = 'Type the quoted price of the full part to see how the credit works.'; return; }
    var after = Math.max(0, total - opt.price);
    out.textContent = 'You pay ' + gbp(opt.price) + ' now for the slice, then ' + gbp(after) + ' for the full part. ' +
      'Still ' + gbp(Math.max(total, opt.price)) + ' in all, as long as you go ahead within ' + CFG.creditDays + ' days. If you don’t, the slice is yours to keep.';
  }
  root.querySelector('.fs-calc').addEventListener('input', sums);
  root.querySelector('.fs-calc').addEventListener('change', sums);
  sums();
  if (FP.prices) FP.prices.on(function (p) { if (p && p.fitSlice) { CFG = p.fitSlice; sums(); } });

  /* ---------------- fit report */
  var amount = byId('fr-mm'), amountWrap = byId('fr-mm-wrap');
  function next() {
    var fit = checked('fr-fit'), mm = Math.round(Math.max(MIN_STEP, parseFloat(amount.value) || MIN_STEP) * 10) / 10;
    amountWrap.hidden = !fit || fit === 'right';
    byId('fr-mm-v').textContent = mm.toFixed(1) + ' mm';
    var h = byId('fr-next-h'), d = byId('fr-next-d');
    if (!fit) { h.textContent = ''; d.textContent = ''; byId('fr-next').hidden = true; return null; }
    byId('fr-next').hidden = false;
    if (fit === 'right') { h.textContent = 'Lock it in'; d.textContent = 'No change. I print the full part from exactly the model that made your slice.'; return 'Just right'; }
    var sign = fit === 'tight' ? '+' : '−';
    var what = fit === 'tight' ? 'open up the gaps (holes and slots get bigger, clips get a wider gap)' : 'close up the gaps (holes and slots get smaller, clips grip harder)';
    if (mm > MAX_STEP) { h.textContent = 'Adjust ' + sign + mm.toFixed(1) + ' mm, then a second slice, free'; d.textContent = 'That’s more than one ' + MAX_STEP + ' mm step, so I ' + what + ' and post a second slice at no charge before printing the full part.'; }
    else { h.textContent = 'Adjust ' + sign + mm.toFixed(1) + ' mm and print'; d.textContent = 'I ' + what + ' by ' + mm.toFixed(1) + ' mm and print the full part.'; }
    return (fit === 'tight' ? 'Too tight' : 'Too loose') + ' by about ' + mm.toFixed(1) + ' mm';
  }
  var form = byId('fr-form');
  form.addEventListener('input', next); form.addEventListener('change', next);
  next();
  if (forms.liveClear) forms.liveClear(form);
  var status = byId('fr-status'), send = byId('fr-send'), sending = false;
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (sending) return;
    status.textContent = ''; status.className = 'status';
    var first = form.querySelector('input[name=fr-fit]');
    if (forms.validate && !forms.validate([byId('fr-ref'), first, byId('fr-name'), byId('fr-email')])) return;
    var verdict = next(), ref = byId('fr-ref').value.trim(), notes = byId('fr-notes').value.trim();
    var lines = ['Fit report: ' + ref + ', ' + verdict.toLowerCase(), 'Next step: ' + byId('fr-next-h').textContent];
    if (notes) lines.push('Notes: ' + notes);
    var p = new URLSearchParams();
    p.set('form-name', 'part-request'); p.set('bot-field', byId('fr-bot').value);
    p.set('category', 'Fit report'); p.set('details', lines.join('\n')); p.set('quantity', '1');
    p.set('name', byId('fr-name').value.trim()); p.set('email', byId('fr-email').value.trim());
    p.set('fit_report', verdict);
    if (/^FP-[A-Z]{3}-\d{4}/i.test(ref)) p.set('part_code', ref.toUpperCase());
    if (forms.addUtm) forms.addUtm(p);
    if (forms.PREVIEW) { status.textContent = 'This is the preview, so nothing was sent. It works once the site is on Netlify.'; status.className = 'status err'; return; }
    sending = true; send.disabled = true; send.textContent = 'Sending…';
    forms.postForm(p).then(function () {
      form.hidden = true; var d = byId('fr-done'); d.hidden = false; byId('fr-done-h').focus();
    }).catch(function () {
      sending = false; send.disabled = false; send.textContent = 'Send my fit report';
      status.textContent = "Couldn't send it. Check your connection and try again."; status.className = 'status err';
    });
  });
})();
