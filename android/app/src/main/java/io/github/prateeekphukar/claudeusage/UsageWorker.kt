package io.github.prateeekphukar.claudeusage

import android.content.Context
import androidx.work.Constraints
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.Worker
import androidx.work.WorkerParameters
import java.util.concurrent.TimeUnit

/** Background check (every 15 minutes, Android's minimum): refreshes the widget and sends limit alerts. */
class UsageWorker(ctx: Context, params: WorkerParameters) : Worker(ctx, params) {
    override fun doWork(): Result {
        val ctx = applicationContext
        if (!UsageRepo.signedIn(ctx)) return Result.success()
        val raw = try {
            UsageRepo.fetch(ctx) ?: return Result.success()   // signed in, but the PC hasn't synced yet
        } catch (e: SignedOutException) {
            UsageWidget.updateAll(ctx)
            return Result.success()
        } catch (e: Exception) {
            return Result.retry()
        }
        val usage = try { UsageRepo.parse(raw) } catch (e: Exception) { return Result.failure() }
        UsageRepo.prefs(ctx).edit().putString("last", raw).apply()
        UsageWidget.updateAll(ctx)
        try { UsageRepo.syncAlertSettings(ctx) } catch (e: Exception) { }   // keep the last settings if this fails
        Alerts.check(ctx, usage)
        return Result.success()
    }

    companion object {
        private val online = Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build()

        fun schedule(ctx: Context) {
            WorkManager.getInstance(ctx).enqueueUniquePeriodicWork(
                "usage", ExistingPeriodicWorkPolicy.KEEP,
                PeriodicWorkRequestBuilder<UsageWorker>(15, TimeUnit.MINUTES).setConstraints(online).build(),
            )
        }

        fun runNow(ctx: Context) {
            WorkManager.getInstance(ctx).enqueueUniqueWork(
                "usage-now", ExistingWorkPolicy.REPLACE,
                OneTimeWorkRequestBuilder<UsageWorker>().setConstraints(online).build(),
            )
        }
    }
}
