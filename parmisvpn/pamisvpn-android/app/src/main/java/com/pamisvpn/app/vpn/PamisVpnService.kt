package com.pamisvpn.app.vpn

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.net.VpnService
import android.os.Build
import android.os.ParcelFileDescriptor
import androidx.core.app.NotificationCompat
import androidx.core.app.ServiceCompat
import androidx.core.content.ContextCompat
import com.pamisvpn.app.MainActivity
import com.pamisvpn.app.R
import com.pamisvpn.app.core.CoreManager
import com.pamisvpn.app.core.CoreOptions
import com.pamisvpn.app.core.XrayConfigBuilder
import com.pamisvpn.app.data.Store
import com.pamisvpn.app.model.Profile
import libv2ray.CoreController

/**
 * سرویس VPN:
 *  1) یک رابط TUN می‌سازد (Builder.establish)
 *  2) fd آن را به هسته Xray می‌دهد (ورودی tun از خود Xray، بدون نیاز به tun2socks جدا)
 *  3) اتصال را با یک درخواست واقعی تأیید می‌کند؛ اگر شکست خورد کانفیگ بعدیِ صف را امتحان می‌کند.
 *
 * خود اپ از VPN مستثنی است (addDisallowedApplication) تا ترافیک هسته دوباره داخل تونل نیفتد.
 */
class PamisVpnService : VpnService() {

    private var tun: ParcelFileDescriptor? = null
    private var controller: CoreController? = null
    @Volatile private var running = false

    companion object {
        const val ACTION_START = "com.pamisvpn.app.START"
        const val ACTION_STOP = "com.pamisvpn.app.STOP"
        private const val CHANNEL = "pamis_status"
        private const val NOTIF_ID = 1

        fun start(ctx: Context) {
            val i = Intent(ctx, PamisVpnService::class.java).setAction(ACTION_START)
            ContextCompat.startForegroundService(ctx, i)
        }

        fun stop(ctx: Context) {
            ctx.startService(Intent(ctx, PamisVpnService::class.java).setAction(ACTION_STOP))
        }
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) {
            Thread { shutdown() }.start()
            return START_NOT_STICKY
        }
        startForegroundCompat()
        VpnState.status.value = VpnStatus.CONNECTING
        VpnState.message.value = "در حال اتصال…"
        Thread { runQueue() }.start()
        return START_NOT_STICKY
    }

    override fun onRevoke() {
        shutdown()
    }

    override fun onDestroy() {
        teardown()
        super.onDestroy()
    }

    // ------------------------------------------------------------------ منطق اتصال

    private fun runQueue() {
        CoreManager.awaitAssets()
        while (true) {
            val p = VpnState.next() ?: break
            VpnState.active.value = p
            VpnState.message.value = "اتصال به ${p.title}…"
            if (tryStart(p)) {
                running = true
                VpnState.status.value = VpnStatus.CONNECTED
                VpnState.message.value = "متصل شدید"
                updateNotification(p)
                return
            }
            teardown()
            VpnState.failed.tryEmit(p.id)
        }
        VpnState.active.value = null
        VpnState.status.value = VpnStatus.ERROR
        VpnState.message.value = "هیچ کانفیگ سالمی وصل نشد. دوباره اسکن کنید."
        stopForegroundCompat()
        stopSelf()
    }

    private fun tryStart(p: Profile): Boolean {
        return try {
            val b = Builder()
                .setSession("PamisVPN")
                .setMtu(1500)
                .addAddress("10.10.14.1", 30)
                .addRoute("0.0.0.0", 0)
                .addDnsServer("1.1.1.1")
                .addDnsServer("8.8.8.8")
            b.addDisallowedApplication(packageName)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) b.setMetered(false)

            val pfd = b.establish() ?: return false
            tun = pfd

            val opts = CoreOptions(
                fragment = Store.fragment,
                bypassIran = Store.bypassIran,
                geoFilesPresent = CoreManager.hasGeoFiles(),
            )
            val ctl = CoreManager.newController()
            ctl.startLoop(XrayConfigBuilder.forVpn(p, opts), pfd.fd)
            controller = ctl

            // تأیید واقعی: از داخل هسته‌ای که الان بالا آمده یک درخواست می‌زنیم
            val d = try { CoreManager.measure(ctl) } catch (e: Throwable) { -1L }
            VpnState.connectedDelay.value = d
            d >= 0 // -1 means failure; zero is a valid sub-millisecond measurement.
        } catch (e: Throwable) {
            false
        }
    }

    private fun shutdown() {
        teardown()
        VpnState.active.value = null
        VpnState.connectedDelay.value = -1
        VpnState.status.value = VpnStatus.IDLE
        VpnState.message.value = ""
        stopForegroundCompat()
        stopSelf()
    }

    private fun teardown() {
        running = false
        try { controller?.stopLoop() } catch (_: Throwable) {}
        controller = null
        try { tun?.close() } catch (_: Throwable) {}
        tun = null
    }

    // ------------------------------------------------------------------ نوتیفیکیشن

    private fun buildNotification(text: String): Notification {
        val nm = getSystemService(NotificationManager::class.java)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            nm.createNotificationChannel(
                NotificationChannel(CHANNEL, getString(R.string.notif_channel), NotificationManager.IMPORTANCE_LOW)
            )
        }
        val open = PendingIntent.getActivity(
            this, 0, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE
        )
        val stop = PendingIntent.getService(
            this, 1, Intent(this, PamisVpnService::class.java).setAction(ACTION_STOP), PendingIntent.FLAG_IMMUTABLE
        )
        return NotificationCompat.Builder(this, CHANNEL)
            .setSmallIcon(R.drawable.ic_stat_vpn)
            .setContentTitle(getString(R.string.notif_title))
            .setContentText(text)
            .setContentIntent(open)
            .setOngoing(true)
            .addAction(0, getString(R.string.notif_stop), stop)
            .build()
    }

    private fun startForegroundCompat() {
        val n = buildNotification("در حال اتصال…")
        val type = if (Build.VERSION.SDK_INT >= 34) ServiceInfo.FOREGROUND_SERVICE_TYPE_SYSTEM_EXEMPTED else 0
        ServiceCompat.startForeground(this, NOTIF_ID, n, type)
    }

    private fun updateNotification(p: Profile) {
        getSystemService(NotificationManager::class.java).notify(NOTIF_ID, buildNotification(p.title))
    }

    private fun stopForegroundCompat() {
        ServiceCompat.stopForeground(this, ServiceCompat.STOP_FOREGROUND_REMOVE)
    }
}
