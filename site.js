// Shared by AiMoni's public pages (the home page, blog, status, contact and policies). Two things:
// 1. Microsoft Clarity (heatmaps and session recordings). It loads only after the visitor taps Allow, and never on the
// dashboard (/app/, app.aimoni.dpdns.org), which shows people's email and usage and runs inside the Android app. Self-hosted copies and local testing never load it.
// The choice is kept for 180 days in the aimoni_analytics cookie, shared by aimoni.dpdns.org and its subdomains.
// 2. After 40 seconds on the site, a small card inviting a message through the contact form. It waits until the analytics
// question is answered, never shows on the contact page, and shows at most once in 30 days (the aimoni_prompt cookie).
(function () {
  var PROJECT = "zximrcsl8a", COOKIE = "aimoni_analytics", DOMAIN = "aimoni.dpdns.org";
  var host = location.hostname;
  if (host !== DOMAIN && host.slice(-DOMAIN.length - 1) !== "." + DOMAIN) return;
  if (host === "app." + DOMAIN || location.pathname.indexOf("/app/") === 0) return;

  function choice() { var m = document.cookie.match(/(?:^|; )aimoni_analytics=(yes|no)/); return m && m[1]; }
  function remember(value, maxAge) {
    document.cookie = COOKIE + "=" + value + "; domain=" + DOMAIN + "; path=/; max-age=" + maxAge + "; SameSite=Lax; Secure";
  }

  function load() {
    (function (c, l, a, r, i, t, y) {
      c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments); };
      t = l.createElement(r); t.async = 1; t.src = "https://www.clarity.ms/tag/" + i;
      y = l.getElementsByTagName(r)[0]; y.parentNode.insertBefore(t, y);
    })(window, document, "clarity", "script", PROJECT);
    window.clarity("consentv2", { ad_Storage: "denied", analytics_Storage: "granted" });
  }

  function banner() {
    var box = document.createElement("div");
    box.setAttribute("role", "region");
    box.setAttribute("aria-label", "Analytics choice");
    box.style.cssText = "position:fixed;left:12px;right:12px;bottom:12px;z-index:1000;max-width:560px;margin:0 auto;" +
      "background:var(--surface,#fff);color:var(--ink,#191919);border-radius:14px;padding:14px 16px;" +
      "box-shadow:0 0 0 1px var(--hair,#e7e7e7),0 8px 28px rgba(0,0,0,.18);font:14px/1.5 system-ui,-apple-system,'Segoe UI',Roboto,sans-serif";
    box.innerHTML =
      '<p style="margin:0 0 10px">Can we measure how this site is used? With your OK, Microsoft Clarity records clicks, scrolling and page visits ' +
      'so we can see what helps. What you type in forms is hidden. The dashboard is never recorded. ' +
      '<a href="https://' + DOMAIN + '/privacy.html#analytics" style="color:var(--accent,#257de0)">Privacy policy</a></p>' +
      '<div style="display:flex;gap:8px;flex-wrap:wrap">' +
      '<button type="button" data-v="yes" style="font:inherit;font-weight:600;border:0;border-radius:10px;padding:8px 16px;cursor:pointer;' +
      'background:var(--accent,#257de0);color:#fff">Allow</button>' +
      '<button type="button" data-v="no" style="font:inherit;font-weight:600;border:1px solid var(--hair,#e7e7e7);border-radius:10px;' +
      'padding:8px 16px;cursor:pointer;background:transparent;color:inherit">No thanks</button></div>';
    box.addEventListener("click", function (e) {
      var v = e.target.getAttribute && e.target.getAttribute("data-v");
      if (!v) return;
      remember(v, 60 * 60 * 24 * 180);
      box.remove();
      if (v === "yes") load();
      contactPrompt();
    });
    document.body.appendChild(box);
  }

  // The privacy policy's "Change your choice" button calls this.
  window.aimoniAnalytics = {
    choice: choice,
    reset: function () {
      remember("", 0);
      ["_clck", "_clsk"].forEach(function (name) {   // Clarity's own cookies
        document.cookie = name + "=; domain=." + DOMAIN + "; path=/; max-age=0";
        document.cookie = name + "=; path=/; max-age=0";
      });
      location.reload();
    },
  };

  // An invitation to get in touch, once someone has spent a while on the site. Time counts only while the page is
  // visible, and adds up across pages of the same address (aimoni.dpdns.org, blog., status.) in this tab.
  var promptStarted = false;
  function contactPrompt() {
    if (promptStarted || !choice() || /(^|; )aimoni_prompt=/.test(document.cookie)) return;
    if (/\/contact(\.html)?$/.test(location.pathname)) return;
    promptStarted = true;
    var KEY = "aimoni_seconds", WAIT = 40, seen = +sessionStorage.getItem(KEY) || 0;
    var timer = setInterval(function () {
      if (document.visibilityState !== "visible") return;
      seen += 1;
      sessionStorage.setItem(KEY, seen);
      if (seen >= WAIT) { clearInterval(timer); showPrompt(); }
    }, 1000);
  }

  function showPrompt() {
    document.cookie = "aimoni_prompt=seen; domain=" + DOMAIN + "; path=/; max-age=" + 60 * 60 * 24 * 30 + "; SameSite=Lax; Secure";
    var box = document.createElement("div");
    box.setAttribute("role", "region");
    box.setAttribute("aria-label", "Contact");
    box.style.cssText = "position:fixed;right:16px;bottom:16px;z-index:1000;width:min(340px,calc(100vw - 32px));" +
      "background:var(--surface,#fff);color:var(--ink,#191919);border-radius:14px;padding:16px 18px;" +
      "box-shadow:0 0 0 1px var(--hair,#e7e7e7),0 8px 28px rgba(0,0,0,.18);font:14px/1.5 system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;" +
      "opacity:0;transform:translateY(8px);transition:opacity .25s,transform .25s";
    box.innerHTML =
      '<button type="button" data-a="close" aria-label="Close" style="position:absolute;top:6px;right:8px;border:0;background:none;' +
      'color:var(--ink-2,#666);font-size:20px;line-height:1;cursor:pointer;padding:4px">×</button>' +
      '<p style="margin:0 0 4px;font-weight:600;font-size:15px">Questions or ideas?</p>' +
      '<p style="margin:0 0 12px;color:var(--ink-2,#666)">I\'m Pratik, and I build AiMoni on my own. I read every message, and reply by email.</p>' +
      '<div style="display:flex;gap:8px;flex-wrap:wrap">' +
      '<a data-a="go" href="https://' + DOMAIN + '/contact.html" style="font-weight:600;border-radius:10px;padding:8px 16px;' +
      'background:var(--accent,#257de0);color:#fff;text-decoration:none">Send a message</a>' +
      '<button type="button" data-a="close" style="font:inherit;font-weight:600;border:1px solid var(--hair,#e7e7e7);border-radius:10px;' +
      'padding:8px 16px;cursor:pointer;background:transparent;color:inherit">Not now</button></div>';
    function close() { box.remove(); document.removeEventListener("keydown", onKey); }
    function onKey(e) { if (e.key === "Escape") close(); }
    box.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("[data-a]");
      if (a && a.getAttribute("data-a") === "close") close();
    });
    document.addEventListener("keydown", onKey);
    document.body.appendChild(box);
    requestAnimationFrame(function () { box.style.opacity = "1"; box.style.transform = "none"; });
  }

  var c = choice();
  if (c === "yes") load();
  if (c) contactPrompt();
  else {
    if (document.body) banner();
    else document.addEventListener("DOMContentLoaded", banner);
  }
})();
