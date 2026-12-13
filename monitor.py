"""Claude usage monitor: serves a dashboard (PC + Android on same Wi-Fi) that refreshes every 60s.

Data sources (also uploaded each minute to a secret gist for the GitHub Pages site; PUBLISH=0 disables):
  1. Claude subscription limits (5-hour + weekly) via the OAuth token Claude Code stores in
     ~/.claude/.credentials.json  (same endpoint Claude Code's /usage uses; undocumented, may change).
  2. Anthropic API spend this month (optional) via an Admin API key in env ANTHROPIC_ADMIN_KEY.
  3. Claude / Anthropic service status from status.claude.com.

Only usage numbers are served; tokens never leave this process.
"""
import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = int(os.environ.get("PORT", "8765"))
INTERVAL = 60
CREDS = Path(os.environ.get("CLAUDE_CREDENTIALS", Path.home() / ".claude" / ".credentials.json"))
HERE = Path(__file__).parent
GIST_FILE = HERE / "gist.txt"  # "<user>/<gist id>" of the secret gist we publish to (gitignored)
# The hosted dashboard reads any user's gist, so forks don't need their own Pages site.
PAGES = os.environ.get("PAGES_URL", "https://prateeekphukar.github.io/claude-usage-monitor/")
HISTORY_FILE = HERE / "history.json"  # [[unix minute, 5-hour %, weekly %], ...] (gitignored)
HISTORY_STEP_MIN, HISTORY_DAYS = 5, 7

state = {"updated": None}
try:
    state["history"] = json.loads(HISTORY_FILE.read_text())
except (OSError, ValueError):
    state["history"] = []


def get_json(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "claude-usage-monitor", **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


def fetch_subscription():
    if CREDS.exists():
        raw = CREDS.read_text()
    elif sys.platform == "darwin":  # macOS: Claude Code keeps its login in the Keychain
        raw = subprocess.run(["security", "find-generic-password", "-s", "Claude Code-credentials", "-w"],
                             capture_output=True, text=True, check=True).stdout
    else:
        raise FileNotFoundError(f"{CREDS} not found. Log in to Claude Code first (run: claude)")
    token = json.loads(raw)["claudeAiOauth"]["accessToken"]
    return get_json("https://api.anthropic.com/api/oauth/usage",
                    {"Authorization": f"Bearer {token}", "anthropic-beta": "oauth-2025-04-20"})


def fetch_api_cost():
    key = os.environ.get("ANTHROPIC_ADMIN_KEY")
    if not key:
        return None
    start = datetime.now(timezone.utc).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    data = get_json(
        "https://api.anthropic.com/v1/organizations/cost_report"
        f"?starting_at={start.strftime('%Y-%m-%dT%H:%M:%SZ')}&limit=31",
        {"x-api-key": key, "anthropic-version": "2023-06-01"})
    cents = sum(float(r["amount"]) for b in data.get("data", []) for r in b.get("results", []))
    return {"month_usd": round(cents / 100, 2), "since": start.isoformat()}


def fetch_status():
    s = get_json("https://status.claude.com/api/v2/summary.json")
    return {
        "overall": s["status"]["description"],
        "components": [{"name": c["name"], "status": c["status"]}
                       for c in s.get("components", []) if not c.get("group")],
        "incidents": [i["name"] for i in s.get("incidents", [])],
    }


_gh_token = None


def github(method, path, body=None):
    global _gh_token
    if not _gh_token:
        _gh_token = os.environ.get("GITHUB_TOKEN") or subprocess.run(
            ["gh", "auth", "token"], capture_output=True, text=True, check=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.strip()
    req = urllib.request.Request(
        "https://api.github.com" + path, method=method, data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {_gh_token}", "Accept": "application/vnd.github+json",
                 "User-Agent": "claude-usage-monitor"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


def publish():
    """Upload usage (numbers only, no tokens) to a secret gist that the GitHub Pages site reads."""
    files = {"usage.json": {"content": json.dumps({k: v for k, v in state.items() if k != "share_url"}, separators=(",", ":"))}}
    if GIST_FILE.exists():
        gist = GIST_FILE.read_text().strip()
        github("PATCH", "/gists/" + gist.split("/")[1], {"files": files})
    else:
        g = github("POST", "/gists", {"public": False, "description": "Claude usage monitor data", "files": files})
        gist = f"{g['owner']['login']}/{g['id']}"
        GIST_FILE.write_text(gist)
    state["share_url"] = PAGES + "?gist=" + gist


def record_history():
    """Keep one sample every 5 minutes for 7 days (about 2,000 points)."""
    sub = state.get("subscription") or {}
    pct = lambda k: (sub.get(k) or {}).get("utilization")
    now = int(time.time() // 60)
    h = state["history"]
    if "subscription_error" in state or (h and now - h[-1][0] < HISTORY_STEP_MIN):
        return
    h.append([now, pct("five_hour"), pct("seven_day")])
    state["history"] = [x for x in h if x[0] > now - HISTORY_DAYS * 1440]
    HISTORY_FILE.write_text(json.dumps(state["history"], separators=(",", ":")))


def refresh():
    for name, fn in (("subscription", fetch_subscription), ("api", fetch_api_cost), ("status", fetch_status)):
        try:
            state[name] = fn()
            state.pop(name + "_error", None)
        except Exception as e:  # keep last good value, show the error
            state[name + "_error"] = f"{type(e).__name__}: {e}"
    state["updated"] = datetime.now(timezone.utc).isoformat()
    record_history()
    if os.environ.get("PUBLISH", "1") != "0":
        try:
            publish()
            state.pop("publish_error", None)
        except Exception as e:
            state["publish_error"] = f"{type(e).__name__}: {e}"


def loop():
    while True:
        refresh()
        time.sleep(INTERVAL)


STATIC = {"/": "index.html", "/index.html": "index.html", "/manifest.json": "manifest.json", "/sw.js": "sw.js",
          **{f"/icons/{p.name}": f"icons/{p.name}" for p in (HERE / "icons").glob("*.png")}}
TYPES = {".html": "text/html; charset=utf-8", ".json": "application/manifest+json",
         ".js": "text/javascript", ".png": "image/png"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/usage"):
            body, ctype = json.dumps(state).encode(), "application/json"
        elif (name := STATIC.get(self.path.split("?")[0])):
            body, ctype = (HERE / name).read_bytes(), TYPES[Path(name).suffix]
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


if __name__ == "__main__":
    threading.Thread(target=loop, daemon=True).start()
    print(f"PC:      http://localhost:{PORT}")
    print(f"Android: http://{lan_ip()}:{PORT}  (same Wi-Fi)")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
