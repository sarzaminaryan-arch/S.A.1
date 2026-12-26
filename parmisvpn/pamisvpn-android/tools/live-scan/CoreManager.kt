package com.pamisvpn.app.core

import com.pamisvpn.app.diagnostics.DiagnosticLog
import org.json.JSONArray
import org.json.JSONObject
import java.io.BufferedInputStream
import java.io.ByteArrayOutputStream
import java.io.EOFException
import java.io.IOException
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.ServerSocket
import java.net.Socket
import java.net.SocketTimeoutException
import java.net.URI
import java.nio.charset.StandardCharsets
import java.nio.file.Files
import java.nio.file.attribute.PosixFilePermissions
import java.util.concurrent.TimeUnit
import javax.net.ssl.SSLException
import javax.net.ssl.SSLSocket
import javax.net.ssl.SSLSocketFactory

class ConfigLoadException : IOException("Xray rejected the configuration")
class CoreStartException : IOException("Xray did not start")
class SocksRejectedException : IOException("SOCKS rejected the request")
class TlsException : IOException("TLS handshake failed")
class ProbeTimeoutException : IOException("probe timed out")
class HttpStatusException : IOException("unexpected HTTP status")
class ProbeIOException : IOException("probe I/O failed")

data class CoreMeasureResult(val delay: Long, val error: Throwable? = null)

/** Desktop bridge: official pinned Xray CLI + a loopback SOCKS inbound, no Android dependencies. */
object CoreManager {
    const val PROBE_URL = "https://www.gstatic.com/generate_204"
    val PROBE_URLS = listOf(PROBE_URL, "https://www.google.com/generate_204")
    private const val TIMEOUT_MS = 12_000L
    private val xray: String get() = System.getProperty("pamis.xray", "xray")

    fun version(): String = try {
        val process = ProcessBuilder(xray, "version").redirectErrorStream(true).start()
        if (!process.waitFor(5, TimeUnit.SECONDS)) { process.destroyForcibly(); "unavailable" } else {
            val text = process.inputStream.bufferedReader().readText()
            Regex("(?i)Xray\\s+([0-9][0-9.]+)").find(text)?.groupValues?.get(1) ?: "unavailable"
        }
    } catch (_: Exception) { "unavailable" }

    fun measureDetailed(configJson: String, url: String = PROBE_URL): CoreMeasureResult {
        val urls = if (url == PROBE_URL) PROBE_URLS else listOf(url)
        var last: Throwable? = null
        urls.forEachIndexed { index, candidate ->
            val result = probeUrl(configJson, candidate)
            if (result.delay >= 0) return result
            last = result.error
            if (index < urls.lastIndex) DiagnosticLog.event("core_probe", "trying fallback probe")
        }
        return CoreMeasureResult(-1, last ?: ProbeIOException())
    }

    private fun privateTemp(prefix: String, suffix: String): java.nio.file.Path = try {
        Files.createTempFile(prefix, suffix, PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")))
    } catch (_: UnsupportedOperationException) { Files.createTempFile(prefix, suffix) }

    private fun probeUrl(configJson: String, url: String): CoreMeasureResult {
        val deadline = System.nanoTime() + TimeUnit.MILLISECONDS.toNanos(TIMEOUT_MS)
        // Xray's default auto format uses the filename extension; .tmp is rejected before loading JSON.
        val config = privateTemp("pamis-xray-config-", ".json")
        val log = privateTemp("pamis-xray-log-", ".log")
        var process: Process? = null
        try {
            val port = ServerSocket(0, 1, InetAddress.getByName("127.0.0.1")).use { it.localPort }
            val json = JSONObject(configJson)
            json.put("inbounds", JSONArray().put(JSONObject().put("tag", "probe-in")
                .put("listen", "127.0.0.1").put("port", port).put("protocol", "socks")
                .put("settings", JSONObject().put("auth", "noauth").put("udp", false))))
            Files.writeString(config, json.toString(), StandardCharsets.UTF_8)
            process = ProcessBuilder(xray, "run", "-c", config.toString()).redirectErrorStream(true)
                .redirectOutput(log.toFile()).start()
            val readyDeadline = minOf(deadline, System.nanoTime() + TimeUnit.SECONDS.toNanos(2))
            var ready = false
            while (System.nanoTime() < readyDeadline) {
                if (!process.isAlive) {
                    val text = try { Files.readString(log).lowercase() } catch (_: Exception) { "" }
                    return CoreMeasureResult(-1, if (process.exitValue() == 23 || text.contains("failed to get format") || text.contains("failed to parse") || text.contains("invalid config")) ConfigLoadException() else CoreStartException())
                }
                try { Socket().use { it.connect(InetSocketAddress("127.0.0.1", port), 100) }; ready = true; break }
                catch (_: IOException) { Thread.sleep(35) }
            }
            if (!ready) return CoreMeasureResult(-1, CoreStartException())
            var min = Long.MAX_VALUE
            var success = false
            var last: Throwable? = null
            repeat(2) {
                if (System.nanoTime() >= deadline) return@repeat
                val start = System.nanoTime()
                try {
                    request(port, URI(url), deadline, 0)
                    val elapsed = TimeUnit.NANOSECONDS.toMillis(System.nanoTime() - start)
                    min = minOf(min, elapsed)
                    success = true
                } catch (e: Throwable) { last = e }
            }
            return if (success) CoreMeasureResult(min) else CoreMeasureResult(-1, last ?: ProbeTimeoutException())
        } catch (e: SocketTimeoutException) { return CoreMeasureResult(-1, ProbeTimeoutException())
        } catch (e: SSLException) { return CoreMeasureResult(-1, TlsException())
        } catch (_: Exception) { return CoreMeasureResult(-1, CoreStartException())
        } finally {
            process?.let { p ->
                if (p.isAlive) { p.destroy(); if (!p.waitFor(500, TimeUnit.MILLISECONDS)) p.destroyForcibly() }
            }
            Files.deleteIfExists(config)
            Files.deleteIfExists(log)
        }
    }

    private fun remaining(deadline: Long): Int =
        TimeUnit.NANOSECONDS.toMillis(deadline - System.nanoTime()).coerceAtLeast(0).toInt()

    private fun timeout(deadline: Long): Int = remaining(deadline).also { if (it == 0) throw ProbeTimeoutException() }

    private fun readExactly(input: BufferedInputStream, count: Int): ByteArray {
        val bytes = ByteArray(count)
        var offset = 0
        while (offset < count) {
            val n = input.read(bytes, offset, count - offset)
            if (n < 0) throw EOFException()
            offset += n
        }
        return bytes
    }

    private fun line(input: BufferedInputStream): String {
        val out = ByteArrayOutputStream()
        while (out.size() < 16_384) {
            val byte = input.read()
            if (byte < 0) throw EOFException()
            if (byte == 10) break
            if (byte != 13) out.write(byte)
        }
        return out.toString(StandardCharsets.ISO_8859_1)
    }

    private fun request(port: Int, uri: URI, deadline: Long, redirects: Int) {
        if (redirects > 5 || uri.host.isNullOrEmpty() || uri.scheme !in setOf("http", "https")) throw ProbeIOException()
        val host = uri.host
        val targetPort = if (uri.port > 0) uri.port else if (uri.scheme == "https") 443 else 80
        try {
            Socket().use { tunnel ->
                tunnel.connect(InetSocketAddress("127.0.0.1", port), minOf(1000, timeout(deadline)))
                tunnel.soTimeout = minOf(6000, timeout(deadline))
                val out = tunnel.getOutputStream()
                val input = BufferedInputStream(tunnel.getInputStream())
                out.write(byteArrayOf(5, 1, 0)); out.flush()
                val greeting = readExactly(input, 2)
                if (greeting[0].toInt() != 5 || greeting[1].toInt() != 0) throw SocksRejectedException()
                val hostname = host.toByteArray(StandardCharsets.US_ASCII)
                val connect = ByteArrayOutputStream()
                connect.write(5); connect.write(1); connect.write(0); connect.write(3); connect.write(hostname.size)
                connect.write(hostname); connect.write(targetPort shr 8); connect.write(targetPort and 255)
                out.write(connect.toByteArray()); out.flush()
                val reply = readExactly(input, 4)
                if (reply[1].toInt() != 0) throw SocksRejectedException()
                val addressLength = when (reply[3].toInt()) { 1 -> 4; 4 -> 16; 3 -> input.read(); else -> -1 }
                if (addressLength < 0) throw SocksRejectedException()
                readExactly(input, addressLength + 2)
                val stream = if (uri.scheme == "https") {
                    ((SSLSocketFactory.getDefault() as SSLSocketFactory).createSocket(tunnel, host, targetPort, true) as SSLSocket).also {
                        it.soTimeout = minOf(6000, timeout(deadline)); it.startHandshake()
                    }
                } else tunnel
                stream.soTimeout = timeout(deadline)
                val path = (uri.rawPath?.takeIf { it.isNotEmpty() } ?: "/") + (uri.rawQuery?.let { "?$it" } ?: "")
                val defaultPort = if (uri.scheme == "https") 443 else 80
                val hostHeader = if (uri.port > 0 && uri.port != defaultPort) "$host:${uri.port}" else host
                val request = "GET $path HTTP/1.1\r\nHost: $hostHeader\r\nUser-Agent: Go-http-client/1.1\r\nConnection: close\r\n\r\n"
                stream.getOutputStream().write(request.toByteArray(StandardCharsets.US_ASCII)); stream.getOutputStream().flush()
                val response = BufferedInputStream(stream.getInputStream())
                val status = line(response).split(' ').getOrNull(1)?.toIntOrNull() ?: throw ProbeIOException()
                val headers = linkedMapOf<String, String>()
                while (true) {
                    val header = line(response)
                    if (header.isEmpty()) break
                    val colon = header.indexOf(':')
                    if (colon > 0) headers[header.substring(0, colon).lowercase()] = header.substring(colon + 1).trim()
                }
                if (status in setOf(301, 302, 303, 307, 308)) {
                    val location = headers["location"] ?: throw HttpStatusException()
                    val next = uri.resolve(location)
                    if (next.scheme !in setOf("http", "https")) throw HttpStatusException()
                    stream.close()
                    request(port, next, deadline, redirects + 1)
                    return
                }
                if (status != 200 && status != 204) throw HttpStatusException()
                if (status == 204) return
                val length = headers["content-length"]?.toLongOrNull()
                if (length != null) {
                    var left = length
                    val buffer = ByteArray(8192)
                    while (left > 0) {
                        val n = response.read(buffer, 0, minOf(buffer.size.toLong(), left).toInt())
                        if (n < 0) throw EOFException()
                        left -= n
                    }
                } else if (headers["transfer-encoding"] != null || headers["connection"]?.equals("close", true) == true) {
                    val buffer = ByteArray(8192)
                    var total = 0
                    while (total < 1_048_576) {
                        val n = response.read(buffer)
                        if (n < 0) break
                        total += n
                    }
                }
            }
        } catch (e: ProbeTimeoutException) { throw e
        } catch (e: SocksRejectedException) { throw e
        } catch (e: HttpStatusException) { throw e
        } catch (e: SocketTimeoutException) { throw ProbeTimeoutException()
        } catch (e: SSLException) { throw TlsException()
        } catch (_: IOException) { throw ProbeIOException() }
    }
}
