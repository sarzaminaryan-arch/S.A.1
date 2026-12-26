package com.pamisvpn.app.core

import com.pamisvpn.app.model.Profile
import com.pamisvpn.app.model.Proto
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Test

class XrayConfigBuilderTest {
    private val dummyUuid = "00000000-0000-0000-0000-000000000001"

    private fun profile(proto: Proto): Profile = Profile(
        proto = proto,
        name = "test",
        host = "192.0.2.10",
        port = 443,
        secret = when (proto) {
            Proto.VLESS, Proto.VMESS -> dummyUuid
            Proto.TROJAN, Proto.SS -> "test-password"
        },
        method = if (proto == Proto.SS) "aes-256-gcm" else "auto",
        flow = if (proto == Proto.VLESS) "xtls-rprx-vision" else "",
        network = "tcp",
        security = "none",
    )

    @Test
    fun vlessOutboundUsesFlatSettings() {
        val outbound = XrayConfigBuilder.outbound(profile(Proto.VLESS), false)
        val settings = outbound.getJSONObject("settings")

        assertEquals("vless", outbound.getString("protocol"))
        assertEquals("192.0.2.10", settings.getString("address"))
        assertEquals(443, settings.getInt("port"))
        assertEquals(dummyUuid, settings.getString("id"))
        assertEquals("none", settings.getString("encryption"))
        assertEquals("xtls-rprx-vision", settings.getString("flow"))
        assertFlatSettings(settings)
    }

    @Test
    fun vmessOutboundUsesFlatSettings() {
        val settings = XrayConfigBuilder.outbound(profile(Proto.VMESS), false)
            .getJSONObject("settings")

        assertEquals("192.0.2.10", settings.getString("address"))
        assertEquals(443, settings.getInt("port"))
        assertEquals(dummyUuid, settings.getString("id"))
        assertEquals("auto", settings.getString("security"))
        assertFlatSettings(settings)
    }

    @Test
    fun trojanOutboundUsesFlatSettings() {
        val settings = XrayConfigBuilder.outbound(profile(Proto.TROJAN), false)
            .getJSONObject("settings")

        assertEquals("192.0.2.10", settings.getString("address"))
        assertEquals(443, settings.getInt("port"))
        assertEquals("test-password", settings.getString("password"))
        assertFlatSettings(settings)
    }

    @Test
    fun shadowsocksOutboundUsesFlatSettings() {
        val settings = XrayConfigBuilder.outbound(profile(Proto.SS), false)
            .getJSONObject("settings")

        assertEquals("192.0.2.10", settings.getString("address"))
        assertEquals(443, settings.getInt("port"))
        assertEquals("aes-256-gcm", settings.getString("method"))
        assertEquals("test-password", settings.getString("password"))
        assertFlatSettings(settings)
    }

    @Test
    fun probeAndVpnConfigsUseFlatProxyOutbound() {
        for (proto in Proto.values()) {
            val profile = profile(proto)
            val probe = JSONObject(XrayConfigBuilder.forProbe(profile, false))
            val vpn = JSONObject(XrayConfigBuilder.forVpn(profile, CoreOptions()))

            assertFlatSettings(probe.getJSONArray("outbounds").getJSONObject(0).getJSONObject("settings"))
            assertFlatSettings(vpn.getJSONArray("outbounds").getJSONObject(0).getJSONObject("settings"))
        }
    }

    @Test
    fun legacyHttpTransportsBecomeXhttpStreamOne() {
        for (network in listOf("http", "h2")) {
            val stream = XrayConfigBuilder.outbound(
                profile(Proto.VLESS).copy(
                    network = network,
                    security = "reality",
                    sni = "example.com",
                    pbk = "A".repeat(43),
                    sid = "0123456789abcdef",
                ),
                false,
            ).getJSONObject("streamSettings")

            assertEquals("xhttp", stream.getString("network"))
            assertEquals("stream-one", stream.getJSONObject("xhttpSettings").getString("mode"))
            assertFalse(stream.has("httpSettings"))
        }
    }

    @Test
    fun xhttpKeepsRequestedModePathAndHost() {
        val stream = XrayConfigBuilder.outbound(
            profile(Proto.VMESS).copy(
                network = "xhttp",
                security = "tls",
                mode = "packet-up",
                path = "/xhttp",
                hostHeader = "cdn.example.com",
            ),
            false,
        ).getJSONObject("streamSettings")
        val xhttp = stream.getJSONObject("xhttpSettings")

        assertEquals("xhttp", stream.getString("network"))
        assertEquals("packet-up", xhttp.getString("mode"))
        assertEquals("/xhttp", xhttp.getString("path"))
        assertEquals("cdn.example.com", xhttp.getString("host"))
    }

    private fun assertFlatSettings(settings: JSONObject) {
        assertFalse(settings.has("vnext"))
        assertFalse(settings.has("servers"))
        assertFalse(settings.has("users"))
    }
}
