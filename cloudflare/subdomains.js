// Cloudflare Worker for AiMoni's subdomains. The main site stays on GitHub Pages at aimoni.dpdns.org, which allows only one
// custom domain, so this Worker answers for the others:
//   app.aimoni.dpdns.org     redirects to the dashboard, aimoni.dpdns.org/app/ (sign-in and the installed app depend on that address)
//   blog.aimoni.dpdns.org    shows aimoni.dpdns.org/blog/   (the blog/ folder in this repo)
//   status.aimoni.dpdns.org  shows aimoni.dpdns.org/status/ (the status/ folder in this repo)
// Pages are fetched from the main site, so a change to blog/ or status/ goes live with the site; the Worker only needs
// redeploying when this file changes. Deployed as the Worker "aimoni-subdomains" with a custom domain for each name.
const SITE = "https://aimoni.dpdns.org";
const MIRROR = { "blog.aimoni.dpdns.org": "/blog", "status.aimoni.dpdns.org": "/status" };

export default {
  async fetch(request) {
    const url = new URL(request.url);

    if (url.hostname === "app.aimoni.dpdns.org") {
      return Response.redirect(`${SITE}/app${url.pathname}${url.search}`, 301);
    }

    const base = MIRROR[url.hostname];
    if (!base) return new Response("Not found", { status: 404 });
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("Method not allowed", { status: 405, headers: { Allow: "GET, HEAD" } });
    }

    const upstream = await fetch(`${SITE}${base}${url.pathname}${url.search}`, {
      method: request.method,
      headers: { Accept: request.headers.get("Accept") || "*/*" },
      redirect: "manual",
      cf: { cacheTtl: 300 },
    });

    const headers = new Headers(upstream.headers);
    // GitHub Pages redirects folders to their trailing-slash address (/blog/post -> /blog/post/): keep the visitor on the subdomain.
    const location = headers.get("Location");
    if (location) {
      const to = new URL(location, `${SITE}${base}/`);
      if (to.origin === SITE && (to.pathname === base || to.pathname.startsWith(base + "/"))) {
        headers.set("Location", `https://${url.hostname}${to.pathname.slice(base.length) || "/"}${to.search}`);
      }
    }
    headers.set("X-Content-Type-Options", "nosniff");
    headers.set("Referrer-Policy", "strict-origin-when-cross-origin");
    headers.set("X-Frame-Options", "DENY");
    headers.set("Strict-Transport-Security", "max-age=31536000");
    return new Response(upstream.body, { status: upstream.status, statusText: upstream.statusText, headers });
  },
};
