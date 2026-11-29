// Live prices: staff can change numbers (never the shape), the public endpoint serves them.
import test from 'node:test';
import assert from 'node:assert/strict';
import { handle, hashPassword } from '../netlify/lib/staff-core.mjs';
import { handlePublic, cleanPrices, DEFAULTS } from '../netlify/lib/prices-core.mjs';

const ORIGIN = 'https://fieldprinted.co.uk';
function memStore() { const m = new Map(); return { get: async (k) => (m.has(k) ? structuredClone(m.get(k)) : null), set: async (k, v) => { m.set(k, structuredClone(v)); }, del: async (k) => { m.delete(k); } }; }
const store = memStore();
const env = { STAFF_USERS: `josh:${hashPassword('correct horse battery')}`, STAFF_SESSION_SECRET: 'x'.repeat(48), NETLIFY_API_TOKEN: 'tok' };
const deps = { store, env, fetch: async () => new Response('[]'), now: () => Date.parse('2026-11-29T20:00:00Z'), ip: '203.0.113.5', siteId: 's' };
async function call(method, route, { body, cookie, origin = ORIGIN } = {}) {
  const h = new Headers(); if (body) h.set('content-type', 'application/json'); if (cookie) h.set('cookie', cookie); if (origin) h.set('origin', origin);
  const r = await handle(new Request(ORIGIN + '/api/staff/' + route, { method, headers: h, body: body ? JSON.stringify(body) : undefined }), deps);
  return { status: r.status, data: await r.json(), cookie: r.headers.get('set-cookie') };
}
const pub = async () => (await handlePublic(new Request(ORIGIN + '/api/prices'), { store })).json();

test('cleanPrices keeps the shape and refuses silly numbers', () => {
  const bad = structuredClone(DEFAULTS);
  bad.estimator.filamentMarkup = 3; bad.estimator.setupFee = -4; bad.estimator.minimumOrder = 'lots';
  bad.estimator.materials[0].offered = false; bad.estimator.materials.push({ id: 'X', pricePerKg: 1 });
  bad.READ_ME = '<script>'; bad.extra = 1; bad.shop.items[0].options[0].price = 99;
  const c = cleanPrices(bad);
  assert.equal(c.estimator.filamentMarkup, 3);
  assert.equal(c.estimator.setupFee, DEFAULTS.estimator.setupFee);
  assert.equal(c.estimator.minimumOrder, DEFAULTS.estimator.minimumOrder);
  assert.equal(c.estimator.materials[0].offered, false);
  assert.equal(c.estimator.materials.length, DEFAULTS.estimator.materials.length);
  assert.equal(c.READ_ME, DEFAULTS.READ_ME); assert.equal(c.extra, undefined);
  assert.equal(c.shop.items[0].options[0].price, 99);
  assert.deepEqual(cleanPrices(null), DEFAULTS);
});

test('staff save prices, public page reads them, reset goes back', async () => {
  assert.equal((await call('GET', 'prices')).status, 401, 'needs sign-in');
  assert.equal((await pub()).live, false);
  const login = await call('POST', 'login', { body: { username: 'josh', password: 'correct horse battery' } });
  const jar = login.cookie.split(';')[0];
  const g = await call('GET', 'prices', { cookie: jar });
  assert.equal(g.status, 200); assert.equal(g.data.live, false); assert.ok(g.data.defaults.shop);
  const p = g.data.prices; p.estimator.setupFee = 3; p.shop.items[1].options[1].price = 60;
  assert.equal((await call('POST', 'prices', { cookie: jar, body: { prices: p }, origin: 'https://evil.example' })).status, 403, 'other sites refused');
  const s = await call('POST', 'prices', { cookie: jar, body: { prices: p } });
  assert.equal(s.status, 200); assert.equal(s.data.savedBy, 'Josh');
  const live = await pub();
  assert.equal(live.live, true); assert.equal(live.prices.estimator.setupFee, 3); assert.equal(live.prices.shop.items[1].options[1].price, 60);
  assert.equal((await call('POST', 'prices/reset', { cookie: jar, body: {} })).status, 200);
  assert.equal((await pub()).prices.estimator.setupFee, DEFAULTS.estimator.setupFee);
});
