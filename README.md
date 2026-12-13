# Claude Usage Monitor

See how much of your Claude plan you've used, on your computer and your Android phone. It shows the **5-hour session limit**, the **weekly limits**, when each one resets, whether you're on pace to run out early, and whether Claude's services are up. The page refreshes every minute.

<img src="docs/screenshot.png" alt="Dashboard showing 28% of the 5-hour session used, resetting in 44 minutes; 13% of the weekly limit used; all Claude services operational" width="380">

**Live dashboard:** https://prateeekphukar.github.io/claude-usage-monitor/ (it shows your own numbers once you complete the setup below)

> This is an unofficial community tool. It isn't made by Anthropic or affiliated with Anthropic.

---

## Contents

- [What it shows](#what-it-shows)
- [Before you start: who can use this](#before-you-start-who-can-use-this)
- [Setup on Windows](#setup-on-windows)
- [Setup on macOS or Linux](#setup-on-macos-or-linux)
- [Put it on your Android phone](#put-it-on-your-android-phone)
- [Reading the dashboard](#reading-the-dashboard)
- [Optional: Anthropic API spend](#optional-anthropic-api-spend)
- [Settings](#settings)
- [Privacy and security](#privacy-and-security)
- [Troubleshooting](#troubleshooting)
- [Stop or uninstall](#stop-or-uninstall)
- [How it works](#how-it-works)

---

## What it shows

| Section | What you see |
|---|---|
| **5-hour session** | The share of your current 5-hour limit you've used, the time until it resets, and a pace check |
| **Weekly limits** | Your weekly limit across all models, plus the Opus or Sonnet weekly limits and extra usage if your plan has them |
| **Anthropic API** | What you've spent on the API this month (optional, see [below](#optional-anthropic-api-spend)) |
| **Claude services** | Status of claude.ai, Claude Code, the API, the Console and more, with any open incidents, from [status.claude.com](https://status.claude.com) |

These are the same numbers you see with `/usage` in Claude Code or under **Settings → Usage** on claude.ai. Your plan limits are shared across the Claude apps, so it doesn't matter whether you used up your allowance on the website, the Android app or Claude Code.

---

## Before you start: who can use this

You need **all** of these:

1. **A Claude Pro or Max subscription.** Free plans and API-only accounts don't have 5-hour or weekly limits to show. API users can still see their spend; see [Optional: Anthropic API spend](#optional-anthropic-api-spend).
2. **A Windows, macOS or Linux computer that you leave switched on.** A small program runs on it and fetches your usage every minute. Your phone only displays what the computer fetches.
3. **Claude Code installed on that computer and logged in to your Claude account.** The monitor reads your usage with Claude Code's saved login. You don't need to use Claude Code for anything else.
4. **A free GitHub account** (only if you want to see your usage on your phone away from home).

> **Android-only users:** the Claude Android app doesn't expose usage data to other apps, so this tool can't run on a phone by itself. It needs a computer to fetch the numbers. The phone is the screen.

---

## Setup on Windows

This takes about 10 minutes. Run the commands in **PowerShell**: press the Windows key, type `PowerShell` and press Enter.

### 1. Install Python

```powershell
winget install Python.Python.3.12
```

Or download it from [python.org](https://www.python.org/downloads/). If you use the installer, tick **"Add python.exe to PATH"**. Close and reopen PowerShell afterwards, then check that it works:

```powershell
python --version
```

### 2. Install Claude Code and log in

```powershell
irm https://claude.ai/install.ps1 | iex
```

Then run `claude` and log in with your Claude account (choose your Pro or Max subscription, not the API). Once you're logged in you can close it by typing `/exit`. For other install options, see the [Claude Code setup docs](https://docs.claude.com/en/docs/claude-code/setup).

### 3. Install the GitHub CLI and log in (for the phone link)

Skip this step if you'll only check usage on your computer, or on your phone over home Wi‑Fi.

```powershell
winget install GitHub.cli
gh auth login
```

Choose **GitHub.com → HTTPS → Login with a web browser** and follow the prompts.

### 4. Download this project

```powershell
git clone https://github.com/prateeekphukar/claude-usage-monitor.git
cd claude-usage-monitor
```

If you don't have git, click **Code → Download ZIP** at the top of this page, extract it, then `cd` into the extracted folder.

### 5. Try it

```powershell
python monitor.py
```

Open **http://localhost:8765** in your browser. You should see your usage within a few seconds. Press `Ctrl+C` in PowerShell to stop it.

### 6. Start it automatically (recommended)

```powershell
powershell -ExecutionPolicy Bypass -File install-startup.ps1
```

This starts the monitor in the background now, with no window, and again every time you log in to Windows. It also opens the dashboard.

---

## Setup on macOS or Linux

1. **Python 3:** macOS has it already, or run `brew install python`. On Linux, use your package manager, for example `sudo apt install python3`.
2. **Claude Code:** run `curl -fsSL https://claude.ai/install.sh | bash`, then `claude` to log in.
3. **GitHub CLI (for the phone link):** run `brew install gh` (macOS) or see [cli.github.com](https://cli.github.com) (Linux), then `gh auth login`.
4. **Download and run:**
   ```bash
   git clone https://github.com/prateeekphukar/claude-usage-monitor.git
   cd claude-usage-monitor
   python3 monitor.py
   ```
5. Open **http://localhost:8765**.

To keep it running after you close the terminal: `nohup python3 monitor.py >/dev/null 2>&1 &`
To start it at boot on Linux, add this line with `crontab -e`:
`@reboot cd /path/to/claude-usage-monitor && python3 monitor.py >/dev/null 2>&1`

> **macOS note:** Claude Code saves its login in the macOS Keychain. The monitor reads it from there. The first time, macOS may ask whether to allow access; click **Always Allow**. The macOS path hasn't been tested yet; please open an issue if it doesn't work.

---

## Put it on your Android phone

### Option A: from anywhere (recommended)

1. On your computer, open **http://localhost:8765** and scroll to **Open on your phone**.
2. Tap **Copy** and get the link to your phone, for example by emailing it to yourself or using Chrome tab sync.
3. Open the link in **Chrome** on your phone.
4. Tap **⋮ → Add to Home screen**. You now have an app icon that opens straight to your dashboard.

This works on mobile data and any Wi‑Fi, as long as your computer is on and the monitor is running. Needs step 3 of the setup (GitHub CLI).

### Option B: home Wi‑Fi only (no GitHub needed)

1. Find your computer's address: it's printed when you run `python monitor.py` in a terminal, for example `http://192.168.1.20:8765`.
2. Open that address in Chrome on your phone while connected to the **same Wi‑Fi**.
3. If it doesn't load on Windows, allow Python through the firewall: when Windows asks, tick **Private networks**. Or go to **Windows Security → Firewall → Allow an app through firewall**.

> Your computer's local address can change after a restart. Option A doesn't have this problem.

### iPhone

The same links work in Safari. Use **Share → Add to Home Screen**.

---

## Reading the dashboard

- **The big number** is the share of your current 5-hour session used. The session starts with your first message and resets 5 hours later.
- **The bar color** shows how close you are: blue below 70%, amber from 70%, red from 90%.
- **The white tick on each bar** shows how much of the time window has passed. If the colored fill is to the left of the tick, you're using it more slowly than time is passing.
- **The pace line** under each bar says what that means:
  - ✓ **On pace:** at your current rate you won't run out before the reset.
  - **! At this pace you'll hit the limit in ~1h 10m:** you'll run out before the reset if you keep going at the same rate.
- **The badge at the top right** says **Live** when the numbers are fresh. If it shows **Updated 12m ago**, your computer has stopped sending updates; check that it's on and the monitor is running.
- **Claude services** collapses to one line when everything is up. It opens automatically during an outage. Tap it to see each service.

---

## Optional: Anthropic API spend

If your organization uses the Anthropic API, the dashboard can show this month's API spend.

1. In the [Claude Console](https://console.anthropic.com), go to **Settings → Admin keys** and create a key. Only organization admins can do this.
2. Save it for the monitor:
   - Windows: `setx ANTHROPIC_ADMIN_KEY "sk-ant-admin..."`
   - macOS/Linux: add `export ANTHROPIC_ADMIN_KEY="sk-ant-admin..."` to `~/.bashrc` or `~/.zshrc`.
3. Restart the monitor (see [Stop or uninstall](#stop-or-uninstall), then start it again).

The admin key stays on your computer. Only the dollar total is shown or uploaded.

---

## Settings

All settings are optional environment variables.

| Variable | Default | What it does |
|---|---|---|
| `PORT` | `8765` | Port for the local dashboard |
| `PUBLISH` | `1` | Set to `0` to stop uploading to a gist; the phone link then stops updating |
| `GITHUB_TOKEN` | from `gh auth token` | GitHub token with the `gist` scope, if you don't use the GitHub CLI |
| `ANTHROPIC_ADMIN_KEY` | none | Shows Anthropic API spend |
| `CLAUDE_CREDENTIALS` | `~/.claude/.credentials.json` | Where Claude Code's login file is |
| `PAGES_URL` | the hosted dashboard | Point the phone link at your own copy of the site (see [How it works](#how-it-works)) |

---

## Privacy and security

- **Your Claude login never leaves your computer.** The monitor uses it to ask Anthropic for your usage, the same way Claude Code's `/usage` does. It is never uploaded or shown.
- **For the phone link, only these numbers are uploaded:** usage percentages, reset times, API spend (if enabled), service status and the time of the last update. They go to a **secret gist** in *your own* GitHub account.
- **A secret gist is unlisted, not private.** Anyone who has your link can see those numbers, so share it only with people you'd show your usage to. To cut off an old link, delete the gist (see [Stop or uninstall](#stop-or-uninstall)); a new one with a new link is created on the next run.
- **The local dashboard is visible to your network.** Anyone on the same Wi‑Fi can open `http://<your-computer>:8765`. It shows only usage numbers.
- The hosted dashboard is a plain static page with no tracking. It reads your gist directly from GitHub in your browser.

---

## Troubleshooting

| Problem | What to do |
|---|---|
| **"Couldn't read plan usage: … 401"** | Your Claude Code login expired. Run `claude` once, or run any command in it, to refresh the login. The dashboard recovers within a minute. |
| **"… credentials.json not found"** | Claude Code isn't installed or isn't logged in on this computer. Do [step 2](#2-install-claude-code-and-log-in). |
| **Plan limits section is empty** | You may be logged in to Claude Code with an API key instead of a Pro or Max subscription. Run `claude`, type `/logout`, then log in again with your Claude account. |
| **"Not publishing for the phone"** | The GitHub CLI isn't installed or logged in. Run `gh auth login`, or set `GITHUB_TOKEN`. |
| **Phone shows "Updated 20m ago"** | The computer is asleep or off, or the monitor stopped. Wake the computer; on Windows, rerun `install-startup.ps1` if needed. To keep it fresh, stop the computer from sleeping while plugged in. |
| **Phone says "GitHub rate limit reached"** | GitHub allows 60 checks per hour from each network, and the page checks once a minute while it's open. Several devices using the phone link on the same Wi‑Fi can go over that. On the computer, use http://localhost:8765 instead, which doesn't count. The page resumes by itself at the time it shows. |
| **Phone link says "Not connected"** | Open the full link from your computer's dashboard; it ends in `?gist=...`. Or paste it into the box on that screen. |
| **`localhost:8765` won't open** | The monitor isn't running. Start it with `python monitor.py` and read any error it prints. If another program uses port 8765, set `PORT` to another number. |
| **Usage numbers stop working after a Claude update** | The monitor uses the same usage service as Claude Code's `/usage`. Anthropic doesn't document it, so it can change without notice. Please open an issue. |

---

## Stop or uninstall

**Stop the background monitor (Windows, PowerShell):**

```powershell
Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" | Where-Object CommandLine -like '*monitor.py*' | ForEach-Object { Stop-Process -Id $_.ProcessId }
```

**Stop it starting at login (Windows):** press `Win+R`, type `shell:startup`, and delete **Claude Usage Monitor**.

**macOS/Linux:** `pkill -f monitor.py`, and remove the `crontab` line if you added one.

**Delete the uploaded data:** the project folder's `gist.txt` file contains `your-username/<gist id>`. Run `gh gist delete <gist id>`, or delete **Claude usage monitor data** at [gist.github.com](https://gist.github.com). Then delete `gist.txt`.

Then delete the project folder.

---

## How it works

```
 your computer                                  GitHub                    your phone
┌───────────────────────────┐   every minute  ┌──────────────┐  every   ┌──────────────┐
│ monitor.py                │ ──────────────▶ │ secret gist  │ ◀─────── │ dashboard    │
│  • usage from Anthropic   │  numbers only   │ usage.json   │  minute  │ (GitHub      │
│    (Claude Code's login)  │                 └──────────────┘          │  Pages)      │
│  • status.claude.com      │                                           └──────────────┘
│  • API spend (optional)   │ ──▶ http://localhost:8765 (same dashboard, no GitHub needed)
└───────────────────────────┘
```

- `monitor.py` uses Python's standard library only, so there's nothing to `pip install`. It fetches your data every 60 seconds, serves the dashboard on port 8765 and uploads the numbers to your gist.
- `index.html` is the whole dashboard. When it's opened from `localhost` it reads the monitor directly. When it's opened from GitHub Pages it reads the gist named in the link through the GitHub API.
- **Hosting your own copy:** fork this repo, enable **Settings → Pages → Deploy from branch → main / (root)**, and set `PAGES_URL=https://<you>.github.io/claude-usage-monitor/` so your phone link points to your copy.
