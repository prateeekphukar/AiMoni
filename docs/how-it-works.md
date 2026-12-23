[← Back to the README](../README.md) · [All guides](README.md)

# How it works

<p align="center"><img src="how-it-works.svg" alt="Your PC asks Anthropic for your usage every 2 minutes, sends only the numbers to Supabase, and your phone signs in to read them. Your Claude login stays on your PC." width="100%"></p>

**Where the numbers come from:** Claude Code saves a sign-in token on your computer when you log in (in `~/.claude/.credentials.json`, or the Keychain on macOS). Every 2 minutes, the monitor uses it to ask Anthropic for your usage, the same request behind Claude Code's `/usage`:

```http
GET https://api.anthropic.com/api/oauth/usage
Authorization: Bearer <Claude Code's token>
anthropic-beta: oauth-2025-04-20
```

Anthropic answers with each limit's percentage and reset time:

```json
{ "five_hour": { "utilization": 34.0, "resets_at": "2026-12-14T06:03:00+00:00" },
  "seven_day": { "utilization": 41.0, "resets_at": "2026-12-17T01:51:00+00:00" } }
```

The pace forecast, history and alerts are worked out from those numbers. Only the numbers go to Supabase, never the token. Anthropic doesn't document this endpoint, so it may change without notice.

<details>
<summary><b>What's in this repo</b></summary>
<br>

- `monitor.py` uses Python's standard library only, so there's nothing to `pip install`. Every 2 minutes it fetches your usage, serves the dashboard on port 8765, and saves the numbers to Supabase with your dashboard sign-in.
- `android/` is the Android app. It shows the hosted dashboard; a background job reads Supabase every 15 minutes to update the widget and send alerts. GitHub Actions builds it and publishes `UsageMonitor.apk`, the PC monitor (`UsageMonitor-pc.zip`) and checksums to Releases whenever the apps change (`.github/workflows/android.yml`).
- `sw.js` caches the dashboard so it opens offline; the page keeps your last numbers in the browser.
- `index.html` is the whole dashboard. When it's opened from `localhost` it reads the monitor directly, and its **Sync to your phone** buttons sign the monitor in. Anywhere else, you sign in and it reads your rows from Supabase. Google, Apple and GitHub sign-in go through Supabase Auth.
- `supabase/schema.sql` creates the tables, security rules, history function and the daily job that deletes readings older than 180 days.
- `tests/` checks the monitor (alerts, rate limits, and that only this computer's dashboard can use it). Run `python -m unittest discover tests`. GitHub Actions runs them on Windows and Linux on every change (`.github/workflows/checks.yml`).
- **Security:** the monitor only answers this computer (`127.0.0.1`), and refuses requests that use any other host name, so websites can't read it. Your Claude login never leaves your computer; only the numbers are sent to Supabase.
- <a id="host-your-own-copy"></a>**Hosting your own copy, with your own database:**
  1. Create a free project at [supabase.com](https://supabase.com) and run `supabase/schema.sql` in its **SQL Editor**.
  2. Fork this repo. Put your project's URL and **publishable** key in `index.html` (`SB_URL`, `SB_KEY`), `monitor.py` (or the `SUPABASE_URL` / `SUPABASE_KEY` settings) and `android/.../Usage.kt`. Replace `aimoni.dpdns.org` with your own address (your GitHub Pages address works too).
  3. Enable **Settings → Pages → Source: GitHub Actions** (`.github/workflows/pages.yml` builds and publishes the site), and set `PAGES_URL=https://<you>.github.io/AiMoni/app/`.
  4. In Supabase, set **Authentication → URL Configuration → Site URL** to that address, and follow [Project owner: turn on…](owner-setup.md) with your own project's callback URL.

</details>

## Your data in Supabase

Each reading is stored in Supabase, a hosted Postgres database:

| Table | What's in it | How often |
|---|---|---|
| `usage_latest` | One row per account: the current snapshot (all limits, reset times, API spend, service status) | Overwritten every 5 minutes |
| `usage_readings` | Every reading: 5-hour %, weekly %, Opus and Sonnet weekly %, reset times, and the full raw usage response | One row every 5 minutes |

Readings older than 180 days are deleted by a daily job in the database (`trim-usage-readings`, run by `pg_cron`) and can't be recovered. At about 300 rows, roughly 100 KB, a day, an account levels off near 18 MB. To keep older history, download it first (see below). The chart shows the last 24 hours or 7 days.

**Who can see it:** row-level security limits every account to its own rows. Nobody else who signs in can read or change your data. The project owner can see everything in the Supabase dashboard.

**Usage per person (project owner):** every row has the `user_id` of the account that recorded it. In the **SQL Editor**:

```sql
-- Everyone's latest numbers, with how they signed in
select u.email, u.raw_app_meta_data->>'provider' as signed_in_with, l.updated_at,
       l.data->'subscription'->'five_hour'->>'utilization' as five_hour_pct,
       l.data->'subscription'->'seven_day'->>'utilization' as weekly_pct
from usage_latest l join auth.users u on u.id = l.user_id
order by l.updated_at desc;

-- One person's history (the last 180 days)
select r.recorded_at, r.five_hour, r.seven_day
from usage_readings r join auth.users u on u.id = r.user_id
where u.email = 'someone@example.com'
order by r.recorded_at desc;
```

**Looking at or exporting your data:**
- *Project owner:* in the [Supabase dashboard](https://supabase.com/dashboard), open the project → **Table Editor** → `usage_readings`, then **Export → CSV**. Or run SQL in the **SQL Editor**, for example: `select recorded_at, five_hour, seven_day from usage_readings order by recorded_at desc;`
- *Everyone:* sign in to the dashboard or the Android app, tap **Your data** at the bottom, then **Download my data**. You get every stored reading as a JSON file.

> **The hosted dashboard stores everyone's data in one Supabase project, owned by this repo's author.** If you'd rather keep your data in your own database, host your own copy (see [Hosting your own copy](#host-your-own-copy) under **What's in this repo** above).

## Privacy and security

Read the full [privacy policy](https://aimoni.dpdns.org/privacy.html) and [terms of use](https://aimoni.dpdns.org/terms.html). Store and platform compliance (Google Play, Apple, Google sign-in) is tracked in [docs/compliance.md](compliance.md).

- **Your Claude login never leaves your computer.** The monitor uses it to ask Anthropic for your usage, the same way Claude Code's `/usage` does. It is never uploaded or shown.
- **Only these numbers are synced to Supabase:** usage percentages, reset times, the raw usage response from Anthropic (percentages and reset times only), API spend if enabled, service status, and the time of each reading. Never a token.
- **Your dashboard account is separate from your Claude account.** With Google, Apple or GitHub, Supabase receives your email address and name from that service; it never sees that service's password. With email and password, the password is stored by Supabase, never by this project. Your computer keeps its sign-in in `supabase_session.json`, which git ignores.
- **Row-level security** means each account can only read and write its own rows.
- **The Android app** signs in to the same dashboard account and keeps its own session for the widget and alerts. It has no tracking and no access to your Claude login.
- **History** is also kept on your computer in `history.json` (7 days), so the local dashboard works without signing in.
- **The local dashboard only answers your own computer.** Other devices on your Wi‑Fi can't open it unless you turn that on with `HOST=0.0.0.0`, and websites can't read it.
- The hosted dashboard is a plain static page with no tracking. It talks to Supabase directly from your browser.
