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
import android.graphics.Bitmap
import android.webkit.JavascriptInterface
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import android.widget.Toast
import android.window.OnBackInvokedDispatcher
import androidx.browser.customtabs.CustomTabsIntent
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat

/** Shows the hosted dashboard. When you sign in there, the page gives the app its own session for the widget and alerts. */
class MainActivity : Activity() {
    private lateinit var web: WebView

    /** True only while the app's own dashboard is showing: the bridge refuses calls from any other page. */
    @Volatile private var trusted = false
    private fun isOwnPage(url: String?): Boolean {
        val u = Uri.parse(url ?: return false)
        return u.scheme == "https" && (u.host == SITE_HOST || u.host == OLD_HOST && u.path.orEmpty().startsWith(OLD_PATH))
    }

    /** "Download my data": the file waiting for the user to pick where to save it. */
    private var pendingFile: String? = null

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
                if (isOwnPage(req.url.toString())) return false
                startActivity(Intent(Intent.ACTION_VIEW, req.url))  // other links open in the browser
                return true
            }

            override fun onPageStarted(view: WebView, url: String?, favicon: Bitmap?) {
                trusted = isOwnPage(url)
            }
        }

        // Back: go back in the page if it can, otherwise leave the app (works with Android 16's predictive back).
        if (Build.VERSION.SDK_INT >= 33) {
            onBackInvokedDispatcher.registerOnBackInvokedCallback(OnBackInvokedDispatcher.PRIORITY_DEFAULT) {
                if (web.canGoBack()) web.goBack() else moveTaskToBack(true)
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
        if (UsageRepo.signedIn(this)) UsageWorker.runNow(this)   // the widget and alert settings catch up too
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

    @Deprecated("Only used before Android 13; newer versions use the callback in onCreate")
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
            u.host == SITE_HOST || u.host == OLD_HOST ->
                u.buildUpon().appendQueryParameter("t", System.currentTimeMillis().toString()).build().toString()
            else -> UsageRepo.SITE
        }
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        val text = pendingFile ?: return
        pendingFile = null
        val uri = data?.data
        if (requestCode != SAVE_FILE || resultCode != RESULT_OK || uri == null) return
        try {
            contentResolver.openOutputStream(uri)?.use { it.write(text.toByteArray()) }
            Toast.makeText(this, "Saved your data", Toast.LENGTH_SHORT).show()
        } catch (e: Exception) {
            Toast.makeText(this, "Couldn't save: ${e.message}", Toast.LENGTH_LONG).show()
        }
    }

    companion object {
        private const val SITE_HOST = "aimoni.dpdns.org"
        private const val OLD_HOST = "prateeekphukar.github.io"   // the site's first address, which now forwards here
        private const val OLD_PATH = "/claude-usage-monitor"
        private const val SAVE_FILE = 2
    }

    /** Called by the page. The app keeps its own Supabase session for the widget and alerts. */
    inner class Bridge {
        /** "Download my data": web views can't download files, so the app asks where to save it. */
        @JavascriptInterface
        fun saveFile(name: String, text: String) {
            if (!trusted) return
            pendingFile = text
            val pick = Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                .setType("application/json").putExtra(Intent.EXTRA_TITLE, name)
            runOnUiThread { startActivityForResult(pick, SAVE_FILE) }
        }

        @JavascriptInterface
        fun setSession(refreshToken: String) {
            if (!trusted) return
            UsageRepo.saveSession(this@MainActivity, refreshToken)
            UsageWorker.runNow(this@MainActivity)
        }

        @JavascriptInterface
        fun hasSession(): Boolean = trusted && UsageRepo.signedIn(this@MainActivity)

        /** A short-lived token for the page: "" when signed out, "!" when Supabase can't be reached. */
        @JavascriptInterface
        fun accessToken(): String = if (!trusted) "" else try {
            UsageRepo.accessToken(this@MainActivity)
        } catch (e: SignedOutException) {
            ""
        } catch (e: Exception) {
            "!"
        }

        /** Google doesn't allow sign-in inside an app's web view, so sign-in opens in a Chrome tab. */
        @JavascriptInterface
        fun oauth(provider: String) {
            if (!trusted || provider !in setOf("google", "apple", "github")) return
            val url = Uri.parse("${UsageRepo.SB_URL}/auth/v1/authorize?provider=$provider&redirect_to=" +
                Uri.encode("claudeusage://auth"))
            runOnUiThread { CustomTabsIntent.Builder().build().launchUrl(this@MainActivity, url) }
        }

        @JavascriptInterface
        fun signOut() {
            if (!trusted) return
            UsageRepo.signOut(this@MainActivity)
            UsageWidget.updateAll(this@MainActivity)
        }
    }
}
