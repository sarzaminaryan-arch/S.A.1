package com.pamisvpn.app.core

import android.content.Context
import android.util.Log
import go.Seq
import libv2ray.CoreCallbackHandler
import libv2ray.CoreController
import libv2ray.Libv2ray
import com.pamisvpn.app.diagnostics.DiagnosticLog
import com.pamisvpn.app.diagnostics.LogRedactor
import java.io.File
import java.io.IOException
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

/** نتیجهٔ تست هسته؛ error برای گزارش دقیق نگهداری می‌شود، نه برای تغییر رفتار موجود. */
data class CoreMeasureResult(val delay: Long, val error: Throwable? = null)

/**
 * پوشش نازک روی libv2ray.aar (پروژه 2dust/AndroidLibXrayLite — هسته Xray).
 *
 * ⚠️ API این AAR گاهی تغییر می‌کند. اگر کامپایل خطا داد، امضای توابع را با
 *    https://github.com/2dust/AndroidLibXrayLite (libv2ray_main.go, libv2ray_utils.go) تطبیق دهید.
 *    فقط همین یک فایل به AAR وابسته است.
 */
object CoreManager {
    private const val TAG = "PamisVPN/Core"
    private val assetsReady = CountDownLatch(1)
    private val initLock = Any()

    @Volatile private var initialized = false
    private var appContext: Context? = null
    private lateinit var dir: File

    const val PROBE_URL = "https://www.gstatic.com/generate_204"
    /** همان دو endpoint که v2rayNG برای تست تأخیر استفاده می‌کند. */
    val PROBE_URLS = listOf(PROBE_URL, "https://www.google.com/generate_204")

    val xrayDir: File get() {
        ensureEnvironment()
        return dir
    }

    fun hasGeoFiles(): Boolean = geoFile("geoip.dat").let { it.isFile && it.length() > 0 } &&
        geoFile("geosite.dat").let { it.isFile && it.length() > 0 }

    private fun geoFile(name: String): File {
        ensureEnvironment()
        return File(dir, name)
    }

    private fun geoState(name: String): String {
        val file = try { geoFile(name) } catch (_: Throwable) { return "unavailable" }
        return if (file.isFile && file.length() > 0) "present:${file.length()}" else "missing"
    }

    private fun coreVersionOrUnknown(): String = try {
        Libv2ray.checkVersionX()
    } catch (_: Throwable) {
        "unknown"
    }

    /**
     * Seq context برای gomobile asset لازم است؛ بدون آن Libv2ray می‌تواند نسخه را نشان دهد
     * اما measureOutboundDelay در شروع سرد با -1 شکست بخورد.
     */
    fun init(ctx: Context) {
        val appCtx = ctx.applicationContext
        synchronized(initLock) {
            if (initialized) return
            appContext = appCtx
            try {
                dir = File(appCtx.filesDir, "xray").apply { mkdirs() }
                Seq.setContext(appCtx)
                Libv2ray.initCoreEnv(dir.absolutePath, "")
                initialized = true
                DiagnosticLog.event(
                    "core",
                    "initCoreEnv succeeded",
                    mapOf(
                        "libv2ray_xray" to coreVersionOrUnknown(),
                        "geoip" to geoState("geoip.dat"),
                        "geosite" to geoState("geosite.dat"),
                    ),
                )
            } catch (e: Throwable) {
                DiagnosticLog.failure("core_init", error = e)
                Log.w(TAG, LogRedactor.exceptionText(e))
                throw e
            }
        }
        // کپی فایل‌های geo (۲۵ مگابایت) در پس‌زمینه
        Thread {
            try {
                for (n in listOf("geoip.dat", "geosite.dat")) {
                    val out = File(dir, n)
                    val size = try { appCtx.assets.openFd(n).use { it.length } } catch (e: Exception) { -1L }
                    if (size > 0 && out.length() != size) {
                        appCtx.assets.open(n).use { input -> out.outputStream().use { output -> input.copyTo(output) } }
                    }
                }
                DiagnosticLog.event(
                    "core_assets",
                    "geo asset copy finished",
                    mapOf("geoip" to geoState("geoip.dat"), "geosite" to geoState("geosite.dat")),
                )
            } catch (e: Exception) {
                DiagnosticLog.failure("core_assets", error = e)
            } finally {
                assetsReady.countDown()
            }
        }.start()
    }

    private fun ensureEnvironment() {
        if (initialized) return
        appContext?.let { init(it) }
    }

    fun awaitAssets() {
        ensureEnvironment()
        val ready = assetsReady.await(60, TimeUnit.SECONDS)
        if (!ready) DiagnosticLog.event("core_assets", "asset wait timed out")
    }

    fun version(): String = try {
        ensureEnvironment()
        Libv2ray.checkVersionX().also {
            DiagnosticLog.event("core", "core version", mapOf("libv2ray_xray" to it))
        }
    } catch (e: Throwable) {
        DiagnosticLog.failure("core_version", error = e)
        "?"
    }

    /**
     * تست واقعی: یک نمونه موقت از Xray با همین کانفیگ بالا می‌آید و یک درخواست HTTPS
     * به generate_204 از مسیر پروکسی می‌فرستد. اگر جواب 204/200 برگشت یعنی کانفیگ واقعاً کار می‌کند.
     * خروجی: تأخیر به میلی‌ثانیه، یا -1 در صورت شکست.
     */
    fun measure(configJson: String, url: String = PROBE_URL): Long =
        measureDetailed(configJson, url).delay

    fun measureDetailed(configJson: String, url: String = PROBE_URL): CoreMeasureResult =
        measureWithFallback(url) { Libv2ray.measureOutboundDelay(configJson, it) }

    /** همان fallback برای سرویسی که هسته VPN را قبلاً راه‌اندازی کرده است. */
    fun measure(controller: CoreController, url: String = PROBE_URL): Long =
        measureDetailed(controller, url).delay

    fun measureDetailed(controller: CoreController, url: String = PROBE_URL): CoreMeasureResult =
        measureWithFallback(url) { controller.measureDelay(it) }

    private fun measureWithFallback(url: String, probe: (String) -> Long): CoreMeasureResult {
        val candidates = if (url == PROBE_URL) PROBE_URLS else listOf(url)
        var lastError: Throwable? = null
        candidates.forEachIndexed { index, candidate ->
            try {
                ensureEnvironment()
                if (!initialized) {
                    lastError = IllegalStateException("core environment is not initialized")
                    return@forEachIndexed
                }
                val delay = probe(candidate)
                if (delay >= 0) return CoreMeasureResult(delay)
                lastError = IOException("measureOutboundDelay returned -1")
            } catch (e: Throwable) {
                lastError = e
            }
            if (index < candidates.lastIndex) {
                DiagnosticLog.event("core_probe", "trying fallback probe", mapOf("attempt" to (index + 2).toString()))
            }
        }
        return CoreMeasureResult(-1, lastError ?: IOException("probe failed"))
    }

    private val callback = object : CoreCallbackHandler {
        // gomobile maps Go's platform-width int to Java/Kotlin Long.
        override fun startup(): Long = 0L.also { DiagnosticLog.event("core_lifecycle", "core startup") }
        override fun shutdown(): Long = 0L.also { DiagnosticLog.event("core_lifecycle", "core shutdown") }
        override fun onEmitStatus(code: Long, msg: String?): Long {
            // This is the app-side bridge for Go/core status messages (GoLog). The message is
            // sanitized before entering the journal; no config or server value is retained.
            DiagnosticLog.event(
                "core_golog",
                "Go/core status",
                mapOf("code" to code.toString(), "message" to msg.orEmpty()),
            )
            return 0
        }
    }

    fun newController(): CoreController = try {
        ensureEnvironment()
        Libv2ray.newCoreController(callback)
    } catch (e: Throwable) {
        DiagnosticLog.failure("core_controller", error = e)
        throw e
    }
}
