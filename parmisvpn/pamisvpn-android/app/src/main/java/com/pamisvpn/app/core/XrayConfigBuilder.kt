package com.pamisvpn.app.core

import com.pamisvpn.app.model.Profile
import com.pamisvpn.app.model.Proto
import org.json.JSONArray
import org.json.JSONObject

data class CoreOptions(
    /** Fragment روی TLS ClientHello؛ برای دور زدن فیلتر SNI در ایران (فقط روی TLS معمولی) */
    val fragment: Boolean = true,
    /** سایت‌ها و آی‌پی‌های ایرانی مستقیم (بدون VPN) باز شوند */
    val bypassIran: Boolean = true,
    val geoFilesPresent: Boolean = true,
    val mtu: Int = 1500,
)

/** ساخت JSON هسته Xray برای «تست سلامت» و «اتصال واقعی VPN» */
object XrayConfigBuilder {

    private fun arr(vararg v: Any) = JSONArray().apply { v.forEach { put(it) } }

    private fun csv(s: String): JSONArray = JSONArray().apply {
        s.split(',').map { it.trim() }.filter { it.isNotEmpty() }.forEach { put(it) }
    }

    /** خروجی پروکسی؛ برچسب "proxy" */
    fun outbound(p: Profile, useFragment: Boolean): JSONObject {
        val o = JSONObject().put("tag", "proxy")
        when (p.proto) {
            Proto.VLESS -> {
                o.put("protocol", "vless")
                val settings = JSONObject()
                    .put("address", p.host)
                    .put("port", p.port)
                    .put("id", p.secret)
                    .put("encryption", p.encryption.ifBlank { "none" })
                if (p.flow.isNotBlank()) settings.put("flow", p.flow)
                o.put("settings", settings)
            }
            Proto.VMESS -> {
                o.put("protocol", "vmess")
                o.put("settings", JSONObject()
                    .put("address", p.host)
                    .put("port", p.port)
                    .put("id", p.secret)
                    .put("security", p.method.ifBlank { "auto" }))
            }
            Proto.TROJAN -> {
                o.put("protocol", "trojan")
                o.put("settings", JSONObject()
                    .put("address", p.host)
                    .put("port", p.port)
                    .put("password", p.secret))
            }
            Proto.SS -> {
                o.put("protocol", "shadowsocks")
                o.put("settings", JSONObject()
                    .put("address", p.host)
                    .put("port", p.port)
                    .put("method", p.method)
                    .put("password", p.secret))
            }
        }
        o.put("streamSettings", stream(p, useFragment))
        return o
    }

    private fun stream(p: Profile, useFragment: Boolean): JSONObject {
        val s = JSONObject()
        // Xray-core v26.12.22 removed the HTTP/2 transport. Legacy HTTP/2
        // share links are imported as XHTTP stream-one instead of emitting
        // the removed h2 network and nonexistent httpSettings object.
        val legacyHttp = p.network == "http" || p.network == "h2"
        val net = if (legacyHttp) "xhttp" else p.network
        s.put("network", net)
        s.put("security", p.security)

        when (p.security) {
            "tls" -> {
                val t = JSONObject()
                t.put("serverName", p.sni.ifBlank { p.hostHeader.ifBlank { p.host } })
                t.put("fingerprint", p.fp.ifBlank { "chrome" })
                if (p.alpn.isNotBlank()) t.put("alpn", csv(p.alpn))
                s.put("tlsSettings", t)
            }
            "reality" -> {
                s.put("realitySettings", JSONObject()
                    .put("serverName", p.sni)
                    .put("fingerprint", p.fp.ifBlank { "chrome" })
                    .put("publicKey", p.pbk)
                    .put("shortId", p.sid)
                    .put("spiderX", p.spx))
            }
        }

        val hostH = p.hostHeader.ifBlank { p.sni }
        when (net) {
            "tcp" -> if (p.headerType == "http") s.put("tcpSettings", JSONObject().put("header", JSONObject()
                .put("type", "http")
                .put("request", JSONObject()
                    .put("path", arr(p.path.ifBlank { "/" }))
                    .put("headers", JSONObject().put("Host", if (hostH.isBlank()) JSONArray() else csv(hostH))))))
            "ws" -> s.put("wsSettings", JSONObject()
                .put("path", p.path.ifBlank { "/" })
                .put("headers", JSONObject().apply { if (hostH.isNotBlank()) put("Host", hostH) }))
            "grpc" -> s.put("grpcSettings", JSONObject()
                .put("serviceName", p.serviceName.ifBlank { p.path })
                .put("multiMode", p.mode == "multi"))
            "httpupgrade" -> s.put("httpupgradeSettings", JSONObject()
                .put("path", p.path.ifBlank { "/" }).put("host", hostH))
            "xhttp" -> s.put("xhttpSettings", JSONObject()
                .put("path", p.path.ifBlank { "/" }).put("host", hostH)
                .put("mode", if (legacyHttp) "stream-one" else p.mode.ifBlank { "auto" }))
        }

        // Fragment فقط روی TLS معمولی؛ روی Reality لازم نیست و گاهی ضرر دارد
        if (useFragment && p.security == "tls") {
            s.put("sockopt", JSONObject().put("dialerProxy", "fragment"))
        }
        return s
    }

    private fun fragmentOutbound() = JSONObject()
        .put("tag", "fragment").put("protocol", "freedom")
        .put("settings", JSONObject()
            .put("fragment", JSONObject()
                .put("packets", "tlshello").put("length", "100-200").put("interval", "10-20")))

    private fun direct() = JSONObject().put("tag", "direct").put("protocol", "freedom")
    private fun block() = JSONObject().put("tag", "block").put("protocol", "blackhole")

    /** کانفیگ سبک برای تست: فقط outbound ها (اولین outbound پیش‌فرض است) */
    fun forProbe(p: Profile, fragment: Boolean): String {
        val useFrag = fragment && p.security == "tls"
        val outs = JSONArray().put(outbound(p, useFrag)).put(direct())
        if (useFrag) outs.put(fragmentOutbound())
        return JSONObject()
            .put("log", JSONObject().put("loglevel", "none"))
            .put("outbounds", outs)
            .toString()
    }

    /** کنترل بدون کانفیگ کاربر: تنها یک outbound مستقیم freedom برای measureOutboundDelay. */
    fun freedomProbeConfig(): String = JSONObject()
        .put("log", JSONObject().put("loglevel", "none"))
        .put("outbounds", JSONArray().put(JSONObject()
            .put("tag", "proxy")
            .put("protocol", "freedom")
            .put("settings", JSONObject())))
        .toString()

    /** کانفیگ کامل VPN با ورودی TUN (fd توسط VpnService به هسته داده می‌شود) */
    fun forVpn(p: Profile, o: CoreOptions): String {
        val useFrag = o.fragment && p.security == "tls"
        val outs = JSONArray().put(outbound(p, useFrag)).put(direct()).put(block())
            .put(JSONObject().put("tag", "dns-out").put("protocol", "dns"))
        if (useFrag) outs.put(fragmentOutbound())

        val rules = JSONArray()
        // DNS برنامه‌ها را هسته خودش جواب می‌دهد (از مسیر پروکسی)
        rules.put(JSONObject().put("type", "field").put("inboundTag", arr("tun-in"))
            .put("network", "udp").put("port", "53").put("outboundTag", "dns-out"))
        rules.put(JSONObject().put("type", "field").put("ip", arr("geoip:private")).put("outboundTag", "direct"))
        if (o.bypassIran) {
            val domains = JSONArray().put("regexp:\\.ir$")
            if (o.geoFilesPresent) domains.put("geosite:category-ir")
            rules.put(JSONObject().put("type", "field").put("domain", domains).put("outboundTag", "direct"))
            if (o.geoFilesPresent) {
                rules.put(JSONObject().put("type", "field").put("ip", arr("geoip:ir")).put("outboundTag", "direct"))
            }
        }
        rules.put(JSONObject().put("type", "field").put("network", "tcp,udp").put("outboundTag", "proxy"))

        val inbound = JSONObject()
            .put("tag", "tun-in").put("protocol", "tun")
            .put("settings", JSONObject().put("name", "xray0").put("mtu", o.mtu).put("userLevel", 0))
            .put("sniffing", JSONObject().put("enabled", true)
                .put("destOverride", arr("http", "tls", "quic")).put("routeOnly", true))

        return JSONObject()
            .put("log", JSONObject().put("loglevel", "warning"))
            .put("dns", JSONObject().put("servers", arr("1.1.1.1", "8.8.8.8")).put("queryStrategy", "UseIPv4"))
            .put("inbounds", arr(inbound))
            .put("outbounds", outs)
            .put("routing", JSONObject().put("domainStrategy", "IPIfNonMatch").put("rules", rules))
            .toString()
    }
}
