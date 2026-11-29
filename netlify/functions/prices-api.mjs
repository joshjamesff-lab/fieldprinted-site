// Netlify Function behind /api/prices: the public, read-only live price list.
// Prices are changed on the staff page (/api/staff/prices, sign-in needed).
import { getStore } from '@netlify/blobs';
import { handlePublic } from '../lib/prices-core.mjs';

export default async (req) => {
  const blobs = getStore({ name: 'fp-staff', consistency: 'strong' });
  return handlePublic(req, { store: { get: (key) => blobs.get(key, { type: 'json' }) } });
};

export const config = { path: '/api/prices' };
