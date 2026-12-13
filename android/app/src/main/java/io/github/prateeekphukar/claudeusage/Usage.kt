package io.github.prateeekphukar.claudeusage

import android.content.Context
import android.content.SharedPreferences
import org.json.JSONObject
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL
import java.time.OffsetDateTime

/** One plan limit, e.g. the 5-hour session. [resetsAt] is epoch milliseconds. */
data class Limit(val key: String, val label: String, val pct: Double, val resetsAt: Long?)

data class Usage(val limits: List<Limit>, val updated: Long?)

/** Reads the usage that the PC monitor publishes to a secret gist, and keeps the last copy. */
object UsageRepo {
    const val SITE = "https://prateeekphukar.github.io/claude-usage-monitor/"
    const val STALE_MS = 30 * 60_000L
    private val LABELS = mapOf(
        "five_hour" to "5-hour", "seven_day" to "Weekly",
        "seven_day_opus" to "Weekly · Opus", "seven_day_sonnet" to "Weekly · Sonnet",
    )
    private val ORDER = listOf("five_hour", "seven_day", "seven_day_opus", "seven_day_sonnet")

    fun prefs(ctx: Context): SharedPreferences = ctx.getSharedPreferences("usage", Context.MODE_PRIVATE)

    fun gist(ctx: Context): String? = prefs(ctx).getString("gist", null)

    fun cached(ctx: Context): Usage? =
        prefs(ctx).getString("last", null)?.let { runCatching { parse(it) }.getOrNull() }

    /** Downloads usage.json from the gist and returns its text. */
    fun fetch(gist: String): String {
        val c = URL("https://api.github.com/gists/$gist").openConnection() as HttpURLConnection
        c.setRequestProperty("Accept", "application/vnd.github+json")
        c.setRequestProperty("User-Agent", "claude-usage-android")
        c.connectTimeout = 15_000
        c.readTimeout = 15_000
        try {
            if (c.responseCode != 200) throw IOException("GitHub returned ${c.responseCode}")
            val body = c.inputStream.bufferedReader().use { it.readText() }
            return JSONObject(body).getJSONObject("files").getJSONObject("usage.json").getString("content")
        } finally {
            c.disconnect()
        }
    }

    fun parse(raw: String): Usage {
        val o = JSONObject(raw)
        val sub = o.optJSONObject("subscription")
        val limits = mutableListOf<Limit>()
        sub?.keys()?.forEach { k ->
            val v = sub.optJSONObject(k)
            if (k != "extra_usage" && v != null && v.has("utilization") && !v.isNull("utilization")) {
                limits += Limit(k, LABELS[k] ?: k.replace('_', ' '), v.getDouble("utilization"), time(v.optString("resets_at")))
            }
        }
        limits.sortBy { ORDER.indexOf(it.key).let { i -> if (i < 0) 99 else i } }
        return Usage(limits, time(o.optString("updated")))
    }

    private fun time(s: String?): Long? =
        if (s.isNullOrEmpty() || s == "null") null
        else runCatching { OffsetDateTime.parse(s).toInstant().toEpochMilli() }.getOrNull()
}
