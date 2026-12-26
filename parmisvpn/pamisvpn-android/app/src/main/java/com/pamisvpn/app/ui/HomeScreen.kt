package com.pamisvpn.app.ui

import android.widget.Toast
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.systemBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.Switch
import androidx.compose.material3.SwitchDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.pamisvpn.app.data.Store
import com.pamisvpn.app.diagnostics.DiagnosticLog
import com.pamisvpn.app.model.Health
import com.pamisvpn.app.model.Profile
import com.pamisvpn.app.vpn.VpnState
import com.pamisvpn.app.vpn.VpnStatus

@Composable
fun HomeScreen(vm: MainViewModel, onToggle: () -> Unit) {
    val profiles by vm.profiles.collectAsStateWithLifecycle()
    val scanning by vm.scanning.collectAsStateWithLifecycle()
    val phase by vm.phase.collectAsStateWithLifecycle()
    val progress by vm.progress.collectAsStateWithLifecycle()
    val selected by vm.selectedId.collectAsStateWithLifecycle()
    val filter by vm.filter.collectAsStateWithLifecycle()
    val status by VpnState.status.collectAsStateWithLifecycle()
    val active by VpnState.active.collectAsStateWithLifecycle()
    val message by VpnState.message.collectAsStateWithLifecycle()
    val delay by VpnState.connectedDelay.collectAsStateWithLifecycle()

    val good = profiles.count { it.health.isGood }
    val bad = profiles.count { it.health.isBad }
    val other = profiles.size - good - bad
    val shown = when (filter) {
        Filter.ALL -> profiles
        Filter.GOOD -> profiles.filter { it.health.isGood }
        Filter.BAD -> profiles.filter { it.health.isBad }
    }

    val ctx = LocalContext.current
    val clipboard = LocalClipboardManager.current
    var showReport by remember { mutableStateOf(false) }
    var reportText by remember { mutableStateOf("") }

    CrystalBackground {
        LazyColumn(
            Modifier.fillMaxSize().systemBarsPadding(),
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            item { Header(vm.coreVersion) }

            item {
                GlassCard(Modifier.fillMaxWidth(), contentPadding = PaddingValues(vertical = 22.dp, horizontal = 16.dp)) {
                    Column(Modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally) {
                        ConnectOrb(status, onToggle)
                        Spacer(Modifier.height(14.dp))
                        val (txt, col) = when (status) {
                            VpnStatus.CONNECTED -> "متصل شدید" to Pamis.Green
                            VpnStatus.CONNECTING -> "در حال اتصال…" to Pamis.Ice
                            VpnStatus.ERROR -> message.ifBlank { "اتصال ناموفق" } to Pamis.Red
                            VpnStatus.IDLE -> "متصل نیستید — برای اتصال هوشمند لمس کنید" to Pamis.TextLo
                        }
                        Text(txt, color = col, fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
                        if (status == VpnStatus.CONNECTED || status == VpnStatus.CONNECTING) {
                            active?.let {
                                Spacer(Modifier.height(4.dp))
                                Text(it.title, color = Pamis.TextHi, fontSize = 13.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                                if (status == VpnStatus.CONNECTED && delay > 0)
                                    Text("تأخیر واقعی: $delay ms", color = Pamis.TextLo, fontSize = 12.sp)
                            }
                        }
                    }
                }
            }

            item {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    StatChip("سالم", good, Pamis.Green, Modifier.weight(1f)) { vm.setFilter(Filter.GOOD) }
                    StatChip("خراب", bad, Pamis.Red, Modifier.weight(1f)) { vm.setFilter(Filter.BAD) }
                    StatChip("نامشخص", other, Pamis.TextLo, Modifier.weight(1f)) { vm.setFilter(Filter.ALL) }
                }
            }

            item {
                GlassCard(Modifier.fillMaxWidth()) {
                    Column {
                        Text(phase, color = Pamis.TextHi, fontSize = 13.sp)
                        if (scanning) {
                            Spacer(Modifier.height(10.dp))
                            LinearProgressIndicator(
                                progress = { progress }, modifier = Modifier.fillMaxWidth().height(4.dp),
                                color = Pamis.Ice, trackColor = Color.White.copy(0.08f),
                            )
                        }
                        Spacer(Modifier.height(12.dp))
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            if (!scanning) GlassButton("🔍 اسکن و تست", Modifier.weight(1f)) { vm.scan() }
                            else GlassButton("■ توقف", Modifier.weight(1f), Pamis.Red) { vm.stopScan() }
                            GlassButton("➕ افزودن از کلیپ‌بورد", Modifier.weight(1.2f), Pamis.Violet) {
                                val t = clipboard.getText()?.text.orEmpty()
                                val n = vm.importText(t)
                                Toast.makeText(ctx, if (n > 0) "$n مورد اضافه شد و در حال تست است" else "لینک معتبری در کلیپ‌بورد نیست", Toast.LENGTH_SHORT).show()
                            }
                        }
                    }
                }
            }

            item {
                GlassButton("🐞 گزارش برنامه", Modifier.fillMaxWidth()) {
                    reportText = DiagnosticLog.reportText()
                    showReport = true
                }
            }

            item { SettingsCard() }

            item {
                GlassCard(Modifier.fillMaxWidth(), tint = Pamis.Amber, borderTint = Pamis.Amber.copy(0.5f), contentPadding = PaddingValues(12.dp)) {
                    Text(
                        "⚠️ کانفیگ‌های عمومی GitHub را افراد ناشناس اداره می‌کنند و می‌توانند ترافیک شما را ببینند. " +
                            "با آن‌ها وارد بانک و حساب‌های حساس نشوید. برای امنیت کامل «سرور اختصاصی» خودتان را با دکمه افزودن اضافه کنید.",
                        color = Pamis.Amber, fontSize = 11.5.sp, lineHeight = 18.sp,
                    )
                }
            }

            item {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    FilterPill("همه (${profiles.size})", filter == Filter.ALL) { vm.setFilter(Filter.ALL) }
                    FilterPill("سالم ($good)", filter == Filter.GOOD) { vm.setFilter(Filter.GOOD) }
                    FilterPill("خراب ($bad)", filter == Filter.BAD) { vm.setFilter(Filter.BAD) }
                }
            }

            if (shown.isEmpty()) {
                item {
                    Text(
                        "هنوز کانفیگی نیست. «اسکن و تست» را بزنید.",
                        color = Pamis.TextLo, fontSize = 13.sp,
                        modifier = Modifier.fillMaxWidth().padding(24.dp),
                    )
                }
            }

            items(shown, key = { it.id }) { p ->
                ConfigRow(p, selected = p.id == selected, onClick = { vm.select(p.id) }, onRemove = { vm.remove(p.id) })
            }
            item { Spacer(Modifier.height(24.dp)) }
        }
    }

    if (showReport) {
        ReportDialog(
            report = reportText,
            onDismiss = { showReport = false },
            onClear = { reportText = DiagnosticLog.reportText() },
        )
    }
}

@Composable
private fun Header(coreVersion: String) {
    Row(Modifier.fillMaxWidth().padding(top = 4.dp), verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text(
                "PamisVPN",
                style = TextStyle(
                    brush = Brush.linearGradient(listOf(Color.White, Pamis.Ice, Pamis.Violet)),
                    fontSize = 30.sp, fontWeight = FontWeight.ExtraBold, letterSpacing = 1.sp,
                ),
            )
            Text("کریستال سیاه · کانفیگ سالم، خودکار", color = Pamis.TextLo, fontSize = 12.sp)
        }
        GlassCard(shape = RoundedCornerShape(14.dp), contentPadding = PaddingValues(horizontal = 10.dp, vertical = 6.dp)) {
            Text("Xray $coreVersion", color = Pamis.Ice, fontSize = 11.sp)
        }
    }
}

@Composable
private fun ConnectOrb(status: VpnStatus, onClick: () -> Unit) {
    val t = rememberInfiniteTransition(label = "pulse")
    val pulse by t.animateFloat(
        0.88f, 1.08f,
        infiniteRepeatable(tween(if (status == VpnStatus.CONNECTING) 700 else 1800), RepeatMode.Reverse), label = "p",
    )
    val color = when (status) {
        VpnStatus.CONNECTED -> Pamis.Green
        VpnStatus.CONNECTING -> Pamis.Amber
        VpnStatus.ERROR -> Pamis.Red
        VpnStatus.IDLE -> Pamis.Ice
    }
    Box(
        Modifier.size(200.dp).clickable(remember { MutableInteractionSource() }, null, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Canvas(Modifier.fillMaxSize()) {
            val r = size.minDimension / 2
            val c = center
            // هاله
            drawCircle(Brush.radialGradient(listOf(color.copy(0.38f), Color.Transparent), c, r * pulse), radius = r * pulse)
            // کره سیاه براق
            val sr = r * 0.62f
            drawCircle(
                Brush.radialGradient(
                    listOf(Color(0xFF30333F), Color(0xFF0B0C11), Color(0xFF020203)),
                    Offset(c.x - sr * 0.35f, c.y - sr * 0.45f), sr * 1.45f,
                ),
                radius = sr, center = c,
            )
            // لبه نوری
            drawCircle(
                Brush.sweepGradient(listOf(color, Color.White.copy(0.15f), color.copy(0.6f), Color.White.copy(0.1f), color), c),
                radius = sr, center = c, style = Stroke(3.dp.toPx()),
            )
            // بازتاب شیشه‌ای
            drawOval(
                Brush.verticalGradient(listOf(Color.White.copy(0.34f), Color.Transparent), startY = c.y - sr, endY = c.y),
                topLeft = Offset(c.x - sr * 0.72f, c.y - sr * 0.93f), size = Size(sr * 1.44f, sr * 0.8f),
            )
            // آیکون پاور
            val pw = sr * 0.52f
            drawArc(
                color, -58f, 296f, false, Offset(c.x - pw, c.y - pw + sr * 0.06f), Size(pw * 2, pw * 2),
                style = Stroke(5.dp.toPx(), cap = StrokeCap.Round),
            )
            drawLine(color, Offset(c.x, c.y - pw * 1.05f), Offset(c.x, c.y - pw * 0.1f), 5.dp.toPx(), StrokeCap.Round)
        }
    }
}

@Composable
private fun StatChip(label: String, n: Int, color: Color, modifier: Modifier, onClick: () -> Unit) {
    GlassCard(modifier, tint = color, borderTint = color.copy(0.55f), shape = RoundedCornerShape(18.dp), onClick = onClick,
        contentPadding = PaddingValues(vertical = 12.dp)) {
        Column(Modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally) {
            Text("$n", color = color, fontSize = 24.sp, fontWeight = FontWeight.Bold)
            Text(label, color = Pamis.TextLo, fontSize = 11.sp)
        }
    }
}

@Composable
private fun FilterPill(text: String, on: Boolean, onClick: () -> Unit) {
    GlassCard(
        tint = if (on) Pamis.Ice else Color.White, borderTint = if (on) Pamis.Ice else null,
        shape = RoundedCornerShape(50), onClick = onClick, contentPadding = PaddingValues(horizontal = 14.dp, vertical = 7.dp),
    ) { Text(text, color = if (on) Pamis.Ice else Pamis.TextLo, fontSize = 12.sp) }
}

@Composable
private fun SettingsCard() {
    var frag by remember { mutableStateOf(Store.fragment) }
    var ir by remember { mutableStateOf(Store.bypassIran) }
    GlassCard(Modifier.fillMaxWidth(), contentPadding = PaddingValues(horizontal = 16.dp, vertical = 8.dp)) {
        Column {
            SwitchRow("Fragment (دور زدن فیلتر SNI)", frag) { frag = it; Store.fragment = it }
            SwitchRow("سایت‌های ایرانی مستقیم باز شوند", ir) { ir = it; Store.bypassIran = it }
        }
    }
}

@Composable
private fun SwitchRow(label: String, value: Boolean, onChange: (Boolean) -> Unit) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        Text(label, color = Pamis.TextHi, fontSize = 13.sp, modifier = Modifier.weight(1f))
        Switch(
            value, onChange,
            colors = SwitchDefaults.colors(
                checkedThumbColor = Color.White, checkedTrackColor = Pamis.Ice.copy(0.6f),
                uncheckedThumbColor = Pamis.TextLo, uncheckedTrackColor = Color.White.copy(0.08f),
            ),
        )
    }
}

@Composable
private fun ConfigRow(p: Profile, selected: Boolean, onClick: () -> Unit, onRemove: () -> Unit) {
    val ledColor = when (p.health) {
        Health.OK -> Pamis.Green
        Health.SLOW -> Pamis.Amber
        Health.DEAD, Health.INVALID -> Pamis.Red
        Health.TESTING -> Pamis.Ice
        Health.UNTESTED -> Pamis.TextLo
    }
    val isBad = p.health.isBad
    GlassCard(
        Modifier.fillMaxWidth(),
        tint = if (isBad) Pamis.Red else Color.White,
        borderTint = when { selected -> Pamis.Ice; isBad -> Pamis.Red.copy(0.8f); else -> null },
        shape = RoundedCornerShape(20.dp), onClick = onClick, contentPadding = PaddingValues(12.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            if (isBad) {
                Box(
                    Modifier.size(22.dp).background(Pamis.Red.copy(0.2f), RoundedCornerShape(50)),
                    contentAlignment = Alignment.Center,
                ) { Text("✕", color = Pamis.Red, fontSize = 12.sp, fontWeight = FontWeight.Bold) }
            } else StatusLed(ledColor)
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(p.title, color = if (isBad) Pamis.Red.copy(0.95f) else Pamis.TextHi, fontSize = 13.5.sp,
                    fontWeight = FontWeight.SemiBold, maxLines = 1, overflow = TextOverflow.Ellipsis)
                Text(
                    "${p.proto.label} · ${p.security} · ${p.network} · ${p.host}:${p.port}",
                    color = Pamis.TextLo, fontSize = 10.5.sp, maxLines = 1, overflow = TextOverflow.Ellipsis,
                )
                if (isBad && p.reason.isNotBlank())
                    Text(p.reason, color = Pamis.Red, fontSize = 11.sp, maxLines = 2)
            }
            Spacer(Modifier.width(8.dp))
            Column(horizontalAlignment = Alignment.End) {
                when (p.health) {
                    Health.OK, Health.SLOW -> Text("${p.delayMs} ms", color = ledColor, fontSize = 13.sp, fontWeight = FontWeight.Bold)
                    Health.TESTING -> Text("تست…", color = Pamis.Ice, fontSize = 11.sp)
                    Health.UNTESTED -> Text("—", color = Pamis.TextLo, fontSize = 13.sp)
                    else -> {}
                }
                if (p.isCustom) Text("حذف", color = Pamis.TextLo, fontSize = 11.sp,
                    modifier = Modifier.clickable(onClick = onRemove).padding(top = 4.dp))
            }
        }
    }
}
