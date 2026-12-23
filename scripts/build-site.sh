#!/bin/sh
# Builds the public website into dist/ for Vercel and Cloudflare Pages: only the web app's own files,
# never the Android code, tests, Python monitor or anything else in the repo.
set -eu
cd "$(dirname "$0")/.."
rm -rf dist
mkdir -p dist/app
# The home address is the landing page; the dashboard lives in app/. The policy and confirmation pages are in both:
# app/ for the dashboard's own links, the top level for addresses already given out (store listings, emails).
cp download.html dist/index.html
cp download.html confirmed.html privacy.html terms.html contact.html help.html press.html site.js 404.html robots.txt sitemap.xml dist/
cp -R icons dist/icons
# Served at blog.aimoni.dpdns.org and status.aimoni.dpdns.org by the Cloudflare Worker in cloudflare/subdomains.js.
cp -R blog status .well-known dist/
mkdir -p dist/docs && cp docs/screens.png docs/social-preview.png dist/docs/
cp index.html confirmed.html privacy.html terms.html contact.html manifest.json sw.js dist/app/
cp -R icons dist/app/icons

# Mark the page as a hosted website, so it never acts as the PC monitor's dashboard (see "const local" in index.html).
sed -i.bak 's|<meta charset="utf-8">|<meta charset="utf-8">\n<meta name="hosted" content="1">|' dist/app/index.html && rm dist/app/index.html.bak
grep -q 'name="hosted"' dist/app/index.html

# Cloudflare Pages reads response headers from this file (Vercel uses vercel.json instead).
cat > dist/_headers <<'HEADERS'
/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: DENY
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Strict-Transport-Security: max-age=31536000
/app/sw.js
  Cache-Control: no-cache
/app/manifest.json
  Cache-Control: no-cache
HEADERS

echo "Built dist/:"
ls dist
