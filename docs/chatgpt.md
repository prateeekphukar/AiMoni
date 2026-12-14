[← Back to the README](../README.md) · [All guides](README.md)

# Add your ChatGPT limits

The monitor can show your ChatGPT Plus or Pro 5-hour and weekly limits next to Claude's. It reads them the way it reads Claude's: with the login [Codex CLI](https://github.com/openai/codex) saves on your computer, using the same request as Codex's `/status`.

1. Install Node.js, then Codex CLI: `npm install -g @openai/codex`
2. Run `codex login` and sign in with your ChatGPT account.
3. Within 5 minutes, a **ChatGPT** section appears on the dashboard, in the history charts, and on your phone. Windows alerts work for it too.

Only the usage numbers and your plan name are saved; the ChatGPT login never leaves your computer. If the dashboard says the login has expired, run any `codex` command to refresh it. Like Claude's, this request isn't documented by OpenAI and could change.

> OpenAI doesn't offer "Sign in with OpenAI" to other apps, so you sign in to this app with Google or email, and connect ChatGPT on the computer as above.
