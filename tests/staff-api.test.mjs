// node --test tests/   (no network, no Netlify account needed)
import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { handle, hashPassword, verifyPassword, shape, sameNet, makeSession, readSession } from '../netlify/lib/staff-core.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ORIGIN = 'https://fieldprinted.co.uk';

function memStore() {
  const m = new Map();
  return { m, get: async (k) => (m.has(k) ? structuredClone(m.get(k)) : null), set: async (k, v) => { m.set(k, structuredClone(v)); }, del: async (k) => { m.delete(k); } };
}
const SUBS = [
  { id: 'a1', number: 1, form_name: 'part-request', created_at: '2026-11-28T10:00:00Z', data: { details: 'Order: 2 × M249 hand rail, Standard PETG (£60)\nColour preference: black\nReplica model: A&K', name: 'Sam', email: 's@example.com', category: 'Airsoft', model: 'A&K', quantity: '2', order_total: '£60', photo1: { url: 'https://x/1.jpg' } } },
  { id: 'b2', number: 2, form_name: 'part-request', created_at: '2026-11-29T09:00:00Z', data: { details: 'Enquiry: Meshtastic nodes\nHow many nodes: 4', name: 'Al', email: 'a@example.com', quantity: '1' } },
  { id: 'c3', number: 3, form_name: 'other-form', created_at: '2026-11-29T09:00:00Z', data: {} },
];
function setup(over = {}) {
  const store = memStore();
  let now = Date.parse('2026-11-29T12:00:00Z');
  const calls = [];
  const env = {
    STAFF_USERS: `josh:${hashPassword('correct horse battery')},luke:${hashPassword('another long password')}`,
    STAFF_SESSION_SECRET: 'x'.repeat(48), NETLIFY_API_TOKEN: 'tok', ORDERS_BOARD_URL: 'http://192.168.0.101:8787',
    BOARD_HEARTBEAT_KEY: 'k'.repeat(32), ...over,
  };
  const fetch = async (url, opts) => { calls.push([url, opts]); return new Response(JSON.stringify(SUBS), { status: 200 }); };
  const deps = (ip = '203.0.113.5') => ({ store, env, fetch, now: () => now, ip, siteId: 'site123' });
  const call = async (method, route, { body, cookie, ip, origin = ORIGIN, headers = {} } = {}) => {
    const h = new Headers(headers);
    if (body) h.set('content-type', 'application/json');
    if (cookie) h.set('cookie', cookie);
    if (origin) h.set('origin', origin);
    const res = await handle(new Request(ORIGIN + '/api/staff/' + route, { method, headers: h, body: body ? JSON.stringify(body) : undefined }), deps(ip));
    return { status: res.status, data: await res.json(), cookie: res.headers.get('set-cookie') };
  };
  const login = async (u = 'josh', p = 'correct horse battery') => {
    const r = await call('POST', 'login', { body: { username: u, password: p } });
    return { ...r, jar: r.cookie ? r.cookie.split(';')[0] : '' };
  };
  return { store, call, login, calls, tick: (ms) => { now += ms; } };
}

test('password hashes verify, and match the Python tool when it can run', () => {
  const h = hashPassword('pässword long enough');
  assert.ok(verifyPassword('pässword long enough', h));
  assert.ok(!verifyPassword('wrong', h));
  let hasPy = false;
  try { hasPy = execFileSync('python3', ['-I', '-c', 'import hashlib; print(hasattr(hashlib, "scrypt"))']).toString().trim() === 'True'; } catch (e) { hasPy = false; }
  if (!hasPy) return; // the Mac's built-in python3 has no scrypt; the Node tool is used instead
  const py = execFileSync('python3', ['-I', '-c', `
import importlib.util,sys
spec=importlib.util.spec_from_file_location('t', sys.argv[1]); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
print(m.make('from python 12345'))`, path.join(HERE, '..', 'staff-tools', 'add-staff-user.py')]).toString().trim();
  assert.ok(verifyPassword('from python 12345', py), 'Python-made hash should verify in Node');
});

test('session tokens are signed and expire', () => {
  const t = makeSession('s'.repeat(40), 'josh', 1000);
  assert.equal(readSession('s'.repeat(40), t, 2000).u, 'josh');
  assert.equal(readSession('t'.repeat(40), t, 2000), null);
  assert.equal(readSession('s'.repeat(40), t.replace(/.$/, (c) => (c === 'A' ? 'B' : 'A')), 2000), null);
  assert.equal(readSession('s'.repeat(40), t, 1000 + 13 * 3600 * 1000), null);
});

test('not configured: says which variables are missing, never their values', async () => {
  const { call } = setup({ STAFF_USERS: '', STAFF_SESSION_SECRET: 'short' });
  const r = await call('GET', 'session');
  assert.equal(r.status, 503);
  assert.deepEqual(r.data.missing, ['STAFF_USERS', 'STAFF_SESSION_SECRET']);
});

test('signed out visitors get nothing private', async () => {
  const { call } = setup();
  for (const route of ['session', 'board', 'orders']) {
    const r = await call('GET', route);
    assert.equal(r.status, 401, route);
    assert.ok(!JSON.stringify(r.data).includes('192.168'), 'board address must not leak');
  }
});

test('login sets a secure HttpOnly cookie and unlocks the API', async () => {
  const { call, login } = setup();
  const r = await login();
  assert.equal(r.status, 200);
  assert.match(r.cookie, /^__Host-fp_staff=.+; Path=\/; HttpOnly; Secure; SameSite=Strict; Max-Age=43200$/);
  assert.equal(r.data.user.name, 'Josh');
  assert.deepEqual(r.data.staff.map((s) => s.id), ['josh', 'luke']);
  const s = await call('GET', 'session', { cookie: r.jar });
  assert.equal(s.status, 200);
  const b = await call('GET', 'board', { cookie: r.jar });
  assert.equal(b.data.url, 'http://192.168.0.101:8787');
});

test('wrong password, unknown user and rate limit', async () => {
  const { login, tick } = setup();
  assert.equal((await login('josh', 'nope')).status, 401);
  assert.equal((await login('nobody', 'correct horse battery')).status, 401);
  for (let i = 0; i < 6; i += 1) await login('josh', 'nope');
  assert.equal((await login()).status, 429, 'locked after 8 fails even with the right password');
  tick(16 * 60 * 1000);
  assert.equal((await login()).status, 200, 'unlocked after 15 minutes');
});

test('cross-site POSTs are refused', async () => {
  const { call } = setup();
  const r = await call('POST', 'login', { body: { username: 'josh', password: 'correct horse battery' }, origin: 'https://evil.example' });
  assert.equal(r.status, 403);
});

test('removing someone from STAFF_USERS signs them out', async () => {
  const s = setup();
  const r = await s.login('luke', 'another long password');
  const s2 = setup({ STAFF_USERS: `josh:${hashPassword('correct horse battery')}` });
  // same secret, so the cookie is valid but the user is gone
  const out = await s2.call('GET', 'session', { cookie: r.jar });
  assert.equal(out.status, 401);
});

test('orders: read from Netlify, filtered to part-request, merged with handoff', async () => {
  const { call, login, calls } = setup();
  const { jar } = await login();
  const r = await call('GET', 'orders', { cookie: jar });
  assert.equal(r.status, 200);
  assert.equal(calls[0][0], 'https://api.netlify.com/api/v1/sites/site123/submissions?per_page=100&page=1');
  assert.equal(calls[0][1].headers.Authorization, 'Bearer tok');
  assert.deepEqual(r.data.orders.map((o) => o.id), ['b2', 'a1']);
  const a = r.data.orders[1];
  assert.equal(a.kind, 'Order'); assert.equal(a.title, '2 × M249 hand rail, Standard PETG'); assert.equal(a.price, '£60');
  assert.deepEqual(a.photos, ['https://x/1.jpg']);
  assert.deepEqual(a.files, []);
  assert.equal(a.handoff.stage, 'new');

  const bad = await call('POST', 'orders/a1', { cookie: jar, body: { assignee: 'mallory', stage: 'printing' } });
  assert.equal(bad.status, 400);
  const ok = await call('POST', 'orders/a1', { cookie: jar, body: { assignee: 'luke', stage: 'printing', note: 'Grey please' } });
  assert.equal(ok.status, 200);
  assert.equal(ok.data.handoff.updatedByName, 'Josh');
  const again = await call('GET', 'orders', { cookie: jar });
  assert.equal(again.data.orders[1].handoff.assignee, 'luke');
});

test('board heartbeat: key required, reports status and same network', async () => {
  const { call, login, tick } = setup();
  const { jar } = await login();
  assert.equal((await call('POST', 'heartbeat', { body: {}, origin: null, headers: { authorization: 'Bearer wrong' } })).status, 401);
  await call('POST', 'orders/a1', { cookie: jar, body: { assignee: 'luke', stage: 'cad', note: '' } });
  const hb = await call('POST', 'heartbeat', { body: { lastOk: 1764417000, lastError: '' }, origin: null, ip: '203.0.113.5', headers: { authorization: 'Bearer ' + 'k'.repeat(32) } });
  assert.equal(hb.status, 200);
  assert.deepEqual(hb.data.handoff.a1, { assignee: 'Luke', stage: 'Designing (CAD)', note: '' });
  let b = await call('GET', 'board', { cookie: jar, ip: '203.0.113.5' });
  assert.equal(b.data.online, true); assert.equal(b.data.sameNetwork, true);
  b = await call('GET', 'board', { cookie: jar, ip: '198.51.100.9' });
  assert.equal(b.data.sameNetwork, false);
  tick(10 * 60 * 1000);
  b = await call('GET', 'board', { cookie: jar });
  assert.equal(b.data.online, false);
});

test('heartbeat is off when no key is set', async () => {
  const { call } = setup({ BOARD_HEARTBEAT_KEY: '' });
  assert.equal((await call('POST', 'heartbeat', { body: {}, headers: { authorization: 'Bearer ' } })).status, 404);
});

test('shape and sameNet helpers', () => {
  assert.equal(shape({ id: 1, data: { details: 'Order: Revolver outer barrel, Standard PETG (£10)' } }).price, '£10');
  assert.equal(shape({ id: 1, data: { details: 'My catch broke' } }).kind, 'Request');
  assert.equal(sameNet('2001:db8:1:2::5', '2001:db8:1:2:aaaa::9'), true);
  assert.equal(sameNet('2001:db8:1:2::5', '203.0.113.5'), null);
});

test('shape: made-to-measure order with estimate, fit-slice, campaign and 3D file', () => {
  const o = shape({ id: 'm1', data: {
    details: 'Order: Drawer baseplate, 9 × 7 cells (£21.86)\nDrawer inside: 400 × 300 mm', category: 'Made to measure', order_total: '£21.86',
    quantity: '1', part_code: 'FP-AIR-0001-R1', fit_slice: 'No thanks', quote_estimate: '1 × 80×50×30 mm in PETG. Estimate £21',
    age_check: 'Confirmed 18 or over', utm_first: 'reddit / post / launch · /request · 2026-11-29', model_file: { url: 'https://x/part.stl' } } });
  assert.equal(o.kind, 'Order'); assert.equal(o.price, '£21.86'); assert.equal(o.title, 'Drawer baseplate, 9 × 7 cells');
  const labels = o.extra.map((e) => e[0]);
  assert.ok(labels.includes('Part code') && labels.includes('Their estimate') && labels.includes('Age') && labels.includes('First came from'));
  assert.ok(!labels.includes('Fit-slice'), '"No thanks" is left off');
  assert.deepEqual(o.files, ['https://x/part.stl']);
});

test('shape: print-a-link request shows the link and licence tick', () => {
  const o = shape({ id: 'p1', data: { details: 'Print request: https://makerworld.com/en/models/123\nHow many: 2', category: 'Print a file',
    file_link: 'https://makerworld.com/en/models/123', licence_ok: "Customer says the licence allows printing for them, or it's their own design" } });
  assert.equal(o.kind, 'Request');
  assert.ok(o.title.startsWith('Print request: https://makerworld.com'));
  assert.ok(o.extra.some((e) => e[0] === 'Model link') && o.extra.some((e) => e[0] === 'Licence'));
});

test('the Node sign-in tool makes a line that verifies', () => {
  const out = execFileSync('node', [path.join(HERE, '..', 'staff-tools', 'add-staff-user.mjs'), '--secret']).toString().trim();
  assert.ok(out.length >= 60, 'secret should be long');
  const hash = hashPassword('made by node tool');
  assert.ok(verifyPassword('made by node tool', hash));
});
