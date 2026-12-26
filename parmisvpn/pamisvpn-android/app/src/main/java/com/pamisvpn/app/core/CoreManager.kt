package com.pamisvpn.app.core

import android.content.Context
import libv2ray.CoreCallbackHandler
import libv2ray.CoreController
import libv2ray.Libv2ray
import java.io.File
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

/**
 * پوشش نازک روی libv2ray.aar (پروژه 2dust/AndroidLibXrayLite — هسته Xray).
 *
 * ⚠️ API این AAR گاهی تغییر می‌کند. اگر کامپایل خطا داد، امضای توابع را با
 *    https://github.com/2dust/AndroidLibXrayLite (libv2ray_main.go و libv2ray_utils.go) تطبیق دهید.
 *    فقط همین یک فایل به AAR وابسته است.
 */
object CoreManager {
    private val assetsReady = CountDownLatch(1)
    private lateinit var dir: File

    const val PROBE_URL = "https://www.gstatic.com/generate_204"

    val xrayDir: File get() = dir
    fun hasGeoFiles(): Boolean = File(dir, "geoip.dat").length() > 0 && File(dir, "geosite.dat").length() > 0

    fun init(ctx: Context) {
        dir = File(ctx.filesDir, "xray").apply { mkdirs() }
        Libv2ray.initCoreEnv(dir.absolutePath, "")
        // کپی فایل‌های geo (۲۵ مگابایت) در پس‌زمینه
        Thread {
            try {
                for (n in listOf("geoip.dat", "geosite.dat")) {
                    val out = File(dir, n)
                    val size = try { ctx.assets.openFd(n).use { it.length } } catch (e: Exception) { -1L }
                    if (size > 0 && out.length() != size) {
                        ctx.assets.open(n).use { i -> out.outputStream().use { o -> i.copyTo(o) } }
                    }
                }
            } catch (_: Exception) {
            } finally {
                assetsReady.countDown()
            }
        }.start()
    }

    fun awaitAssets() { assetsReady.await(60, TimeUnit.SECONDS) }

    fun version(): String = try { Libv2ray.checkVersionX() } catch (e: Throwable) { "?" }

    /**
     * تست واقعی: یک نمونه موقت از Xray با همین کانفیگ بالا می‌آید و یک درخواست HTTPS
     * به generate_204 از مسیر پروکسی می‌فرستد. اگر جواب 204/200 برگشت یعنی کانفیگ واقعاً کار می‌کند.
     * خروجی: تأخیر به میلی‌ثانیه، یا -1 در صورت شکست.
     */
    fun measure(configJson: String, url: String = PROBE_URL): Long = try {
        Libv2ray.measureOutboundDelay(configJson, url)
    } catch (e: Throwable) {
        -1L
    }

    private val callback = object : CoreCallbackHandler {
        // gomobile maps Go's platform-width int to Java/Kotlin Long.
        override fun startup(): Long = 0
        override fun shutdown(): Long = 0
        override fun onEmitStatus(code: Long, msg: String?): Long = 0
    }

    fun newController(): CoreController = Libv2ray.newCoreController(callback)
}
