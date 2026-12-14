#!/bin/sh
# Builds the public website into dist/ for Vercel and Cloudflare Pages: only the web app's own files,
# never the Android code, tests, Python monitor or anything else in the repo.
set -eu
cd "$(dirname "$0")/.."
rm -rf dist
mkdir -p dist
cp index.html confirmed.html download.html privacy.html terms.html manifest.json sw.js dist/
cp -R icons dist/icons
mkdir -p dist/docs && cp docs/screens.png dist/docs/

# Mark the page as a hosted website, so it never acts as the PC monitor's dashboard (see "const local" in index.html).
sed -i.bak 's|<meta charset="utf-8">|<meta charset="utf-8">\n<meta name="hosted" content="1">|' dist/index.html && rm dist/index.html.bak
grep -q 'name="hosted"' dist/index.html

# Cloudflare Pages reads response headers from this file (Vercel uses vercel.json instead).
cat > dist/_headers <<'HEADERS'
/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: DENY
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Strict-Transport-Security: max-age=31536000
/sw.js
  Cache-Control: no-cache
/manifest.json
  Cache-Control: no-cache
HEADERS

echo "Built dist/:"
ls dist
