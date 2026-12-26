package com.pamisvpn.app.diagnostics

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.net.UnknownHostException

class LogRedactorTest {
    private val dummyUuid = "00000000-0000-0000-0000-000000000000"
    private val dummyAddress = "192.0.2.10"
    private val dummyDomain = "example.com"
    private val dummyPassword = "test-only-password"
    private val dummyKey = "test-key-material-1234567890-1234567890-1234567890"

    @Test
    fun `redacts links credentials addresses domains and keys`() {
        val input = buildString {
            append("vless://").append(dummyUuid).append('@').append(dummyAddress).append(":443#node\n")
            append("https://user:pass@").append(dummyDomain).append("/subscription\n")
            append("password=").append(dummyPassword).append("; serverName=").append(dummyDomain)
            append("; address=").append(dummyAddress).append("; publicKey=").append(dummyKey)
        }

        val clean = LogRedactor.sanitize(input)

        listOf(dummyUuid, dummyAddress, dummyDomain, dummyPassword, dummyKey, "user:pass", "vless://", "https://")
            .forEach { assertFalse("sensitive value remained: $it", clean.contains(it)) }
        assertTrue(clean.contains(LogRedactor.REDACTED))
    }

    @Test
    fun `redacts values inside json and exception text`() {
        val json = "{\"id\":\"$dummyUuid\",\"password\":\"$dummyPassword\"," +
            "\"address\":\"$dummyAddress\",\"serverName\":\"$dummyDomain\",\"publicKey\":\"$dummyKey\"}"
        val cleanJson = LogRedactor.sanitize(json)
        listOf(dummyUuid, dummyAddress, dummyDomain, dummyPassword, dummyKey).forEach {
            assertFalse(cleanJson.contains(it))
        }

        val cleanError = LogRedactor.exceptionText(UnknownHostException(dummyDomain))
        assertTrue(cleanError.contains("UnknownHostException"))
        assertFalse(cleanError.contains(dummyDomain))
    }

    @Test
    fun `redacts ipv6 subscription and long token forms`() {
        val input = "ss://method:password@[2001:db8::1]:8388#node " +
            "token=abcdefabcdefabcdefabcdefabcdefabcdef"
        val clean = LogRedactor.sanitize(input)
        assertFalse(clean.contains("2001:db8::1"))
        assertFalse(clean.contains("abcdefabcdefabcdefabcdefabcdefabcdef"))
        assertFalse(clean.contains("ss://"))
    }

    @Test
    fun `redacts bare credential tokens in exception messages`() {
        val clean = LogRedactor.exceptionText(IllegalStateException("failed: $dummyPassword"))
        assertFalse(clean.contains(dummyPassword))
        assertTrue(clean.contains("IllegalStateException"))
    }

    @Test
    fun `utf8 budget never splits a code point`() {
        val clean = LogRedactor.boundedUtf8("خ".repeat(1_000), 100)
        assertTrue(clean.toByteArray(Charsets.UTF_8).size <= 100)
        assertFalse(clean.contains('\uFFFD'))
        assertTrue(LogRedactor.boundedUtf8("خ", 1).toByteArray(Charsets.UTF_8).size <= 1)
        assertEquals("", LogRedactor.boundedUtf8("خ", 0))
    }

    @Test
    fun `null and ordinary diagnostics remain readable`() {
        assertEquals("", LogRedactor.sanitize(null))
        val clean = LogRedactor.sanitize("scan finished; good=2; bad=1")
        assertTrue(clean.contains("scan finished"))
        assertTrue(clean.contains("good=2"))
    }
}
