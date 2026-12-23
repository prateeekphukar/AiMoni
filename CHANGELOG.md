# Changelog

What changed, newest first. Every release, with downloads and the full list of changes, is on the [releases page](https://github.com/prateeekphukar/AiMoni/releases).

## 1.21: maintenance

- No changes to the app. The Docker image passes its start-up test again, and the tools that build and publish AiMoni are up to date.
- Release notes now list what changed in the app first, with maintenance folded away below, and start with a direct link to the Android app.

## 1.18 to 1.19: AiMoni

- New name: **AiMoni** (was Usage Monitor). The code moved to [github.com/prateeekphukar/AiMoni](https://github.com/prateeekphukar/AiMoni); old links forward there.
- The app, the computer monitor, the website and the emails all use the new name. Updates install over the previous version as before, and you stay signed in.

## 1.16 to 1.17: a new address

- The website moved to [aimoni.dpdns.org](https://aimoni.dpdns.org). The old address forwards there, and the app trusts both.
- A landing page at the home address. The dashboard is now at [/app/](https://aimoni.dpdns.org/app/).

## 1.11 to 1.15: alerts you choose, and deeper history

- **Alerts:** choose the levels and quiet hours on the dashboard. Windows, Android, iPhone and browser alerts all follow them.
- **History:** 30 days with each day's peak, this week against last week in Patterns, your busiest day, and a CSV download.
- **Dashboard:** a setup checklist for new accounts, what to check when your computer goes quiet, a **?** explainer on every limit, and which computer saved the numbers.
- **Android widget:** follows light and dark mode, has a small size, and refreshes when you open the app.
- **Windows:** one-line install and update. It downloads the latest release, checks its checksum, installs Python if needed, and keeps your sign-in and history.

## 1.10

- Usage readings older than 180 days are now deleted automatically. Before, they were kept until you deleted your account. To keep older history, use **Your data → Download my data**.
- Releases include the monitor for Windows, macOS and Linux (`UsageMonitor-pc.zip`), checksums (`SHA256SUMS.txt`) and notes listing what changed.
- The Android download is now `UsageMonitor.apk`. `ClaudeUsage.apk` is still attached, so old links work.
- README shortened to one page, with focused guides in [`docs/`](docs/README.md).

## 1.9: Usage Monitor

- New name and icon: two gauges, Claude outside and ChatGPT inside.
- **Patterns:** 5-hour windows used this week, average peak, windows that reached 90%, weekly limit used a day, and an hour-by-day heatmap.
- **Android widget:** a ChatGPT column beside Claude's. Phone alerts cover ChatGPT too.
- **Windows:** alerts show as Usage Monitor with its icon. The installer replaces the old Claude Usage shortcuts.
- Charts, heatmap and logo animate when they come into view. All motion is off when your device asks for reduced motion.

## 1.8: ChatGPT limits and a calmer design

- ChatGPT 5-hour and weekly limits next to Claude's, read from the Codex CLI login on your computer.
- Separate 5-hour and weekly history charts. Over 7 days, each 5-hour window shows as one bar at its highest point.
- Redesigned dashboard, download page and emails. Continue with Google on the sign-in page.
- The Docker image is built for x86 and ARM, tested before publishing, and runs read-only.

## 1.6 to 1.7: saved every 5 minutes

- The computer saves a reading to your account every 5 minutes. The website and app show when it was saved, and refresh when you ask.
- Download page for every platform. Docker image for self-hosting.
- Privacy policy, terms, data download and account deletion in the app.
- Every release is signed with the same key, so updates install over the previous version.

## 1.1 to 1.5: first releases

- The monitor: 5-hour and weekly limits, pace forecast, Claude service status, Anthropic API spend.
- Sync through your own account, with sign-in on the web, iPhone, Android and the computer.
- Android app with a home-screen widget and limit alerts. Windows app with notifications.
- Usage history, pull to refresh, offline support.
