#!/usr/bin/env bash
# Rebuilds the website from source into live-site (the folder Netlify publishes). Commit live-site afterwards.
# Needs Python 3 with:  pip install fonttools uharfbuzz skia-pathops
set -euo pipefail
cd "$(dirname "$0")"
OUT="$(mktemp -d)"
KIT=brand-kit; [ -d "$KIT" ] || KIT=../01-brand/kit
python3 source/site_build.py source/fonts "$KIT" "$OUT"
rm -rf live-site && mkdir -p live-site/img
cp "$OUT"/site/*.html "$OUT"/site/_headers "$OUT"/site/_redirects live-site/
cp source/site-README.txt live-site/README.txt
node staff-tools/write-default-prices.mjs   # starting prices for /api/prices and the staff page
cp photos/*.jpg live-site/img/
rm -rf "$OUT"
echo "Built: $(pwd)/live-site  (deploy with ./deploy.sh; dragging the folder works for public pages only)"
