"""Usage monitor: serves a dashboard on this PC and saves your Claude and ChatGPT usage to Supabase every 5 minutes.

Run `python monitor.py login` once to sign in to Supabase; the phone apps then sign in with the same account.

Data sources:
  1. Claude subscription limits (5-hour + weekly) via the OAuth token Claude Code stores in
     ~/.claude/.credentials.json  (same endpoint Claude Code's /usage uses; undocumented, may change).
  2. ChatGPT plan limits (Codex 5-hour + weekly) via the ChatGPT login Codex CLI stores in
     ~/.codex/auth.json  (same endpoint Codex's /status uses; undocumented, may change). Optional.
  3. Anthropic API spend this month (optional) via an Admin API key in env ANTHROPIC_ADMIN_KEY.
  4. Claude / Anthropic service status from status.claude.com.

Only usage numbers are served or synced; your Claude and ChatGPT logins never leave this process.
"""
import json
import logging
import logging.handlers
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = int(os.environ.get("PORT", "8765"))
# Only this computer can open the dashboard. HOST=0.0.0.0 also lets phones on your Wi-Fi open it, without sign-in.
HOST = os.environ.get("HOST", "127.0.0.1")
INTERVAL = 60  # look for something to do this often (seconds), so saves land every 5 minutes
USAGE_EVERY = 120  # ask Anthropic for plan usage this often (seconds); its usage endpoint rate-limits frequent checks
CREDS = Path(os.environ.get("CLAUDE_CREDENTIALS", Path.home() / ".claude" / ".credentials.json"))
CODEX_AUTH = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "auth.json"
OPENAI_EVERY = 300  # ask ChatGPT for its limits this often (seconds)
HERE = Path(__file__).parent
# Supabase project the readings are stored in. The publishable key is safe to share: row-level
# security limits every account to its own rows.
SB_URL = os.environ.get("SUPABASE_URL", "https://txrfeuamdnpwnerwbvxk.supabase.co")
SB_KEY = os.environ.get("SUPABASE_KEY", "sb_publishable_bxI7pkqh6zHMkxrZWdBFhA_PLPYag7D")
SESSION_FILE = HERE / "supabase_session.json"  # your Supabase sign-in (gitignored)
SYNC_EVERY = 300  # save to the database this often (seconds): the latest numbers and one history row
PAGES = os.environ.get("PAGES_URL", "https://aimoni.dpdns.org/app/")
HISTORY_FILE = HERE / "history.json"  # [[unix minute, Claude 5-hour %, weekly %, ChatGPT 5-hour %, weekly %], ...] (gitignored)
HISTORY_STEP_MIN, HISTORY_DAYS = 5, 7
LAST_FILE = HERE / "last_usage.json"  # last good plan usage, shown straight away after a restart (gitignored)

# Runs hidden (pythonw), so problems go to a small log file next to this script.
log = logging.getLogger("monitor")
_log_file = logging.handlers.RotatingFileHandler(HERE / "monitor.log", maxBytes=256_000, backupCount=1, encoding="utf-8")
_log_file.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
log.addHandler(_log_file)
log.setLevel(logging.INFO)

state = {"updated": None}
try:
    state["history"] = json.loads(HISTORY_FILE.read_text())
except (OSError, ValueError):
    state["history"] = []
try:
    _last = json.loads(LAST_FILE.read_text())
    state["subscription"], state["subscription_at"] = _last["subscription"], _last["at"]
    if _last.get("openai"):
        state["openai"], state["openai_at"] = _last["openai"], _last["openai_at"]
except (OSError, ValueError, KeyError):
    pass
_usage_next = 0.0      # when to ask Anthropic for plan usage next (later when it says "too many requests")
_openai_next = 0.0     # when to ask ChatGPT for its limits next


def write_file(path, text, private=False):
    """Write a whole file atomically: a crash mid-write leaves the old file, never a broken one.
    private: readable by this user only (0600), for files that hold sign-in tokens."""
    tmp = path.with_name(path.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600 if private else 0o644)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    if private:
        os.chmod(tmp, 0o600)   # in case an old temp file was left with wider permissions
    for attempt in range(3):   # Windows refuses the swap while another program (an antivirus) has the file open
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if attempt == 2:
                raise
            time.sleep(0.2)


class NotLoggedIn(Exception):
    """Claude Code isn't logged in on this computer. The message is shown as it is."""


def get_json(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "claude-usage-monitor", **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


def fetch_subscription():
    if CREDS.exists():
        raw = CREDS.read_text()
    elif sys.platform == "darwin":  # macOS: Claude Code keeps its login in the Keychain
        try:
            raw = subprocess.run(["security", "find-generic-password", "-s", "Claude Code-credentials", "-w"],
                                 capture_output=True, text=True, check=True).stdout
        except subprocess.CalledProcessError:   # exit status 44: no such Keychain item
            raise NotLoggedIn("Claude Code's login isn't in the Keychain. Log in to Claude Code first (run: claude)") from None
    else:
        raise NotLoggedIn(f"{CREDS} not found. Log in to Claude Code first (run: claude)")
    token = json.loads(raw)["claudeAiOauth"]["accessToken"]
    return get_json("https://api.anthropic.com/api/oauth/usage",
                    {"Authorization": f"Bearer {token}", "anthropic-beta": "oauth-2025-04-20"})


def fetch_openai():
    """ChatGPT plan limits, read with the ChatGPT login Codex CLI saves on this PC.
    Returns None when Codex isn't installed or is logged in with an API key (which has no plan limits)."""
    if not CODEX_AUTH.exists():
        return None
    tokens = json.loads(CODEX_AUTH.read_text()).get("tokens") or {}
    if not tokens.get("access_token"):
        return None
    headers = {"Authorization": f"Bearer {tokens['access_token']}", "Accept": "application/json"}
    if tokens.get("account_id"):
        headers["chatgpt-account-id"] = tokens["account_id"]
    return parse_openai(get_json("https://chatgpt.com/backend-api/wham/usage", headers))


def parse_openai(raw):
    """Turn ChatGPT's usage response into the same shape as Claude's: {key: {utilization, resets_at}}."""
    limits = {}
    windows = raw.get("rate_limit") or {}
    for w in (windows.get("primary_window"), windows.get("secondary_window")):
        if not w or w.get("used_percent") is None:
            continue
        secs = int(w.get("limit_window_seconds") or 0)
        key = ("five_hour" if abs(secs - 5 * 3600) <= 600 else
               "seven_day" if abs(secs - 7 * 86400) <= 3600 else f"window_{secs // 60}m")
        reset = w.get("reset_at")
        limits[key] = {"utilization": float(w["used_percent"]), "window_minutes": secs // 60,
                       "resets_at": datetime.fromtimestamp(reset, timezone.utc).isoformat() if reset else None}
    return {"plan": raw.get("plan_type"), "limits": limits}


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


def sb(method, path, body=None, token=None, prefer=None):
    """Call the Supabase REST or auth API."""
    headers = {"apikey": SB_KEY, "Content-Type": "application/json", "User-Agent": "claude-usage-monitor"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if prefer:
        headers["Prefer"] = prefer
    req = urllib.request.Request(SB_URL + path, method=method, headers=headers,
                                 data=None if body is None else json.dumps(body).encode())
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = r.read().decode()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Supabase {e.code}: {e.read().decode(errors='replace')[:300]}") from None


def save_session(s):
    user = s["user"]
    write_file(SESSION_FILE, json.dumps({
        "access_token": s["access_token"], "refresh_token": s["refresh_token"],
        "expires_at": s.get("expires_at") or time.time() + s["expires_in"],
        "user_id": user["id"], "email": user.get("email") or user.get("user_metadata", {}).get("user_name") or user["id"]}),
        private=True)


def session():
    """The saved Supabase session, refreshed when it is about to expire."""
    s = json.loads(SESSION_FILE.read_text())
    if s["expires_at"] - time.time() < 120:
        try:
            save_session(sb("POST", "/auth/v1/token?grant_type=refresh_token", {"refresh_token": s["refresh_token"]}))
        except RuntimeError as e:
            raise RuntimeError(f"Signed out of Supabase ({e}). Run: python monitor.py login") from None
        s = json.loads(SESSION_FILE.read_text())
    return s


_last_sync = 0.0  # when the last save to the database succeeded


def sync():
    """Every 5 minutes, save the latest snapshot and one history row to Supabase. A failed save, or one without fresh
    numbers (for example while Anthropic is rate-limiting), is retried at the next check."""
    global _last_sync
    if not SESSION_FILE.exists():
        raise RuntimeError("Not signed in to Supabase. Run: python monitor.py login")
    if time.time() - _last_sync < SYNC_EVERY:
        return
    s = session()
    snapshot = {k: state[k] for k in ("updated", "subscription", "subscription_at", "api", "status",
                                      "subscription_error", "api_error", "openai", "openai_at", "openai_error")
                if k in state}
    snapshot["pc"] = socket.gethostname()   # so phones can say which computer saved the numbers
    sb("POST", "/rest/v1/usage_latest?on_conflict=user_id",
       {"user_id": s["user_id"], "updated_at": state["updated"], "data": snapshot},
       s["access_token"], "resolution=merge-duplicates,return=minimal")
    sub = state.get("subscription")
    if sub and "subscription_error" not in state:
        pct = lambda k: (sub.get(k) or {}).get("utilization")
        reset = lambda k: (sub.get(k) or {}).get("resets_at")
        row = {"user_id": s["user_id"], "subscription": sub,
               "five_hour": pct("five_hour"), "five_hour_resets_at": reset("five_hour"),
               "seven_day": pct("seven_day"), "seven_day_resets_at": reset("seven_day"),
               "seven_day_opus": pct("seven_day_opus"), "seven_day_sonnet": pct("seven_day_sonnet"),
               "openai_five_hour": openai_pct("five_hour"), "openai_seven_day": openai_pct("seven_day")}
        sb("POST", "/rest/v1/usage_readings", row, s["access_token"], "return=minimal")
        _last_sync = time.time()   # only a fresh history row counts as this 5 minutes' save
        after_save(s["access_token"])
    state["sync"] = s["email"]


def after_save(token):
    """Load the person's alert settings, and let the push function alert their phones. Neither may stop syncing."""
    try:
        rows = sb("GET", "/rest/v1/alert_settings?select=levels,quiet_start,quiet_end,tz", None, token)
        if rows:
            alert_prefs.update(rows[0], levels=tuple(sorted(rows[0]["levels"])) or THRESHOLDS)
    except Exception as e:
        log.warning("couldn't read alert settings: %s", e)
    try:
        sb("POST", "/functions/v1/push", {}, token)
    except Exception as e:
        log.warning("push alerts: %s", e)


def icu_hour(tz, icu):
    """The hour now in a time zone, from the ICU library, or None if ICU doesn't know the zone."""
    import ctypes as c
    icu.ucal_open.restype = c.c_void_p
    icu.ucal_open.argtypes = [c.c_void_p, c.c_int32, c.c_char_p, c.c_int, c.POINTER(c.c_int)]
    icu.ucal_getTimeZoneID.argtypes = [c.c_void_p, c.c_void_p, c.c_int32, c.POINTER(c.c_int)]
    icu.ucal_get.argtypes = [c.c_void_p, c.c_int, c.POINTER(c.c_int)]
    icu.ucal_close.argtypes = [c.c_void_p]
    err = c.c_int(0)   # above 0 means a call failed
    cal = icu.ucal_open(c.create_string_buffer(tz.encode("utf-16-le") + b"\0\0"), -1, b"en", 0, c.byref(err))
    if not cal:
        return None
    try:
        name = c.create_string_buffer(256)
        n = icu.ucal_getTimeZoneID(cal, name, 128, c.byref(err))
        hour = icu.ucal_get(cal, 11, c.byref(err))   # 11: UCAL_HOUR_OF_DAY
        known = name.raw[:2 * n].decode("utf-16-le") != "Etc/Unknown"   # ICU uses GMT for zones it doesn't know
        return hour if err.value <= 0 and known else None
    finally:
        icu.ucal_close(cal)


def local_hour(tz):
    """The hour now in the time zone saved with the alert settings, so quiet hours match the phone's push alerts.
    Falls back to this computer's clock when there's no zone, or it isn't known."""
    if tz:
        try:
            from zoneinfo import ZoneInfo
            return datetime.now(ZoneInfo(tz)).hour
        except Exception:   # Python on Windows comes without time zone data, but Windows 10 and later have their own
            pass
        if sys.platform == "win32":
            try:
                import ctypes
                hour = icu_hour(tz, ctypes.CDLL("icu.dll"))
                if hour is not None:
                    return hour
            except Exception as e:
                log.warning("time zone %s: %s", tz, e)
    return datetime.now().hour


def quiet_now():
    a, b = alert_prefs["quiet_start"], alert_prefs["quiet_end"]
    if a is None or b is None:
        return False
    h = local_hour(alert_prefs.get("tz"))
    return a <= h < b if a <= b else h >= a or h < b


def login():
    """Sign in to (or create) the Supabase account the phone apps will use."""
    import getpass
    print(f"Sign in to the account you'll also use on your phone ({PAGES}).")
    email = input("Email: ").strip()
    password = getpass.getpass("Password: ")
    try:
        s = sb("POST", "/auth/v1/token?grant_type=password", {"email": email, "password": password})
    except RuntimeError as e:
        if "email_not_confirmed" in str(e) or "not confirmed" in str(e):
            sys.exit("Confirm your email first: click the link Supabase sent you, then run this again.")
        if input("No account with that email and password. Create one? [y/N] ").strip().lower() != "y":
            sys.exit(1)
        s = sb("POST", "/auth/v1/signup?redirect_to=" + urllib.parse.quote(PAGES + "confirmed.html", safe=""),
               {"email": email, "password": password})
        if not s.get("access_token"):
            sys.exit("Account created. Click the confirmation link in your email, then run this again.")
    save_session(s)
    print(f"Signed in as {email}. The running monitor starts syncing within a minute.")


def openai_pct(key):
    """A ChatGPT limit's %, or None when ChatGPT isn't connected or its last reading failed."""
    if "openai_error" in state:
        return None
    return ((state.get("openai") or {}).get("limits", {}).get(key) or {}).get("utilization")


def record_history():
    """Keep one sample every 5 minutes for 7 days (about 2,000 points)."""
    sub = {} if "subscription_error" in state else state.get("subscription") or {}
    pct = lambda k: (sub.get(k) or {}).get("utilization")
    now = int(time.time() // 60)
    h = state["history"]
    row = [now, pct("five_hour"), pct("seven_day"), openai_pct("five_hour"), openai_pct("seven_day")]
    if all(v is None for v in row[1:]) or (h and now - h[-1][0] < HISTORY_STEP_MIN):
        return
    h.append(row)
    state["history"] = [x for x in h if x[0] > now - HISTORY_DAYS * 1440]
    write_file(HISTORY_FILE, json.dumps(state["history"], separators=(",", ":")))


def refresh_usage():
    """Plan usage, keeping the last good numbers (also across restarts) and backing off when rate-limited."""
    global _usage_next
    if time.time() < _usage_next:
        return  # not due yet, or waiting out a rate limit; an error from the last try stays on show
    _usage_next = time.time() + USAGE_EVERY
    try:
        state["subscription"] = fetch_subscription()
        state["subscription_at"] = datetime.now(timezone.utc).isoformat()
        state.pop("subscription_error", None)
        save_last()
        if sys.platform == "win32":
            try:
                check_alerts(state["subscription"])
            except Exception as e:  # a notification problem must never stop the monitor
                state["alerts_error"] = f"{type(e).__name__}: {e}"
                log.warning("alerts: %s", state["alerts_error"])
    except urllib.error.HTTPError as e:
        if e.code == 429:
            wait = int(e.headers.get("Retry-After") or 0) or 300
            _usage_next = time.time() + max(wait, USAGE_EVERY)
            at = datetime.fromtimestamp(_usage_next).strftime("%H:%M")
            state["subscription_error"] = f"Anthropic is limiting how often usage can be checked. Trying again at {at}."
            log.warning("usage: rate-limited until %s", at)
        elif e.code == 401:
            state["subscription_error"] = "Your Claude Code login has expired. Run claude once on this PC to refresh it."
            log.warning("usage: %s", state["subscription_error"])
        else:
            state["subscription_error"] = f"HTTP {e.code}: {e.reason}"
            log.warning("usage: %s", state["subscription_error"])
    except NotLoggedIn as e:
        state["subscription_error"] = str(e)
        log.warning("usage: %s", e)
    except Exception as e:
        state["subscription_error"] = f"{type(e).__name__}: {e}"
        log.warning("usage: %s", state["subscription_error"])


def save_last():
    """Remember the last good numbers, so they show straight away after a restart."""
    write_file(LAST_FILE, json.dumps({"subscription": state.get("subscription"), "at": state.get("subscription_at"),
                                      "openai": state.get("openai"), "openai_at": state.get("openai_at")}))


def refresh_openai():
    """ChatGPT limits every 5 minutes, keeping the last good numbers and backing off when rate-limited."""
    global _openai_next
    if time.time() < _openai_next:
        return
    _openai_next = time.time() + OPENAI_EVERY
    try:
        o = fetch_openai()
        if o is None:  # not connected: nothing to show
            for k in ("openai", "openai_at", "openai_error"):
                state.pop(k, None)
            return
        state["openai"], state["openai_at"] = o, datetime.now(timezone.utc).isoformat()
        state.pop("openai_error", None)
        save_last()
        if sys.platform == "win32":
            try:
                check_alerts(o["limits"], name="ChatGPT")
            except Exception as e:
                log.warning("alerts: %s", e)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            _openai_next = time.time() + (int(e.headers.get("Retry-After") or 0) or 600)
            at = datetime.fromtimestamp(_openai_next).strftime("%H:%M")
            state["openai_error"] = f"ChatGPT is limiting how often usage can be checked. Trying again at {at}."
        elif e.code in (401, 403):
            state["openai_error"] = "The ChatGPT login has expired. Run any codex command on this PC to refresh it."
        else:
            state["openai_error"] = f"HTTP {e.code}: {e.reason}"
        log.warning("chatgpt: %s", state["openai_error"])
    except Exception as e:
        state["openai_error"] = f"{type(e).__name__}: {e}"
        log.warning("chatgpt: %s", state["openai_error"])


def refresh():
    refresh_usage()
    refresh_openai()
    for name, fn in (("api", fetch_api_cost), ("status", fetch_status)):
        try:
            state[name] = fn()
            state.pop(name + "_error", None)
        except Exception as e:  # keep last good value, show the error
            state[name + "_error"] = f"{type(e).__name__}: {e}"
    state["updated"] = datetime.now(timezone.utc).isoformat()
    record_history()
    try:
        sync()
        state.pop("sync_error", None)
    except Exception as e:
        state["sync_error"] = str(e)


_refresh_lock = threading.Lock()


# ---------- Windows notifications: once per window at 80% and 95%, and when a heavily used limit resets ----------
ALERTS_FILE = HERE / "alerts.json"  # {limit: {"reset": unix seconds, "level": 0/80/95}} (gitignored)
THRESHOLDS = (80, 95)   # default alert levels; the person can choose others on the dashboard (alert_settings)
alert_prefs = {"levels": THRESHOLDS, "quiet_start": None, "quiet_end": None, "tz": None}
LABELS = {"five_hour": "5-hour session", "seven_day": "Weekly · all models", "seven_day_opus": "Weekly · Opus",
          "seven_day_sonnet": "Weekly · Sonnet", "seven_day_oauth_apps": "Weekly · apps"}


def label(key):
    return LABELS.get(key) or ("Weekly · " + key[10:].replace("_", " ") if key.startswith("seven_day_") else "Other limit")


def fmt_dur(seconds):
    m = max(0, round(seconds / 60))
    h, d = m // 60, m // 1440
    return f"{d}d {h % 24}h" if d else f"{h}h {m % 60}m" if h else f"{m}m"


APP_ID = "prateeekphukar.UsageMonitor"   # set on the Start-menu shortcut by install-startup.ps1


def toast(title, text):
    """Show a Windows notification (no extra packages). Once install-startup.ps1 has registered the app, it shows as
    AiMoni with its icon; before that, Windows only lets it show as PowerShell."""
    programs = Path(os.environ.get("APPDATA", "")) / r"Microsoft\Windows\Start Menu\Programs"
    registered = any((programs / n).is_file() for n in ("AiMoni.lnk", "Usage Monitor.lnk"))  # the name before AiMoni
    app = APP_ID if registered else "{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\\WindowsPowerShell\\v1.0\\powershell.exe"
    ps = ("[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType=WindowsRuntime] > $null;"
          "$x = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent("
          "[Windows.UI.Notifications.ToastTemplateType]::ToastText02);"
          "$t = $x.GetElementsByTagName('text');"
          "$t.Item(0).AppendChild($x.CreateTextNode($env:TOAST_TITLE)) > $null;"
          "$t.Item(1).AppendChild($x.CreateTextNode($env:TOAST_TEXT)) > $null;"
          "[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($env:TOAST_APP)"
          ".Show([Windows.UI.Notifications.ToastNotification]::new($x))")
    subprocess.Popen(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                     env={**os.environ, "TOAST_TITLE": title, "TOAST_TEXT": text, "TOAST_APP": app},
                     creationflags=0x08000000)  # CREATE_NO_WINDOW: no console flash


def check_alerts(sub, name=""):
    """name: "" for Claude, "ChatGPT" for ChatGPT's limits (their alerts are named and remembered separately)."""
    try:
        seen = json.loads(ALERTS_FILE.read_text())
    except (OSError, ValueError):
        seen = {}
    levels = alert_prefs["levels"]
    for key, u in sub.items():
        if not isinstance(u, dict) or key == "extra_usage" or not u.get("resets_at") or u.get("utilization") is None:
            continue
        what = f"{name} {label(key)}" if name else label(key)
        store = f"{name.lower()}:{key}" if name else key
        reset = datetime.fromisoformat(u["resets_at"].replace("Z", "+00:00")).timestamp()  # "Z": Python < 3.11
        pct = u["utilization"]
        old = seen.get(store, {"reset": 0, "level": 0})
        level = old["level"]
        if not old["reset"] or reset - old["reset"] > 600:  # a new window has started
            if old["reset"] and level >= levels[0] and not quiet_now():
                toast(f"{what} limit has reset", f"Your full {label(key).lower()} allowance is back.")
            level = 0
            old["reset"] = reset
        crossed = max([t for t in levels if pct >= t], default=0)
        if crossed > level:
            at = datetime.fromtimestamp(reset).strftime("%a %H:%M")
            if not quiet_now():
                toast(f"{what} usage at {round(pct)}%", f"Resets in {fmt_dur(reset - time.time())}, at {at}")
            level = crossed
        seen[store] = {"reset": old["reset"], "level": level}
    write_file(ALERTS_FILE, json.dumps(seen))


def refresh_now():
    with _refresh_lock:
        refresh()


def loop():
    while True:
        try:
            refresh_now()
        except Exception:  # never let one bad refresh stop the updates
            log.exception("refresh failed")
        time.sleep(INTERVAL)


STATIC = {"/": "index.html", "/index.html": "index.html", "/manifest.json": "manifest.json", "/sw.js": "sw.js",
          **{f"/icons/{p.name}": f"icons/{p.name}" for p in (HERE / "icons").glob("*.png")}}
TYPES = {".html": "text/html; charset=utf-8", ".json": "application/manifest+json",
         ".js": "text/javascript", ".png": "image/png"}


class Handler(BaseHTTPRequestHandler):
    def allowed_host(self):
        """Refuse requests that name another host, so a website can't read this through DNS rebinding."""
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]").lower()
        return host in ("localhost", "127.0.0.1", "::1") or (HOST != "127.0.0.1" and host == lan_ip())

    def send_common_headers(self, ctype):
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")

    def do_GET(self):
        if not self.allowed_host():
            self.send_error(403)
            return
        if self.path.startswith("/api/usage"):
            body, ctype = json.dumps(state).encode(), "application/json"
        elif (name := STATIC.get(self.path.split("?")[0])):
            body, ctype = (HERE / name).read_bytes(), TYPES[Path(name).suffix]
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_common_headers(ctype)
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        """Sign the monitor in with a Google, Apple or GitHub sign-in finished on this computer's dashboard."""
        if self.path != "/api/session":
            self.send_error(404)
            return
        # Only the dashboard open on this computer may do this: not other devices, and not other websites.
        own = (f"http://localhost:{PORT}", f"http://127.0.0.1:{PORT}")
        if (self.client_address[0] not in ("127.0.0.1", "::1") or self.headers.get("Origin") not in own
                or not self.allowed_host()):
            self.send_error(403)
            return
        try:
            token = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))["refresh_token"]
            save_session(sb("POST", "/auth/v1/token?grant_type=refresh_token", {"refresh_token": token}))
            threading.Thread(target=refresh_now, daemon=True).start()   # start syncing straight away
            status, body = 200, json.dumps({"email": json.loads(SESSION_FILE.read_text())["email"]})
        except Exception as e:
            status, body = 400, str(e)
            log.warning("sign-in from dashboard failed: %s", e)
        self.send_response(status)
        self.send_common_headers("application/json" if status == 200 else "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())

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


def running():
    try:
        with socket.create_connection(("127.0.0.1", PORT), timeout=1):
            return True
    except OSError:
        return False


def open_app():
    """The Start-menu shortcut: start the monitor if it isn't running, then open the dashboard in its own window."""
    if not running():
        pythonw = Path(sys.executable).with_name("pythonw.exe")
        subprocess.Popen([str(pythonw if pythonw.exists() else sys.executable), str(Path(__file__).resolve())],
                         cwd=HERE, creationflags=0x00000008 | 0x08000000)  # detached, no console
        for _ in range(40):
            if running():
                break
            time.sleep(0.25)
    url = f"http://localhost:{PORT}/"
    for exe in (Path(os.environ.get(v, "")) / p for v in ("ProgramFiles(x86)", "ProgramFiles", "LocalAppData")
                for p in (r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe")):
        if exe.is_file():  # an app window: no tabs or address bar
            subprocess.Popen([str(exe), f"--app={url}", "--window-size=500,960"])
            return
    import webbrowser
    webbrowser.open(url)


if __name__ == "__main__":
    if sys.argv[1:] == ["login"]:
        login()
        sys.exit()
    if sys.argv[1:] == ["open"]:
        open_app()
        sys.exit()
    try:
        server = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError as e:  # usually: the monitor is already running
        log.error("can't listen on port %s: %s", PORT, e)
        sys.exit(f"Port {PORT} is in use. Is the monitor already running? Open http://localhost:{PORT}")
    log.info("started on %s:%s", HOST, PORT)
    threading.Thread(target=loop, daemon=True).start()
    print(f"Dashboard: http://localhost:{PORT}")
    if HOST != "127.0.0.1":
        print(f"Same Wi-Fi: http://{lan_ip()}:{PORT}")
    server.serve_forever()
