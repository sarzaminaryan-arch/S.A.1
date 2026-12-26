package com.pamisvpn.app

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.net.VpnService
import android.os.Build
import android.os.Bundle
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.viewModels
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.LayoutDirection
import com.pamisvpn.app.ui.HomeScreen
import com.pamisvpn.app.ui.MainViewModel
import com.pamisvpn.app.ui.PamisTheme
import com.pamisvpn.app.vpn.PamisVpnService
import com.pamisvpn.app.vpn.VpnState
import com.pamisvpn.app.vpn.VpnStatus

class MainActivity : ComponentActivity() {
    private val vm: MainViewModel by viewModels()

    private val vpnPermission =
        registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { r ->
            if (r.resultCode == RESULT_OK) PamisVpnService.start(this)
            else Toast.makeText(this, "اجازه VPN داده نشد", Toast.LENGTH_SHORT).show()
        }

    private val notifPermission =
        registerForActivityResult(ActivityResultContracts.RequestPermission()) { }

    private val legacyStoragePermission =
        registerForActivityResult(ActivityResultContracts.RequestPermission()) { }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge(
            statusBarStyle = SystemBarStyle.dark(Color.TRANSPARENT),
            navigationBarStyle = SystemBarStyle.dark(Color.TRANSPARENT),
        )
        if (Build.VERSION.SDK_INT >= 33) notifPermission.launch(Manifest.permission.POST_NOTIFICATIONS)
        if (Build.VERSION.SDK_INT <= 28 &&
            checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE) != PackageManager.PERMISSION_GRANTED
        ) {
            legacyStoragePermission.launch(Manifest.permission.WRITE_EXTERNAL_STORAGE)
        }

        setContent {
            PamisTheme {
                CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Rtl) {
                    HomeScreen(vm, onToggle = ::toggle)
                }
            }
        }
    }

    private fun toggle() {
        val st = VpnState.status.value
        if (st == VpnStatus.CONNECTED || st == VpnStatus.CONNECTING) {
            PamisVpnService.stop(this)
            return
        }
        val queue = vm.buildQueue()
        if (queue.isEmpty()) {
            Toast.makeText(this, "ابتدا «اسکن و تست» را بزنید تا کانفیگ سالم پیدا شود", Toast.LENGTH_LONG).show()
            return
        }
        VpnState.setQueue(queue)
        val i: Intent? = VpnService.prepare(this)
        if (i != null) vpnPermission.launch(i) else PamisVpnService.start(this)
    }
}
