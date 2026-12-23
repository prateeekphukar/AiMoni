package io.github.prateeekphukar.claudeusage

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

/** The snapshot the PC monitor saves (see monitor.py sync()) becomes the limits the widget and alerts show. */
class UsageParseTest {
    private val snapshot = """
        {"updated": "2026-12-14T12:00:00+00:00",
         "subscription": {
           "seven_day": {"utilization": 34.0, "resets_at": "2026-12-18T09:00:00+00:00"},
           "five_hour": {"utilization": 52.5, "resets_at": "2026-12-14T14:00:00Z"},
           "seven_day_opus": {"utilization": null, "resets_at": null},
           "seven_day_new_model": {"utilization": 3, "resets_at": null},
           "extra_usage": {"utilization": 99}},
         "openai": {"limits": {"seven_day": {"utilization": 10, "resets_at": "2026-12-19T00:00:00Z"},
                               "five_hour": {"utilization": 28, "resets_at": "2026-12-14T15:00:00Z"}}},
         "pc": "DESKTOP"}
    """

    @Test fun claudeLimitsInOrderWithLabels() {
        val u = UsageRepo.parse(snapshot)
        assertEquals(listOf("five_hour", "seven_day", "seven_day_new_model"), u.limits.map { it.key })
        assertEquals(listOf("5-hour", "Weekly", "Weekly · new model"), u.limits.map { it.label })
        assertEquals(52.5, u.limits[0].pct, 0.0)
        assertEquals(1797256800000L, u.limits[0].resetsAt)   // 2026-12-14 14:00 UTC
        assertNull(u.limits[2].resetsAt)
        assertEquals(1797249600000L, u.updated)
    }

    @Test fun chatgptLimitsAreSeparate() {
        val u = UsageRepo.parse(snapshot)
        assertEquals(listOf("chatgpt_five_hour", "chatgpt_seven_day"), u.chatgpt.map { it.key })
        assertEquals("ChatGPT 5-hour", u.chatgpt[0].label)
    }

    @Test fun chatgptIgnoredWhenItsReadFailed() {
        val u = UsageRepo.parse(snapshot.replace("\"pc\"", "\"openai_error\": \"signed out\", \"pc\""))
        assertEquals(0, u.chatgpt.size)
        assertEquals(3, u.limits.size)
    }

    @Test fun chatgptLimitsOfOtherLengthsAreNamed() {
        val u = UsageRepo.parse("""{"openai":{"limits":{"window_43200m":{"utilization":9.0},"window_180m":{"utilization":1.0}}}}""")
        assertEquals(setOf("ChatGPT 30-day", "ChatGPT 3-hour"), u.chatgpt.map { it.label }.toSet())
    }

    @Test fun emptySnapshot() {
        val u = UsageRepo.parse("{}")
        assertEquals(0, u.limits.size)
        assertNull(u.updated)
    }
}
