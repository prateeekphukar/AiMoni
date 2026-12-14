[← Back to the README](../README.md) · [All guides](README.md)

# Troubleshooting

| Problem | What to do |
|---|---|
| **"Couldn't read plan usage: … 401"** | Your Claude Code login expired. Run `claude` once, or run any command in it, to refresh the login. The dashboard recovers within a minute. |
| **"… credentials.json not found"** | Claude Code isn't installed or isn't logged in on this computer. Do [step 2](setup-windows.md#2-install-claude-code-and-log-in). |
| **Plan limits section is empty** | You may be logged in to Claude Code with an API key instead of a Pro or Max subscription. Run `claude`, type `/logout`, then log in again with your Claude account. |
| **"Not syncing to your phone: Not signed in to Supabase"** | Run `python monitor.py login` in the project folder. |
| **"Signed out of Supabase"** | Your computer's sign-in expired or was revoked. Run `python monitor.py login` again. |
| **Phone says "No usage yet for you@example.com"** | Your computer isn't signed in with that account. Run `python monitor.py login` and use the same email as on your phone. |
| **"Email not confirmed"** | Click the confirmation link Supabase sent when you created the account. Check spam. Then sign in again. |
| **"That sign-in option isn't working right now"** | The Google or GitHub settings in Supabase are wrong, usually the client secret. Project owner: see [Project owner setup](owner-setup.md). Use email meanwhile. |
| **"Unsupported provider: provider is not enabled"** | That sign-in option is turned off in Supabase. Use another option, or ask the project owner (see [Project owner: turn on…](owner-setup.md)). |
| **After Google, Apple or GitHub you land on `localhost:3000` or an error page** | The return address isn't allowed in Supabase. Project owner: add it under **Redirect URLs** (step 1 of [Project owner: turn on…](owner-setup.md)). |
| **Android: after signing in, Chrome stays open instead of returning to the app** | Tap **Open in app**, or switch back to Usage Monitor. If it keeps happening, update the app to the latest version. |
| **"Anthropic is limiting how often usage can be checked"** | Usually after restarting the monitor several times in a row. It waits and tries again at the time shown, and keeps showing your last numbers meanwhile. |
| **Something isn't working and there's no error on screen** | Open `monitor.log` in the project folder. The monitor runs hidden, so it writes problems there. |
| **"Port 8765 is in use"** | The monitor is already running: open http://localhost:8765. To restart it, run `install-startup.ps1` again. |
| **No Windows notifications** | Check **Settings → System → Notifications**: notifications on, **Usage Monitor** allowed, and Do not disturb off. If you installed before the rename, run `install-startup.ps1` again. |
| **The confirmation link opens an error page** | Your account is still confirmed. Go back to the app or dashboard and sign in. (Project owner: set **Authentication → URL Configuration → Site URL** to the dashboard address to fix this.) |
| **Android widget shows "Tap to sign in"** | Open the app and sign in. The widget fills in within a minute. |
| **Widget or alerts stopped updating** | Set the app's battery usage to **Unrestricted** in Android settings. Check that notifications are allowed for Usage Monitor. |
| **Android says "App not installed" when updating** | Versions before 1.6 were each signed with a temporary key. Uninstall the app once, install the latest APK, and sign in again. From 1.6 on, every update installs over the last. |
| **History chart is empty** | It fills in as the monitor runs. On your phone, check that your computer is signed in with the same account. Update to the latest `monitor.py` if the chart doesn't appear at all. |
| **A limit shows an odd name, such as "harbor lantern"** | Anthropic added a limit this dashboard doesn't recognize yet, and it shows the internal name Anthropic uses. The number is still correct. Please open an issue so it can get a proper label. |
| **`localhost:8765` won't open** | The monitor isn't running. Start it with `python monitor.py` and read any error it prints. If another program uses port 8765, set `PORT` to another number. |
| **Usage numbers stop working after a Claude update** | The monitor uses the same usage service as Claude Code's `/usage`. Anthropic doesn't document it, so it can change without notice. Please open an issue. |
