// Netlify Function behind /api/staff/*. The logic lives in ../lib/staff-core.mjs so it can be tested.
import { getStore } from '@netlify/blobs';
import { handle } from '../lib/staff-core.mjs';

export default async (req, context) => {
  const blobs = getStore({ name: 'fp-staff', consistency: 'strong' });
  const store = {
    get: (key) => blobs.get(key, { type: 'json' }),
    set: (key, value) => blobs.setJSON(key, value),
    del: (key) => blobs.delete(key),
  };
  return handle(req, {
    store,
    env: process.env,
    fetch: globalThis.fetch,
    now: () => Date.now(),
    ip: context.ip || '',
    siteId: (context.site && context.site.id) || process.env.SITE_ID || '',
  });
};

export const config = { path: '/api/staff/*' };
