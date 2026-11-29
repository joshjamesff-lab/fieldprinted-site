// Live prices for fieldprinted.co.uk.
// default-prices.mjs is a copy of source/prices.json made by build.sh: it's the starting price
// list and the fixed shape. The staff page can change the numbers (and switch materials on or
// off); it can't add, remove or rename anything. Saved prices live in Netlify Blobs under "prices".
import DEFAULTS from './default-prices.mjs';

export { DEFAULTS };
const MAX = 100000;

// Walk the default price list and take each number (or on/off switch) from the saved copy
// when it's sensible. Anything else in the saved copy is ignored.
export function cleanPrices(saved, def = DEFAULTS) {
  return merge(def, saved);
}

function keyOf(o) { return o && typeof o === 'object' ? (o.id ?? o.code ?? o.minQty ?? o.label) : undefined; }

function merge(def, inp) {
  if (typeof def === 'number') {
    const n = typeof inp === 'number' ? inp : typeof inp === 'string' && inp.trim() !== '' ? Number(inp) : NaN;
    return Number.isFinite(n) && n >= 0 && n <= MAX ? Math.round(n * 1000) / 1000 : def;
  }
  if (typeof def === 'boolean') return typeof inp === 'boolean' ? inp : def;
  if (Array.isArray(def)) {
    const list = Array.isArray(inp) ? inp : [];
    return def.map((d, i) => {
      const k = keyOf(d);
      const match = k !== undefined && typeof d.minQty !== 'number' ? list.find((x) => keyOf(x) === k) : list[i];
      return merge(d, match);
    });
  }
  if (def && typeof def === 'object') {
    const out = {};
    for (const k of Object.keys(def)) out[k] = merge(def[k], inp && typeof inp === 'object' ? inp[k] : undefined);
    return out;
  }
  return def;
}

export async function livePrices(store) {
  let saved = null;
  try { saved = await store.get('prices'); } catch { saved = null; }
  return { prices: cleanPrices(saved && saved.prices), live: !!(saved && saved.prices), savedAt: saved ? saved.savedAt || 0 : 0, savedBy: saved ? saved.savedByName || '' : '' };
}

// GET /api/prices (public, no sign-in): the price list the shop and the price tools use.
export async function handlePublic(req, deps) {
  if (req.method.toUpperCase() !== 'GET') return new Response('{"error":"method"}', { status: 405, headers: { 'Content-Type': 'application/json', Allow: 'GET' } });
  const p = await livePrices(deps.store);
  return new Response(JSON.stringify({ prices: p.prices, live: p.live, savedAt: p.savedAt }), {
    status: 200,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'public, max-age=30', 'X-Content-Type-Options': 'nosniff' },
  });
}
