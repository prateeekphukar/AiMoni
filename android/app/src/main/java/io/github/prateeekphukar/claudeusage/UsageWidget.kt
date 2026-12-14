package io.github.prateeekphukar.claudeusage

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.res.ColorStateList
import android.os.Build
import android.view.View
import android.widget.RemoteViews
import kotlin.math.roundToInt

/** Home-screen widget: Claude's 5-hour and weekly usage, with reset times, and ChatGPT's beside it when there is any. */
class UsageWidget : AppWidgetProvider() {
    override fun onUpdate(ctx: Context, mgr: AppWidgetManager, ids: IntArray) {
        render(ctx, mgr, ids)
        UsageWorker.schedule(ctx)
        UsageWorker.runNow(ctx)
    }

    companion object {
        private const val ACCENT = 0xFF338CED.toInt()
        private const val WARNING = 0xFFFBB315.toInt()
        private const val CRITICAL = 0xFFDC3C3D.toInt()

        fun updateAll(ctx: Context) {
            val mgr = AppWidgetManager.getInstance(ctx)
            val ids = mgr.getAppWidgetIds(ComponentName(ctx, UsageWidget::class.java))
            if (ids.isNotEmpty()) render(ctx, mgr, ids)
        }

        fun render(ctx: Context, mgr: AppWidgetManager, ids: IntArray) {
            val u = UsageRepo.cached(ctx)
            val v = RemoteViews(ctx.packageName, R.layout.widget)
            v.setOnClickPendingIntent(R.id.root, PendingIntent.getActivity(ctx, 0,
                Intent(ctx, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT))
            row(ctx, v, R.id.label1, R.id.pct1, R.id.bar1, R.id.reset1, u?.limits?.getOrNull(0), "5-hour")
            row(ctx, v, R.id.label2, R.id.pct2, R.id.bar2, R.id.reset2, u?.limits?.getOrNull(1), "Weekly")
            val gpt = u?.chatgpt.orEmpty()
            v.setViewVisibility(R.id.col2, if (gpt.isEmpty()) View.GONE else View.VISIBLE)
            row(ctx, v, R.id.label3, R.id.pct3, R.id.bar3, R.id.reset3, gpt.getOrNull(0), "5-hour")
            row(ctx, v, R.id.label4, R.id.pct4, R.id.bar4, R.id.reset4, gpt.getOrNull(1), "Weekly")
            val updated = u?.updated
            v.setTextViewText(R.id.footer, when {
                !UsageRepo.signedIn(ctx) -> "Tap to sign in"
                updated == null -> "Loading…"
                System.currentTimeMillis() - updated > UsageRepo.STALE_MS -> "⚠ PC offline · last update ${Format.time(ctx, updated)}"
                else -> "Updated ${Format.time(ctx, updated)}"
            })
            mgr.updateAppWidget(ids, v)
        }

        private fun row(ctx: Context, v: RemoteViews, label: Int, pct: Int, bar: Int, reset: Int, l: Limit?, fallback: String) {
            v.setTextViewText(label, l?.label?.removePrefix("ChatGPT ") ?: fallback)   // the column already says which
            v.setTextViewText(pct, l?.let { "${it.pct.roundToInt()}%" } ?: "–")
            v.setProgressBar(bar, 100, l?.pct?.roundToInt()?.coerceIn(0, 100) ?: 0, false)
            if (Build.VERSION.SDK_INT >= 31 && l != null) {
                val c = if (l.pct >= 90) CRITICAL else if (l.pct >= 75) WARNING else ACCENT  // Anthropic's own thresholds
                v.setColorStateList(bar, "setProgressTintList", ColorStateList.valueOf(c))
            }
            v.setTextViewText(reset, l?.resetsAt?.let { "Resets ${Format.time(ctx, it)}" } ?: "")
        }
    }
}
