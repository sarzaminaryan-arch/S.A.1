package com.pamisvpn.app.data

import android.content.Context
import android.content.SharedPreferences
import com.pamisvpn.app.model.Health
import com.pamisvpn.app.model.Profile
import com.pamisvpn.app.parser.LinkParser
import org.json.JSONArray
import org.json.JSONObject

/** ذخیره تنظیمات، کانفیگ‌های شخصی و آخرین نتیجه تست (کش) */
object Store {
    private lateinit var sp: SharedPreferences

    fun init(ctx: Context) {
        sp = ctx.getSharedPreferences("pamis", Context.MODE_PRIVATE)
    }

    var fragment: Boolean
        get() = sp.getBoolean("fragment", true)
        set(v) = sp.edit().putBoolean("fragment", v).apply()

    var bypassIran: Boolean
        get() = sp.getBoolean("bypassIran", true)
        set(v) = sp.edit().putBoolean("bypassIran", v).apply()

    var selectedId: String?
        get() = sp.getString("selected", null)
        set(v) = sp.edit().putString("selected", v).apply()

    // ---- کانفیگ‌های شخصی (سرور اختصاصی شما) و ساب‌های شخصی
    fun customConfigs(): List<String> = list("custom_configs")
    fun addCustomConfigs(raw: List<String>) = save("custom_configs", (customConfigs() + raw).distinct())
    fun removeCustomConfig(raw: String) = save("custom_configs", customConfigs() - raw)

    fun customSubs(): List<String> = list("custom_subs")
    fun addCustomSub(url: String) = save("custom_subs", (customSubs() + url).distinct())

    private fun list(key: String): List<String> {
        val a = JSONArray(sp.getString(key, "[]"))
        return (0 until a.length()).map { a.getString(it) }
    }

    private fun save(key: String, v: List<String>) {
        sp.edit().putString(key, JSONArray(v).toString()).apply()
    }

    // ---- کش نتایج
    fun saveCache(list: List<Profile>) {
        val a = JSONArray()
        list.take(400).forEach {
            a.put(JSONObject().put("r", it.raw).put("s", it.source).put("h", it.health.name)
                .put("d", it.delayMs).put("why", it.reason))
        }
        sp.edit().putString("cache", a.toString()).apply()
    }

    fun loadCache(): List<Profile> = try {
        val a = JSONArray(sp.getString("cache", "[]"))
        (0 until a.length()).mapNotNull {
            val o = a.getJSONObject(it)
            LinkParser.parse(o.getString("r"), o.optString("s")).getOrNull()?.copy(
                health = Health.valueOf(o.optString("h", "UNTESTED")).let { h -> if (h == Health.TESTING) Health.UNTESTED else h },
                delayMs = o.optLong("d", -1),
                reason = o.optString("why"),
            )
        }
    } catch (e: Exception) {
        emptyList()
    }
}
