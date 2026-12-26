package com.pamisvpn.app.parser

import android.util.Base64
import com.pamisvpn.app.model.Profile
import com.pamisvpn.app.model.Proto
import org.json.JSONObject
import java.net.URLDecoder

/** Aggregate parser outcome; rejected links themselves are never retained in this object. */
data class ParseBatch(
    val profiles: List<Profile>,
    val rejected: Map<String, Int>,
    val skipped: Int = 0,
) {
    val rejectedCount: Int get() = rejected.values.sum()
}

/** تبدیل لینک‌های اشتراکی (vless:// vmess:// trojan:// ss://) به Profile */
object LinkParser {

    fun parse(line: String, source: String = ""): Result<Profile> = try {
        val l = line.trim()
        when {
            l.startsWith("vless://") -> parseStd(l, "vless://", Proto.VLESS, source)
            l.startsWith("trojan://") -> parseStd(l, "trojan://", Proto.TROJAN, source)
            l.startsWith("vmess://") -> parseVmess(l, source)
            l.startsWith("ss://") -> parseSs(l, source)
            else -> Result.failure(IllegalArgumentException("پروتکل پشتیبانی‌نشده"))
        }
    } catch (e: Exception) {
        Result.failure(e)
    }

    /** متن کامل یک ساب‌اسکریپشن (متن ساده یا base64) → لیست پروفایل */
    fun parseMany(body: String, source: String, limit: Int = Int.MAX_VALUE): List<Profile> =
        parseManyDetailed(body, source, limit).profiles

    /**
     * Same parsing behavior as parseMany, plus aggregate counters for the local report.
     * Only fixed reason categories are returned; raw rejected lines are not stored.
     */
    fun parseManyDetailed(body: String, source: String, limit: Int = Int.MAX_VALUE): ParseBatch {
        val text = decodeSubscription(body)
        val out = ArrayList<Profile>()
        val rejected = LinkedHashMap<String, Int>()
        var skipped = 0
        for (line in text.lineSequence()) {
            if (out.size >= limit) break
            val t = line.trim()
            if (t.isEmpty() || t.startsWith("#")) {
                skipped++
                continue
            }
            val result = parse(t, source)
            val profile = result.getOrNull()
            if (profile != null) out.add(profile)
            else {
                val reason = rejectionReason(result.exceptionOrNull())
                rejected[reason] = (rejected[reason] ?: 0) + 1
            }
        }
        return ParseBatch(out, rejected, skipped)
    }

    private fun rejectionReason(error: Throwable?): String {
        val message = error?.message.orEmpty()
        return when {
            message.contains("پروتکل") -> "unsupported_protocol"
            message.contains("لینک ناقص") -> "incomplete_link"
            message.contains("plugin", ignoreCase = true) -> "plugin"
            message.contains("پورت") || message.contains("port", ignoreCase = true) -> "invalid_port"
            message.contains("ss") -> "invalid_shadowsocks"
            else -> error?.javaClass?.simpleName ?: "parse_error"
        }
    }

    fun decodeSubscription(body: String): String {
        val t = body.trim()
        if (t.contains("://")) return t
        return try { String(b64(t)) } catch (e: Exception) { t }
    }

    // ---------------------------------------------------------------- helpers

    private class Url(val user: String, val host: String, val port: Int, val q: Map<String, String>, val name: String)

    private fun dec(s: String): String = try { URLDecoder.decode(s, "UTF-8") } catch (e: Exception) { s }

    private fun b64(s: String): ByteArray {
        var x = s.trim().replace('-', '+').replace('_', '/')
        while (x.length % 4 != 0) x += "="
        return Base64.decode(x, Base64.DEFAULT)
    }

    private fun query(q: String): Map<String, String> {
        val m = HashMap<String, String>()
        for (part in q.split('&')) {
            if (part.isEmpty()) continue
            val i = part.indexOf('=')
            if (i < 0) m[part] = "" else m[part.substring(0, i)] = dec(part.substring(i + 1))
        }
        return m
    }

    private fun splitUrl(rest: String): Url? {
        var s = rest
        var name = ""
        val hash = s.indexOf('#')
        if (hash >= 0) { name = dec(s.substring(hash + 1)); s = s.substring(0, hash) }
        var q: Map<String, String> = emptyMap()
        val qm = s.indexOf('?')
        if (qm >= 0) { q = query(s.substring(qm + 1)); s = s.substring(0, qm) }
        s = s.trimEnd('/')
        val at = s.lastIndexOf('@')
        if (at < 0) return null
        val user = dec(s.substring(0, at))
        val hp = s.substring(at + 1)
        val host: String
        val portStr: String
        if (hp.startsWith("[")) {
            val e = hp.indexOf(']')
            if (e < 0) return null
            host = hp.substring(1, e)
            portStr = hp.substring(e + 1).removePrefix(":")
        } else {
            val c = hp.lastIndexOf(':')
            if (c < 0) return null
            host = hp.substring(0, c)
            portStr = hp.substring(c + 1)
        }
        val port = portStr.toIntOrNull() ?: return null
        return Url(user, host, port, q, name.trim())
    }

    private fun parseStd(l: String, prefix: String, proto: Proto, source: String): Result<Profile> {
        val u = splitUrl(l.removePrefix(prefix)) ?: return Result.failure(IllegalArgumentException("لینک ناقص"))
        val q = u.q
        val net = (q["type"] ?: "tcp").lowercase().let { if (it == "splithttp") "xhttp" else it }
        val sec = (q["security"]?.takeIf { it.isNotBlank() } ?: if (proto == Proto.TROJAN) "tls" else "none").lowercase()
        return Result.success(
            Profile(
                proto = proto, name = u.name, host = u.host, port = u.port, secret = u.user,
                flow = q["flow"] ?: "", network = net, security = sec,
                sni = q["sni"] ?: q["peer"] ?: "", fp = q["fp"] ?: "", alpn = q["alpn"] ?: "",
                pbk = q["pbk"] ?: "", sid = q["sid"] ?: "", spx = q["spx"] ?: "",
                path = q["path"] ?: "", hostHeader = q["host"] ?: "",
                serviceName = q["serviceName"] ?: q["path"].takeIf { net == "grpc" } ?: "",
                mode = q["mode"] ?: "", raw = l, source = source,
                encryption = q["encryption"]?.takeIf { it.isNotBlank() } ?: "none",
                headerType = q["headerType"]?.takeIf { it.isNotBlank() } ?: "none",
            )
        )
    }

    private fun parseVmess(l: String, source: String): Result<Profile> {
        val json = JSONObject(String(b64(l.removePrefix("vmess://"))))
        val net = json.optString("net", "tcp").lowercase().let { if (it == "splithttp") "xhttp" else it }
        val tls = json.optString("tls", "")
        val port = json.optString("port", "0").toIntOrNull() ?: return Result.failure(IllegalArgumentException("پورت"))
        return Result.success(
            Profile(
                proto = Proto.VMESS, name = json.optString("ps"), host = json.optString("add"), port = port,
                secret = json.optString("id"), method = json.optString("scy", "auto").ifBlank { "auto" },
                network = net, security = if (tls == "tls") "tls" else "none",
                sni = json.optString("sni"), fp = json.optString("fp"), alpn = json.optString("alpn"),
                path = json.optString("path"), hostHeader = json.optString("host"),
                serviceName = if (net == "grpc") json.optString("path") else "",
                headerType = json.optString("type", "none").ifBlank { "none" },
                raw = l, source = source,
            )
        )
    }

    private fun parseSs(l: String, source: String): Result<Profile> {
        var s = l.removePrefix("ss://")
        var name = ""
        val hash = s.indexOf('#')
        if (hash >= 0) { name = dec(s.substring(hash + 1)); s = s.substring(0, hash) }
        val qm = s.indexOf('?')
        if (qm >= 0) {
            if (s.substring(qm + 1).contains("plugin=")) return Result.failure(IllegalArgumentException("plugin"))
            s = s.substring(0, qm)
        }
        s = s.trimEnd('/')
        val method: String
        val pass: String
        val hostPort: String
        if (s.contains('@')) {
            val at = s.lastIndexOf('@')
            var cred = s.substring(0, at)
            if (!cred.contains(':')) cred = String(b64(cred)) else cred = dec(cred)
            val c = cred.indexOf(':')
            if (c < 0) return Result.failure(IllegalArgumentException("ss"))
            method = cred.substring(0, c); pass = cred.substring(c + 1); hostPort = s.substring(at + 1)
        } else {
            val all = String(b64(s))
            val at = all.lastIndexOf('@')
            if (at < 0) return Result.failure(IllegalArgumentException("ss"))
            val cred = all.substring(0, at)
            val c = cred.indexOf(':')
            if (c < 0) return Result.failure(IllegalArgumentException("ss"))
            method = cred.substring(0, c); pass = cred.substring(c + 1); hostPort = all.substring(at + 1)
        }
        val host: String
        val port: Int
        if (hostPort.startsWith("[")) {
            val e = hostPort.indexOf(']')
            host = hostPort.substring(1, e)
            port = hostPort.substring(e + 1).removePrefix(":").toIntOrNull() ?: return Result.failure(IllegalArgumentException("port"))
        } else {
            val c = hostPort.lastIndexOf(':')
            if (c < 0) return Result.failure(IllegalArgumentException("port"))
            host = hostPort.substring(0, c)
            port = hostPort.substring(c + 1).toIntOrNull() ?: return Result.failure(IllegalArgumentException("port"))
        }
        return Result.success(
            Profile(
                proto = Proto.SS, name = name.trim(), host = host, port = port, secret = pass,
                method = method.lowercase(), network = "tcp", security = "none", raw = l, source = source,
            )
        )
    }
}
