package com.pamisvpn.app

import android.app.Application
import com.pamisvpn.app.core.CoreManager
import com.pamisvpn.app.data.Store

class PamisApp : Application() {
    override fun onCreate() {
        super.onCreate()
        Store.init(this)
        CoreManager.init(this)
    }
}
