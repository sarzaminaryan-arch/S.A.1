package com.pamisvpn.app.health

import com.pamisvpn.app.core.CoreManager
import com.pamisvpn.app.core.XrayConfigBuilder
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
        val result = LinkedHashMap<String, Profile>()
        fun put(p: Profile) { synchronized(result) { result[p.id] = p }; onUpdate(p) }

        // ---- مرحله ۰
        onPhase("بررسی ساختار کانفیگ‌ها…")
        val valid = ArrayList<Profile>()
        for (p in input) {
            val why = Validator.check(p)
            if (why != null) put(p.copy(health = Health.INVALID, delayMs = -1, reason = why))
            else valid.add(p)
        }
        val candidates = prioritize(valid)
        candidates.forEach { put(it.copy(health = Health.TESTING, reason = "")) }
        onProgress(0.05f)

        // ---- مرحله ۱: TCP
        onPhase("تست اتصال شبکه (${candidates.size} کانفیگ)…")
        val tcpSem = Semaphore(60)
        val done = AtomicInteger(0)
        val reachable = coroutineScope {
            candidates.map { p ->
                async(Dispatchers.IO) {
                    tcpSem.withPermit {
                        ensureActive()
                        val (ms, err) = tcpPing(p.host, p.port)
                        val i = done.incrementAndGet()
                        if (i % 5 == 0) onProgress(0.05f + 0.45f * i / candidates.size)
                        if (err != null) {
                            put(p.copy(health = Health.DEAD, delayMs = -1, reason = err)); null
                        } else p.copy(delayMs = ms)
                    }
                }
            }.awaitAll().filterNotNull()
        }

        // ---- مرحله ۲: تست واقعی با هسته Xray
        val deep = reachable.sortedBy { it.delayMs }.take(MAX_DEEP)
        reachable.drop(MAX_DEEP).forEach { put(it.copy(health = Health.UNTESTED, reason = "پورت باز است؛ تست عمیق نشد")) }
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
                            put(p.copy(health = Health.UNTESTED, reason = "تست نشد (کانفیگ سالم کافی پیدا شد)"))
                        } else {
                            val d = CoreManager.measure(XrayConfigBuilder.forProbe(p, fragment))
                            when {
                                d < 0 -> put(p.copy(health = Health.DEAD, delayMs = -1,
                                    reason = "پورت باز است ولی ترافیک عبور نمی‌دهد"))
                                d > SLOW_MS -> { good.incrementAndGet(); put(p.copy(health = Health.SLOW, delayMs = d, reason = "کند")) }
                                else -> { good.incrementAndGet(); put(p.copy(health = Health.OK, delayMs = d, reason = "")) }
                            }
                        }
                        onProgress(0.5f + 0.5f * finished.incrementAndGet() / deep.size)
                    }
                }
            }.awaitAll()
        }
        onProgress(1f)
        synchronized(result) { result.values.toList() }
    }

    private fun tcpPing(host: String, port: Int): Pair<Long, String?> {
        return try {
            val addr = InetAddress.getByName(host)
            if (addr.isAnyLocalAddress || addr.isLoopbackAddress || addr.isSiteLocalAddress || addr.isLinkLocalAddress) {
                return -1L to "دامنه به آی‌پی محلی resolve شد (DNS مسموم/ساختگی)"
            }
            val t0 = System.nanoTime()
            Socket().use { it.connect(InetSocketAddress(addr, port), TCP_TIMEOUT) }
            ((System.nanoTime() - t0) / 1_000_000) to null
        } catch (e: UnknownHostException) {
            -1L to "دامنه resolve نشد"
        } catch (e: SocketTimeoutException) {
            -1L to "تایم‌اوت؛ سرور پاسخ نمی‌دهد"
        } catch (e: Exception) {
            -1L to "اتصال رد شد"
        }
    }
}
