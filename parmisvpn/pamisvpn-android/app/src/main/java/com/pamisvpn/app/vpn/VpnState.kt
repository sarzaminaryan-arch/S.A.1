package com.pamisvpn.app.vpn

import com.pamisvpn.app.model.Profile
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow

enum class VpnStatus { IDLE, CONNECTING, CONNECTED, ERROR }

/** وضعیت اشتراکی بین UI و سرویس (هر دو در یک پروسه‌اند) */
object VpnState {
    val status = MutableStateFlow(VpnStatus.IDLE)
    val active = MutableStateFlow<Profile?>(null)
    val message = MutableStateFlow("")
    val connectedDelay = MutableStateFlow(-1L)

    /** شناسه کانفیگ‌هایی که هنگام اتصال شکست خوردند؛ UI آن‌ها را قرمز می‌کند */
    val failed = MutableSharedFlow<String>(extraBufferCapacity = 64)

    private val queue = ArrayDeque<Profile>()

    @Synchronized fun setQueue(list: List<Profile>) { queue.clear(); queue.addAll(list) }
    @Synchronized fun next(): Profile? = queue.removeFirstOrNull()
}
