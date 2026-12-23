package io.github.prateeekphukar.claudeusage

import android.content.Context
import android.text.format.DateUtils

object Format {
    /** "3:10 PM", or "Fri 3:10 PM" when it is more than 20 hours away. */
    fun time(ctx: Context, ms: Long): String {
        var flags = DateUtils.FORMAT_SHOW_TIME
        if (Math.abs(ms - System.currentTimeMillis()) > 20 * 3_600_000L)
            flags = flags or DateUtils.FORMAT_SHOW_WEEKDAY or DateUtils.FORMAT_ABBREV_WEEKDAY
        return DateUtils.formatDateTime(ctx, ms, flags)
    }

    /** Like [time], but with the weekday on its own line, for narrow columns. */
    fun stacked(ctx: Context, ms: Long): String {
        val time = DateUtils.formatDateTime(ctx, ms, DateUtils.FORMAT_SHOW_TIME)
        if (Math.abs(ms - System.currentTimeMillis()) <= 20 * 3_600_000L) return time
        return DateUtils.formatDateTime(ctx, ms, DateUtils.FORMAT_SHOW_WEEKDAY or DateUtils.FORMAT_ABBREV_WEEKDAY) + "\n" + time
    }

    /** "2h 15m", "3d 4h", "12m". */
    fun duration(ms: Long): String {
        if (ms <= 0) return "now"
        val m = Math.round(ms / 60_000.0)
        val h = m / 60
        val d = h / 24
        return when {
            d > 0 -> "${d}d ${h % 24}h"
            h > 0 -> "${h}h ${m % 60}m"
            else -> "${m}m"
        }
    }
}
