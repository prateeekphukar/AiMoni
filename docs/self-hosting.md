[← Back to the README](../README.md) · [All guides](README.md)

# Self-hosting and settings

## Self-host the website with Docker

The dashboard website is published as a container image. It runs as a non-root user and holds only the public website files:

```bash
docker run -d --name claude-usage -p 8080:8080 --restart unless-stopped ghcr.io/prateeekphukar/claude-usage-monitor:latest
```

Open http://localhost:8080 and sign in. Or, from a copy of this repo, `docker compose up -d` runs it read-only with all extra permissions dropped (see [`docker-compose.yml`](../docker-compose.yml)). Images are built for x86 and ARM (Raspberry Pi, Apple silicon servers). To let sign-in links come back to your server, add its address (ending in `/**`) to Supabase's **Redirect URLs**. A new image is published automatically whenever the website changes (`.github/workflows/docker.yml`).

## Anthropic API spend (optional)

If your organization uses the Anthropic API, the dashboard can show this month's API spend.

1. In the [Claude Console](https://console.anthropic.com), go to **Settings → Admin keys** and create a key. Only organization admins can do this.
2. Save it for the monitor:
   - Windows: `setx ANTHROPIC_ADMIN_KEY "sk-ant-admin..."`
   - macOS/Linux: add `export ANTHROPIC_ADMIN_KEY="sk-ant-admin..."` to `~/.bashrc` or `~/.zshrc`.
3. Restart the monitor (see [Stop or uninstall](uninstall.md), then start it again).

The admin key stays on your computer. Only the dollar total is shown and synced.

## Settings

All settings are optional environment variables.

| Variable | Default | What it does |
|---|---|---|
| `PORT` | `8765` | Port for the local dashboard |
| `HOST` | `127.0.0.1` | `0.0.0.0` lets phones on your Wi‑Fi open the dashboard without sign-in. Only on a network you trust. |
| `SUPABASE_URL` | this project's Supabase | Your own Supabase project's URL (see [Host your own copy](how-it-works.md#host-your-own-copy)) |
| `SUPABASE_KEY` | this project's publishable key | Your own Supabase project's **publishable** key, never the secret one |
| `ANTHROPIC_ADMIN_KEY` | none | Shows Anthropic API spend |
| `CLAUDE_CREDENTIALS` | `~/.claude/.credentials.json` | Where Claude Code's login file is |
| `CODEX_HOME` | `~/.codex` | The folder with Codex CLI's login file, `auth.json` |
| `PAGES_URL` | the hosted dashboard | The dashboard address shown when you run `python monitor.py login` |

The Windows installer has one more. Set it before you run the install command, and again each time you update:

| Variable | Default | What it does |
|---|---|---|
| `USAGE_MONITOR_DIR` | `%LOCALAPPDATA%\UsageMonitor` | The folder the monitor is installed in |
