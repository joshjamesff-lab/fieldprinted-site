#!/usr/bin/env bash
# One-step deploy for fieldprinted.co.uk: builds, checks, deploys pages + staff sign-in,
# then checks the live site. Double-click "Deploy Field Printed.command" to run this.
set -uo pipefail
cd "$(dirname "$0")"
SITE=delicate-cheesecake-5ed7c1
URL=https://fieldprinted.co.uk
say() { printf '\n== %s\n' "$*"; }
stop() { printf '\nSTOPPED: %s\nNothing was deployed, so the live site is unchanged.\n' "$*"; exit 1; }

command -v node >/dev/null || stop "Node isn't installed. Get the LTS version from https://nodejs.org, then run this again."

say "Building the site"
if python3 -c "import fontTools, uharfbuzz, pathops, brotli" 2>/dev/null; then
  bash build.sh || stop "The build failed (message above)."
else
  echo "Python build tools not found, so using the ready-built live-site folder."
  echo "(To rebuild after editing site_build.py: pip3 install fonttools uharfbuzz skia-pathops brotli)"
fi

node staff-tools/write-default-prices.mjs || stop "Couldn't read source/prices.json (is a comma missing?)."

say "Checking the pages"
for f in index shop request tools fit-slice drawer-baseplates rack-faceplates jobs minis staff; do [ -f "live-site/$f.html" ] || stop "live-site is missing $f.html."; done
node tests/check-pages.mjs live-site || stop "The page checks failed."

say "Getting the staff sign-in function ready"
npm install --no-audit --no-fund --loglevel=error || stop "npm install failed. Check your internet connection."
npm test --silent >/dev/null 2>&1 || { npm test; stop "The staff sign-in tests failed."; }

say "Deploying to Netlify"
if npx --yes netlify-cli@27 status 2>&1 | grep -qi "not logged in"; then
  echo "First time: a browser window opens so you can sign in to Netlify. Come back here afterwards."
  npx --yes netlify-cli@27 login || stop "Netlify sign-in didn't finish."
fi
# Netlify wants the site's ID. Use the one saved last time, else look it up by name or domain and save it.
SITE_ID=$(node -e "try{process.stdout.write(require('./.netlify/state.json').siteId||'')}catch(e){}")
if [ -z "$SITE_ID" ]; then
  SITE_ID=$(npx --yes netlify-cli@27 sites:list --json 2>/dev/null | node staff-tools/find-site.mjs "$SITE" fieldprinted.co.uk) || {
    printf '\nYour Netlify sign-in can'"'"'t see the fieldprinted.co.uk site, so you'"'"'re probably signed in to a different\n'
    printf 'Netlify account or team. To switch: run  npx netlify-cli@27 logout  then run this again and sign in\n'
    printf 'with the account that owns fieldprinted.co.uk.\n'
    stop "Couldn't find the site in this Netlify account."
  }
  mkdir -p .netlify && printf '{\n  "siteId": "%s"\n}\n' "$SITE_ID" > .netlify/state.json
  echo "Found the site ($SITE_ID) and saved it for next time."
fi
npx --yes netlify-cli@27 deploy --prod --dir live-site --functions netlify/functions --site "$SITE_ID" || stop "Netlify refused the deploy (message above)."

say "Checking the live site"
sleep 5
BAD=0
for p in / /shop.html /request.html /tools.html /fit-slice.html /drawer-baseplates.html /rack-faceplates.html /jobs.html /staff; do
  code=$(curl -s -o /dev/null -w '%{http_code}' "$URL$p")
  printf '  %-24s %s\n' "$p" "$code"
  [ "$code" = 200 ] || BAD=1
done
api=$(curl -s -w ' %{http_code}' "$URL/api/staff/session")
case "$api" in
  *' 401') echo "  staff sign-in  ready" ;;
  *' 503') echo "  staff sign-in  deployed, but these are missing in Netlify: $(echo "$api" | sed -E 's/.*"missing":\[([^]]*)\].*/\1/' | tr -d '"')"
           echo "  Add them under Site configuration > Environment variables, then run this again." ;;
  *) echo "  staff sign-in  NOT working (answer: $api)"; BAD=1 ;;
esac
if [ "$BAD" = 1 ]; then
  printf '\nSomething on the live site is wrong. To undo: Netlify > Deploys > click the previous deploy > "Publish deploy".\n'
  exit 1
fi
printf '\nAll good: %s is live. Staff: %s/staff\n' "$URL" "$URL"
