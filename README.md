# Claude Usage Monitor

See how much of your Claude plan you've used: in an **Android app** with a home-screen widget and limit alerts, as an **iPhone home-screen app**, or in your computer's browser. It shows the **5-hour session limit**, the **weekly limits**, when each one resets, whether you're on pace to run out early, and whether Claude's services are up. The page refreshes every minute.

<img src="docs/screenshot.png" alt="Dashboard with sample numbers: 34% of the 5-hour session used, resetting in 2h 12m; weekly limits at 41% and 22%; a 24-hour usage history chart; all Claude services operational" width="380">

**Live dashboard:** https://prateeekphukar.github.io/claude-usage-monitor/ (sign in to see your own numbers once you complete the setup below)

Every reading is also **saved to Supabase**, so your full usage history is kept and you can sign in from any phone or computer to see it.

> This is an unofficial community tool. It isn't made by Anthropic or affiliated with Anthropic.

---

## Contents

- [What it shows](#what-it-shows)
- [Before you start: who can use this](#before-you-start-who-can-use-this)
- [Setup on Windows](#setup-on-windows)
- [Setup on macOS or Linux](#setup-on-macos-or-linux)
- [Sign in and sync](#sign-in-and-sync)
- [Project owner: turn on Google, Apple and GitHub sign-in](#project-owner-turn-on-google-apple-and-github-sign-in)
- [Android app](#android-app)
- [iPhone and iPad](#iphone-and-ipad)
- [Other ways to open it on a phone](#other-ways-to-open-it-on-a-phone)
- [Reading the dashboard](#reading-the-dashboard)
- [Get the most out of it](#get-the-most-out-of-it)
- [Optional: Anthropic API spend](#optional-anthropic-api-spend)
- [Your data in Supabase](#your-data-in-supabase)
- [Settings](#settings)
- [Privacy and security](#privacy-and-security)
- [Troubleshooting](#troubleshooting)
- [Stop or uninstall](#stop-or-uninstall)
- [How it works](#how-it-works)
- [License](#license)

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
4. **A Google, Apple or GitHub account, or an email address,** to sign in to the dashboard on your computer and phones.

> **Why can't I just sign in with my Claude account on my phone?** Anthropic doesn't offer a way for other apps to sign in with a Claude account or read its usage. The only ways would be to copy Claude Code's login or scrape claude.ai, which break Anthropic's terms and could get your Claude account suspended. So the computer reads your usage with Claude Code's official login, and your phone signs in to this dashboard's own account to see it. The phone is the screen; the computer fetches the numbers.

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

### 3. Download this project

```powershell
git clone https://github.com/prateeekphukar/claude-usage-monitor.git
cd claude-usage-monitor
```

If you don't have git, click **Code → Download ZIP** at the top of this page, extract it, then `cd` into the extracted folder.

### 4. Try it

```powershell
python monitor.py
```

Open **http://localhost:8765** in your browser. You should see your usage within a few seconds. Press `Ctrl+C` in PowerShell to stop it.

### 5. Start it automatically (recommended)

```powershell
powershell -ExecutionPolicy Bypass -File install-startup.ps1
```

This installs **Claude Usage** as a Windows app:

- The monitor runs in the background with no console window, now and every time you log in to Windows.
- **Claude Usage** appears in the **Start menu** and on the **desktop**. It opens the dashboard in its own window, without tabs or an address bar, and starts the monitor first if it isn't running. Pin it to the taskbar: right-click the open window's taskbar icon → **Pin to taskbar**.
- **Windows notifications** tell you when a limit passes **80%** and **95%**, and when a limit you'd used heavily resets. They come from **Windows PowerShell**; to mute them, open **Settings → System → Notifications → Windows PowerShell**.

Run it again any time, for example after updating the project, to restart the monitor on the new code.

### 6. Sign in to sync (for your phone and history)

```powershell
python monitor.py login
```

See [Sign in and sync](#sign-in-and-sync) for details.

---

## Setup on macOS or Linux

1. **Python 3:** macOS has it already, or run `brew install python`. On Linux, use your package manager, for example `sudo apt install python3`.
2. **Claude Code:** run `curl -fsSL https://claude.ai/install.sh | bash`, then `claude` to log in.
3. **Download and run:**
   ```bash
   git clone https://github.com/prateeekphukar/claude-usage-monitor.git
   cd claude-usage-monitor
   python3 monitor.py
   ```
4. Open **http://localhost:8765**.
5. Sign in to sync: see [Sign in and sync](#sign-in-and-sync).

To keep it running after you close the terminal: `nohup python3 monitor.py >/dev/null 2>&1 &`
To start it at boot on Linux, add this line with `crontab -e`:
`@reboot cd /path/to/claude-usage-monitor && python3 monitor.py >/dev/null 2>&1`

> **macOS note:** Claude Code saves its login in the macOS Keychain. The monitor reads it from there. The first time, macOS may ask whether to allow access; click **Always Allow**. The macOS path hasn't been tested yet; please open an issue if it doesn't work.

---

## Sign in and sync

Each person signs in, so every reading is saved to **their own account** and only they can see it. Use **the same sign-in on your computer and your phones**, so your phone shows the usage your computer records.

**Ways to sign in:** **Continue with Google**, **Continue with Apple**, **Continue with GitHub**, or email and password. Only the options the project owner has turned on are shown.

### On your computer (once)

Open **http://localhost:8765**. Under **Sync to your phone**, tap **Continue with Google**, **Apple** or **GitHub** and sign in. You come back to the dashboard, which says **Signed in as you@example.com. Syncing has started.**

To use email and password instead, run this in the project folder:

```
python monitor.py login
```

Enter an email and a password (6+ characters). If you don't have an account yet, answer **y** to create one, click the confirmation link that arrives by email, then run `python monitor.py login` again.

### On your phone

Sign in with the same account in the Android app, or at https://prateeekphukar.github.io/claude-usage-monitor/ on any device.

- Each account only sees its own data. If your phone says **No usage yet**, you signed in with a different account than your computer.
- Signing in with Google and then with GitHub creates two separate accounts, unless both use the same email address.
- To sign out on a phone or browser, tap **Sign out** at the bottom of the dashboard. To sign the computer out, delete `supabase_session.json` from the project folder.

---

## Project owner: turn on Google, Apple and GitHub sign-in

Only the owner of the Supabase project needs to do this, once. Each button appears on the login page by itself as soon as its provider is turned on. All three need your project's **callback URL**. Find it in the Supabase dashboard under **Authentication → Sign In / Providers**, in any provider's settings. It looks like this, with your project's ID in place of `YOUR-PROJECT`:

```
https://YOUR-PROJECT.supabase.co/auth/v1/callback
```

**1. Allow the return addresses.** In the [Supabase dashboard](https://supabase.com/dashboard), open the project → **Authentication → URL Configuration**:
- **Site URL:** `https://prateeekphukar.github.io/claude-usage-monitor/`
- **Redirect URLs:** add all three:
  - `https://prateeekphukar.github.io/claude-usage-monitor/` (web and iPhone)
  - `http://localhost:8765/` (signing in the computer)
  - `claudeusage://auth` (the Android app)

**2. GitHub** (free, about 2 minutes)
1. Go to [github.com/settings/developers](https://github.com/settings/developers) → **OAuth Apps → New OAuth App**.
2. **Homepage URL:** the dashboard address. **Authorization callback URL:** the Supabase callback URL above. Register it.
3. Copy the **Client ID**, then **Generate a new client secret** and copy it.
4. In Supabase: **Authentication → Sign In / Providers → GitHub**: turn it on, paste both, and save.

**3. Google** (free, about 10 minutes)
1. In [Google Cloud Console](https://console.cloud.google.com), create a project (or pick one).
2. **APIs & Services → OAuth consent screen**: choose **External**, enter the app name and your email, and publish it.
3. **APIs & Services → Credentials → Create credentials → OAuth client ID** → **Web application**. Under **Authorized redirect URIs**, add the Supabase callback URL.
4. Copy the **Client ID** and **Client secret** into Supabase: **Authentication → Sign In / Providers → Google**, turn it on, and save.

**4. Apple** (needs the [Apple Developer Program](https://developer.apple.com/programs/), $99/year)
1. In [Certificates, Identifiers & Profiles](https://developer.apple.com/account/resources/identifiers/list), create an **App ID** with **Sign in with Apple** turned on.
2. Create a **Services ID**. Its identifier is your client ID. Turn on **Sign in with Apple** for it; set the domain to `YOUR-PROJECT.supabase.co` and the return URL to the Supabase callback URL.
3. Create a **Key** with **Sign in with Apple**, and download the `.p8` file.
4. In Supabase: **Authentication → Sign In / Providers → Apple**: turn it on, and enter the Services ID and the secret made from your key, following [Supabase's Apple guide](https://supabase.com/docs/guides/auth/social-login/auth-apple). Apple's secret expires every 6 months; make a new one before then.

> Supabase's own guides, with screenshots: [GitHub](https://supabase.com/docs/guides/auth/social-login/auth-github), [Google](https://supabase.com/docs/guides/auth/social-login/auth-google), [Apple](https://supabase.com/docs/guides/auth/social-login/auth-apple).

---

## Android app

The app shows the full dashboard, plus two things a web page can't do:

- **Home-screen widget:** your 5-hour and weekly usage, bars and reset times at a glance.
- **Limit alerts:** a notification when a limit passes **80%** and again at **95%**, and when a limit you'd used heavily **resets**.

### Install

1. Finish the computer setup above, including [Sign in and sync](#sign-in-and-sync). The app shows what your computer syncs.
2. On your phone, open the **[latest release](https://github.com/prateeekphukar/claude-usage-monitor/releases/latest)** and tap **ClaudeUsage.apk** to download it.
3. Open the downloaded file. If Android asks, allow your browser to **install unknown apps**, then tap **Install**.
   The app isn't on the Play Store, which is why Android asks. If Play Protect warns about an unknown developer, tap **More details → Install anyway**.
4. Open **Claude Usage** and allow notifications when asked.

### Sign in

Open the app and sign in with **the same account as your computer**. **Continue with Google**, **Apple** or **GitHub** opens a Chrome tab to sign in, then returns you to the app. (Google doesn't allow signing in inside an app's built-in browser, which is why it uses Chrome.) That's all: the dashboard, widget and alerts all use that sign-in, and you stay signed in.

### Add the widget

Long-press an empty spot on your home screen → **Widgets** → **Claude Usage**, then drag it onto the home screen. Tap the widget to open the app.

### Updates

New versions appear on the [releases page](https://github.com/prateeekphukar/claude-usage-monitor/releases). Download the new APK and install it over the old one; you stay signed in. If Android says **App not installed**, see [Troubleshooting](#troubleshooting).

> **Good to know**
> - Android limits background work, so the widget and alerts refresh **every 15 minutes**, not every minute. Open the app to see the latest numbers right away.
> - Some phones (Xiaomi, Oppo, Vivo, OnePlus, Samsung) stop background apps to save battery. If the widget stops updating, set **Claude Usage → Battery** to **Unrestricted** in your phone's settings.

---

## iPhone and iPad

Apple only allows apps from the App Store, which needs a paid developer account. Instead, the dashboard installs as a **home-screen web app**: it gets its own icon, opens full-screen without Safari's toolbars, and shows your last numbers when you're offline.

1. Do the computer setup above, including [Sign in and sync](#sign-in-and-sync).
2. On your iPhone, open https://prateeekphukar.github.io/claude-usage-monitor/ in **Safari**. Other browsers can't add web apps on older iOS versions.
3. Tap **Share** (the square with an arrow) → **Add to Home Screen** → **Add**.
4. Open it from the home screen and sign in with the same account as your computer.

The iPhone version updates every minute while it's open. It has no widget or alerts: iOS only allows those for App Store apps or with a push server, which this project doesn't have.

---

## Other ways to open it on a phone

- **Android without the app:** open https://prateeekphukar.github.io/claude-usage-monitor/ in Chrome, sign in, and tap **⋮ → Add to Home screen**. You get the dashboard as an app icon, without the widget or alerts.
- **Home Wi‑Fi only, no sign-in:** off by default, because anyone on the same network could then see your usage. To turn it on, start the monitor with the setting `HOST=0.0.0.0`; it prints a `http://<computer-address>:8765` address to open on your phone, which must be on the **same Wi‑Fi**. On Windows, allow Python through the firewall on **Private networks** only. Use this only on a network you trust, never on public Wi‑Fi.

---

## Reading the dashboard

- **The big number** is the share of your current 5-hour session used. The session starts with your first message and resets 5 hours later.
- **The bar color** shows how close you are: blue below 70%, amber from 70%, red from 90%.
- **The white tick on each bar** shows how much of the time window has passed. If the colored fill is to the left of the tick, you're using it more slowly than time is passing.
- **The pace line** under each bar says what that means:
  - ✓ **On pace:** at your current rate you won't run out before the reset.
  - **! At this pace you'll hit the limit in ~1h 10m:** you'll run out before the reset if you keep going at the same rate.
- **History** shows the last 24 hours or 7 days; switch with the **24h / 7d** buttons. Drag a finger or the mouse across the chart to read exact values, or tap **Show as table**. Gaps in the lines are times your computer was off. When you're signed in, the chart comes from your readings in Supabase, so the full history is kept (see [Your data in Supabase](#your-data-in-supabase)).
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

The admin key stays on your computer. Only the dollar total is shown and synced.

---

## Your data in Supabase

Each reading is stored in Supabase, a hosted Postgres database:

| Table | What's in it | How often |
|---|---|---|
| `usage_latest` | One row per account: the current snapshot (all limits, reset times, API spend, service status) | Overwritten every minute |
| `usage_readings` | Every reading: 5-hour %, weekly %, Opus and Sonnet weekly %, reset times, and the full raw usage response | Whenever the numbers change, and at least every 5 minutes |

`usage_readings` is never trimmed, so your history grows forever: about 300 rows, roughly 100 KB, a day. The chart shows the last 24 hours or 7 days.

**Who can see it:** row-level security limits every account to its own rows. Nobody else who signs in can read or change your data. The project owner can see everything in the Supabase dashboard.

**Usage per person (project owner):** every row has the `user_id` of the account that recorded it. In the **SQL Editor**:

```sql
-- Everyone's latest numbers, with how they signed in
select u.email, u.raw_app_meta_data->>'provider' as signed_in_with, l.updated_at,
       l.data->'subscription'->'five_hour'->>'utilization' as five_hour_pct,
       l.data->'subscription'->'seven_day'->>'utilization' as weekly_pct
from usage_latest l join auth.users u on u.id = l.user_id
order by l.updated_at desc;

-- One person's full history
select r.recorded_at, r.five_hour, r.seven_day
from usage_readings r join auth.users u on u.id = r.user_id
where u.email = 'someone@example.com'
order by r.recorded_at desc;
```

**Looking at or exporting your data:**
- *Project owner:* in the [Supabase dashboard](https://supabase.com/dashboard), open the project → **Table Editor** → `usage_readings`, then **Export → CSV**. Or run SQL in the **SQL Editor**, for example: `select recorded_at, five_hour, seven_day from usage_readings order by recorded_at desc;`
- *Everyone else:* the dashboard shows your history. Ask the project owner for an export, or host your own copy (see [How it works](#how-it-works)).

> **The hosted dashboard stores everyone's data in one Supabase project, owned by this repo's author.** If you'd rather keep your data in your own database, host your own copy (see [How it works](#how-it-works)).

---

## Settings

All settings are optional environment variables.

| Variable | Default | What it does |
|---|---|---|
| `PORT` | `8765` | Port for the local dashboard |
| `HOST` | `127.0.0.1` | `0.0.0.0` lets phones on your Wi‑Fi open the dashboard without sign-in. Only on a network you trust. |
| `SUPABASE_URL` | this project's Supabase | Your own Supabase project's URL (see [How it works](#how-it-works)) |
| `SUPABASE_KEY` | this project's publishable key | Your own Supabase project's **publishable** key, never the secret one |
| `ANTHROPIC_ADMIN_KEY` | none | Shows Anthropic API spend |
| `CLAUDE_CREDENTIALS` | `~/.claude/.credentials.json` | Where Claude Code's login file is |
| `PAGES_URL` | the hosted dashboard | The dashboard address shown when you run `python monitor.py login` |

---

## Privacy and security

- **Your Claude login never leaves your computer.** The monitor uses it to ask Anthropic for your usage, the same way Claude Code's `/usage` does. It is never uploaded or shown.
- **Only these numbers are synced to Supabase:** usage percentages, reset times, the raw usage response from Anthropic (percentages and reset times only), API spend if enabled, service status, and the time of each reading. Never a token.
- **Your dashboard account is separate from your Claude account.** With Google, Apple or GitHub, Supabase receives your email address and name from that service; it never sees that service's password. With email and password, the password is stored by Supabase, never by this project. Your computer keeps its sign-in in `supabase_session.json`, which git ignores.
- **Row-level security** means each account can only read and write its own rows.
- **The Android app** signs in to the same dashboard account and keeps its own session for the widget and alerts. It has no tracking and no access to your Claude login.
- **History** is also kept on your computer in `history.json` (7 days), so the local dashboard works without signing in.
- **The local dashboard is visible to your network.** Anyone on the same Wi‑Fi can open `http://<your-computer>:8765`. It shows only usage numbers.
- The hosted dashboard is a plain static page with no tracking. It talks to Supabase directly from your browser.

---

## Troubleshooting

| Problem | What to do |
|---|---|
| **"Couldn't read plan usage: … 401"** | Your Claude Code login expired. Run `claude` once, or run any command in it, to refresh the login. The dashboard recovers within a minute. |
| **"… credentials.json not found"** | Claude Code isn't installed or isn't logged in on this computer. Do [step 2](#2-install-claude-code-and-log-in). |
| **Plan limits section is empty** | You may be logged in to Claude Code with an API key instead of a Pro or Max subscription. Run `claude`, type `/logout`, then log in again with your Claude account. |
| **"Not syncing to your phone: Not signed in to Supabase"** | Run `python monitor.py login` in the project folder. |
| **"Signed out of Supabase"** | Your computer's sign-in expired or was revoked. Run `python monitor.py login` again. |
| **Phone says "No usage yet for you@example.com"** | Your computer isn't signed in with that account. Run `python monitor.py login` and use the same email as on your phone. |
| **"Email not confirmed"** | Click the confirmation link Supabase sent when you created the account. Check spam. Then sign in again. |
| **"Unsupported provider: provider is not enabled"** | That sign-in option is turned off in Supabase. Use another option, or ask the project owner (see [Project owner: turn on…](#project-owner-turn-on-google-apple-and-github-sign-in)). |
| **After Google, Apple or GitHub you land on `localhost:3000` or an error page** | The return address isn't allowed in Supabase. Project owner: add it under **Redirect URLs** (step 1 of [Project owner: turn on…](#project-owner-turn-on-google-apple-and-github-sign-in)). |
| **Android: after signing in, Chrome stays open instead of returning to the app** | Tap **Open in app**, or switch back to Claude Usage. If it keeps happening, update the app to the latest version. |
| **"Anthropic is limiting how often usage can be checked"** | Usually after restarting the monitor several times in a row. It waits and tries again at the time shown, and keeps showing your last numbers meanwhile. |
| **Something isn't working and there's no error on screen** | Open `monitor.log` in the project folder. The monitor runs hidden, so it writes problems there. |
| **"Port 8765 is in use"** | The monitor is already running: open http://localhost:8765. To restart it, run `install-startup.ps1` again. |
| **No Windows notifications** | Check **Settings → System → Notifications**: notifications on, **Windows PowerShell** allowed, and Do not disturb off. |
| **The confirmation link opens an error page** | Your account is still confirmed. Go back to the app or dashboard and sign in. (Project owner: set **Authentication → URL Configuration → Site URL** to the dashboard address to fix this.) |
| **Android widget shows "Tap to sign in"** | Open the app and sign in. The widget fills in within a minute. |
| **Widget or alerts stopped updating** | Set the app's battery usage to **Unrestricted** in Android settings. Check that notifications are allowed for Claude Usage. |
| **Android says "App not installed" when updating** | The new APK was signed differently from the one you have (early versions, up to 1.2, were each signed differently). Uninstall Claude Usage, install the new APK, and sign in again. |
| **History chart is empty** | It fills in as the monitor runs. On your phone, check that your computer is signed in with the same account. Update to the latest `monitor.py` if the chart doesn't appear at all. |
| **A limit shows an odd name, such as "harbor lantern"** | Anthropic added a limit this dashboard doesn't recognize yet, and it shows the internal name Anthropic uses. The number is still correct. Please open an issue so it can get a proper label. |
| **`localhost:8765` won't open** | The monitor isn't running. Start it with `python monitor.py` and read any error it prints. If another program uses port 8765, set `PORT` to another number. |
| **Usage numbers stop working after a Claude update** | The monitor uses the same usage service as Claude Code's `/usage`. Anthropic doesn't document it, so it can change without notice. Please open an issue. |

---

## Stop or uninstall

**Windows:** in the project folder, run:

```powershell
powershell -ExecutionPolicy Bypass -File install-startup.ps1 -Uninstall
```

This stops the monitor and removes it from startup, the Start menu and the desktop.

**macOS/Linux:** `pkill -f monitor.py`, and remove the `crontab` line if you added one.

**Android app:** long-press **Claude Usage → App info → Uninstall**.

**Stop syncing from this computer:** delete `supabase_session.json` from the project folder.

**Delete your synced data:** the project owner can delete your account in the Supabase dashboard (**Authentication → Users**), which deletes all its readings too.

Then delete the project folder.

---

## How it works

```
 your computer                                  Supabase                  your phone
┌───────────────────────────┐   every minute  ┌────────────────┐  sign   ┌──────────────┐
│ monitor.py                │ ──────────────▶ │ usage_latest   │ ◀────── │ Android app  │
│  • usage from Anthropic   │  numbers only   │ usage_readings │   in    │ or dashboard │
│    (Claude Code's login)  │                 │ (your rows     │         │ (GitHub      │
│  • status.claude.com      │                 │  only)         │         │  Pages)      │
│  • API spend (optional)   │                 └────────────────┘         └──────────────┘
│                           │ ──▶ http://localhost:8765 (same dashboard, no sign-in needed)
└───────────────────────────┘
```

- `monitor.py` uses Python's standard library only, so there's nothing to `pip install`. Every 60 seconds it fetches your usage, serves the dashboard on port 8765, and saves the numbers to Supabase with your dashboard sign-in.
- `android/` is the Android app. It shows the hosted dashboard; a background job reads Supabase every 15 minutes to update the widget and send alerts. GitHub Actions builds it and publishes `ClaudeUsage.apk` to Releases on every change (`.github/workflows/android.yml`).
- `sw.js` caches the dashboard so it opens offline; the page keeps your last numbers in the browser.
- `index.html` is the whole dashboard. When it's opened from `localhost` it reads the monitor directly, and its **Sync to your phone** buttons sign the monitor in. Anywhere else, you sign in and it reads your rows from Supabase. Google, Apple and GitHub sign-in go through Supabase Auth.
- `supabase/schema.sql` creates the tables, security rules and history function.
- `tests/` checks the monitor (alerts, rate limits, and that only this computer's dashboard can use it). Run `python -m unittest discover tests`. GitHub Actions runs them on Windows and Linux on every change (`.github/workflows/checks.yml`).
- **Security:** the monitor only answers this computer (`127.0.0.1`), and refuses requests that use any other host name, so websites can't read it. Your Claude login never leaves your computer; only the numbers are sent to Supabase.
- **Hosting your own copy, with your own database:**
  1. Create a free project at [supabase.com](https://supabase.com) and run `supabase/schema.sql` in its **SQL Editor**.
  2. Fork this repo. Put your project's URL and **publishable** key in `index.html` (`SB_URL`, `SB_KEY`), `monitor.py` (or the `SUPABASE_URL` / `SUPABASE_KEY` settings) and `android/.../Usage.kt`. Replace `prateeekphukar.github.io` with your own address.
  3. Enable **Settings → Pages → Deploy from branch → main / (root)**, and set `PAGES_URL=https://<you>.github.io/claude-usage-monitor/`.
  4. In Supabase, set **Authentication → URL Configuration → Site URL** to that address, and follow [Project owner: turn on…](#project-owner-turn-on-google-apple-and-github-sign-in) with your own project's callback URL.

---

## License

[MIT](LICENSE). This is an independent project, not made or endorsed by Anthropic. It reads an unofficial usage endpoint that may change without notice.
