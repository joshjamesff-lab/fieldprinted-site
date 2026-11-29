// Reads `netlify sites:list --json` on stdin and prints the ID of the Field Printed site.
// Matches the site name, then the custom domain. Usage: ... | node staff-tools/find-site.mjs <name> <domain>
const [name, domain] = process.argv.slice(2);
let raw = '';
process.stdin.on('data', (c) => { raw += c; });
process.stdin.on('end', () => {
  let sites = [];
  try { sites = JSON.parse(raw.slice(raw.indexOf('['))); } catch (e) { sites = []; }
  const d = (s) => [s.custom_domain, ...(s.domain_aliases || []), s.url, s.ssl_url].filter(Boolean).map((x) => String(x).replace(/^https?:\/\//, '').replace(/^www\./, '').replace(/\/$/, ''));
  const hit = sites.find((s) => s.name === name) || sites.find((s) => d(s).includes(domain));
  if (hit) { console.log(hit.id || hit.site_id); return; }
  console.error(sites.length ? 'Sites this Netlify login can see: ' + sites.map((s) => s.name + (s.custom_domain ? ' (' + s.custom_domain + ')' : '')).join(', ') : 'This Netlify login can see no sites at all.');
  process.exit(1);
});
