# Claude Usage Monitor

A small dashboard that shows your Claude usage and refreshes every minute, on your PC and on your Android phone.

- **Plan limits:** the 5-hour session and weekly limits (plus the Opus/Sonnet weekly limits and extra usage, if your plan has them), with countdowns to each reset
- **API spend:** your Anthropic API cost this month (optional, needs an Admin API key)
- **Service status:** Claude and Anthropic service status and any open incidents from status.claude.com

Needs only Python 3, with no packages to install.

## Run

```
python monitor.py
```

- PC: open http://localhost:8765
- Android: open the `http://<PC-IP>:8765` address it prints, with the phone on the same Wi‑Fi. In Chrome, use ⋮ → **Add to Home screen** to get an app icon.
  If Windows Firewall asks, allow Python on **private** networks.

To start it automatically at every login, with no window:

```
powershell -ExecutionPolicy Bypass -File install-startup.ps1
```

To remove that, delete "Claude Usage Monitor" from `shell:startup`.

## Optional: API spend

Create an Admin API key in the Claude Console (Settings → Admin keys). Then set it in your environment:

```
setx ANTHROPIC_ADMIN_KEY sk-ant-admin...
```

## Notes

- Plan usage is read with the login that Claude Code saves in `~/.claude/.credentials.json`, so you must have logged in to Claude Code. The endpoint it calls is the one Claude Code's `/usage` uses. Anthropic doesn't document it, so it may change. If you see a 401 error, run any `claude` command to refresh the login.
- The server only ever returns usage numbers, never your token. Anyone on your Wi‑Fi can open the page, though.
