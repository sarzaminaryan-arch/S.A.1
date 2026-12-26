package com.pamisvpn.app.diagnostics

import com.pamisvpn.app.model.Health
import com.pamisvpn.app.model.Profile
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicInteger

/** Aggregate-only shim for the unchanged Android HealthChecker; never stores raw values. */
object DiagnosticLog {
    private val stages = ConcurrentHashMap<String, AtomicInteger>()
    private val validation = ConcurrentHashMap<String, AtomicInteger>()
    private val ssMethods = ConcurrentHashMap<String, AtomicInteger>()
    private val tcp = ConcurrentHashMap<String, AtomicInteger>()
    private val deep = ConcurrentHashMap<String, AtomicInteger>()
    private val skipped = ConcurrentHashMap<String, AtomicInteger>()
    private val fields = ConcurrentHashMap<String, String>()

    private fun inc(map: ConcurrentHashMap<String, AtomicInteger>, key: String) {
        map.computeIfAbsent(key) { AtomicInteger() }.incrementAndGet()
    }

    private fun snapshot(map: ConcurrentHashMap<String, AtomicInteger>): Map<String, Int> =
        map.toSortedMap().mapValues { it.value.get() }

    fun event(category: String, message: String, values: Map<String, String> = emptyMap()) {
        when (category) {
            "health_stage" -> values.forEach { (key, value) ->
                if (key in setOf("valid", "invalid", "reachable", "failed") && value.toIntOrNull() != null) fields[key] = value
            }
            "core_probe" -> if (message == "trying fallback probe") inc(stages, "fallbacks")
        }
    }

    fun failure(stage: String, error: Throwable? = null, profile: Profile? = null,
                reason: String? = null, extra: Map<String, String> = emptyMap()) {
        inc(stages, stage)
        when (stage) {
            "validation" -> {
                val key = when {
                    reason?.startsWith("رمزگذاری SS") == true -> "ss_method"
                    reason?.startsWith("UUID") == true -> "uuid"
                    reason?.startsWith("Reality:") == true -> "reality"
                    reason?.contains("دامنه") == true -> "domain"
                    reason?.contains("پورت") == true -> "port"
                    reason?.contains("محلی") == true -> "local_address"
                    reason?.contains("انتقال") == true -> "transport"
                    reason?.contains("امنیت") == true -> "security"
                    reason?.contains("flow") == true -> "flow"
                    else -> "other"
                }
                inc(validation, key)
                if (key == "ss_method" && profile != null) {
                    val method = profile.method
                    val kind = when {
                        method.isEmpty() -> "empty"
                        method.any { it == '\uFFFD' } -> "replacement_character"
                        method.any { it.code < 32 || it.code == 127 } -> "control_character"
                        method.any { it.code > 127 } -> "non_ascii"
                        else -> "unknown_ascii"
                    }
                    inc(ssMethods, kind)
                }
            }
            "tcp" -> inc(tcp, when (error?.javaClass?.simpleName) {
                "UnknownHostException" -> "dns"
                "SocketTimeoutException" -> "timeout"
                "ConnectException" -> "refused"
                "IOException" -> "io"
                else -> "other"
            })
            "xray_measure" -> inc(deep, when (error?.javaClass?.simpleName) {
                "ConfigLoadException" -> "config_load"
                "CoreStartException" -> "core_start"
                "SocksRejectedException" -> "socks_rejected"
                "TlsException" -> "tls"
                "ProbeTimeoutException" -> "timeout"
                "HttpStatusException" -> "http_status"
                "ProbeIOException" -> "io"
                else -> "other"
            })
            "deep_test_skipped" -> inc(skipped, when {
                reason?.contains("سالم کافی") == true -> "target_good"
                else -> "deep_cap"
            })
        }
    }

    fun scanStarted(total: Int) { fields["scan_total"] = total.toString() }
    fun scanFinished(startedAt: Long, profiles: List<Profile>) {
        fields["duration_ms"] = (System.currentTimeMillis() - startedAt).coerceAtLeast(0).toString()
        fields["good"] = profiles.count { it.health.isGood }.toString()
        fields["bad"] = profiles.count { it.health.isBad }.toString()
        fields["unknown"] = profiles.count { !it.health.isGood && !it.health.isBad }.toString()
    }

    fun parseResult(source: String, parsed: Int, rejected: Map<String, Int>, skipped: Int) = Unit

    fun snapshot(): Map<String, Any> = mapOf(
        "fields" to fields.toSortedMap(), "stages" to snapshot(stages), "validation" to snapshot(validation),
        "ss_method_kinds" to snapshot(ssMethods), "tcp_errors" to snapshot(tcp),
        "deep_errors" to snapshot(deep), "deep_skipped" to snapshot(skipped),
    )
}
