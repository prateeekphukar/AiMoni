package io.github.prateeekphukar.claudeusage

import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.os.Build
import android.util.SizeF
import android.util.TypedValue
import android.view.View
import android.widget.RemoteViews

/** Home-screen widget: Claude's 5-hour and weekly usage as two rings. */
class RingsWidget : AppWidgetProvider() {
    override fun onUpdate(ctx: Context, mgr: AppWidgetManager, ids: IntArray) {
        render(ctx, mgr, ids)
        UsageWorker.schedule(ctx)
        UsageWorker.runNow(ctx)
    }

    companion object {
        fun updateAll(ctx: Context) {
            val mgr = AppWidgetManager.getInstance(ctx)
            val ids = mgr.getAppWidgetIds(ComponentName(ctx, RingsWidget::class.java))
            if (ids.isNotEmpty()) render(ctx, mgr, ids)
        }

        private fun render(ctx: Context, mgr: AppWidgetManager, ids: IntArray) {
            val u = UsageRepo.cached(ctx)
            // Android 12+: the launcher shows the largest that fits. Before that, the rings stay at the layout's size.
            mgr.updateAppWidget(ids, if (Build.VERSION.SDK_INT >= 31) RemoteViews(mapOf(
                SizeF(130f, 90f) to rings(ctx, u, 48f, resets = false),
                SizeF(210f, 110f) to rings(ctx, u),
                SizeF(210f, 140f) to rings(ctx, u, 84f),
                SizeF(260f, 170f) to rings(ctx, u, 112f),
            )) else rings(ctx, u))
        }

        /** [size]: the rings' diameter in dp, or null for the layout's own. [resets]: whether there's room for the reset times. */
        fun rings(ctx: Context, u: Usage?, size: Float? = null, resets: Boolean = true): RemoteViews {
            val v = RemoteViews(ctx.packageName, R.layout.widget_rings)
            v.setOnClickPendingIntent(R.id.root, UsageWidget.open(ctx))
            UsageWidget.row(ctx, v, R.id.label1, R.id.pct1, R.id.bar1, R.id.reset1, u?.limits?.find { it.key == "five_hour" }, "5-hour")
            UsageWidget.row(ctx, v, R.id.label2, R.id.pct2, R.id.bar2, R.id.reset2, u?.limits?.find { it.key == "seven_day" }, "Weekly")
            if (Build.VERSION.SDK_INT >= 31 && size != null) {
                for (bar in intArrayOf(R.id.bar1, R.id.bar2)) {
                    v.setViewLayoutWidth(bar, size, TypedValue.COMPLEX_UNIT_DIP)
                    v.setViewLayoutHeight(bar, size, TypedValue.COMPLEX_UNIT_DIP)
                }
                for (pct in intArrayOf(R.id.pct1, R.id.pct2)) v.setTextViewTextSize(pct, TypedValue.COMPLEX_UNIT_DIP, size / 4)
            }
            // When the numbers are missing or old, say so in place of the reset times.
            val updated = u?.updated
            val fresh = UsageRepo.signedIn(ctx) && updated != null && System.currentTimeMillis() - updated <= UsageRepo.STALE_MS
            v.setTextViewText(R.id.footer, UsageWidget.status(ctx, u))
            v.setViewVisibility(R.id.footer, if (fresh) View.GONE else View.VISIBLE)
            for (reset in intArrayOf(R.id.reset1, R.id.reset2)) v.setViewVisibility(reset, if (fresh && resets) View.VISIBLE else View.GONE)
            return v
        }
    }
}
