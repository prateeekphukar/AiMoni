# Claude Usage Monitor

A small dashboard that shows your Claude usage and refreshes every minute, on your PC and on your Android phone.

**Live site:** https://prateeekphukar.github.io/claude-usage-monitor/ (shows your numbers once it is linked to the monitor on your PC; see below)

- **Pace:** a marker on each bar shows how much of the time window has passed, and it warns you if you'll hit the limit before it resets
- **Plan limits:** the 5-hour session and weekly limits (plus the Opus/Sonnet weekly limits and extra usage, if your plan has them), with countdowns to each reset
- **API spend:** your Anthropic API cost this month (optional, needs an Admin API key)
- **Service status:** Claude and Anthropic service status and any open incidents from status.claude.com

Needs only Python 3, with no packages to install.

## Run

```
python monitor.py
```

- PC: open http://localhost:8765
- Android, from anywhere: copy the link under **Open on your phone** on the PC dashboard and open it in Chrome, then use ⋮ → **Add to Home screen**.
- Android, on the same Wi‑Fi only: open the `http://<PC-IP>:8765` address it prints. If Windows Firewall asks, allow Python on **private** networks.

## How the GitHub Pages site gets your data

GitHub Pages can only host static files, and it can't read your Claude login. So each minute the monitor on your PC uploads the usage numbers to a **secret gist** under your GitHub account, using your `gh` login (or `GITHUB_TOKEN`). The Pages site reads that gist through the GitHub API.

- The upload holds only the usage percentages, reset times, API spend and service status. It never includes a token.
- A secret gist is unlisted, not private: anyone who has the link can read your usage numbers.
- The gist ID is saved in `gist.txt`, which git ignores. Delete it to start a new gist.
- The GitHub API allows 60 unauthenticated checks per hour from each network. The site only checks while it is open on screen, so one phone fits within that. On the PC, use http://localhost:8765, which doesn't count toward the limit.
- To turn publishing off, set `PUBLISH=0`.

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
