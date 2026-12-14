[← Back to the README](../README.md) · [All guides](README.md)

# Set up on Windows

## Before you start

You need **all** of these:

- 💳 **A Claude Pro or Max subscription.** Free plans and API-only accounts don't have 5-hour or weekly limits. API users can still see their spend; see [Optional: Anthropic API spend](self-hosting.md#anthropic-api-spend-optional).
- 💻 **A Windows, macOS or Linux computer that you leave switched on.** A small program on it fetches your usage every minute. Your phone shows what the computer fetches.
- 🤖 **Claude Code installed on that computer and logged in to your Claude account.** The monitor reads your usage with Claude Code's saved login. You don't need to use Claude Code for anything else.
- 🔑 **A Google, Apple or GitHub account, or an email address,** to sign in on your computer and phones.

> [!TIP]
> **Why can't I just sign in with my Claude account on my phone?** Anthropic doesn't offer a way for other apps to sign in with a Claude account or read its usage. The only ways would be to copy Claude Code's login or scrape claude.ai, which break Anthropic's terms and could get your account suspended. So your computer reads your usage with Claude Code's official login, and your phone signs in to this dashboard's own account to see it. The phone is the screen; the computer fetches the numbers.

## Setup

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

This installs **Usage Monitor** as a Windows app:

- The monitor runs in the background with no console window, now and every time you log in to Windows.
- **Usage Monitor** appears in the **Start menu** and on the **desktop**. It opens the dashboard in its own window, without tabs or an address bar, and starts the monitor first if it isn't running. Pin it to the taskbar: right-click the open window's taskbar icon → **Pin to taskbar**.
- **Windows notifications** tell you when a limit passes **80%** and **95%**, and when a limit you'd used heavily resets. They come from **Usage Monitor**, with its icon; to mute them, open **Settings → System → Notifications → Usage Monitor**. If you installed before the rename, run the installer again: it replaces the old **Claude Usage** shortcuts, whose alerts came from **Windows PowerShell**.

Run it again any time, for example after updating the project, to restart the monitor on the new code.

### 6. Sign in to sync (for your phone and history)

```powershell
python monitor.py login
```

See [Sign in and sync](phone.md#sign-in-and-sync) for details.
