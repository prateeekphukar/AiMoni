// Tests for the subdomain Worker (cloudflare/subdomains.js). Run: node tests/subdomains.test.mjs  (no network)
import assert from "node:assert/strict";
import worker from "../cloudflare/subdomains.js";

const asked = [];
globalThis.fetch = async (url, init) => {
  asked.push(url);
  if (url === "https://aimoni.dpdns.org/blog/why-i-built-aimoni") {
    return new Response(null, { status: 301, headers: { Location: "https://aimoni.dpdns.org/blog/why-i-built-aimoni/" } });
  }
  if (url.endsWith("/missing/")) return new Response("404 page", { status: 404, headers: { "Content-Type": "text/html" } });
  return new Response(`page ${url}`, { status: 200, headers: { "Content-Type": "text/html" } });
};
const get = (url, method = "GET") => worker.fetch(new Request(url, { method }));

let passed = 0;
async function test(name, fn) { await fn(); passed++; console.log("ok  ", name); }

await test("app redirects to the dashboard, keeping the path and query", async () => {
  let r = await get("https://app.aimoni.dpdns.org/");
  assert.equal(r.status, 301);
  assert.equal(r.headers.get("Location"), "https://aimoni.dpdns.org/app/");
  r = await get("https://app.aimoni.dpdns.org/privacy.html?x=1");
  assert.equal(r.headers.get("Location"), "https://aimoni.dpdns.org/app/privacy.html?x=1");
});

await test("blog and status show the site's folders", async () => {
  let r = await get("https://blog.aimoni.dpdns.org/");
  assert.equal(await r.text(), "page https://aimoni.dpdns.org/blog/");
  assert.equal(r.headers.get("X-Frame-Options"), "DENY");
  r = await get("https://status.aimoni.dpdns.org/");
  assert.equal(await r.text(), "page https://aimoni.dpdns.org/status/");
});

await test("a folder redirect stays on the subdomain", async () => {
  const r = await get("https://blog.aimoni.dpdns.org/why-i-built-aimoni");
  assert.equal(r.status, 301);
  assert.equal(r.headers.get("Location"), "https://blog.aimoni.dpdns.org/why-i-built-aimoni/");
});

await test("missing pages stay 404", async () => {
  assert.equal((await get("https://blog.aimoni.dpdns.org/missing/")).status, 404);
});

await test("other hosts and methods are refused without asking the site", async () => {
  const before = asked.length;
  assert.equal((await get("https://evil.example/")).status, 404);
  assert.equal((await get("https://blog.aimoni.dpdns.org/", "POST")).status, 405);
  assert.equal(asked.length, before);
});

console.log(`${passed} of 5 passed`);
