// Local stand-in for Netlify, for testing only: node tests/dev-server.mjs [port]
// Serves live-site/, accepts form posts like Netlify Forms (kept in memory), runs the
// staff function with an in-memory store, and fakes the Netlify submissions API.
// Test logins: josh / "test password 1", luke / "test password 2". Check-in key: "k" x 32.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { handle, hashPassword } from '../netlify/lib/staff-core.mjs';
import { handlePublic } from '../netlify/lib/prices-core.mjs';

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'live-site');
const PORT = Number(process.argv[2] || 8888);
const subs = [];
const mem = new Map();
const store = { get: async (k) => (mem.has(k) ? structuredClone(mem.get(k)) : null), set: async (k, v) => { mem.set(k, structuredClone(v)); }, del: async (k) => { mem.delete(k); } };
const env = {
  STAFF_USERS: `josh:${hashPassword('test password 1')},luke:${hashPassword('test password 2')}`,
  STAFF_SESSION_SECRET: crypto.randomBytes(32).toString('hex'), NETLIFY_API_TOKEN: 'local-test-token',
  ORDERS_BOARD_URL: 'http://192.168.0.101:8787', BOARD_HEARTBEAT_KEY: 'k'.repeat(32),
  FP_NETLIFY_API: `http://127.0.0.1:${PORT}/fake-netlify`,
};
const TYPES = { '.html': 'text/html; charset=utf-8', '.jpg': 'image/jpeg', '.txt': 'text/plain' };

function readBody(req) { return new Promise((ok) => { const c = []; req.on('data', (d) => c.push(d)); req.on('end', () => ok(Buffer.concat(c))); }); }

http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host}`);
  const raw = await readBody(req);
  if (url.pathname === '/api/prices') {
    const r = await handlePublic(new Request(url, { method: req.method }), { store });
    res.writeHead(r.status, Object.fromEntries(r.headers)); res.end(await r.text()); return;
  }
  if (url.pathname.startsWith('/api/staff/')) {
    const headers = new Headers();
    for (const [k, v] of Object.entries(req.headers)) headers.set(k, Array.isArray(v) ? v.join(', ') : v);
    const r = await handle(new Request(url, { method: req.method, headers, body: ['GET', 'HEAD'].includes(req.method) ? undefined : raw }), {
      store, env, fetch, now: () => Date.now(), ip: req.headers['x-test-ip'] || '203.0.113.5', siteId: 'local-site',
    });
    res.writeHead(r.status, Object.fromEntries(r.headers)); res.end(Buffer.from(await r.arrayBuffer())); return;
  }
  if (url.pathname.startsWith('/fake-netlify/')) {
    if (req.headers.authorization !== 'Bearer local-test-token') { res.writeHead(401); res.end('[]'); return; }
    if (!url.pathname.endsWith('/submissions')) { res.writeHead(200, { 'Content-Type': 'application/json' }); res.end(JSON.stringify({ id: 'local-site', name: 'local-site' })); return; }
    const page = Number(url.searchParams.get('page') || 1);
    res.writeHead(200, { 'Content-Type': 'application/json' }); res.end(JSON.stringify(page === 1 ? [...subs].reverse() : [])); return;
  }
  if (req.method === 'POST' && url.pathname === '/') {
    let data = {};
    const ct = req.headers['content-type'] || '';
    if (ct.includes('urlencoded')) data = Object.fromEntries(new URLSearchParams(raw.toString()));
    else {
      const fd = await new Response(raw, { headers: { 'content-type': ct } }).formData();
      for (const [k, v] of fd) data[k] = typeof v === 'string' ? v : { url: `https://files.example/${k}.jpg`, size: v.size };
    }
    const id = crypto.randomBytes(12).toString('hex');
    subs.push({ id, number: subs.length + 1, form_name: data['form-name'], created_at: new Date().toISOString(), data });
    res.writeHead(200, { 'Content-Type': 'text/html' }); res.end('ok'); return;
  }
  if (url.pathname === '/_test/submissions') { res.writeHead(200, { 'Content-Type': 'application/json' }); res.end(JSON.stringify(subs)); return; }
  let p = decodeURIComponent(url.pathname);
  if (p.endsWith('/')) p += 'index.html';
  let file = path.join(ROOT, p);
  if (!file.startsWith(ROOT)) { res.writeHead(403); res.end(); return; }
  if (!fs.existsSync(file) && fs.existsSync(file + '.html')) file += '.html';
  if (!fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); res.end('Not found'); return; }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
}).listen(PORT, '127.0.0.1', () => console.log(`dev server on http://localhost:${PORT}`));
