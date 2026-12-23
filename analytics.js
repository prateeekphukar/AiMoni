// Microsoft Clarity (heatmaps and session recordings) on AiMoni's public pages: the home page, blog, status, contact and
// policies. It loads only after the visitor taps Allow, and never on the dashboard (/app/, app.aimoni.dpdns.org), which
// shows people's email and usage and runs inside the Android app. Self-hosted copies and local testing never load it.
// The choice is kept for 180 days in the aimoni_analytics cookie, shared by aimoni.dpdns.org and its subdomains.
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

  var c = choice();
  if (c === "yes") load();
  else if (!c) {
    if (document.body) banner();
    else document.addEventListener("DOMContentLoaded", banner);
  }
})();
