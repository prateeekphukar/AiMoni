package io.github.prateeekphukar.claudeusage

import android.content.Context
import android.content.SharedPreferences
import org.json.JSONObject
import java.io.IOException
import java.io.OutputStreamWriter
import java.net.HttpURLConnection
import java.net.URL
import java.time.OffsetDateTime

/** One plan limit, e.g. the 5-hour session. [resetsAt] is epoch milliseconds. */
data class Limit(val key: String, val label: String, val pct: Double, val resetsAt: Long?)

/** [limits]: Claude's. [chatgpt]: ChatGPT's, when the PC reads them from a Codex CLI login (keys start with "chatgpt_"). */
data class Usage(val limits: List<Limit>, val updated: Long?, val chatgpt: List<Limit> = emptyList())

/** Thrown when Supabase rejects the saved sign-in, so the user has to sign in again in the app. */
class SignedOutException : IOException("Signed out")

/** Reads the usage that the PC monitor saves to Supabase, using the app's own sign-in, and keeps the last copy. */
object UsageRepo {
    const val SITE = "https://aimoni.dpdns.org/app/"
    const val SB_URL = "https://txrfeuamdnpwnerwbvxk.supabase.co"
    private const val SB_KEY = "sb_publishable_bxI7pkqh6zHMkxrZWdBFhA_PLPYag7D"
    private val lock = Any()
    const val STALE_MS = 30 * 60_000L
    private val LABELS = mapOf(
        "five_hour" to "5-hour", "seven_day" to "Weekly",
        "seven_day_opus" to "Weekly · Opus", "seven_day_sonnet" to "Weekly · Sonnet",
    )
    private val ORDER = listOf("five_hour", "seven_day", "seven_day_opus", "seven_day_sonnet")

    fun prefs(ctx: Context): SharedPreferences = ctx.getSharedPreferences("usage", Context.MODE_PRIVATE)

    fun signedIn(ctx: Context): Boolean = prefs(ctx).getString("refresh_token", null) != null

    fun saveSession(ctx: Context, refreshToken: String) = synchronized(lock) {
        prefs(ctx).edit().putString("refresh_token", refreshToken).remove("access_token").putLong("expires_at", 0).apply()
    }

    fun signOut(ctx: Context) = synchronized(lock) {
        prefs(ctx).edit().clear().apply()
    }

    fun cached(ctx: Context): Usage? =
        prefs(ctx).getString("last", null)?.let { runCatching { parse(it) }.getOrNull() }

    /** Returns the latest snapshot as JSON text, or null when the PC hasn't synced anything yet. */
    fun fetch(ctx: Context): String? {
        val token = accessToken(ctx)
        val rows = org.json.JSONArray(request("GET", "/rest/v1/usage_latest?select=updated_at,data", null, token))
        if (rows.length() == 0) return null
        val row = rows.getJSONObject(0)
        return row.getJSONObject("data").put("updated", row.getString("updated_at")).toString()
    }

    /** A valid access token, refreshed when needed. Refreshes one at a time: Supabase refresh tokens are single-use. */
    fun accessToken(ctx: Context): String {
        synchronized(lock) {
            val p = prefs(ctx)
            val refresh = p.getString("refresh_token", null) ?: throw SignedOutException()
            val access = p.getString("access_token", null)
            if (access != null && p.getLong("expires_at", 0) - System.currentTimeMillis() / 1000 > 120) return access
            val s = try {
                JSONObject(request("POST", "/auth/v1/token?grant_type=refresh_token", JSONObject().put("refresh_token", refresh), null))
            } catch (e: HttpException) {
                if (e.code in 400..499) { p.edit().remove("refresh_token").apply(); throw SignedOutException() }
                throw e
            }
            p.edit().putString("access_token", s.getString("access_token"))
                .putString("refresh_token", s.getString("refresh_token"))
                .putLong("expires_at", s.optLong("expires_at", System.currentTimeMillis() / 1000 + s.optLong("expires_in", 3600)))
                .apply()
            return s.getString("access_token")
        }
    }

    /** Copies the alert levels and quiet hours chosen on the dashboard, for [Alerts]. */
    fun syncAlertSettings(ctx: Context) {
        val rows = org.json.JSONArray(request("GET", "/rest/v1/alert_settings?select=levels,quiet_start,quiet_end", null, accessToken(ctx)))
        val e = prefs(ctx).edit().remove("levels").remove("quiet_start").remove("quiet_end")
        if (rows.length() > 0) {
            val o = rows.getJSONObject(0)
            val l = o.getJSONArray("levels")
            e.putString("levels", (0 until l.length()).map { l.getInt(it) }.sorted().joinToString(","))
            if (!o.isNull("quiet_start") && !o.isNull("quiet_end")) e.putInt("quiet_start", o.getInt("quiet_start")).putInt("quiet_end", o.getInt("quiet_end"))
        }
        e.apply()
    }

    class HttpException(val code: Int) : IOException("Supabase returned $code")

    private fun request(method: String, path: String, body: JSONObject?, token: String?): String {
        val c = URL(SB_URL + path).openConnection() as HttpURLConnection
        c.requestMethod = method
        c.setRequestProperty("apikey", SB_KEY)
        c.setRequestProperty("Content-Type", "application/json")
        if (token != null) c.setRequestProperty("Authorization", "Bearer $token")
        c.connectTimeout = 15_000
        c.readTimeout = 15_000
        try {
            if (body != null) {
                c.doOutput = true
                OutputStreamWriter(c.outputStream).use { it.write(body.toString()) }
            }
            if (c.responseCode !in 200..299) throw HttpException(c.responseCode)
            return c.inputStream.bufferedReader().use { it.readText() }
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
                limits += Limit(k, label(k), v.getDouble("utilization"), time(v.optString("resets_at")))
            }
        }
        limits.sortBy { ORDER.indexOf(it.key).let { i -> if (i < 0) 99 else i } }
        val chatgpt = mutableListOf<Limit>()
        val oa = if (o.isNull("openai_error")) o.optJSONObject("openai")?.optJSONObject("limits") else null
        oa?.keys()?.forEach { k ->
            val v = oa.optJSONObject(k)
            if (v != null && v.has("utilization") && !v.isNull("utilization"))
                chatgpt += Limit("chatgpt_$k", "ChatGPT " + (LABELS[k] ?: window(k)), v.getDouble("utilization"), time(v.optString("resets_at")))
        }
        chatgpt.sortBy { ORDER.indexOf(it.key.removePrefix("chatgpt_")).let { i -> if (i < 0) 99 else i } }
        return Usage(limits, time(o.optString("updated")), chatgpt)
    }

    /** A limit the app doesn't know yet: "seven_day_x" -> "Weekly · x"; anything else is "Other limit". */
    private fun label(k: String): String = LABELS[k]
        ?: if (k.startsWith("seven_day_")) "Weekly · " + k.removePrefix("seven_day_").replace('_', ' ') else "Other limit"

    /** ChatGPT limits of other lengths: "window_43200m" -> "30-day". */
    private fun window(k: String): String {
        val m = k.removePrefix("window_").removeSuffix("m").toIntOrNull() ?: return "limit"
        return if (m >= 1440) "${Math.round(m / 1440.0)}-day" else "${Math.round(m / 60.0)}-hour"
    }

    private fun time(s: String?): Long? =
        if (s.isNullOrEmpty() || s == "null") null
        else runCatching { OffsetDateTime.parse(s).toInstant().toEpochMilli() }.getOrNull()
}
