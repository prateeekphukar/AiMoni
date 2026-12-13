# Claude Usage Monitor

See how much of your Claude plan you've used: in an **Android app** with a home-screen widget and limit alerts, as an **iPhone home-screen app**, or in your computer's browser. It shows the **5-hour session limit**, the **weekly limits**, when each one resets, whether you're on pace to run out early, and whether Claude's services are up. The page refreshes every minute.

<img src="docs/screenshot.png" alt="Dashboard showing 28% of the 5-hour session used, resetting in 44 minutes; 13% of the weekly limit used; all Claude services operational" width="380">

**Live dashboard:** https://prateeekphukar.github.io/claude-usage-monitor/ (it shows your own numbers once you complete the setup below)

> This is an unofficial community tool. It isn't made by Anthropic or affiliated with Anthropic.

---

## Contents

- [What it shows](#what-it-shows)
- [Before you start: who can use this](#before-you-start-who-can-use-this)
- [Setup on Windows](#setup-on-windows)
- [Setup on macOS or Linux](#setup-on-macos-or-linux)
- [Android app](#android-app)
- [iPhone and iPad](#iphone-and-ipad)
- [Other ways to open it on a phone](#other-ways-to-open-it-on-a-phone)
- [Reading the dashboard](#reading-the-dashboard)
- [Get the most out of it](#get-the-most-out-of-it)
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
| **History** | A chart of your 5-hour and weekly usage over the last 24 hours or 7 days |
| **Anthropic API** | What you've spent on the API this month (optional, see [below](#optional-anthropic-api-spend)) |
| **Claude services** | Status of claude.ai, Claude Code, the API, the Console and more, with any open incidents, from [status.claude.com](https://status.claude.com) |

**Ways to view it:**

| | Updates | Extras |
|---|---|---|
| **Android app** | Every minute while open; every 15 minutes in the background | Home-screen widget, notifications when you near a limit or it resets |
| **iPhone / iPad** (home-screen web app) | Every minute while open | Full-screen app icon, works offline with your last numbers |
| **Computer browser** (http://localhost:8765) | Every minute | Works with no internet except to Anthropic |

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

## Android app

The app shows the full dashboard, plus two things a web page can't do:

- **Home-screen widget:** your 5-hour and weekly usage, bars and reset times at a glance.
- **Limit alerts:** a notification when a limit passes **80%** and again at **95%**, and when a limit you'd used heavily **resets**.

### Install

1. Finish the computer setup above, including **step 3 (GitHub CLI)**. The app reads what your computer publishes.
2. On your phone, open the **[latest release](https://github.com/prateeekphukar/claude-usage-monitor/releases/latest)** and tap **ClaudeUsage.apk** to download it.
3. Open the downloaded file. If Android asks, allow your browser to **install unknown apps**, then tap **Install**.
   The app isn't on the Play Store, which is why Android asks. If Play Protect warns about an unknown developer, tap **More details → Install anyway**.
4. Open **Claude Usage** and allow notifications when asked.

### Connect it to your computer

1. On your computer, open **http://localhost:8765** and scroll to **Open on your phone**. Tap **Copy**.
2. Get the link to your phone, for example by emailing it to yourself.
3. In the app, paste the link into the **Connect to your PC** box and tap **Connect**.

You only do this once. The app, widget and alerts all use the same connection.

### Add the widget

Long-press an empty spot on your home screen → **Widgets** → **Claude Usage**, then drag it onto the home screen. Tap the widget to open the app.

### Updates

New versions appear on the [releases page](https://github.com/prateeekphukar/claude-usage-monitor/releases). Download and install the new APK over the old one; your connection is kept.

> **Good to know**
> - Android limits background work, so the widget and alerts refresh **every 15 minutes**, not every minute. Open the app to see the latest numbers right away.
> - Some phones (Xiaomi, Oppo, Vivo, OnePlus, Samsung) stop background apps to save battery. If the widget stops updating, set **Claude Usage → Battery** to **Unrestricted** in your phone's settings.

---

## iPhone and iPad

Apple only allows apps from the App Store, which needs a paid developer account. Instead, the dashboard installs as a **home-screen web app**: it gets its own icon, opens full-screen without Safari's toolbars, and shows your last numbers when you're offline.

1. Do the computer setup above, including **step 3 (GitHub CLI)**.
2. On your computer, open **http://localhost:8765**, scroll to **Open on your phone** and copy the link. Send it to your iPhone.
3. Open the link in **Safari**. Other browsers can't add web apps on older iOS versions.
4. Tap **Share** (the square with an arrow) → **Add to Home Screen** → **Add**.

The iPhone version updates every minute while it's open. It has no widget or alerts: iOS only allows those for App Store apps or with a push server, which this project doesn't have.

---

## Other ways to open it on a phone

- **Android without the app:** open the phone link in Chrome and tap **⋮ → Add to Home screen**. You get the dashboard as an app icon, without the widget or alerts.
- **Home Wi‑Fi only, no GitHub:** open the `http://<computer-address>:8765` address that `python monitor.py` prints, with your phone on the **same Wi‑Fi**. On Windows, allow Python through the firewall on **Private networks** when asked. The address can change after a restart.

---

## Reading the dashboard

- **The big number** is the share of your current 5-hour session used. The session starts with your first message and resets 5 hours later.
- **The bar color** shows how close you are: blue below 70%, amber from 70%, red from 90%.
- **The white tick on each bar** shows how much of the time window has passed. If the colored fill is to the left of the tick, you're using it more slowly than time is passing.
- **The pace line** under each bar says what that means:
  - ✓ **On pace:** at your current rate you won't run out before the reset.
  - **! At this pace you'll hit the limit in ~1h 10m:** you'll run out before the reset if you keep going at the same rate.
- **History** shows the last 24 hours or 7 days; switch with the **24h / 7d** buttons. Drag a finger or the mouse across the chart to read exact values, or tap **Show as table**. Gaps in the lines are times your computer was off. The history fills in as the monitor runs, one reading every 5 minutes.
- **The badge at the top right** says **Live** when the numbers are fresh. If it shows **Updated 12m ago**, your computer has stopped sending updates; check that it's on and the monitor is running.
- **Claude services** collapses to one line when everything is up. It opens automatically during an outage. Tap it to see each service.

---

## Get the most out of it

**Set it up once, then forget it**
- Run `install-startup.ps1` on Windows so the monitor starts with your computer. Nothing to remember.
- Set your computer **not to sleep while plugged in** (Windows: **Settings → System → Power**). The phone can only show what the computer fetches.
- Put the **widget** on your main home screen. A glance replaces opening Claude to check `/usage`.

**Plan your work around the limits**
- **Before a big task**, check the 5-hour figure. If it's above about 70% and resets within the hour, wait for the reset and start fresh rather than running out halfway.
- **Watch the pace line, not just the number.** 60% with ✓ *On pace* is fine; 40% with **! hit the limit in ~1h** means slow down or switch to a lighter model now.
- **Your first message starts the 5-hour window.** If you know a long session is coming at 2 pm, sending a quick message around 11 am means the window resets at 4 pm, in the middle of your session, giving you a second allowance.
- **Use the 7-day history** to learn your patterns: which days you hit limits, and whether the weekly limit or the 5-hour one stops you first. If the weekly limit is the one that runs out, spread heavy work across the week; if it's the 5-hour one, split long sessions in two.
- **Leave alerts on.** The 80% alert is your cue to wrap up or save context. The *limit has reset* alert tells you when you can start again without checking.

**Before blaming your limits**, check **Claude services** at the bottom. If Claude is slow or failing during an incident, it's the service, not your usage.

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
- **The Android app** only reads your gist from GitHub. It has no account, no tracking and no access to your Claude login.
- **History** (one reading every 5 minutes for 7 days) is saved in `history.json` on your computer and included in the gist upload.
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
| **Android widget shows "Tap to connect to your PC"** | Open the app and connect it (see [Connect it to your computer](#connect-it-to-your-computer)). The widget fills in within a minute. |
| **Widget or alerts stopped updating** | Set the app's battery usage to **Unrestricted** in Android settings. Check that notifications are allowed for Claude Usage. |
| **Android says "App not installed" when updating** | The new APK was signed differently from the one you have. Uninstall Claude Usage, then install the new APK, and connect it again. |
| **History chart is empty** | It fills in as the monitor runs, one reading every 5 minutes. Update to the latest `monitor.py` if the chart doesn't appear at all. |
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

**Android app:** long-press **Claude Usage → App info → Uninstall**.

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
- `android/` is the Android app: it shows the hosted dashboard, and a background job checks the gist every 15 minutes to update the widget and send alerts. GitHub Actions builds it and publishes `ClaudeUsage.apk` to Releases on every change (`.github/workflows/android.yml`).
- `sw.js` caches the dashboard so it opens offline; the page keeps your last numbers in the browser.
- `index.html` is the whole dashboard. When it's opened from `localhost` it reads the monitor directly. When it's opened from GitHub Pages it reads the gist named in the link through the GitHub API.
- **Hosting your own copy:** fork this repo, enable **Settings → Pages → Deploy from branch → main / (root)**, and set `PAGES_URL=https://<you>.github.io/claude-usage-monitor/` so your phone link points to your copy.
