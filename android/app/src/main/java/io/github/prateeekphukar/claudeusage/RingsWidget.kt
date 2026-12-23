package io.github.prateeekphukar.claudeusage

import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.os.Build
import android.os.Bundle
import android.util.SizeF
import android.util.TypedValue
import android.view.View
import android.widget.RemoteViews

/** Home-screen widget: Claude's 5-hour and weekly usage as rings, and ChatGPT's first limit when there's room. */
class RingsWidget : AppWidgetProvider() {
    override fun onUpdate(ctx: Context, mgr: AppWidgetManager, ids: IntArray) {
        render(ctx, mgr, ids)
        UsageWorker.schedule(ctx)
        UsageWorker.runNow(ctx)
    }

    // Before Android 12 the launcher doesn't pick between sizes itself, so redraw when the widget is resized.
    override fun onAppWidgetOptionsChanged(ctx: Context, mgr: AppWidgetManager, id: Int, options: Bundle) {
        render(ctx, mgr, intArrayOf(id))
    }

    /** How to show the reset times: not at all, "Mon, 9:30 pm", "Resets Mon, 9:30 pm", or the day above the time. */
    enum class Resets { NONE, SHORT, FULL, STACKED }

    companion object {
        fun updateAll(ctx: Context) {
            val mgr = AppWidgetManager.getInstance(ctx)
            val ids = mgr.getAppWidgetIds(ComponentName(ctx, RingsWidget::class.java))
            if (ids.isNotEmpty()) render(ctx, mgr, ids)
        }

        private fun render(ctx: Context, mgr: AppWidgetManager, ids: IntArray) {
            val u = UsageRepo.cached(ctx)
            val three = !u?.chatgpt.isNullOrEmpty()
            if (Build.VERSION.SDK_INT >= 31) {   // the launcher shows the largest that fits
                mgr.updateAppWidget(ids, RemoteViews(sizes(three).mapValues { (_, make) -> make(ctx, u) }))
            } else for (id in ids) {   // the rings stay at the layout's size
                val wide = mgr.getAppWidgetOptions(id).getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH, 200) >= 200
                mgr.updateAppWidget(id, rings(ctx, u, null, if (wide && !three) Resets.SHORT else Resets.STACKED, three && wide))
            }
        }

        fun sizes(three: Boolean): Map<SizeF, (Context, Usage?) -> RemoteViews> {
            fun ring(size: Float, resets: Resets, gpt: Boolean = three) = { c: Context, u: Usage? -> rings(c, u, size, resets, gpt) }
            val smallest = SizeF(130f, 90f) to ring(48f, Resets.NONE, gpt = false)
            return if (three) mapOf(
                smallest,
                SizeF(200f, 110f) to ring(56f, Resets.NONE),
                SizeF(200f, 130f) to ring(56f, Resets.STACKED),
                SizeF(270f, 150f) to ring(76f, Resets.STACKED),
                SizeF(330f, 175f) to ring(96f, Resets.STACKED),
            ) else mapOf(
                smallest,
                SizeF(200f, 110f) to ring(56f, Resets.SHORT),
                SizeF(200f, 140f) to ring(84f, Resets.SHORT),
                SizeF(260f, 170f) to ring(112f, Resets.FULL),
            )
        }

        /** [size]: the rings' diameter in dp, or null for the layout's own. [gpt]: whether to show ChatGPT's ring. */
        private fun rings(ctx: Context, u: Usage?, size: Float?, resets: Resets, gpt: Boolean): RemoteViews {
            val v = RemoteViews(ctx.packageName, R.layout.widget_rings)
            v.setOnClickPendingIntent(R.id.root, UsageWidget.open(ctx))
            // When the numbers are missing or old, say so in place of the reset times.
            val updated = u?.updated
            val fresh = UsageRepo.signedIn(ctx) && updated != null && System.currentTimeMillis() - updated <= UsageRepo.STALE_MS
            v.setTextViewText(R.id.footer, UsageWidget.status(ctx, u))
            v.setViewVisibility(R.id.footer, if (fresh) View.GONE else View.VISIBLE)
            v.setViewVisibility(R.id.col3, if (gpt) View.VISIBLE else View.GONE)

            fun ring(label: Int, pct: Int, bar: Int, reset: Int, l: Limit?, fallback: String) {
                UsageWidget.row(ctx, v, label, pct, bar, reset, l, fallback)
                l?.resetsAt?.let {
                    if (resets == Resets.SHORT) v.setTextViewText(reset, Format.time(ctx, it))
                    if (resets == Resets.STACKED) v.setTextViewText(reset, Format.stacked(ctx, it))
                }
                v.setViewVisibility(reset, if (fresh && resets != Resets.NONE) View.VISIBLE else View.GONE)
                if (Build.VERSION.SDK_INT >= 31 && size != null) {
                    v.setViewLayoutWidth(bar, size, TypedValue.COMPLEX_UNIT_DIP)
                    v.setViewLayoutHeight(bar, size, TypedValue.COMPLEX_UNIT_DIP)
                    v.setTextViewTextSize(pct, TypedValue.COMPLEX_UNIT_DIP, size / 4)
                }
            }
            ring(R.id.label1, R.id.pct1, R.id.bar1, R.id.reset1, u?.limits?.find { it.key == "five_hour" }, "5-hour")
            ring(R.id.label2, R.id.pct2, R.id.bar2, R.id.reset2, u?.limits?.find { it.key == "seven_day" }, "Weekly")
            ring(R.id.label3, R.id.pct3, R.id.bar3, R.id.reset3, u?.chatgpt?.firstOrNull(), "5-hour")
            return v
        }
    }
}
