package com.pamisvpn.app.model

import java.security.MessageDigest

enum class Proto(val label: String) { VLESS("VLESS"), VMESS("VMess"), TROJAN("Trojan"), SS("Shadowsocks") }

/**
 * وضعیت سلامت یک کانفیگ:
 *  OK       → تست واقعی از داخل هسته Xray موفق بود (علامت سبز)
 *  SLOW     → کار می‌کند ولی کند است (علامت زرد)
 *  DEAD     → تست واقعی/TCP شکست خورد (علامت قرمز)
 *  INVALID  → کانفیگ ساختگی/ناقص است؛ اصلاً نباید تست شود (علامت قرمز)
 */
enum class Health { UNTESTED, TESTING, OK, SLOW, DEAD, INVALID;

    val isBad get() = this == DEAD || this == INVALID
    val isGood get() = this == OK || this == SLOW
}

data class Profile(
    val proto: Proto,
    val name: String,
    val host: String,
    val port: Int,
    /** uuid برای vless/vmess، رمز برای trojan/ss */
    val secret: String,
    /** cipher برای ss، security برای vmess */
    val method: String = "",
    val flow: String = "",
    val network: String = "tcp",
    val security: String = "none",
    val sni: String = "",
    val fp: String = "",
    val alpn: String = "",
    val pbk: String = "",
    val sid: String = "",
    val spx: String = "",
    val path: String = "",
    val hostHeader: String = "",
    val serviceName: String = "",
    val mode: String = "",
    /** VLESS encryption (none یا mlkem768x25519plus…) */
    val encryption: String = "none",
    /** tcp header: none | http */
    val headerType: String = "none",
    val raw: String = "",
    val source: String = "",
    val health: Health = Health.UNTESTED,
    val delayMs: Long = -1,
    val reason: String = "",
) {
    /** شناسه پایدار؛ برای حذف تکراری‌ها و ذخیره نتیجه تست */
    val id: String by lazy {
        val key = listOf(proto, host.lowercase(), port, secret, network, path, sni, pbk).joinToString("|")
        MessageDigest.getInstance("SHA-1").digest(key.toByteArray())
            .joinToString("") { "%02x".format(it) }.take(16)
    }

    val title: String get() = name.ifBlank { "$host:$port" }
    val isCustom: Boolean get() = source == "custom"
}
