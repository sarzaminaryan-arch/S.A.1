package com.pamisvpn.app.diagnostics

import android.content.Context
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.pamisvpn.app.core.XrayConfigBuilder
import com.pamisvpn.app.parser.LinkParser
import org.json.JSONObject
import org.junit.After
import org.junit.Assert.assertFalse
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class DiagnosticLogInstrumentedTest {
    private val dummyUuid = "00000000-0000-0000-0000-000000000000"
    private val dummyAddress = "192.0.2.10"
    private val dummyDomain = "example.com"
    private val dummyPassword = "test-only-password"

    @Before
    fun setUp() {
        DiagnosticLog.init(ApplicationProvider.getApplicationContext<Context>())
        DiagnosticLog.clear()
    }

    @After
    fun tearDown() {
        DiagnosticLog.clear()
    }

    @Test
    fun reportRedactsSensitiveValuesAndCountsRepeatedErrorsOnce() {
        val error = IllegalStateException("failed for $dummyUuid at $dummyAddress ($dummyDomain): $dummyPassword")
        DiagnosticLog.failure("test_stage", error = error, reason = dummyPassword)
        DiagnosticLog.failure("test_stage", error = error, reason = dummyPassword)

        val report = DiagnosticLog.reportText()
        listOf(dummyUuid, dummyAddress, dummyDomain, dummyPassword).forEach {
            assertFalse("sensitive value in report: $it", report.contains(it))
        }
        assertTrue(report.contains("count=2"))
        assertTrue(report.contains("test_stage"))

        val exported = DiagnosticLog.exportFile()
        assertTrue(exported.length() <= DiagnosticLog.MAX_BYTES)
        val exportedText = exported.readText()
        listOf(dummyUuid, dummyAddress, dummyDomain, dummyPassword).forEach {
            assertFalse("sensitive value in export: $it", exportedText.contains(it))
        }
    }

    @Test
    fun freedomControlConfigAndExportBudgetAreValid() {
        val config = JSONObject(XrayConfigBuilder.freedomProbeConfig())
        assertEquals(
            "freedom",
            config.getJSONArray("outbounds").getJSONObject(0).getString("protocol"),
        )

        repeat(320) {
            DiagnosticLog.event("budget_test", "خطای طولانی ".repeat(500))
        }
        val exported = DiagnosticLog.exportFile()
        assertTrue(exported.length() <= DiagnosticLog.MAX_BYTES)
    }

    @Test
    fun clearRemovesJournalAndParserCountsDoNotRetainLinks() {
        DiagnosticLog.event("test", "temporary entry")
        DiagnosticLog.clear()
        assertFalse(DiagnosticLog.reportText().contains("temporary entry"))

        val batch = LinkParser.parseManyDetailed("not-a-link ://\n# comment\n", "test")
        assertEquals(0, batch.profiles.size)
        assertEquals(1, batch.rejectedCount)
        assertEquals(1, batch.skipped)
        assertFalse(batch.rejected.keys.any { it.contains("://") })
    }
}
