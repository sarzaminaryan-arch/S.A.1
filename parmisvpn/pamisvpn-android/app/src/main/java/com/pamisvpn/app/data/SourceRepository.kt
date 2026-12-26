package com.pamisvpn.app.data

import android.content.Context
import com.pamisvpn.app.diagnostics.DiagnosticLog
import com.pamisvpn.app.model.Profile
import com.pamisvpn.app.parser.LinkParser
import com.pamisvpn.app.parser.ParseBatch
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL

/** دریافت لیست کانفیگ‌ها از منابع GitHub (assets/sources.json) + ساب‌های شخصی کاربر */
object SourceRepository {

    private const val MAX_BYTES = 12 * 1024 * 1024

    private data class Src(val name: String, val urls: List<String>)
    private data class DownloadResult(
        val body: String?,
        val httpCode: Int,
        val bytesRead: Int,
        val error: Exception?,
    )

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

    /** Read only bounded response bytes; neither the URL nor the response body is logged. */
    private fun download(url: String): DownloadResult {
        var connection: HttpURLConnection? = null
        var code = -1
        var bytesRead = 0
        try {
            connection = URL(url).openConnection() as HttpURLConnection
            connection.connectTimeout = 12_000
            connection.readTimeout = 25_000
            connection.setRequestProperty("User-Agent", "PamisVPN/1.0")
            code = connection.responseCode
            val stream = if (code in 200..299) connection.inputStream else connection.errorStream
            val output = ByteArrayOutputStream()
            val buffer = ByteArray(16 * 1024)
            var tooLarge = false
            stream?.use { input ->
                while (true) {
                    val count = input.read(buffer)
                    if (count < 0) break
                    bytesRead += count
                    if (bytesRead > MAX_BYTES) {
                        tooLarge = true
                        break
                    }
                    output.write(buffer, 0, count)
                }
            }
            if (code !in 200..299) {
                return DownloadResult(null, code, bytesRead, IOException("HTTP $code"))
            }
            if (tooLarge) {
                return DownloadResult(null, code, bytesRead, IOException("response exceeds byte limit"))
            }
            return DownloadResult(String(output.toByteArray(), Charsets.UTF_8), code, bytesRead, null)
        } catch (e: Exception) {
            return DownloadResult(null, code, bytesRead, e)
        } finally {
            connection?.disconnect()
        }
    }

    /** هر آدرس (mirror) به ترتیب امتحان می‌شود تا یکی جواب دهد. */
    private fun downloadAny(urls: List<String>, source: String): String? {
        urls.forEachIndexed { index, url ->
            val result = download(url)
            DiagnosticLog.event(
                "subscription_http",
                "HTTP response",
                mapOf(
                    "source" to source,
                    "mirror" to (index + 1).toString(),
                    "http" to result.httpCode.toString(),
                    "bytes_read" to result.bytesRead.toString(),
                ),
            )
            result.error?.let {
                DiagnosticLog.failure(
                    "subscription_http",
                    error = it,
                    reason = "HTTP ${result.httpCode}; bytes_read=${result.bytesRead}",
                )
            }
            if (!result.body.isNullOrBlank()) return result.body
        }
        return null
    }

    private fun recordParse(source: String, batch: ParseBatch) {
        DiagnosticLog.parseResult(source, batch.profiles.size, batch.rejected, batch.skipped)
    }

    suspend fun fetchAll(ctx: Context, onPhase: (String) -> Unit): List<Profile> = withContext(Dispatchers.IO) {
        val (sources, maxPer) = try {
            loadSources(ctx)
        } catch (e: Exception) {
            DiagnosticLog.failure("source_config", error = e)
            emptyList<Src>() to 2500
        }
        // The raw custom subscription URL stays in Store; only the fixed label is logged.
        val custom = Store.customSubs().map { Src("custom-sub", listOf(it)) }
        var done = 0
        val total = sources.size + custom.size
        val results = coroutineScope {
            (sources + custom).map { s ->
                async {
                    val source = if (s.name == "custom-sub") "custom" else s.name
                    val body = downloadAny(s.urls, source)
                    val list = if (body == null) {
                        emptyList()
                    } else {
                        val batch = LinkParser.parseManyDetailed(body, source, maxPer)
                        recordParse(source, batch)
                        batch.profiles
                    }
                    synchronized(this@SourceRepository) {
                        done++
                        onPhase("دریافت منابع GitHub… $done/$total")
                    }
                    list
                }
            }.awaitAll()
        }.flatten()

        if (results.isNotEmpty()) return@withContext results

        // اینترنت/GitHub در دسترس نیست → نسخه آفلاین داخل APK
        onPhase("GitHub در دسترس نیست؛ استفاده از نسخه آفلاین…")
        try {
            val seed = ctx.assets.open("seed_configs.txt").bufferedReader().use { it.readText() }
            val batch = LinkParser.parseManyDetailed(seed, "seed")
            recordParse("seed", batch)
            batch.profiles
        } catch (e: Exception) {
            DiagnosticLog.failure("offline_seed", error = e)
            emptyList()
        }
    }
}
