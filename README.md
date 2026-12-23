<div align="center">

<img src="docs/banner.svg" alt="AiMoni: your Claude and ChatGPT 5-hour and weekly limits, on your phone and computer" width="100%">

[![Latest release](https://img.shields.io/github/v/release/prateeekphukar/AiMoni?label=release&style=flat-square&color=338ced)](https://github.com/prateeekphukar/AiMoni/releases/latest)
[![Checks](https://img.shields.io/github/actions/workflow/status/prateeekphukar/AiMoni/checks.yml?branch=main&label=checks&style=flat-square)](https://github.com/prateeekphukar/AiMoni/actions/workflows/checks.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-555?style=flat-square)](LICENSE)

**[Download](https://aimoni.dpdns.org/download.html)** · **[Open the dashboard](https://aimoni.dpdns.org/app/)** · **[Guides](docs/README.md)** · **[Help](docs/troubleshooting.md)** · **[Blog](https://blog.aimoni.dpdns.org/)** · **[Status](https://status.aimoni.dpdns.org/)**

<img src="docs/demo.gif" alt="The dashboard on a phone, with demo data: Claude and ChatGPT 5-hour and weekly limits filling in, then the 24-hour history charts and the weekly patterns with an hour-by-day heatmap" width="320">

</div>

AiMoni shows how much of your **Claude** plan you've used, and optionally your **ChatGPT** plan: each 5-hour and weekly limit, when it resets, and whether you'll run out first. It works on Android (with a widget and alerts), iPhone, Windows, macOS, Linux and any browser. Free and open source.

> [!NOTE]
> An independent project, not made by or affiliated with Anthropic or OpenAI.

## What you get

- **Every limit at a glance:** the 5-hour window and weekly limits, including Opus, Sonnet and extra usage when your plan has them.
- **A pace forecast:** *"At this pace you'll hit the limit in ~1h 10m"*, before it happens.
- **History:** 24-hour and 7-day charts, kept in your own account.
- **Patterns:** how many 5-hour windows you used this week, how often you reached 90%, and the hours you use it most.
- **Alerts** at 80% and 95%, and when a limit resets, on Android and Windows.
- **An Android widget** with Claude and ChatGPT side by side.
- **Claude's service status**, so you know whether it's you or Claude.
- **Private by design:** your Claude and ChatGPT logins never leave your computer. Each account sees only its own data.

## Get started

A small program on your computer reads your usage with the Claude Code login already there, and saves the numbers to your account. Your phone signs in to the same account to show them.

1. **On your computer**, install the monitor: [Windows](docs/setup-windows.md) (about 5 minutes, one command) or [macOS and Linux](docs/setup-mac-linux.md). You need a Claude Pro or Max plan and Claude Code logged in.
2. **Sign in** in the monitor's window, with Google, GitHub or email.
3. **On your phone**, install the [Android app](https://github.com/prateeekphukar/AiMoni/releases/latest) or add the [dashboard](https://aimoni.dpdns.org/app/) to your iPhone's home screen, and sign in with the same account. See [Phones and other devices](docs/phone.md).

Optional: [add your ChatGPT limits](docs/chatgpt.md).

<details>
<summary><b>Windows, in short</b></summary>

In PowerShell, log in to Claude Code once, then install:

```powershell
irm https://claude.ai/install.ps1 | iex        # then run: claude, log in, type /exit
irm https://raw.githubusercontent.com/prateeekphukar/AiMoni/main/install.ps1 | iex
```

Run the second line again any time to update.

</details>

## Guides

| | |
|---|---|
| [Reading the dashboard](docs/using-the-dashboard.md) | What the bars, ticks and pace lines mean, and tips for planning around your limits |
| [How it works](docs/how-it-works.md) | Where the numbers come from, what's stored, privacy and security |
| [Troubleshooting](docs/troubleshooting.md) | Error messages and what to do about them |
| [Self-hosting and settings](docs/self-hosting.md) | Docker, Anthropic API spend, settings |
| [Project owner setup](docs/owner-setup.md) | Sign-in providers and emails, for running your own copy |
| [Stop or uninstall](docs/uninstall.md) | Remove it from your computer and phone, or delete your account |
| [Changelog](CHANGELOG.md) | What changed in each version |

## Privacy

Your Claude and ChatGPT logins stay on your computer and are only used to read your usage. Only the numbers are saved, to a database where each account can read only its own rows. No ads, and no analytics or tracking in the apps or dashboard (the public website asks before using Microsoft Clarity). You can download or delete your data at any time from the dashboard. Read the [privacy policy](https://aimoni.dpdns.org/privacy.html) and [terms](https://aimoni.dpdns.org/terms.html).

## Support

It's free and always will be. If it saves you from a surprise limit, you can [buy me a coffee](https://www.buymeacoffee.com/peedeefff), or star the repo. Bugs and ideas are welcome as [issues](https://github.com/prateeekphukar/AiMoni/issues), or send a message with the [contact form](https://aimoni.dpdns.org/contact.html).

## License

[MIT](LICENSE). The monitor reads usage endpoints that Anthropic and OpenAI don't document, so they may change without notice.
