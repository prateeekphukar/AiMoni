package io.github.prateeekphukar.claudeusage

import android.Manifest
import android.annotation.SuppressLint
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.content.res.Configuration
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.webkit.JavascriptInterface
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import androidx.browser.customtabs.CustomTabsIntent
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat

/** Shows the hosted dashboard. When you sign in there, the page gives the app its own session for the widget and alerts. */
class MainActivity : Activity() {
    private lateinit var web: WebView

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val night = resources.configuration.uiMode and Configuration.UI_MODE_NIGHT_MASK == Configuration.UI_MODE_NIGHT_YES
        val root = FrameLayout(this).apply { setBackgroundColor(if (night) 0xFF0B0B0B.toInt() else 0xFFF9F9F9.toInt()) }
        web = WebView(this).apply { setBackgroundColor(if (night) 0xFF0B0B0B.toInt() else 0xFFF9F9F9.toInt()) }
        root.addView(web)
        setContentView(root)

        // Draw edge to edge, but keep the page clear of the status and navigation bars.
        WindowCompat.setDecorFitsSystemWindows(window, false)
        WindowCompat.getInsetsController(window, root).apply {
            isAppearanceLightStatusBars = !night
            isAppearanceLightNavigationBars = !night
        }
        ViewCompat.setOnApplyWindowInsetsListener(root) { v, insets ->
            val i = insets.getInsets(WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout())
            v.setPadding(i.left, i.top, i.right, i.bottom)
            WindowInsetsCompat.CONSUMED
        }

        web.settings.javaScriptEnabled = true
        web.settings.domStorageEnabled = true
        web.addJavascriptInterface(Bridge(), "AndroidApp")
        web.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView, req: WebResourceRequest): Boolean {
                val u = req.url
                if (u.host == "prateeekphukar.github.io" && u.path.orEmpty().startsWith("/claude-usage-monitor")) return false
                startActivity(Intent(Intent.ACTION_VIEW, u))  // other links open in the browser
                return true
            }
        }
        if (savedInstanceState != null) web.restoreState(savedInstanceState) else web.loadUrl(startUrl(intent))

        if (Build.VERSION.SDK_INT >= 33 &&
            checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED)
            requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 1)
        Alerts.createChannel(this)
        UsageWorker.schedule(this)
    }

    // Pause the page while the app is in the background: it stops polling every minute, which saves battery.
    // Coming back fires the page's visibility change, which refreshes the numbers straight away.
    override fun onResume() {
        super.onResume()
        web.onResume()
        web.resumeTimers()
    }

    override fun onPause() {
        web.onPause()
        web.pauseTimers()
        super.onPause()
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        if (intent.data != null) web.loadUrl(startUrl(intent))
    }

    override fun onStop() {
        super.onStop()
        UsageWidget.updateAll(this)
    }

    override fun onDestroy() {
        web.destroy()
        super.onDestroy()
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        web.saveState(outState)
    }

    @Deprecated("Still called when predictive back isn't enabled")
    override fun onBackPressed() {
        if (web.canGoBack()) web.goBack() else @Suppress("DEPRECATION") super.onBackPressed()
    }

    /**
     * Opens links to the site (such as an email confirmation link) inside the app. A sign-in coming back from
     * Google, Apple or GitHub (claudeusage://auth#access_token=...) is handed to the page, which keeps it.
     */
    private fun startUrl(i: Intent?): String {
        val u = i?.data ?: return UsageRepo.SITE
        // A new query value makes the WebView load the page afresh, even if only the #fragment differs.
        val fresh = "?t=" + System.currentTimeMillis()
        return when {
            u.scheme == "claudeusage" -> UsageRepo.SITE + fresh + "#" + (u.encodedFragment ?: u.encodedQuery ?: "")
            u.host == "prateeekphukar.github.io" ->
                u.buildUpon().appendQueryParameter("t", System.currentTimeMillis().toString()).build().toString()
            else -> UsageRepo.SITE
        }
    }

    /** Called by the page. The app keeps its own Supabase session for the widget and alerts. */
    inner class Bridge {
        @JavascriptInterface
        fun setSession(refreshToken: String) {
            UsageRepo.saveSession(this@MainActivity, refreshToken)
            UsageWorker.runNow(this@MainActivity)
        }

        @JavascriptInterface
        fun hasSession(): Boolean = UsageRepo.signedIn(this@MainActivity)

        /** A short-lived token for the page: "" when signed out, "!" when Supabase can't be reached. */
        @JavascriptInterface
        fun accessToken(): String = try {
            UsageRepo.accessToken(this@MainActivity)
        } catch (e: SignedOutException) {
            ""
        } catch (e: Exception) {
            "!"
        }

        /** Google doesn't allow sign-in inside an app's web view, so sign-in opens in a Chrome tab. */
        @JavascriptInterface
        fun oauth(provider: String) {
            if (provider !in setOf("google", "apple", "github")) return
            val url = Uri.parse("${UsageRepo.SB_URL}/auth/v1/authorize?provider=$provider&redirect_to=" +
                Uri.encode("claudeusage://auth"))
            runOnUiThread { CustomTabsIntent.Builder().build().launchUrl(this@MainActivity, url) }
        }

        @JavascriptInterface
        fun signOut() {
            UsageRepo.signOut(this@MainActivity)
            UsageWidget.updateAll(this@MainActivity)
        }
    }
}
