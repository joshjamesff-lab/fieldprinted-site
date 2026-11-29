// Staff sign-in, orders and handoff for fieldprinted.co.uk.
// Runs server side only (Netlify Functions). Nothing in here is sent to the browser.
//
// Environment variables, set in Netlify > Site configuration > Environment variables
// (scope them to Functions). Never put their values in the site files or in a chat.
//   STAFF_USERS           who can sign in: "josh:<hash>,luke:<hash>". Make each line with
//                         staff-tools/add-staff-user.mjs; the password itself is never stored.
//   STAFF_SESSION_SECRET  long random string that signs the sign-in cookie (40+ characters).
//                         Changing it signs everybody out.
//   NETLIFY_API_TOKEN     Netlify personal access token, so the staff page can read form
//                         submissions. Can be the same kind of token as the orders board's.
//   (optional, only if you still run the old board on the NUC)
//   ORDERS_BOARD_URL      the NUC board's home-network address. Only shown to signed-in staff.
//   BOARD_HEARTBEAT_KEY   shared key the NUC board uses to check in.
import crypto from 'node:crypto';
import { DEFAULTS as PRICE_DEFAULTS, cleanPrices, livePrices } from './prices-core.mjs';

export const STAGES = [
  { value: 'new', label: 'New' },
  { value: 'cad', label: 'Designing (CAD)' },
  { value: 'printing', label: 'Printing' },
  { value: 'testing', label: 'Fit check' },
  { value: 'ready', label: 'Ready to post' },
  { value: 'posted', label: 'Posted' },
  { value: 'done', label: 'Done' },
];
const STAGE_SET = new Set(STAGES.map((s) => s.value));
const COOKIE = '__Host-fp_staff';
const SESSION_HOURS = 12;
const MAX_FAILS = 8;
const FAIL_WINDOW_MS = 15 * 60 * 1000;
const BOARD_ONLINE_MS = 6 * 60 * 1000;
const SCRYPT = { N: 16384, r: 8, p: 1, maxmem: 64 * 1024 * 1024 };

const b64u = (buf) => Buffer.from(buf).toString('base64url');
const unb64u = (s) => Buffer.from(String(s), 'base64url');

// ------------------------------------------------------------------ config
export function readConfig(env) {
  const users = new Map();
  for (const part of String(env.STAFF_USERS || '').split(',')) {
    const entry = part.trim();
    if (!entry) continue;
    const at = entry.indexOf(':');
    if (at < 1) continue;
    const id = entry.slice(0, at).trim().toLowerCase();
    const hash = entry.slice(at + 1).trim();
    if (/^[a-z0-9._-]{1,32}$/.test(id) && hash.startsWith('scrypt$')) users.set(id, hash);
  }
  const secret = String(env.STAFF_SESSION_SECRET || '');
  const missing = [];
  if (!users.size) missing.push('STAFF_USERS');
  if (secret.length < 32) missing.push('STAFF_SESSION_SECRET');
  if (!env.NETLIFY_API_TOKEN) missing.push('NETLIFY_API_TOKEN');
  return {
    users, secret, missing,
    ready: users.size > 0 && secret.length >= 32,
    token: env.NETLIFY_API_TOKEN || '',
    boardUrl: /^https?:\/\/[^\s"'<>]+$/.test(env.ORDERS_BOARD_URL || '') ? env.ORDERS_BOARD_URL : '',
    heartbeatKey: String(env.BOARD_HEARTBEAT_KEY || ''),
    siteId: env.SITE_ID || '',
    api: (env.FP_NETLIFY_API || 'https://api.netlify.com/api/v1').replace(/\/$/, ''),
  };
}

export const displayName = (id) => id.charAt(0).toUpperCase() + id.slice(1);

// ------------------------------------------------------------------ passwords
// Format: scrypt$N$r$p$<salt base64url>$<key base64url>  (same as add-staff-user.py)
export function hashPassword(password, salt = crypto.randomBytes(16)) {
  const key = crypto.scryptSync(String(password).normalize('NFC'), salt, 64, SCRYPT);
  return ['scrypt', SCRYPT.N, SCRYPT.r, SCRYPT.p, b64u(salt), b64u(key)].join('$');
}

const DUMMY_HASH = hashPassword('not-a-real-password', Buffer.alloc(16, 7));

export function verifyPassword(password, stored) {
  const parts = String(stored || '').split('$');
  if (parts.length !== 6 || parts[0] !== 'scrypt') return false;
  const [, N, r, p, salt, key] = parts;
  const want = unb64u(key);
  const n = Number(N);
  if (!want.length || !(n >= 16384 && n <= 1048576)) return false;
  let got;
  try {
    got = crypto.scryptSync(String(password).normalize('NFC'), unb64u(salt), want.length, { N: n, r: Number(r), p: Number(p), maxmem: 256 * 1024 * 1024 });
  } catch { return false; }
  return crypto.timingSafeEqual(got, want);
}

// ------------------------------------------------------------------ sessions
function sign(secret, body) { return b64u(crypto.createHmac('sha256', secret).update(body).digest()); }

export function makeSession(secret, user, now) {
  const body = b64u(JSON.stringify({ u: user, exp: now + SESSION_HOURS * 3600 * 1000 }));
  return body + '.' + sign(secret, body);
}

export function readSession(secret, token, now) {
  if (!token || typeof token !== 'string') return null;
  const [body, sig] = token.split('.');
  if (!body || !sig) return null;
  const want = Buffer.from(sign(secret, body));
  const got = Buffer.from(sig);
  if (want.length !== got.length || !crypto.timingSafeEqual(want, got)) return null;
  try {
    const data = JSON.parse(unb64u(body).toString('utf8'));
    if (typeof data.u !== 'string' || typeof data.exp !== 'number' || data.exp < now) return null;
    return data;
  } catch { return null; }
}

function cookies(req) {
  const out = {};
  for (const part of (req.headers.get('cookie') || '').split(';')) {
    const at = part.indexOf('=');
    if (at > 0) out[part.slice(0, at).trim()] = part.slice(at + 1).trim();
  }
  return out;
}

const sessionCookie = (value, maxAge) => `${COOKIE}=${value}; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=${maxAge}`;

// ------------------------------------------------------------------ helpers
function json(status, data, headers = {}) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', ...headers },
  });
}

// POSTs from the staff page must come from this site. SameSite=Strict already blocks most
// cross-site requests; this is the second lock.
function sameOrigin(req) {
  const origin = req.headers.get('origin');
  const site = req.headers.get('sec-fetch-site');
  if (site && site !== 'same-origin') return false;
  if (!origin) return site === 'same-origin';
  try { return new URL(origin).host === new URL(req.url).host; } catch { return false; }
}

async function body(req, limit = 4000) {
  const text = await req.text();
  if (text.length > limit) throw new Error('too big');
  return text ? JSON.parse(text) : {};
}

// Public IPs are compared to tell whether a staff member is on the same home connection as
// the board. IPv6 addresses are compared on their first four groups (the home's /64).
export function sameNet(a, b) {
  if (!a || !b) return null;
  if (a.includes(':') !== b.includes(':')) return null;
  if (!a.includes(':')) return a === b;
  const pre = (ip) => ip.toLowerCase().split(':').slice(0, 4).join(':');
  return pre(a) === pre(b);
}

// ------------------------------------------------------------------ orders
const text = (v) => (typeof v === 'string' ? v.trim() : '');

function photoUrls(data) {
  return Object.keys(data).sort().filter((k) => k.startsWith('photo')).map((k) => {
    const v = data[k];
    return v && typeof v === 'object' ? v.url : v;
  }).filter((u) => typeof u === 'string' && u.startsWith('https://'));
}

// The customer's 3D file from the rough-price estimator, if they attached one.
function fileUrls(data) {
  const v = data.model_file;
  const u = v && typeof v === 'object' ? v.url : v;
  return typeof u === 'string' && u.startsWith('https://') ? [u] : [];
}

// Same reading of a submission as the orders board (orders_board.py shape()).
export function shape(sub) {
  const d = sub.data || {};
  const details = text(d.details);
  const first = details.split('\n', 1)[0];
  let kind = 'Request';
  let title = text(d.description).slice(0, 90) || first.slice(0, 90) || 'Custom part';
  const m = /^(Order|Enquiry):\s*(.+)$/.exec(first);
  if (m) { kind = m[1]; title = m[2]; }
  let price = '';
  const pm = /\((£[0-9][0-9.,]*)\)\s*$/.exec(title);
  if (kind === 'Order' && pm) { price = pm[1]; title = title.slice(0, pm.index).trim(); }
  if (kind === 'Order' && text(d.order_total)) price = text(d.order_total);
  const extra = [['model', 'Make and model'], ['measurements', 'Measurements'], ['quantity', 'Quantity'], ['order_colour', 'Colour'],
    ['part_code', 'Part code'], ['fit_slice', 'Fit-slice'], ['quote_estimate', 'Their estimate'], ['age_check', 'Age'],
    ['file_link', 'Model link'], ['licence_ok', 'Licence'], ['fit_report', 'Fit report'],
    ['utm_first', 'First came from'], ['utm_last', 'Last came from']]
    .filter(([k]) => text(d[k]) && !(k === 'quantity' && text(d[k]) === '1' && kind !== 'Order') && !(k === 'fit_slice' && text(d[k]) === 'No thanks'))
    .map(([k, label]) => [label, text(d[k])]);
  return {
    id: String(sub.id), kind, title, price,
    name: text(d.name), email: text(d.email), category: text(d.category),
    details, extra, photos: photoUrls(d), files: fileUrls(d), created_at: sub.created_at, number: sub.number,
  };
}

async function fetchSubmissions(cfg, siteId, fetchImpl) {
  const out = [];
  for (let page = 1; page <= 3; page += 1) {
    const r = await fetchImpl(`${cfg.api}/sites/${encodeURIComponent(siteId)}/submissions?per_page=100&page=${page}`, {
      headers: { Authorization: `Bearer ${cfg.token}`, Accept: 'application/json', 'User-Agent': 'FieldPrintedStaff/1.0' },
    });
    if (r.status === 401 || r.status === 403) { const e = new Error('Netlify refused the API token. Make a new one and update NETLIFY_API_TOKEN.'); e.public = true; throw e; }
    if (!r.ok) { const e = new Error(`Netlify answered with error ${r.status}.`); e.public = true; throw e; }
    const list = await r.json();
    if (!Array.isArray(list) || !list.length) break;
    out.push(...list);
    if (list.length < 100) break;
  }
  return out.filter((s) => !s.form_name || s.form_name === 'part-request');
}

function cleanHandoff(h) {
  return {
    assignee: h && typeof h.assignee === 'string' ? h.assignee : '',
    stage: h && STAGE_SET.has(h.stage) ? h.stage : 'new',
    note: h && typeof h.note === 'string' ? h.note : '',
    updatedBy: (h && h.updatedBy) || '',
    updatedByName: h && h.updatedBy ? displayName(h.updatedBy) : '',
    updatedAt: (h && h.updatedAt) || 0,
  };
}

// ------------------------------------------------------------------ the router
// deps: { store, env, fetch, now, ip, siteId }
//   store: { get(key) -> object|null, set(key, object), del(key) }  (Netlify Blobs in production)
export async function handle(req, deps) {
  const cfg = readConfig(deps.env);
  const now = deps.now();
  const url = new URL(req.url);
  const route = url.pathname.replace(/^\/api\/staff\/?/, '').replace(/\/$/, '');
  const method = req.method.toUpperCase();
  const ip = deps.ip || '';

  // The orders board checks in from the home server. Its own key, no staff session.
  if (route === 'heartbeat' && method === 'POST') {
    if (!cfg.heartbeatKey || cfg.heartbeatKey.length < 24) return json(404, { error: 'not_found' });
    const auth = req.headers.get('authorization') || '';
    const given = Buffer.from(auth.replace(/^Bearer\s+/i, ''));
    const want = Buffer.from(cfg.heartbeatKey);
    if (given.length !== want.length || !crypto.timingSafeEqual(given, want)) return json(401, { error: 'bad_key' });
    let b = {};
    try { b = await body(req); } catch { return json(400, { error: 'bad_request' }); }
    await deps.store.set('board', {
      seenAt: now, ip,
      lastOk: typeof b.lastOk === 'number' ? b.lastOk * 1000 : null,
      lastError: typeof b.lastError === 'string' ? b.lastError.slice(0, 200) : '',
      version: typeof b.version === 'string' ? b.version.slice(0, 20) : '',
    });
    const all = (await deps.store.get('handoff')) || {};
    const handoff = {};
    for (const [id, h] of Object.entries(all)) {
      const c = cleanHandoff(h);
      handoff[id] = { assignee: c.assignee ? displayName(c.assignee) : '', stage: STAGES.find((s) => s.value === c.stage).label, note: c.note };
    }
    return json(200, { ok: true, handoff });
  }

  if (!cfg.ready) return json(503, { error: 'not_configured', missing: cfg.missing });

  if (route === 'login' && method === 'POST') {
    if (!sameOrigin(req)) return json(403, { error: 'forbidden' });
    const rlKey = 'fails/' + crypto.createHash('sha256').update(ip || 'unknown').digest('hex').slice(0, 32);
    const fails = (await deps.store.get(rlKey)) || { count: 0, start: now };
    if (now - fails.start > FAIL_WINDOW_MS) { fails.count = 0; fails.start = now; }
    if (fails.count >= MAX_FAILS) return json(429, { error: 'too_many' }, { 'Retry-After': String(Math.ceil((fails.start + FAIL_WINDOW_MS - now) / 1000)) });
    let b;
    try { b = await body(req, 1000); } catch { return json(400, { error: 'bad_request' }); }
    const id = typeof b.username === 'string' ? b.username.trim().toLowerCase() : '';
    const password = typeof b.password === 'string' ? b.password : '';
    const stored = cfg.users.get(id);
    // Always run scrypt, so a wrong name takes as long as a wrong password.
    const ok = verifyPassword(password, stored || DUMMY_HASH) && !!stored;
    if (!ok) {
      fails.count += 1;
      await deps.store.set(rlKey, fails);
      return json(401, { error: 'bad_login' });
    }
    if (fails.count) await deps.store.del(rlKey);
    return json(200, sessionInfo(cfg, id), { 'Set-Cookie': sessionCookie(makeSession(cfg.secret, id, now), SESSION_HOURS * 3600) });
  }

  if (route === 'logout' && method === 'POST') {
    return json(200, { ok: true }, { 'Set-Cookie': sessionCookie('', 0) });
  }

  // Everything below needs a signed-in staff member who is still on the list.
  const sess = readSession(cfg.secret, cookies(req)[COOKIE], now);
  if (!sess || !cfg.users.has(sess.u)) return json(401, { error: 'signed_out' }, sess ? { 'Set-Cookie': sessionCookie('', 0) } : {});
  const user = sess.u;
  if (method === 'POST' && !sameOrigin(req)) return json(403, { error: 'forbidden' });

  if (route === 'session' && method === 'GET') return json(200, sessionInfo(cfg, user));

  if (route === 'board' && method === 'GET') {
    const b = await deps.store.get('board');
    return json(200, {
      url: cfg.boardUrl,
      checkinConfigured: cfg.heartbeatKey.length >= 24,
      lastSeen: b ? b.seenAt : null,
      online: !!(b && now - b.seenAt < BOARD_ONLINE_MS),
      boardError: b ? b.lastError || '' : '',
      boardLastOk: b ? b.lastOk : null,
      sameNetwork: b ? sameNet(b.ip, ip) : null,
    });
  }

  if (route === 'orders' && method === 'GET') {
    const siteId = deps.siteId || cfg.siteId;
    if (!cfg.token || !siteId) return json(503, { error: 'not_configured', message: 'NETLIFY_API_TOKEN is not set in Netlify, so orders can’t be read yet.' });
    let subs;
    try { subs = await fetchSubmissions(cfg, siteId, deps.fetch); } catch (e) {
      return json(502, { error: 'netlify', message: e.public ? e.message : 'Couldn’t reach Netlify. Try again in a minute.' });
    }
    const all = (await deps.store.get('handoff')) || {};
    const orders = subs.map(shape).map((o) => ({ ...o, handoff: cleanHandoff(all[o.id]) }));
    orders.sort((a, b) => String(b.created_at).localeCompare(String(a.created_at)));
    return json(200, { orders });
  }

  // Prices: everything the site prices, editable here, read by the public pages via /api/prices.
  if (route === 'prices' && method === 'GET') {
    const p = await livePrices(deps.store);
    return json(200, { ...p, defaults: PRICE_DEFAULTS });
  }
  if (route === 'prices' && method === 'POST') {
    let b;
    try { b = await body(req, 30000); } catch { return json(400, { error: 'bad_request', message: 'Couldn’t read those prices.' }); }
    if (!b || typeof b.prices !== 'object' || !b.prices) return json(400, { error: 'bad_request', message: 'No prices sent.' });
    const prices = cleanPrices(b.prices);
    await deps.store.set('prices', { prices, savedAt: now, savedBy: user, savedByName: displayName(user) });
    return json(200, { ok: true, prices, live: true, savedAt: now, savedBy: displayName(user) });
  }
  if (route === 'prices/reset' && method === 'POST') {
    await deps.store.del('prices');
    return json(200, { ok: true, prices: cleanPrices(null), live: false, savedAt: 0, savedBy: '' });
  }

  const m = /^orders\/([A-Za-z0-9]{1,64})$/.exec(route);
  if (m && method === 'POST') {
    let b;
    try { b = await body(req); } catch { return json(400, { error: 'bad_request' }); }
    const assignee = typeof b.assignee === 'string' ? b.assignee.trim().toLowerCase() : '';
    if (assignee && !cfg.users.has(assignee)) return json(400, { error: 'bad_assignee', message: 'That person isn’t on the staff list.' });
    if (!STAGE_SET.has(b.stage)) return json(400, { error: 'bad_stage', message: 'Unknown stage.' });
    const note = typeof b.note === 'string' ? b.note.trim().slice(0, 280) : '';
    const all = (await deps.store.get('handoff')) || {};
    all[m[1]] = { assignee, stage: b.stage, note, updatedBy: user, updatedAt: now };
    await deps.store.set('handoff', all);
    return json(200, { ok: true, handoff: cleanHandoff(all[m[1]]) });
  }

  return json(404, { error: 'not_found' });
}

function sessionInfo(cfg, id) {
  return {
    user: { id, name: displayName(id) },
    staff: [...cfg.users.keys()].map((u) => ({ id: u, name: displayName(u) })),
    stages: STAGES,
  };
}
