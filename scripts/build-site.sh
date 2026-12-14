#!/bin/sh
# Builds the public website into dist/ for Vercel and Cloudflare Pages: only the web app's own files,
# never the Android code, tests, Python monitor or anything else in the repo.
set -eu
cd "$(dirname "$0")/.."
rm -rf dist
mkdir -p dist
cp index.html confirmed.html privacy.html terms.html manifest.json sw.js dist/
cp -R icons dist/icons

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
