package com.pamisvpn.app.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.pamisvpn.app.core.CoreManager
import com.pamisvpn.app.data.SourceRepository
import com.pamisvpn.app.data.Store
import com.pamisvpn.app.health.HealthChecker
import com.pamisvpn.app.model.Health
import com.pamisvpn.app.model.Profile
import com.pamisvpn.app.parser.LinkParser
import com.pamisvpn.app.vpn.VpnState
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

enum class Filter { ALL, GOOD, BAD }

class MainViewModel(app: Application) : AndroidViewModel(app) {

    private val _profiles = MutableStateFlow<List<Profile>>(emptyList())
    val profiles: StateFlow<List<Profile>> = _profiles

    val scanning = MutableStateFlow(false)
    val phase = MutableStateFlow("آماده — برای پیدا کردن کانفیگ سالم «اسکن» را بزنید")
    val progress = MutableStateFlow(0f)
    val selectedId = MutableStateFlow(Store.selectedId)
    val filter = MutableStateFlow(Filter.ALL)
    val coreVersion = CoreManager.version()

    private val map = LinkedHashMap<String, Profile>()
    private var job: Job? = null
    private var lastPublish = 0L

    init {
        synchronized(map) { Store.loadCache().forEach { map[it.id] = it } }
        publish(true)
        viewModelScope.launch {
            // کانفیگی که موقع اتصال شکست خورد → قرمز
            VpnState.failed.collect { id ->
                synchronized(map) {
                    map[id]?.let { map[id] = it.copy(health = Health.DEAD, delayMs = -1, reason = "اتصال واقعی ناموفق بود") }
                }
                publish(true)
            }
        }
    }

    private fun rank(p: Profile): Int = when (p.health) {
        Health.OK -> 0; Health.SLOW -> 1; Health.TESTING -> 2; Health.UNTESTED -> 3
        Health.DEAD -> 4; Health.INVALID -> 5
    }

    private fun publish(force: Boolean = false) {
        val now = System.currentTimeMillis()
        if (!force && now - lastPublish < 300) return
        lastPublish = now
        val list = synchronized(map) { map.values.toList() }
        _profiles.value = list.sortedWith(compareBy<Profile>({ rank(it) }, { if (it.delayMs < 0) Long.MAX_VALUE else it.delayMs }))
    }

    private fun update(p: Profile) {
        synchronized(map) { map[p.id] = p }
        publish()
    }

    /** دریافت از GitHub + تست همه */
    fun scan() {
        if (scanning.value) return
        job = viewModelScope.launch(Dispatchers.Default) {
            scanning.value = true
            progress.value = 0f
            try {
                phase.value = "دریافت لیست‌ها از GitHub…"
                val fetched = SourceRepository.fetchAll(getApplication()) { phase.value = it }
                val custom = Store.customConfigs().mapNotNull { LinkParser.parse(it, "custom").getOrNull() }
                val all = (custom + fetched).distinctBy { it.id }
                if (all.isEmpty()) {
                    phase.value = "هیچ کانفیگی دریافت نشد؛ اینترنت را بررسی کنید."
                    return@launch
                }
                phase.value = "${all.size} کانفیگ دریافت شد"
                synchronized(map) { map.clear() }
                runChecks(all)
            } finally {
                scanning.value = false
            }
        }
    }

    /** اضافه کردن کانفیگ/ساب شخصی از متن (کلیپ‌بورد) و تست فوری آن‌ها */
    fun importText(text: String): Int {
        val t = text.trim()
        if (t.startsWith("http://") || t.startsWith("https://")) {
            Store.addCustomSub(t.lines().first().trim())
            scan()
            return 1
        }
        val parsed = LinkParser.parseMany(t, "custom")
        if (parsed.isEmpty()) return 0
        Store.addCustomConfigs(parsed.map { it.raw })
        if (!scanning.value) {
            job = viewModelScope.launch(Dispatchers.Default) {
                scanning.value = true
                try { runChecks(parsed) } finally { scanning.value = false }
            }
        }
        return parsed.size
    }

    private suspend fun runChecks(list: List<Profile>) {
        val checker = HealthChecker(
            fragment = Store.fragment,
            onUpdate = { update(it) },
            onPhase = { phase.value = it },
            onProgress = { progress.value = it },
        )
        checker.run(list)
        publish(true)
        val snapshot = synchronized(map) { map.values.toList() }
        Store.saveCache(snapshot.sortedBy { rank(it) })
        val good = snapshot.count { it.health.isGood }
        val bad = snapshot.count { it.health.isBad }
        phase.value = "پایان تست — $good سالم ✓   $bad خراب ✕"
        val sel = selectedId.value
        val selOk = sel != null && synchronized(map) { map[sel]?.health?.isGood == true }
        if (!selOk) {
            snapshot.filter { it.health == Health.OK }.minByOrNull { it.delayMs }?.let { select(it.id) }
        }
    }

    fun stopScan() { job?.cancel(); scanning.value = false; phase.value = "اسکن متوقف شد"; publish(true) }

    fun select(id: String) { selectedId.value = id; Store.selectedId = id }

    fun setFilter(f: Filter) { filter.value = f }

    /**
     * صف اتصال: ابتدا کانفیگ انتخاب‌شده (اگر سالم است)، سپس بهترین‌های سبز به ترتیب تأخیر.
     * اگر اولی وصل نشد سرویس خودکار بعدی را امتحان می‌کند.
     */
    fun buildQueue(): List<Profile> {
        val all = _profiles.value
        val sel = all.firstOrNull { it.id == selectedId.value && !it.health.isBad }
        val good = all.filter { it.health.isGood }.sortedBy { it.delayMs }
        return (listOfNotNull(sel) + good).distinctBy { it.id }.take(8)
    }

    fun remove(id: String) {
        synchronized(map) { map.remove(id)?.let { if (it.isCustom) Store.removeCustomConfig(it.raw) } }
        publish(true)
    }
}
