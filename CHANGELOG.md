# Changelog

What changed, newest first. Every release, with downloads and the full list of changes, is on the [releases page](https://github.com/prateeekphukar/AiMoni/releases).

## 1.10 and later

- Releases include the monitor for Windows, macOS and Linux (`UsageMonitor-pc.zip`), checksums (`SHA256SUMS.txt`) and notes listing what changed.
- The Android download is now `UsageMonitor.apk`. `ClaudeUsage.apk` is still attached, so old links work.
- README shortened to one page, with focused guides in [`docs/`](docs/README.md).
- Claude's limits are checked every 2 minutes instead of every minute.
- Windows alerts use the time zone saved with your quiet hours. Phone alerts name new weekly limits.
- Clearer messages when the Claude Code login is missing (macOS) or has expired.
- The monitor's saved files can't be left half-written, and only your user account can read them (macOS and Linux).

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
