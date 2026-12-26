package com.pamisvpn.app.parser

import com.pamisvpn.app.model.Profile
import com.pamisvpn.app.model.Proto

/**
 * مرحله صفر سلامت‌سنجی: کانفیگ‌های ساختگی و ناقص را بدون هیچ ترافیکی تشخیص می‌دهد.
 * خیلی از لیست‌های عمومی پر از ورودی‌های تزئینی مثل 127.0.0.1 یا UUID الکی هستند.
 * خروجی: null = ساختار سالم است | متن فارسی = دلیل خراب بودن (علامت قرمز)
 */
object Validator {
    private val uuid = Regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
    private val ipv4 = Regex("^(\\d{1,3})\\.(\\d{1,3})\\.(\\d{1,3})\\.(\\d{1,3})$")
    private val domain = Regex("^(?=.{1,253}$)([a-zA-Z0-9_]([a-zA-Z0-9_-]{0,61}[a-zA-Z0-9_])?\\.)+[a-zA-Z]{2,63}$")
    private val ssMethods = setOf(
        "aes-128-gcm", "aes-256-gcm", "chacha20-ietf-poly1305", "chacha20-poly1305",
        "2022-blake3-aes-128-gcm", "2022-blake3-aes-256-gcm", "2022-blake3-chacha20-poly1305",
    )
    private val networks = setOf("tcp", "ws", "grpc", "httpupgrade", "xhttp", "h2", "http")

    fun check(p: Profile): String? {
        val h = p.host.trim().lowercase()
        if (h.isEmpty()) return "آدرس سرور خالی است"
        if (p.port !in 1..65535) return "پورت نامعتبر"

        val m = ipv4.matchEntire(h)
        if (m != null) {
            val o = m.groupValues.drop(1).map { it.toInt() }
            if (o.any { it > 255 }) return "آی‌پی نامعتبر"
            if (o[0] == 0 || o[0] == 127 || o[0] == 10 || o[0] >= 224) return "آی‌پی محلی/ساختگی (${p.host})"
            if (o[0] == 192 && o[1] == 168) return "آی‌پی محلی/ساختگی (${p.host})"
            if (o[0] == 172 && o[1] in 16..31) return "آی‌پی محلی/ساختگی (${p.host})"
            if (o[0] == 169 && o[1] == 254) return "آی‌پی محلی/ساختگی (${p.host})"
        } else if (h.contains(':')) {
            if (h == "::" || h == "::1" || h.startsWith("fe80") || h.startsWith("fc") || h.startsWith("fd")) return "آی‌پی ۶ محلی/ساختگی"
        } else {
            if (h == "localhost" || !domain.matches(h)) return "نام دامنه نامعتبر"
        }

        if (p.network !in networks) return "نوع انتقال پشتیبانی‌نشده (${p.network})"
        if (p.security !in setOf("none", "tls", "reality")) return "امنیت ناشناخته (${p.security})"

        when (p.proto) {
            Proto.VLESS, Proto.VMESS -> {
                if (!uuid.matches(p.secret)) return "UUID نامعتبر یا ساختگی"
            }
            Proto.TROJAN -> if (p.secret.isBlank()) return "رمز Trojan خالی است"
            Proto.SS -> {
                if (p.method !in ssMethods) return "رمزگذاری SS پشتیبانی نمی‌شود (${p.method})"
                if (p.secret.isBlank()) return "رمز Shadowsocks خالی است"
            }
        }

        if (p.security == "reality") {
            if (p.pbk.length < 40) return "Reality: کلید عمومی (pbk) ناقص است"
            if (p.sni.isBlank()) return "Reality: SNI خالی است"
            if (p.sid.length > 16 || !p.sid.all { it.isDigit() || it.lowercaseChar() in 'a'..'f' }) return "Reality: shortId نامعتبر"
        }
        if (p.flow.isNotBlank() && p.security == "none") return "flow بدون TLS/Reality کار نمی‌کند"
        if (p.network == "grpc" && p.serviceName.isBlank() && p.path.isBlank()) { /* مجاز */ }
        return null
    }
}
