[← Back to the README](../README.md) · [All guides](README.md)

# Set up on Windows

## Before you start

You need **all** of these:

- **A Claude Pro or Max subscription.** Free plans and API-only accounts don't have 5-hour or weekly limits. API users can still see their spend; see [Optional: Anthropic API spend](self-hosting.md#anthropic-api-spend-optional).
- **A Windows, macOS or Linux computer that you leave switched on.** A small program on it fetches your usage every minute. Your phone shows what the computer fetches.
- **Claude Code installed on that computer and logged in to your Claude account.** The monitor reads your usage with Claude Code's saved login. You don't need to use Claude Code for anything else.
- **A Google, Apple or GitHub account, or an email address,** to sign in on your computer and phones.

> [!TIP]
> **Why can't I just sign in with my Claude account on my phone?** Anthropic doesn't offer a way for other apps to sign in with a Claude account or read its usage. The only ways would be to copy Claude Code's login or scrape claude.ai, which break Anthropic's terms and could get your account suspended. So your computer reads your usage with Claude Code's official login, and your phone signs in to this dashboard's own account to see it. The phone is the screen; the computer fetches the numbers.

## Setup

This takes about 5 minutes. Run the commands in **PowerShell**: press the Windows key, type `PowerShell` and press Enter.

### 1. Install Claude Code and log in

```powershell
irm https://claude.ai/install.ps1 | iex
```

Close and reopen PowerShell, then run `claude` and log in with your Claude account (choose your Pro or Max subscription, not the API). Once you're logged in, type `/exit`. For other install options, see the [Claude Code setup docs](https://docs.claude.com/en/docs/claude-code/setup).

### 2. Install Usage Monitor

```powershell
irm https://raw.githubusercontent.com/prateeekphukar/claude-usage-monitor/main/install.ps1 | iex
```

This installer:

- installs Python first if you don't have it,
- downloads the latest release and checks it against the published checksum,
- puts it in `%LOCALAPPDATA%\UsageMonitor`, with no git or administrator rights needed,
- and sets it up as a Windows app:
  - The monitor runs in the background with no console window, now and every time you log in to Windows.
  - **Usage Monitor** appears in the **Start menu** and on the **desktop**. It opens the dashboard in its own window and starts the monitor first if it isn't running. To pin it, right-click its taskbar icon → **Pin to taskbar**.
  - **Windows notifications** tell you when a limit passes **80%** and **95%**, and when a limit you'd used heavily resets. To mute them, open **Settings → System → Notifications → Usage Monitor**.

**To update,** run the same command again. Your sign-in and history are kept.

### 3. Sign in to sync

The **Usage Monitor** window opens by itself. Under **Sync to your phone**, sign in with Google, GitHub or email. Then sign in with the same account on your phone: see [Phones and other devices](phone.md).

<details>
<summary><b>Install from a git copy instead</b> (for developers)</summary>

```powershell
winget install Python.Python.3.12
git clone https://github.com/prateeekphukar/claude-usage-monitor.git
cd claude-usage-monitor
python monitor.py                     # try it at http://localhost:8765, Ctrl+C to stop
powershell -ExecutionPolicy Bypass -File install-startup.ps1   # start with Windows
python monitor.py login               # sign in with email from the terminal
```

Run `install-startup.ps1` again after `git pull` to restart on the new code.

</details>
