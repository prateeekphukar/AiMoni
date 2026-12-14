package io.github.prateeekphukar.claudeusage

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import kotlin.math.roundToInt

/** Notifies once per window when a limit passes 80% and 95%, and when a limit you'd used heavily resets. */
object Alerts {
    private const val CHANNEL = "limits"
    private val DEFAULT_LEVELS = listOf(80, 95)

    /** The levels chosen on the dashboard (saved by [UsageRepo.syncAlertSettings]), or 80 and 95. */
    private fun levels(ctx: Context): List<Int> =
        UsageRepo.prefs(ctx).getString("levels", null)?.split(",")?.mapNotNull { it.toIntOrNull() }?.sorted()
            ?.ifEmpty { null } ?: DEFAULT_LEVELS

    /** Inside the quiet hours chosen on the dashboard, alerts are skipped (but still counted, so they don't come later). */
    private fun quiet(ctx: Context): Boolean {
        val p = UsageRepo.prefs(ctx)
        if (!p.contains("quiet_start")) return false
        val a = p.getInt("quiet_start", 0); val b = p.getInt("quiet_end", 0)
        val h = java.time.LocalTime.now().hour
        return if (a <= b) h in a until b else h >= a || h < b
    }
    private const val NEW_WINDOW_MS = 10 * 60_000L

    fun check(ctx: Context, u: Usage) {
        val updated = u.updated ?: return
        if (System.currentTimeMillis() - updated > UsageRepo.STALE_MS) return  // PC offline: don't alert on old numbers
        val p = UsageRepo.prefs(ctx)
        val e = p.edit()
        val levels = levels(ctx)
        val silent = quiet(ctx)
        for (l in u.limits + u.chatgpt) {
            val reset = l.resetsAt ?: continue
            val oldReset = p.getLong("reset_${l.key}", 0)
            var level = p.getInt("level_${l.key}", 0)
            val newWindow = oldReset == 0L || reset - oldReset > NEW_WINDOW_MS
            if (newWindow) {
                if (oldReset != 0L && level >= levels.first() && !silent)
                    notify(ctx, l.key.hashCode() + 1, "${l.label} limit has reset",
                        "Your full ${l.label.lowercase().replace("chatgpt", "ChatGPT")} allowance is back.")
                level = 0
                e.putLong("reset_${l.key}", reset)
            }
            val crossed = levels.lastOrNull { l.pct >= it } ?: 0
            if (crossed > level) {
                if (!silent) notify(ctx, l.key.hashCode(), "${l.label} usage at ${l.pct.roundToInt()}%",
                    "Resets in ${Format.duration(reset - System.currentTimeMillis())}, at ${Format.time(ctx, reset)}")
                level = crossed
            }
            e.putInt("level_${l.key}", level)
        }
        e.apply()
    }

    /** Creates the channel up front, so "Usage limit alerts" shows in the app's notification settings before the first alert. */
    fun createChannel(ctx: Context) {
        ctx.getSystemService(NotificationManager::class.java).createNotificationChannel(
            NotificationChannel(CHANNEL, "Usage limit alerts", NotificationManager.IMPORTANCE_DEFAULT).apply {
                description = "When a limit passes 80% or 95%, and when it resets"
            })
    }

    private fun notify(ctx: Context, id: Int, title: String, text: String) {
        if (Build.VERSION.SDK_INT >= 33 &&
            ctx.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return
        createChannel(ctx)
        val open = PendingIntent.getActivity(ctx, 0, Intent(ctx, MainActivity::class.java),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        val n = NotificationCompat.Builder(ctx, CHANNEL)
            .setSmallIcon(R.drawable.ic_stat)
            .setContentTitle(title)
            .setContentText(text)
            .setContentIntent(open)
            .setAutoCancel(true)
            .build()
        NotificationManagerCompat.from(ctx).notify(id, n)
    }
}
