package com.pamisvpn.live

import com.pamisvpn.app.core.ConfigLoadException
import com.pamisvpn.app.core.CoreManager
import com.pamisvpn.app.core.XrayConfigBuilder
import com.pamisvpn.app.diagnostics.DiagnosticLog
import com.pamisvpn.app.health.HealthChecker
import com.pamisvpn.app.model.Health
import com.pamisvpn.app.model.Profile
import com.pamisvpn.app.model.Proto
import com.pamisvpn.app.parser.LinkParser
import com.pamisvpn.app.parser.ParseBatch
import com.pamisvpn.app.parser.Validator
import kotlinx.coroutines.runBlocking
import org.json.JSONArray
import org.json.JSONObject
import com.sun.net.httpserver.HttpServer
import java.io.File
import java.net.InetSocketAddress
import java.time.Instant
import java.util.Base64

private data class Parsed(val source: String, val batch: ParseBatch)

private fun obj(entries: Map<String, Any?>): JSONObject = JSONObject().apply {
    entries.forEach { (key, value) -> put(key, value) }
}

private fun counts(values: List<String>): JSONObject = obj(values.groupingBy { it }.eachCount().toSortedMap())

private fun reason(reason: String?): String = when {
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

private fun methodKind(method: String): String = when {
    method.isEmpty() -> "empty"
    method.any { it == '\uFFFD' } -> "replacement_character"
    method.any { it.code < 32 || it.code == 127 } -> "control_character"
    method.any { it.code > 127 } -> "non_ascii"
    else -> "unknown_ascii"
}

private fun parse(directory: File): Pair<JSONObject, List<Profile>> {
    val manifest = JSONObject(File(directory, "manifest.json").readText())
    val parsed = mutableListOf<Parsed>()
    val limit = manifest.getInt("max_per_source")
    val sources = manifest.getJSONArray("sources")
    for (i in 0 until sources.length()) {
        val source = sources.getJSONObject(i)
        val name = source.getString("name")
        val body = File(directory, source.getString("file")).readText(Charsets.UTF_8)
        parsed += Parsed(name, LinkParser.parseManyDetailed(body, name, limit))
    }
    val profiles = parsed.flatMap { it.batch.profiles }.distinctBy { it.id }
    val sourceStats = JSONArray()
    parsed.forEach { entry ->
        sourceStats.put(obj(mapOf(
            "source" to entry.source, "parsed" to entry.batch.profiles.size,
            "rejected" to entry.batch.rejectedCount, "skipped" to entry.batch.skipped,
            "rejection_reasons" to obj(entry.batch.rejected.toSortedMap()),
        )))
    }
    val invalid = profiles.mapNotNull { p -> Validator.check(p)?.let { p to it } }
    val valid = profiles.filter { Validator.check(it) == null }
    val checker = HealthChecker(true, {}, {}, {})
    val candidates = checker.prioritize(valid)
    val summary = obj(mapOf(
        "source_stats" to sourceStats,
        "parsed_before_dedup" to parsed.sumOf { it.batch.profiles.size },
        "total" to profiles.size,
        "protocols" to counts(profiles.map { it.proto.name }),
        "validation" to obj(mapOf("valid" to valid.size, "invalid" to invalid.size,
            "reasons" to counts(invalid.map { reason(it.second) }),
            "ss_method_kinds" to counts(invalid.filter { it.first.proto == Proto.SS && reason(it.second) == "ss_method" }
                .map { methodKind(it.first.method) }))),
        "candidates" to obj(mapOf("total" to candidates.size,
            "protocols" to counts(candidates.map { it.proto.name }),
            "transports" to counts(candidates.map { it.network }),
            "security" to counts(candidates.map { it.security }))),
    ))
    return summary to profiles
}

private fun errorType(error: Throwable?): String? = error?.javaClass?.simpleName

private fun write(path: File, report: JSONObject) {
    path.parentFile?.mkdirs()
    path.writeText(report.toString(2) + "\n", Charsets.UTF_8)
}

private fun selfTest() {
    val uuid = "11111111-1111-4111-8111-111111111111"
    val vless = LinkParser.parse("vless://$uuid@example.org:443?type=h2&security=tls#sample").getOrThrow()
    check(Validator.check(vless) == null)
    val vlessSettings = XrayConfigBuilder.outbound(vless, false).getJSONObject("settings")
    check(vlessSettings.getString("address") == "example.org" && !vlessSettings.has("vnext"))
    check(XrayConfigBuilder.outbound(vless, false).getJSONObject("streamSettings")
        .getJSONObject("xhttpSettings").getString("mode") == "stream-one")
    val ss = LinkParser.parse("ss://YWVzLTI1Ni1nY206cGFzcw==@example.org:443#sample").getOrThrow()
    check(ss.method == "aes-256-gcm" && ss.secret == "pass" && Validator.check(ss) == null)
    check(XrayConfigBuilder.outbound(ss, false).getJSONObject("settings").getString("method") == "aes-256-gcm")
    val vmessJson = """{"v":"2","ps":"sample","add":"example.org","port":"443","id":"$uuid","net":"tcp","tls":"tls"}"""
    val vmess = LinkParser.parse("vmess://" + Base64.getUrlEncoder().withoutPadding().encodeToString(vmessJson.toByteArray())).getOrThrow()
    check(vmess.proto == Proto.VMESS && Validator.check(vmess) == null)
    check(XrayConfigBuilder.outbound(vmess, false).getJSONObject("settings").getString("address") == "example.org")
    val trojan = LinkParser.parse("trojan://password@example.org:443#sample").getOrThrow()
    check(trojan.proto == Proto.TROJAN && Validator.check(trojan) == null)
    check(XrayConfigBuilder.outbound(trojan, false).getJSONObject("settings").getString("password") == "password")
    println("offline harness self-test passed")
}

private fun coreSelfTest() {
    val server = HttpServer.create(InetSocketAddress("127.0.0.1", 0), 0)
    server.createContext("/") { exchange ->
        exchange.sendResponseHeaders(204, -1)
        exchange.close()
    }
    server.start()
    try {
        val url = "http://127.0.0.1:${server.address.port}/generate_204"
        val result = CoreManager.measureDetailed(XrayConfigBuilder.freedomProbeConfig(), url)
        check(result.delay >= 0) { "Xray freedom control failed: ${errorType(result.error)}" }
        println("official Xray loopback HTTP control passed")
    } finally { server.stop(0) }
}

private fun baseline(): JSONObject = obj(mapOf(
    "drive_file_id" to "1AmR6ZVLtxJE3KCadiisA16yEtDdogzJs",
    "duplicate_drive_file_id" to "102wptoepja5G9KqCcBW_12iSp9k6zfw8",
    "drive_log_sha256" to "ba3fc5abea7f448306e38ac3bb64aa59af8d6e1c4eed05e28f80297fe0bb7c8f",
    "generated_at" to "2026-12-26T15:40:02.549Z", "commit" to "5cd453439b12",
    "total" to 6588, "good" to 0, "bad" to 896, "unknown" to 5692,
    "valid" to 5977, "invalid" to 611, "tcp_reachable" to 205, "tcp_failed" to 195,
    "deep_attempted" to 90, "deep_failed" to 90, "deep_skipped" to 115,
    "duration_ms" to 16721,
))

fun main(args: Array<String>) {
    if (args.firstOrNull() == "selftest") { selfTest(); return }
    if (args.firstOrNull() == "core-selftest") {
        if (args.size >= 2) System.setProperty("pamis.xray", args[1])
        coreSelfTest(); return
    }
    require(args.size >= 3) { "usage: LiveScanKt parse|scan <sources-directory> <output-json> [xray-binary]" }
    val mode = args[0]
    val directory = File(args[1])
    val output = File(args[2])
    if (args.size >= 4) System.setProperty("pamis.xray", args[3])
    val manifest = JSONObject(File(directory, "manifest.json").readText())
    val (summary, profiles) = parse(directory)
    val report = obj(mapOf(
        "mode" to mode, "generated_at" to Instant.now().toString(),
        "environment" to obj(mapOf("os" to System.getProperty("os.name"), "arch" to System.getProperty("os.arch"),
            "java" to System.getProperty("java.version"), "runner" to (System.getenv("GITHUB_RUN_ID") ?: "local"),
            "run_url" to (if (System.getenv("GITHUB_RUN_ID") != null) "${System.getenv("GITHUB_SERVER_URL")}/${System.getenv("GITHUB_REPOSITORY")}/actions/runs/${System.getenv("GITHUB_RUN_ID")}" else null))),
        "source_manifest" to manifest, "drive_baseline" to baseline(), "parse" to summary,
    ))
    if (mode == "parse") {
        write(output, report)
        println("parsed=${profiles.size} valid=${summary.getJSONObject("validation").getInt("valid")} invalid=${summary.getJSONObject("validation").getInt("invalid")}")
        return
    }
    require(mode == "scan") { "unknown mode" }
    val version = CoreManager.version()
    require(version != "unavailable") { "Xray binary unavailable" }
    val control = CoreManager.measureDetailed(XrayConfigBuilder.freedomProbeConfig())
    if (control.error is ConfigLoadException) {
        throw IllegalStateException("Xray control configuration was rejected; refusing to report proxy health", control.error)
    }
    val result = runBlocking {
        HealthChecker(true, {}, { println(it) }, {}).run(profiles)
    }
    val health = result.groupingBy { it.health.name }.eachCount().toSortedMap()
    val good = result.count { it.health.isGood }
    val bad = result.count { it.health.isBad }
    val unknown = result.size - good - bad
    val diagnostics = DiagnosticLog.snapshot()
    val stages = diagnostics["stages"] as Map<*, *>
    val deepFailed = (stages["xray_measure"] as? Int) ?: 0
    report.put("xray_version", version)
    report.put("control", obj(mapOf("success" to (control.delay >= 0), "delay_ms" to control.delay,
        "error_type" to errorType(control.error))))
    report.put("health", obj(mapOf("total" to result.size, "good" to good, "bad" to bad, "unknown" to unknown,
        "statuses" to obj(health), "deep_attempted" to (good + deepFailed), "deep_failed" to deepFailed)))
    report.put("diagnostics", obj(diagnostics))
    write(output, report)
    println("health total=${result.size} good=$good bad=$bad unknown=$unknown deep_attempted=${good + deepFailed} deep_failed=$deepFailed control=${control.delay >= 0}")
}
