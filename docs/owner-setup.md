[← Back to the README](../README.md) · [All guides](README.md)

# Project owner setup

Only the owner of the Supabase project needs to do this, once. Each button appears on the login page by itself as soon as its provider is turned on. All three need your project's **callback URL**. Find it in the Supabase dashboard under **Authentication → Sign In / Providers**, in any provider's settings. It looks like this, with your project's ID in place of `YOUR-PROJECT`:

```
https://YOUR-PROJECT.supabase.co/auth/v1/callback
```

<details>
<summary><b>1. Allow the return addresses</b></summary>
<br>

In the [Supabase dashboard](https://supabase.com/dashboard), open the project → **Authentication → URL Configuration**:
- **Site URL:** `https://aimoni.dpdns.org/`
- **Redirect URLs:** add all four:
  - `https://aimoni.dpdns.org/**` (web, iPhone, and the **Email confirmed** page; `**` allows every page of the site)
  - `https://prateeekphukar.github.io/claude-usage-monitor/**` (keep it: older Android apps and links still start there)
  - `http://localhost:8765/` (signing in the computer)
  - `claudeusage://auth` (the Android app)

</details>

<details>
<summary><b>2. GitHub</b> · free, about 2 minutes</summary>
<br>

1. Go to [github.com/settings/developers](https://github.com/settings/developers) → **OAuth Apps → New OAuth App**.
2. **Homepage URL:** the dashboard address. **Authorization callback URL:** the Supabase callback URL above. Register it.
3. Copy the **Client ID** (it starts with `Ov23li`, not your email), then **Generate a new client secret** and copy it with the copy icon. GitHub shows it only once.
4. In Supabase: **Authentication → Sign In / Providers → GitHub**: turn it on, paste both, and save.

</details>

<details>
<summary><b>3. Google</b> · free, about 10 minutes</summary>
<br>

1. In [Google Cloud Console](https://console.cloud.google.com), create a project (or pick one).
2. **APIs & Services → OAuth consent screen**: choose **External**, enter the app name and your email, and publish it.
3. **APIs & Services → Credentials → Create credentials → OAuth client ID** → **Web application**. Under **Authorized redirect URIs**, add the Supabase callback URL.
4. Copy the **Client ID** and **Client secret** into Supabase: **Authentication → Sign In / Providers → Google**, turn it on, and save.

</details>

<details>
<summary><b>4. Apple</b> · needs the Apple Developer Program, $99/year</summary>
<br>

You need a membership of the [Apple Developer Program](https://developer.apple.com/programs/).

1. In [Certificates, Identifiers & Profiles](https://developer.apple.com/account/resources/identifiers/list), create an **App ID** with **Sign in with Apple** turned on.
2. Create a **Services ID**. Its identifier is your client ID. Turn on **Sign in with Apple** for it; set the domain to `YOUR-PROJECT.supabase.co` and the return URL to the Supabase callback URL.
3. Create a **Key** with **Sign in with Apple**, and download the `.p8` file.
4. In Supabase: **Authentication → Sign In / Providers → Apple**: turn it on, and enter the Services ID and the secret made from your key, following [Supabase's Apple guide](https://supabase.com/docs/guides/auth/social-login/auth-apple). Apple's secret expires every 6 months; make a new one before then.

</details>

> Supabase's own guides, with screenshots: [GitHub](https://supabase.com/docs/guides/auth/social-login/auth-github), [Google](https://supabase.com/docs/guides/auth/social-login/auth-google), [Apple](https://supabase.com/docs/guides/auth/social-login/auth-apple).

<details>
<summary><b>5. Branded emails</b> · free, about 3 minutes</summary>
<br>

The confirmation and password-reset emails Supabase sends are plain by default. This repo has branded ones in [`supabase/email-templates/`](../supabase/email-templates/).

1. In Supabase: **Authentication → Emails** (or **Email Templates**).
2. **Confirm signup:** set the subject to `Confirm your email for Usage Monitor`, and paste the whole of [`confirm-signup.html`](../supabase/email-templates/confirm-signup.html) as the body.
3. **Reset password:** set the subject to `Reset your Usage Monitor password`, and paste [`reset-password.html`](../supabase/email-templates/reset-password.html).
4. Save, then create a test account to see it.

After confirming, people land on an **Email confirmed** page that takes them to sign in after 10 seconds (or straight away with **Sign in now**). For that page to be allowed, add the `/**` redirect URL in step 1.

> Supabase only lets you edit the templates once emails go through your own mail server. Its built-in sender is for testing and sends only a few emails an hour.
>
> **Without your own domain, use Gmail.** Create a Gmail account for the app, turn on 2-Step Verification, create an **App password**, then in **Authentication → Emails → SMTP Settings** enter host `smtp.gmail.com`, port `465`, and the Gmail address as both sender and username, with the app password. Gmail sends about 500 emails a day. Resend and several others refuse free domains such as `*.dpdns.org`.

</details>
