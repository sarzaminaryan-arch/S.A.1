package com.pamisvpn.app.health

import com.pamisvpn.app.core.CoreManager
import com.pamisvpn.app.core.XrayConfigBuilder
import com.pamisvpn.app.diagnostics.DiagnosticLog
import com.pamisvpn.app.model.Health
import com.pamisvpn.app.model.Profile
import com.pamisvpn.app.model.Proto
import com.pamisvpn.app.parser.Validator
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.sync.Semaphore
import kotlinx.coroutines.sync.withPermit
import java.io.IOException
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.Socket
import java.net.SocketTimeoutException
import java.net.UnknownHostException
import java.util.concurrent.atomic.AtomicInteger

/**
 * سه مرحله تشخیص کانفیگ سالم از خراب:
 *
 *  ۰) ساختاری (Validator)  : 127.0.0.1، UUID الکی، کلید Reality ناقص… → INVALID (قرمز)
 *  ۱) شبکه (TCP)          : DNS درست؟ (آی‌پی محلی = DNS مسموم) + باز شدن پورت → وگرنه DEAD (قرمز)
 *  ۲) تست واقعی (Xray)    : با خود هسته یک درخواست HTTPS به generate_204 از داخل پروکسی
 *                            می‌زند؛ فقط اگر جواب برگشت OK/SLOW (سبز/زرد) می‌شود.
 *
 * مرحله ۲ مهم‌ترین است: خیلی از سرورها پورت باز دارند ولی ترافیک عبور نمی‌دهند.
 */
class HealthChecker(
    private val fragment: Boolean,
    private val onUpdate: (Profile) -> Unit,
    private val onPhase: (String) -> Unit,
    private val onProgress: (Float) -> Unit,
) {
    companion object {
        const val MAX_CANDIDATES = 400   // حداکثر کانفیگی که وارد مرحله TCP می‌شود
        const val MAX_DEEP = 90          // حداکثر تست واقعی
        const val TARGET_GOOD = 25       // با پیدا شدن این تعداد سالم، تست متوقف می‌شود
        const val SLOW_MS = 2000L
        private const val TCP_TIMEOUT = 3500
    }

    private data class TcpResult(val ms: Long, val reason: String?, val error: Throwable?)

    /** انتخاب هوشمند کاندیداها: Reality و پورت 443 اولویت دارند؛ از هر هاست حداکثر ۲ کانفیگ */
    fun prioritize(list: List<Profile>): List<Profile> {
        fun score(p: Profile): Int {
            var s = 0
            if (p.isCustom) s += 1000
            if (p.security == "reality") s += 30
            if (p.security == "tls") s += 15
            if (p.port == 443) s += 20
            s += when (p.proto) { Proto.VLESS -> 6; Proto.TROJAN -> 5; Proto.VMESS -> 3; Proto.SS -> 1 }
            if (p.network in setOf("tcp", "ws", "grpc", "xhttp")) s += 4
            return s
        }
        val perHost = HashMap<String, Int>()
        val out = ArrayList<Profile>()
        for (p in list.sortedByDescending(::score)) {
            val n = perHost.getOrDefault(p.host.lowercase(), 0)
            if (n >= 2 && !p.isCustom) continue
            perHost[p.host.lowercase()] = n + 1
            out.add(p)
            if (out.size >= MAX_CANDIDATES) break
        }
        return out
    }

    /** اجرای کامل. خروجی: همه پروفایل‌ها با وضعیت نهایی */
    suspend fun run(input: List<Profile>): List<Profile> = coroutineScope {
        val startedAt = System.currentTimeMillis()
        DiagnosticLog.scanStarted(input.size)
        // Keep every input profile in the diagnostic snapshot, including candidates that
        // were not selected for TCP/deep testing. This makes scan counts cover the whole scan.
        val result = LinkedHashMap<String, Profile>()
        input.forEach { result[it.id] = it }
        fun put(p: Profile) { synchronized(result) { result[p.id] = p }; onUpdate(p) }

        // ---- مرحله ۰
        onPhase("بررسی ساختار کانفیگ‌ها…")
        val valid = ArrayList<Profile>()
        for (p in input) {
            val why = Validator.check(p)
            if (why != null) {
                DiagnosticLog.failure("validation", profile = p, reason = why)
                put(p.copy(health = Health.INVALID, delayMs = -1, reason = why))
            } else valid.add(p)
        }
        val candidates = prioritize(valid)
        candidates.forEach { put(it.copy(health = Health.TESTING, reason = "")) }
        onProgress(0.05f)
        DiagnosticLog.event(
            "health_stage",
            "validation completed",
            mapOf("valid" to valid.size.toString(), "invalid" to (input.size - valid.size).toString()),
        )

        // ---- مرحله ۱: TCP
        onPhase("تست اتصال شبکه (${candidates.size} کانفیگ)…")
        val tcpSem = Semaphore(60)
        val done = AtomicInteger(0)
        val reachable = coroutineScope {
            candidates.map { p ->
                async(Dispatchers.IO) {
                    tcpSem.withPermit {
                        ensureActive()
                        val tcp = tcpPing(p.host, p.port)
                        val i = done.incrementAndGet()
                        if (i % 5 == 0) onProgress(0.05f + 0.45f * i / candidates.size)
                        if (tcp.reason != null || tcp.error != null) {
                            DiagnosticLog.failure("tcp", error = tcp.error, profile = p, reason = tcp.reason)
                            put(p.copy(health = Health.DEAD, delayMs = -1, reason = tcp.reason ?: "اتصال رد شد"))
                            null
                        } else p.copy(delayMs = tcp.ms)
                    }
                }
            }.awaitAll().filterNotNull()
        }
        DiagnosticLog.event(
            "health_stage",
            "TCP completed",
            mapOf("reachable" to reachable.size.toString(), "failed" to (candidates.size - reachable.size).toString()),
        )

        // ---- مرحله ۲: تست واقعی با هسته Xray
        val deep = reachable.sortedBy { it.delayMs }.take(MAX_DEEP)
        reachable.drop(MAX_DEEP).forEach { p ->
            DiagnosticLog.failure(
                "deep_test_skipped",
                profile = p,
                reason = "پورت باز است؛ تست عمیق نشد",
            )
            put(p.copy(health = Health.UNTESTED, reason = "پورت باز است؛ تست عمیق نشد"))
        }
        onPhase("تست واقعی با هسته Xray (${deep.size} کانفیگ)…")
        val deepSem = Semaphore(5)
        val good = AtomicInteger(0)
        val finished = AtomicInteger(0)
        coroutineScope {
            deep.map { p ->
                async(Dispatchers.IO) {
                    deepSem.withPermit {
                        ensureActive()
                        if (good.get() >= TARGET_GOOD) {
                            DiagnosticLog.failure(
                                "deep_test_skipped",
                                profile = p,
                                reason = "تست نشد (کانفیگ سالم کافی پیدا شد)",
                            )
                            put(p.copy(health = Health.UNTESTED, reason = "تست نشد (کانفیگ سالم کافی پیدا شد)"))
                        } else {
                            val probe = CoreManager.measureDetailed(XrayConfigBuilder.forProbe(p, fragment))
                            val d = probe.delay
                            when {
                                d < 0 -> {
                                    DiagnosticLog.failure(
                                        "xray_measure",
                                        error = probe.error,
                                        profile = p,
                                        reason = if (probe.error == null) "measureOutboundDelay returned -1" else null,
                                    )
                                    put(p.copy(health = Health.DEAD, delayMs = -1,
                                        reason = "پورت باز است ولی ترافیک عبور نمی‌دهد"))
                                }
                                d > SLOW_MS -> {
                                    good.incrementAndGet()
                                    put(p.copy(health = Health.SLOW, delayMs = d, reason = "کند"))
                                }
                                else -> {
                                    good.incrementAndGet()
                                    put(p.copy(health = Health.OK, delayMs = d, reason = ""))
                                }
                            }
                        }
                        onProgress(0.5f + 0.5f * finished.incrementAndGet() / deep.size)
                    }
                }
            }.awaitAll()
        }
        onProgress(1f)
        val snapshot = synchronized(result) { result.values.toList() }
        DiagnosticLog.scanFinished(startedAt, snapshot)
        snapshot
    }

    private fun tcpPing(host: String, port: Int): TcpResult {
        return try {
            val addr = InetAddress.getByName(host)
            if (addr.isAnyLocalAddress || addr.isLoopbackAddress || addr.isSiteLocalAddress || addr.isLinkLocalAddress) {
                val error = IOException("DNS resolved to a local address")
                return TcpResult(-1L, "دامنه به آی‌پی محلی resolve شد (DNS مسموم/ساختگی)", error)
            }
            val t0 = System.nanoTime()
            Socket().use { it.connect(InetSocketAddress(addr, port), TCP_TIMEOUT) }
            TcpResult((System.nanoTime() - t0) / 1_000_000, null, null)
        } catch (e: UnknownHostException) {
            TcpResult(-1L, "دامنه resolve نشد", e)
        } catch (e: SocketTimeoutException) {
            TcpResult(-1L, "تایم‌اوت؛ سرور پاسخ نمی‌دهد", e)
        } catch (e: Exception) {
            TcpResult(-1L, "اتصال رد شد", e)
        }
    }
}
