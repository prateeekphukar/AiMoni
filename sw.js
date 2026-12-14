// Offline support: keep the app shell cached. Usage data is never cached here;
// the page keeps the last numbers itself and shows them when offline.
const CACHE = "claude-usage-v20";
const SHELL = ["./", "index.html", "manifest.json", "icons/favicon.png", "icons/icon-192.png",
  "icons/icon-512.png", "icons/icon-maskable-512.png", "icons/apple-touch-icon.png"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// Network first so updates show up straight away; fall back to the cache when offline.
self.addEventListener("fetch", e => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin || url.pathname.includes("/api/")) return;
  e.respondWith(fetch(e.request).then(r => {
    if (r.ok) { const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); }
    return r;
  }).catch(() => caches.match(e.request, { ignoreSearch: true })
    .then(r => r || caches.match("index.html"))));
});

// Alerts pushed by the server (supabase/functions/push) when a limit passes one of your levels.
self.addEventListener("push", e => {
  const m = e.data ? e.data.json() : {};
  e.waitUntil(self.registration.showNotification(m.title || "Usage Monitor",
    { body: m.body || "", tag: m.tag, icon: "icons/icon-192.png", badge: "icons/favicon.png", data: { url: m.url || "./" } }));
});
self.addEventListener("notificationclick", e => {
  e.notification.close();
  e.waitUntil(clients.matchAll({ type: "window", includeUncontrolled: true }).then(ws =>
    ws.length ? ws[0].focus() : clients.openWindow(e.notification.data?.url || "./")));
});
