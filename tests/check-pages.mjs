// Static checks on the built site: node tests/check-pages.mjs live-site
// - every inline script parses
// - every local link and image points at a real file
// - the APPROVED KIT block is identical on shop.html and request.html
// - the Netlify form has every field the checkout sends
// - no secrets, tokens or the board's LAN address in any public file
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

const dir = process.argv[2] || 'live-site';
const pages = fs.readdirSync(dir).filter((f) => f.endsWith('.html'));
let fails = 0;
const fail = (m) => { fails += 1; console.error('FAIL ' + m); };

for (const p of pages) {
  const html = fs.readFileSync(path.join(dir, p), 'utf8');
  const scripts = [...html.matchAll(/<script(?![^>]*type="application\/json")[^>]*>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
  scripts.forEach((s, i) => { try { new vm.Script(s, { filename: `${p}#script${i}` }); } catch (e) { fail(`${p} script ${i}: ${e.message}`); } });
  for (const m of html.matchAll(/<script type="application\/json" id="([^"]+)">([\s\S]*?)<\/script>/g)) {
    try { JSON.parse(m[2].replace(/^\s*\/\/.*$/mg, '')); } catch (e) { fail(`${p} ${m[1]} JSON: ${e.message}`); }
  }
  for (const m of html.matchAll(/(?:href|src)="([^"#:]+?)(?:#[^"]*)?"/g)) {
    if (!fs.existsSync(path.join(dir, m[1]))) fail(`${p} links to missing ${m[1]}`);
  }
  for (const m of html.replace(/<!--[\s\S]*?-->/g, "").matchAll(/"src":"(img\/[^"]+)"/g)) if (!fs.existsSync(path.join(dir, m[1]))) fail(`${p} data uses missing ${m[1]}`);
  if (/192\.168\.|:8787|NETLIFY_API_TOKEN=|scrypt\$\d|nfp_[A-Za-z0-9]{20,}/.test(html)) fail(`${p} contains something private`);
  const ids = [...html.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]);
  const dup = ids.filter((x, i) => ids.indexOf(x) !== i);
  if (dup.length) fail(`${p} duplicate ids: ${[...new Set(dup)].join(', ')}`);
}
const kit = (f) => (fs.readFileSync(path.join(dir, f), 'utf8').match(/<!-- APPROVED KIT[\s\S]*?<\/script>/) || [''])[0];
if (!kit('shop.html') || kit('shop.html') !== kit('request.html')) fail('APPROVED KIT differs between shop.html and request.html');
const req = fs.readFileSync(path.join(dir, 'request.html'), 'utf8');
const form = (req.match(/<form id="req"[\s\S]*?<\/form>/) || [''])[0];
const names = new Set([...form.matchAll(/name="([^"]+)"/g)].map((m) => m[1]));
for (const n of ['form-name', 'bot-field', 'category', 'details', 'model', 'quantity', 'name', 'email', 'order_item', 'order_option', 'order_colour', 'order_total', 'photo1', 'quote_estimate', 'part_code', 'utm_first', 'utm_last', 'age_check', 'fit_slice', 'model_file', 'file_link', 'licence_ok', 'fit_report'])
  if (!names.has(n)) fail(`request form is missing field ${n}`);
if (pages.filter((p) => /data-netlify="true"/.test(fs.readFileSync(path.join(dir, p), 'utf8'))).length !== 1) fail('there should be exactly one Netlify form');
if (!fs.existsSync(path.join(dir, '_headers'))) fail('_headers missing');
// every page that prices things carries the same copy of prices.json
const priceCopies = pages.map((p) => (fs.readFileSync(path.join(dir, p), 'utf8').match(/<script type="application\/json" id="fp-prices">([\s\S]*?)<\/script>/) || [])[1]).filter(Boolean);
if (priceCopies.length < 3 || new Set(priceCopies).size !== 1) fail('prices block missing or different between pages');
for (const p of ['tools.html', 'fit-slice.html']) if (!pages.includes(p)) fail(`${p} missing`);
// Drawer baseplates and rack faceplates can be switched off (SHOW_MADE_TO_MEASURE in site_build.py).
// When they are, old links to them must redirect to Tools rather than 404.
const redirects = fs.existsSync(path.join(dir, '_redirects')) ? fs.readFileSync(path.join(dir, '_redirects'), 'utf8') : '';
for (const p of ['drawer-baseplates.html', 'rack-faceplates.html'])
  if (!pages.includes(p) && !redirects.includes(`/${p}  /tools.html`)) fail(`${p} is switched off but has no redirect`);
console.log(fails ? `${fails} problem(s)` : `OK: ${pages.length} pages checked`);
process.exit(fails ? 1 : 0);
