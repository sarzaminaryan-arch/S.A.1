package com.pamisvpn.app

import android.app.Application
import com.pamisvpn.app.core.CoreManager
import com.pamisvpn.app.data.Store
import com.pamisvpn.app.diagnostics.DiagnosticLog

class PamisApp : Application() {
    override fun onCreate() {
        super.onCreate()
        // Install redaction, bounded storage and the crash hook before core initialization.
        DiagnosticLog.init(this)
        Store.init(this)
        CoreManager.init(this)
    }
}
