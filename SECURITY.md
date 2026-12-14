# Security

## Reporting a problem

Report it privately through [GitHub's security advisories](https://github.com/prateeekphukar/claude-usage-monitor/security/advisories/new), not in a public issue. You'll get an answer within a week.

## What Usage Monitor keeps where

- **Your Claude Code and Codex logins stay on your computer.** The monitor reads them to ask Anthropic and OpenAI for your usage, and never sends them anywhere else.
- **Your account** (Supabase) holds only your email, the usage percentages and reset times, the name of the computer that saved them, your alert settings, and, if you turn on browser or iPhone alerts, that device's push address. Row-level security means each account can read only its own rows.
- **The local dashboard** (`127.0.0.1:8765`) listens only on your own computer.
- **Releases** come with `SHA256SUMS.txt`, and the one-line Windows installer refuses a download whose checksum doesn't match.

See [How it works](docs/how-it-works.md) and the [privacy policy](https://prateeekphukar.github.io/claude-usage-monitor/privacy.html) for more.
