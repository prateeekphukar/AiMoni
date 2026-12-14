# Contributing

Thanks for helping. Issues and pull requests are both welcome.

## How the project fits together

| Part | Where | Language |
|---|---|---|
| The computer program | `monitor.py` | Python 3.10+, standard library only |
| The dashboard (local, website, Android app) | `index.html`, `sw.js` | Plain HTML, CSS and JavaScript, no build step |
| The Android app and widget | `android/` | Kotlin |
| Alerts to phones and browsers | `supabase/functions/push` | TypeScript (Supabase Edge Function) |
| Database | `supabase/schema.sql` | SQL |

[How it works](docs/how-it-works.md) explains the flow.

## Running it

```
python monitor.py          # then open http://127.0.0.1:8765
```

## Tests

```
python -m unittest discover tests     # the computer program
node tests/dashboard.test.js          # the dashboard's pace, windows and patterns
cd android && gradle testReleaseUnitTest
```

Every push runs these, CodeQL and the Android build.

## A few rules

- **Logins never leave the computer.** Don't add anything that sends Claude or Codex tokens anywhere.
- **No new dependencies** for `monitor.py`; it has to run on a plain Python install.
- Keep the words plain: short sentences, no jargon, say what the person should do next.
- If you change `index.html`, bump `CACHE` in `sw.js` so installed copies update.
