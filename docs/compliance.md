# Store and platform compliance

Where AiMoni stands against Google Play, Apple, Google sign-in and privacy-law requirements, and the
answers to paste into the store forms. Last checked: 14 December 2026.

**Public URLs**
- Privacy policy: https://aimoni.dpdns.org/privacy.html
- Terms of use: https://aimoni.dpdns.org/terms.html
- Account deletion (web): https://aimoni.dpdns.org/privacy.html#delete
- Support: https://github.com/prateeekphukar/AiMoni/issues

---

## Status

| Requirement | Who asks for it | Status |
|---|---|---|
| Privacy policy at a public URL, linked in the app | Google Play, Apple, Google sign-in | ✅ `privacy.html`, linked in every screen's footer |
| Terms of use | Google sign-in consent screen | ✅ `terms.html` |
| Delete your account **inside the app** | Google Play (account deletion policy), Apple 5.1.1(v) | ✅ **Your data → Delete account** |
| Delete your account **on the web**, without the app | Google Play | ✅ the web dashboard has the same option; `privacy.html#delete` explains it, with a fallback by request |
| Old data deleted automatically | GDPR, India DPDP Act (storage limitation) | ✅ usage readings are deleted after 180 days by a daily database job (`supabase/schema.sql`); `privacy.html` says so |
| Export your data | GDPR, India DPDP Act | ✅ **Your data → Download my data** (JSON) |
| Target the latest Android API level | Google Play target API policy | ✅ `targetSdk 36` |
| Back gesture works with predictive back | Android 16 (API 36) | ✅ `OnBackInvokedCallback` |
| Edge-to-edge layout | Android 15+ | ✅ |
| Notification permission asked at runtime | Android 13+ | ✅ `POST_NOTIFICATIONS` |
| No sign-in inside an embedded web view | Google sign-in policy | ✅ Google, Apple and GitHub open in a Chrome Custom Tab |
| Sign in with Apple offered when other social logins are | Apple 4.8 | ✅ shown first, same size as the others |
| Sign-in buttons follow Google's and Apple's branding | Google, Apple | ✅ official logos, "Continue with …" wording |
| Sign-in tokens not backed up to the cloud or copied to a new phone | Play security best practice | ✅ `allowBackup=false` + `data_extraction_rules.xml` |
| Native bridge only callable by the app's own page | Play WebView security | ✅ every bridge call checks the page is the app's own site |
| HTTPS only, no cleartext traffic | Play, Apple ATS | ✅ |
| No ads, analytics, trackers or third-party scripts in the app and dashboard | Data safety / privacy labels | ✅ The public website pages (home, blog, status, contact, policies) load Microsoft Clarity only after the visitor taps Allow; `site.js` never loads it on `/app/` or `app.` |
| Row-level security on all user data | Good practice | ✅ Supabase security advisor: no issues |
| Release signed with a permanent key | Google Play | ✅ since v1.6 (RSA 4096, valid until 2054); key in GitHub secrets, backup in `signing/` |
| App bundle (AAB) instead of APK | Google Play uploads | ✅ every release includes `ClaudeUsage.aab` |
| App name uses another company's trademark | Play impersonation & IP policy, Apple 5.2.1 | ⚠️ **risk**: see "What's left" |
| Reads Claude usage through Claude Code's login | Anthropic's terms | ⚠️ **risk**: see "What's left" |

---

## Google Play: Data safety form

**Does your app collect or share any of the required user data types?** Yes.
**Is all of the user data collected by your app encrypted in transit?** Yes.
**Do you provide a way for users to request that their data is deleted?** Yes: in the app, and at the web URL above.

| Data type | Collected | Shared | Optional? | Purpose |
|---|---|---|---|---|
| Personal info → **Email address** | Yes | No | Required to sign in | Account management |
| Personal info → **Name** | Yes (only with Google, Apple or GitHub sign-in) | No | Optional (email sign-in has none) | Account management |
| Personal info → **User IDs** | Yes | No | Required | Account management |
| App activity → **Other user-generated content** (usage readings) | Yes | No | Required | App functionality |

Not collected: location, financial info, health, messages, photos, files, contacts, calendar, web history, device or other IDs, crash logs, diagnostics.
Data is not used for advertising or marketing, and not sold.

## Google Play: other forms

- **App access:** sign-in is required. Give reviewers a test account (email + password) whose PC is syncing, or explain that the app shows usage recorded by the user's own computer.
- **Ads:** no ads.
- **Content rating (IARC):** utility; no violence, sexual content, gambling or user-to-user communication → rated Everyone / 3+.
- **Target audience:** 18 and over (a Claude subscription requires it).
- **Permissions:** `INTERNET`, `ACCESS_NETWORK_STATE`, `POST_NOTIFICATIONS`. None need a declaration form.
- **Developer verification:** Google is rolling out mandatory developer verification for Android apps, including ones installed outside Play (sideloaded APKs like the GitHub releases). Register in the Android Developer Console before it reaches your country.

## Apple

The iPhone version is a home-screen web app, not an App Store app, so App Review doesn't apply. Notes if it's ever published:
- **4.2 Minimum functionality:** a plain web-view wrapper is likely to be rejected. It would need native features (a widget, notifications).
- **5.1.1(v) Account deletion:** ✅ in the app.
- **4.8 Login services:** ✅ Sign in with Apple is offered.
- **App privacy labels:** Contact info → Email address, Name; Identifiers → User ID; User content → Other user content. All "linked to the user", none "used to track".
- **Sign in with Apple on the web** needs the Apple Developer Program ($99/year) for the Services ID.

## Google sign-in (OAuth consent screen)

- **App name:** must not suggest it's made by Google or another company: see the trademark risk below.
- **App home page:** https://aimoni.dpdns.org/
- **Privacy policy / Terms:** the URLs at the top.
- **Authorized domains:** `supabase.co` and `aimoni.dpdns.org`. To show a logo, Google verifies the app; verify ownership of `aimoni.dpdns.org` in Google Search Console first (upload its HTML file to the repo root).
- **Scopes:** `openid`, `email`, `profile` only (non-sensitive), so no security assessment is needed.

---

## What's left (needs the owner)

1. **Back up the signing key.** It's in the gitignored `signing/` folder (`release.p12` and `keystore-password.txt`) and in the GitHub secrets. Copy the folder somewhere safe, such as a password manager: if it's lost, the app can never be updated. On Play, also enrol in Play App Signing.
2. **App name and trademark.** "Claude" is Anthropic's trademark. Store reviewers can reject names that look like they're from the trademark owner. A descriptive name such as *"AiMoni for Claude"* (with "unofficial" in the description) is the usual safe pattern. Renaming changes the app name, icon label, page titles and store listing.
3. **Anthropic's terms.** The PC monitor reads usage with Claude Code's saved login, through an endpoint Anthropic doesn't document. It only reads usage (no chats, no model calls), but Anthropic could treat use of that login outside Claude Code as against its terms, or change the endpoint. Read Anthropic's current consumer terms before promoting the app widely.

