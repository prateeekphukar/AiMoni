[← Back to the README](../README.md) · [All guides](README.md)

# Reading the dashboard

<p align="center"><img src="meter.svg" alt="How to read a meter: the colored fill is how much you've used, the tick is how much of the time window has passed, and the line below is your forecast. Blue below 75 percent, amber from 75, red from 90." width="760"></p>

- **The big number** is the share of your current 5-hour session used. The session starts with your first message and resets 5 hours later.
- **The bar color** shows how close you are: blue below 75%, amber from 75%, red from 90%. These are the same thresholds Anthropic uses.
- **The white tick on each bar** shows how much of the time window has passed. If the colored fill is to the left of the tick, you're using it more slowly than time is passing.
- **The pace line** under each bar says what that means:
  - ✓ **On pace:** at your current rate you won't run out before the reset.
  - **! At this pace you'll hit the limit in ~1h 10m:** you'll run out before the reset if you keep going at the same rate.
- **History** shows the last 24 hours, 7 days or, on your phone and the website, 30 days. Over 7 days, the 5-hour chart shows one bar per 5-hour window at its highest point; over 30 days, one bar per day. Drag across a chart to read exact values, or tap **Show as table**. Gaps are times your computer was off.
- **Patterns** sums up the last 7 days: how many 5-hour windows you used, your average peak, how many reached 90%, and how much of the weekly limit you use a day (14% a day lasts the whole week). Once there are two weeks of readings, each number also says how it compares with the week before. The heatmap shows which hours you use it most; outlined squares are hours your computer was off.
- **Tap ? next to a limit** for a short explanation of how it works.
- **Your data** at the bottom downloads everything as JSON, or your history as a spreadsheet (CSV) for Excel, Numbers or Google Sheets.
- **The badge at the top right** says **Live** when the numbers are fresh. If it shows **Updated 12m ago**, your computer has stopped sending updates; check that it's on and the monitor is running.
- **Claude services** collapses to one line when everything is up. It opens automatically during an outage. Tap it to see each service.

## Get the most out of it

**Set it up once, then forget it**
- Run `install-startup.ps1` on Windows so the monitor starts with your computer. Nothing to remember.
- Set your computer **not to sleep while plugged in** (Windows: **Settings → System → Power**). The phone can only show what the computer fetches.
- Put the **widget** on your main home screen. A glance replaces opening Claude to check `/usage`.

**Plan your work around the limits**
- **Before a big task**, check the 5-hour figure. If it's above about 70% and resets within the hour, wait for the reset and start fresh rather than running out halfway.
- **Watch the pace line, not just the number.** 60% with ✓ *On pace* is fine; 40% with **! hit the limit in ~1h** means slow down or switch to a lighter model now.
- **Your first message starts the 5-hour window.** If you know a long session is coming at 2 pm, sending a quick message around 11 am means the window resets at 4 pm, in the middle of your session, giving you a second allowance.
- **Use the 7-day history** to learn your patterns: which days you hit limits, and whether the weekly limit or the 5-hour one stops you first. If the weekly limit is the one that runs out, spread heavy work across the week; if it's the 5-hour one, split long sessions in two.
- **Leave alerts on.** The 80% alert is your cue to wrap up or save context. The *limit has reset* alert tells you when you can start again without checking.

**Before blaming your limits**, check **Claude services** at the bottom. If Claude is slow or failing during an incident, it's the service, not your usage.
