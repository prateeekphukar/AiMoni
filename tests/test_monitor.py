"""Tests for monitor.py. Run: python -m unittest discover tests  (standard library only, no network)."""
import io
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

os.environ["PORT"] = "8799"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import monitor  # noqa: E402

monitor.log.disabled = True   # keep test runs out of the real monitor.log


def in_hours(h):
    return (datetime.now(timezone.utc) + timedelta(hours=h)).isoformat()


class TempFiles(unittest.TestCase):
    """Points every file the monitor writes at a temporary folder."""

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        d = Path(self.dir.name)
        for name in ("HISTORY_FILE", "LAST_FILE", "ALERTS_FILE", "SESSION_FILE"):
            self.addCleanup(setattr, monitor, name, getattr(monitor, name))
            setattr(monitor, name, d / name.lower())
        self.addCleanup(self.dir.cleanup)


class Formatting(unittest.TestCase):
    def test_durations(self):
        self.assertEqual(monitor.fmt_dur(0), "0m")
        self.assertEqual(monitor.fmt_dur(45 * 60), "45m")
        self.assertEqual(monitor.fmt_dur(3 * 3600 + 5 * 60), "3h 5m")
        self.assertEqual(monitor.fmt_dur(2 * 86400 + 4 * 3600), "2d 4h")

    def test_labels(self):
        self.assertEqual(monitor.label("five_hour"), "5-hour session")
        self.assertEqual(monitor.label("seven_day_new_model"), "Weekly · new model")
        self.assertEqual(monitor.label("harbor_lantern"), "Other limit")


class Alerts(TempFiles):
    def setUp(self):
        super().setUp()
        self.shown = []
        self.addCleanup(setattr, monitor, "toast", monitor.toast)
        monitor.toast = lambda title, text: self.shown.append(title)

    def step(self, pct, reset):
        self.shown.clear()
        monitor.check_alerts({"five_hour": {"utilization": pct, "resets_at": reset}, "extra_usage": {"utilization": 99}})
        return list(self.shown)

    def test_thresholds_once_per_window_then_reset(self):
        r1, r2 = in_hours(3), in_hours(8)
        self.assertEqual(self.step(50, r1), [])
        self.assertEqual(self.step(82, r1), ["5-hour session usage at 82%"])
        self.assertEqual(self.step(88, r1), [])
        self.assertEqual(self.step(97, r1), ["5-hour session usage at 97%"])
        self.assertEqual(self.step(97, r1), [], "no repeat, also after a restart (state is on disk)")
        self.assertEqual(self.step(2, r2), ["5-hour session limit has reset"])

    def test_no_reset_alert_after_light_use(self):
        self.step(30, in_hours(1))
        self.assertEqual(self.step(1, in_hours(6)), [])

    def test_chosen_levels_and_quiet_hours(self):
        self.addCleanup(monitor.alert_prefs.update, dict(monitor.alert_prefs))
        monitor.alert_prefs.update(levels=(50,), quiet_start=None, quiet_end=None)
        r = in_hours(3)
        self.assertEqual(self.step(55, r), ["5-hour session usage at 55%"])
        self.assertEqual(self.step(90, r), [], "80 and 95 aren't chosen")
        h = monitor.datetime.now().hour   # quiet for the hour we're in: crossed silently, and not repeated afterwards
        monitor.alert_prefs.update(levels=(50, 95), quiet_start=h, quiet_end=(h + 1) % 24)
        self.assertEqual(self.step(96, r), [])
        monitor.alert_prefs.update(quiet_start=None, quiet_end=None)
        self.assertEqual(self.step(97, r), [])


class RateLimit(TempFiles):
    def test_backs_off_and_keeps_last_numbers(self):
        calls = []

        def limited():
            calls.append(1)
            raise urllib.error.HTTPError("u", 429, "Too Many Requests", {"Retry-After": "120"}, io.BytesIO())

        self.addCleanup(setattr, monitor, "fetch_subscription", monitor.fetch_subscription)
        monitor.state["subscription"] = {"five_hour": {"utilization": 40}}
        monitor._usage_next = 0
        monitor.fetch_subscription = limited
        monitor.refresh_usage()
        monitor.refresh_usage()   # within the back-off: must not ask again
        self.assertEqual(len(calls), 1)
        self.assertIn("Trying again", monitor.state["subscription_error"])
        self.assertEqual(monitor.state["subscription"]["five_hour"]["utilization"], 40)
        monitor._usage_next = 0

    def test_success_is_saved_for_restarts(self):
        self.addCleanup(setattr, monitor, "fetch_subscription", monitor.fetch_subscription)
        monitor._usage_next = 0
        monitor.fetch_subscription = lambda: {"five_hour": {"utilization": 12}}
        monitor.refresh_usage()
        saved = json.loads(monitor.LAST_FILE.read_text())
        self.assertEqual(saved["subscription"]["five_hour"]["utilization"], 12)


class Files(TempFiles):
    def test_session_file_is_private_and_written_whole(self):
        monitor.save_session({"access_token": "a", "refresh_token": "r", "expires_in": 3600,
                              "user": {"id": "u1", "email": "me@example.com"}})
        self.assertEqual(json.loads(monitor.SESSION_FILE.read_text())["email"], "me@example.com")
        self.assertFalse(monitor.SESSION_FILE.with_name(monitor.SESSION_FILE.name + ".tmp").exists())
        if os.name == "posix":
            self.assertEqual(monitor.SESSION_FILE.stat().st_mode & 0o777, 0o600)

    def test_failed_write_keeps_the_old_file(self):
        monitor.write_file(monitor.HISTORY_FILE, "[1]")
        self.addCleanup(setattr, monitor.os, "replace", monitor.os.replace)

        def crash(*_):
            raise OSError("power cut")
        monitor.os.replace = crash
        with self.assertRaises(OSError):
            monitor.write_file(monitor.HISTORY_FILE, "[2]")
        self.assertEqual(monitor.HISTORY_FILE.read_text(), "[1]")


class Errors(TempFiles):
    def fail_with(self, exc):
        def fetch():
            raise exc
        self.addCleanup(setattr, monitor, "fetch_subscription", monitor.fetch_subscription)
        monitor._usage_next = 0
        monitor.fetch_subscription = fetch
        monitor.refresh_usage()
        return monitor.state.pop("subscription_error")

    def test_expired_claude_login_is_explained(self):
        msg = self.fail_with(urllib.error.HTTPError("u", 401, "Unauthorized", {}, io.BytesIO()))
        self.assertIn("login has expired", msg)
        self.assertNotIn("HTTP", msg)

    def test_missing_login_is_shown_plainly(self):
        msg = self.fail_with(monitor.NotLoggedIn("Log in to Claude Code first (run: claude)"))
        self.assertEqual(msg, "Log in to Claude Code first (run: claude)")


class QuietHours(unittest.TestCase):
    def test_uses_the_saved_time_zone(self):
        """Also on Windows, where Python has no time zone data of its own."""
        for tz, hours in (("Asia/Tokyo", 9), ("Etc/GMT+12", -12), ("UTC", 0)):
            before, got, after = datetime.now(timezone.utc), monitor.local_hour(tz), datetime.now(timezone.utc)
            self.assertIn(got, {(t + timedelta(hours=hours)).hour for t in (before, after)}, tz)

    def test_falls_back_to_this_computer(self):
        self.assertEqual(monitor.local_hour(None), datetime.now().hour)
        self.assertEqual(monitor.local_hour("Not/AZone"), datetime.now().hour)


class Server(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = monitor.ThreadingHTTPServer(("127.0.0.1", 8799), monitor.Handler)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def request(self, path, host="localhost:8799", method="GET", body=None, origin=None):
        headers = {"Host": host}
        if origin:
            headers["Origin"] = origin
        req = urllib.request.Request("http://127.0.0.1:8799" + path, method=method, headers=headers,
                                     data=json.dumps(body).encode() if body is not None else None)
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status, dict(r.headers)
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers)

    def test_dashboard_and_api(self):
        for path in ("/", "/api/usage", "/manifest.json", "/sw.js"):
            status, headers = self.request(path)
            self.assertEqual(status, 200, path)
            self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(self.request("/monitor.py")[0], 404, "source files are not served")
        self.assertEqual(self.request("/supabase_session.json")[0], 404)

    def test_other_host_names_are_refused(self):
        self.assertEqual(self.request("/api/usage", host="evil.example:8799")[0], 403)

    def test_sign_in_only_from_own_dashboard(self):
        body = {"refresh_token": "x"}
        self.assertEqual(self.request("/api/session", method="POST", body=body)[0], 403, "no Origin")
        self.assertEqual(self.request("/api/session", method="POST", body=body, origin="https://evil.example")[0], 403)



class Sync(TempFiles):
    """The PC saves to the database every 5 minutes, and retries a failed save the next minute."""

    def setUp(self):
        super().setUp()
        self.calls, self.fail = [], False
        self.clock = 1_000_000.0
        self.patch("SESSION_FILE", Path(self.dir.name) / "session.json")
        monitor.SESSION_FILE.write_text("{}")
        self.patch("session", lambda: {"user_id": "u1", "email": "a@example.com", "access_token": "t"})
        self.patch("sb", self.fake_sb)
        self.patch("_last_sync", 0.0)
        real_time = monitor.time.time
        monitor.time.time = lambda: self.clock
        self.addCleanup(setattr, monitor.time, "time", real_time)
        monitor.state.update(updated="2026-12-14T12:00:00+00:00",
                             subscription={"five_hour": {"utilization": 40, "resets_at": "x"}})
        monitor.state.pop("subscription_error", None)

    def patch(self, name, value):
        self.addCleanup(setattr, monitor, name, getattr(monitor, name))
        setattr(monitor, name, value)

    def fake_sb(self, method, path, body=None, token=None, prefer=None):
        if self.fail:
            raise RuntimeError("network down")
        self.calls.append(path.split("?")[0])

    def run_minutes(self, n):
        for _ in range(n):
            try:
                monitor.sync()
            except RuntimeError:
                pass
            self.clock += 60

    def test_saves_latest_and_a_reading_every_5_minutes(self):
        self.run_minutes(11)   # minutes 0..10: saves at 0, 5 and 10
        self.assertEqual(self.calls.count("/rest/v1/usage_latest"), 3)
        self.assertEqual(self.calls.count("/rest/v1/usage_readings"), 3)

    def test_loop_saves_every_5_minutes_and_asks_anthropic_every_2(self):
        start, asked, saved = self.clock, [], []

        def fetch():
            asked.append((self.clock - start) / 60)
            return {"five_hour": {"utilization": 40, "resets_at": "x"}}
        self.patch("fetch_subscription", fetch)
        self.patch("_usage_next", 0.0)
        while self.clock <= start + 600:
            monitor.refresh_usage()
            before = len(self.calls)
            monitor.sync()
            if len(self.calls) > before:
                saved.append((self.clock - start) / 60)
            self.clock += monitor.INTERVAL
        self.assertEqual(asked, [0, 2, 4, 6, 8, 10])
        self.assertEqual(saved, [0, 5, 10])

    def test_failed_save_is_retried_next_minute(self):
        self.fail = True
        self.run_minutes(2)
        self.fail = False
        self.run_minutes(1)
        self.assertEqual(self.calls, ["/rest/v1/usage_latest", "/rest/v1/usage_readings",
                                      "/rest/v1/alert_settings", "/functions/v1/push"])   # then settings and phone alerts

    def test_rate_limited_save_waits_for_fresh_numbers(self):
        monitor.state["subscription_error"] = "rate-limited"
        self.run_minutes(2)    # latest row kept current, but no history row of old numbers
        self.assertEqual(self.calls, ["/rest/v1/usage_latest"] * 2)
        monitor.state.pop("subscription_error")
        self.run_minutes(1)    # fresh numbers: the history row is saved straight away
        self.assertEqual(self.calls.count("/rest/v1/usage_readings"), 1)



class ChatGPT(TempFiles):
    """ChatGPT's usage response (shape from OpenAI's Codex source) becomes the same limits as Claude's."""

    RAW = {"plan_type": "plus", "rate_limit": {
        "primary_window": {"used_percent": 42, "limit_window_seconds": 18000, "reset_after_seconds": 3600, "reset_at": 1765720800},
        "secondary_window": {"used_percent": 7, "limit_window_seconds": 604800, "reset_after_seconds": 86400, "reset_at": 1766000000}}}

    def test_windows_become_five_hour_and_weekly(self):
        o = monitor.parse_openai(self.RAW)
        self.assertEqual(o["plan"], "plus")
        self.assertEqual(o["limits"]["five_hour"]["utilization"], 42.0)
        self.assertEqual(o["limits"]["seven_day"]["utilization"], 7.0)
        self.assertEqual(o["limits"]["five_hour"]["resets_at"], "2025-12-14T14:00:00+00:00")

    def test_unknown_window_and_missing_parts(self):
        o = monitor.parse_openai({"rate_limit": {"primary_window": {"used_percent": 5, "limit_window_seconds": 3600, "reset_at": 0},
                                                 "secondary_window": None}})
        self.assertEqual(list(o["limits"]), ["window_60m"])
        self.assertEqual(monitor.parse_openai({})["limits"], {})

    def test_not_connected_without_codex_login(self):
        self.addCleanup(setattr, monitor, "CODEX_AUTH", monitor.CODEX_AUTH)
        monitor.CODEX_AUTH = Path(self.dir.name) / "missing.json"
        self.assertIsNone(monitor.fetch_openai())

    def test_chatgpt_alerts_are_kept_apart_from_claude(self):
        shown = []
        self.addCleanup(setattr, monitor, "toast", monitor.toast)
        monitor.toast = lambda title, text: shown.append(title)
        limit = {"five_hour": {"utilization": 85, "resets_at": in_hours(2)}}
        monitor.check_alerts(limit)
        monitor.check_alerts(limit, name="ChatGPT")
        self.assertEqual(shown, ["5-hour session usage at 85%", "ChatGPT 5-hour session usage at 85%"])


if __name__ == "__main__":
    unittest.main()
