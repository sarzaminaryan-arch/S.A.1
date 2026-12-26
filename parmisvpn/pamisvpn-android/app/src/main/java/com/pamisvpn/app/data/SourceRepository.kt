package com.pamisvpn.app.data

import android.content.Context
import com.pamisvpn.app.model.Profile
import com.pamisvpn.app.parser.LinkParser
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

/** دریافت لیست کانفیگ‌ها از منابع GitHub (assets/sources.json) + ساب‌های شخصی کاربر */
object SourceRepository {

    private const val MAX_BYTES = 12 * 1024 * 1024

    private data class Src(val name: String, val urls: List<String>)

    private fun loadSources(ctx: Context): Pair<List<Src>, Int> {
        val json = JSONObject(ctx.assets.open("sources.json").bufferedReader().use { it.readText() })
        val arr = json.getJSONArray("sources")
        val list = (0 until arr.length()).map {
            val o = arr.getJSONObject(it)
            val u = o.getJSONArray("urls")
            Src(o.getString("name"), (0 until u.length()).map { i -> u.getString(i) })
        }
        return list to json.optInt("maxPerSource", 2500)
    }

    private fun download(url: String): String? = try {
        val c = URL(url).openConnection() as HttpURLConnection
        c.connectTimeout = 12_000
        c.readTimeout = 25_000
        c.setRequestProperty("User-Agent", "PamisVPN/1.0")
        c.inputStream.use { ins ->
            val buf = java.io.ByteArrayOutputStream()
            val tmp = ByteArray(16 * 1024)
            while (true) {
                val n = ins.read(tmp)
                if (n < 0) break
                buf.write(tmp, 0, n)
                if (buf.size() > MAX_BYTES) break
            }
            String(buf.toByteArray(), Charsets.UTF_8)
        }
    } catch (e: Exception) {
        null
    }

    /** هر آدرس (mirror) به ترتیب امتحان می‌شود تا یکی جواب دهد */
    private fun downloadAny(urls: List<String>): String? {
        for (u in urls) {
            val body = download(u)
            if (!body.isNullOrBlank()) return body
        }
        return null
    }

    suspend fun fetchAll(ctx: Context, onPhase: (String) -> Unit): List<Profile> = withContext(Dispatchers.IO) {
        val (sources, maxPer) = loadSources(ctx)
        val custom = Store.customSubs().map { Src("custom-sub", listOf(it)) }
        var done = 0
        val total = sources.size + custom.size
        val results = coroutineScope {
            (sources + custom).map { s ->
                async {
                    val body = downloadAny(s.urls)
                    val list = if (body == null) emptyList()
                    else LinkParser.parseMany(body, if (s.name == "custom-sub") "custom" else s.name, maxPer)
                    synchronized(this@SourceRepository) { done++; onPhase("دریافت منابع GitHub… $done/$total") }
                    list
                }
            }.awaitAll()
        }.flatten()

        if (results.isNotEmpty()) return@withContext results

        // اینترنت/GitHub در دسترس نیست → نسخه آفلاین داخل APK
        onPhase("GitHub در دسترس نیست؛ استفاده از نسخه آفلاین…")
        try {
            val seed = ctx.assets.open("seed_configs.txt").bufferedReader().use { it.readText() }
            LinkParser.parseMany(seed, "seed")
        } catch (e: Exception) {
            emptyList()
        }
    }
}
