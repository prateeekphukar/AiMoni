[← Back to the README](../README.md) · [All guides](README.md)

# Phones and other devices

## Sign in and sync

Each person signs in, so every reading is saved to **their own account** and only they can see it. Use **the same sign-in on your computer and your phones**, so your phone shows the usage your computer records.

**Ways to sign in:** **Continue with Google**, **Continue with Apple**, **Continue with GitHub**, or email and password. Only the options the project owner has turned on are shown.

### On your computer (once)

Open **http://localhost:8765**. Under **Sync to your phone**, tap **Continue with Google**, **Apple** or **GitHub** and sign in. You come back to the dashboard, which says **Signed in as you@example.com. Syncing has started.**

To use email and password instead, run this in the project folder:

```
python monitor.py login
```

Enter an email and a password (6+ characters). If you don't have an account yet, answer **y** to create one, click the confirmation link that arrives by email, then run `python monitor.py login` again.

### On your phone

Sign in with the same account in the Android app, or at https://aimoni.dpdns.org/app/ on any device.

- Each account only sees its own data. If your phone says **No usage yet**, you signed in with a different account than your computer.
- Signing in with Google and then with GitHub creates two separate accounts, unless both use the same email address.
- To sign out on a phone or browser, tap **Sign out** at the bottom of the dashboard. **Your data** next to it lets you download everything or delete your account. To sign the computer out, delete `supabase_session.json` from the project folder.

## Android app

The app shows the full dashboard, plus two things a web page can't do:

- **Home-screen widget:** your 5-hour and weekly usage, bars and reset times at a glance.
- **Limit alerts:** a notification when a limit passes **80%** and again at **95%**, and when a limit you'd used heavily **resets**.

### Install

1. Finish the computer setup above, including [Sign in and sync](#sign-in-and-sync). The app shows what your computer syncs.
2. On your phone, open the **[latest release](https://github.com/prateeekphukar/AiMoni/releases/latest)** and tap **UsageMonitor.apk** to download it.
3. Open the downloaded file. If Android asks, allow your browser to **install unknown apps**, then tap **Install**.
   The app isn't on the Play Store, which is why Android asks. If Play Protect warns about an unknown developer, tap **More details → Install anyway**.
4. Open **AiMoni** and allow notifications when asked.

### Sign in

Open the app and sign in with **the same account as your computer**. **Continue with Google**, **Apple** or **GitHub** opens a Chrome tab to sign in, then returns you to the app. (Google doesn't allow signing in inside an app's built-in browser, which is why it uses Chrome.) That's all: the dashboard, widget and alerts all use that sign-in, and you stay signed in.

### Add the widget

Long-press an empty spot on your home screen → **Widgets** → **AiMoni**, then drag one onto the home screen: **AiMoni** (bars, with ChatGPT when you've added it) or **AiMoni rings** (Claude's 5-hour and weekly limits as circles, with a ChatGPT one when there's room). Tap the widget to open the app.

### Updates

New versions appear on the [releases page](https://github.com/prateeekphukar/AiMoni/releases). Download the new APK and install it over the old one; you stay signed in. If Android says **App not installed**, see [Troubleshooting](troubleshooting.md).

> **Good to know**
> - Android limits background work, so the widget and alerts refresh **every 15 minutes**, not every 5 minutes. Open the app, or tap ↻ in it, to see the latest saved numbers.
> - Some phones (Xiaomi, Oppo, Vivo, OnePlus, Samsung) stop background apps to save battery. If the widget stops updating, set **AiMoni → Battery** to **Unrestricted** in your phone's settings.

## iPhone and iPad

Apple only allows apps from the App Store, which needs a paid developer account. Instead, the dashboard installs as a **home-screen web app**: it gets its own icon, opens full-screen without Safari's toolbars, and shows your last numbers when you're offline.

1. Do the computer setup above, including [Sign in and sync](#sign-in-and-sync).
2. On your iPhone, open https://aimoni.dpdns.org/app/ in **Safari**. Other browsers can't add web apps on older iOS versions.
3. Tap **Share** (the square with an arrow) → **Add to Home Screen** → **Add**.
4. Open it from the home screen and sign in with the same account as your computer.

The iPhone version shows the latest reading your computer saved, with the time it was saved; tap ↻ or pull down to get a newer one.

**Alerts on iPhone** (iOS 16.4 or later): open the app from your Home Screen, scroll to **Alerts** and tap **Turn on alerts on this device**, then **Allow**. You'll get a notification when a limit reaches one of your levels, and when it resets. The same works in Chrome, Edge and Firefox on any computer or Android phone.

## Alert levels and quiet hours

In **Alerts** on the dashboard, pick the levels you want to hear about (80% and 95% to start with) and, if you like, quiet hours. They apply everywhere: Windows notifications, the Android app and alerts on iPhone or in a browser. Alerts that come due in quiet hours are skipped, not saved for later.

## Other ways to open it on a phone

- **Android without the app:** open https://aimoni.dpdns.org/app/ in Chrome, sign in, and tap **⋮ → Add to Home screen**. You get the dashboard as an app icon, without the widget or alerts.
- **Home Wi‑Fi only, no sign-in:** off by default, because anyone on the same network could then see your usage. To turn it on, start the monitor with the setting `HOST=0.0.0.0`; it prints a `http://<computer-address>:8765` address to open on your phone, which must be on the **same Wi‑Fi**. On Windows, allow Python through the firewall on **Private networks** only. Use this only on a network you trust, never on public Wi‑Fi.
