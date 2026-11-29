# Field Printed website (fieldprinted.co.uk)

Netlify site `delicate-cheesecake-5ed7c1` is linked to this repo. **A push to `main` goes live**
once the Netlify build passes; every pull request gets a Deploy Preview. Josh is not
technical: never ask him to use Terminal for a normal change.

## Making a change
1. Edit `source/` (pages come from `source/site_build.py`, JS in `source/js/`, prices in
   `source/prices.json`). Never hand-edit `live-site/` or `netlify/lib/default-prices.mjs`.
2. Rebuild: `pip install fonttools uharfbuzz skia-pathops brotli` once, then `bash build.sh`.
   The Netlify build does NOT rebuild pages; it publishes the committed `live-site/`.
   So always commit `live-site/` together with the source change.
3. Check: `npm install && npm run netlify-build` (same checks Netlify runs).
4. Small, safe fixes: push to `main`. Anything bigger or visual: open a PR so Josh can look
   at the Deploy Preview, and merge only when he says so.

## Rules
- Secrets (STAFF_USERS, STAFF_SESSION_SECRET, NETLIFY_API_TOKEN) live only in Netlify
  environment variables. Never commit them, never ask for them in chat.
- Hosting stays on Netlify. Airsoft only, nothing for real firearms. No Games Workshop names.
  No home map or family photos. Only own or permitted designs (Mr. Fixit = Luke Scattergood).
- Brand: sentence case, no hype. The Spec Tag never shows filament cost; customers never see
  filament cost or markup.
- Local stand-in for Netlify: `node tests/dev-server.mjs`.
