package com.pamisvpn.app.core

import android.content.Context
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.pamisvpn.app.model.Profile
import com.pamisvpn.app.model.Proto
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class XrayConfigBuilderInstrumentedTest {
    private val dummyUuid = "00000000-0000-0000-0000-000000000001"

    @Before
    fun setUp() {
        CoreManager.init(ApplicationProvider.getApplicationContext<Context>())
        CoreManager.awaitAssets()
    }

    @Test
    fun generatedProbeConfigsPassPinnedCoreSchema() {
        val base = profile(Proto.VLESS)
        val reality = base.copy(
            security = "reality",
            sni = "example.com",
            fp = "chrome",
            pbk = "A".repeat(43),
            sid = "0123456789abcdef",
        )
        val profiles = listOf(
            "vless-reality-tcp" to reality.copy(flow = "xtls-rprx-vision"),
            "vmess-tls-tcp" to profile(Proto.VMESS).copy(
                security = "tls", sni = "example.com", alpn = "h2,http/1.1",
            ),
            "trojan-tls-tcp" to profile(Proto.TROJAN).copy(
                security = "tls", sni = "example.com",
            ),
            "shadowsocks-tcp" to profile(Proto.SS),
            "vless-reality-xhttp" to reality.copy(
                network = "xhttp", path = "/xhttp", mode = "auto",
            ),
            "vless-reality-grpc" to reality.copy(
                network = "grpc", serviceName = "ExampleService",
            ),
            "vless-reality-legacy-http" to reality.copy(network = "http"),
            "vless-tls-legacy-h2" to base.copy(
                network = "h2", security = "tls", sni = "example.com", flow = "",
            ),
        )

        for ((name, profile) in profiles) {
            assertCoreAcceptedConfig(name, XrayConfigBuilder.forProbe(profile, false))
        }
        assertCoreAcceptedConfig(
            "tls-fragment",
            XrayConfigBuilder.forProbe(profile(Proto.VMESS).copy(
                security = "tls", sni = "example.com",
            ), true),
        )
    }

    private fun assertCoreAcceptedConfig(name: String, config: String) {
        // An invalid URL makes the probe stop after Xray has loaded and started
        // the configuration, without requiring a real proxy or network access.
        val result = CoreManager.measureDetailed(config, "://invalid")
        val message = result.error?.message.orEmpty()
        assertTrue("$name did not return a probe error", result.delay < 0)
        assertTrue(
            "$name was rejected while loading the Xray config: $message",
            message.contains("failed to create HTTP request"),
        )
    }

    private fun profile(proto: Proto): Profile = Profile(
        proto = proto,
        name = "schema-test",
        host = "192.168.1.10",
        port = 443,
        secret = when (proto) {
            Proto.VLESS, Proto.VMESS -> dummyUuid
            Proto.TROJAN, Proto.SS -> "test-password"
        },
        method = when (proto) {
            Proto.SS -> "aes-256-gcm"
            else -> "auto"
        },
        network = "tcp",
        security = "none",
    )
}
