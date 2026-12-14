[← Back to the README](../README.md) · [All guides](README.md)

# Stop or uninstall

**Windows:** in the project folder, run:

```powershell
powershell -ExecutionPolicy Bypass -File install-startup.ps1 -Uninstall
```

This stops the monitor and removes it from startup, the Start menu and the desktop.

**macOS/Linux:** `pkill -f monitor.py`, and remove the `crontab` line if you added one.

**Android app:** long-press **Usage Monitor → App info → Uninstall**.

**Stop syncing from this computer:** delete `supabase_session.json` from the project folder.

**Delete your account and synced data:** sign in to the dashboard or the Android app, tap **Your data → Delete account**, and type DELETE. Your account and every reading are deleted immediately. Your Claude account isn't affected.

Then delete the project folder.
