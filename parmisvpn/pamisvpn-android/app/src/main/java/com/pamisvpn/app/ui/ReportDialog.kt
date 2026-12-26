package com.pamisvpn.app.ui

import android.Manifest
import android.content.pm.PackageManager
import android.os.Build
import android.widget.Toast
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import com.pamisvpn.app.diagnostics.DiagnosticLog
import com.pamisvpn.app.diagnostics.LogRedactor
import com.pamisvpn.app.diagnostics.ReportFiles

/** The only new report surface; all actions are explicit user actions, never uploads. */
@Composable
fun ReportDialog(
    report: String,
    onDismiss: () -> Unit,
    onClear: () -> Unit,
) {
    val context = LocalContext.current
    val clipboard = LocalClipboardManager.current
    val safeReport = remember(report) { LogRedactor.sanitize(report) }
    var actionMessage by remember { mutableStateOf("") }

    fun performDownload() {
        try {
            ReportFiles.download(context, safeReport)
            actionMessage = "در Downloads ذخیره شد"
            DiagnosticLog.event("report", "report downloaded")
        } catch (e: Throwable) {
            DiagnosticLog.failure("report_download", error = e)
            actionMessage = "دانلود ناموفق بود"
            Toast.makeText(context, "دانلود ناموفق بود", Toast.LENGTH_SHORT).show()
        }
    }

    // Legacy permission is requested only after the user explicitly taps Download.
    val storagePermission = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission(),
    ) { granted ->
        if (granted) performDownload()
        else actionMessage = "برای ذخیره در Downloads اجازه ذخیره‌سازی لازم است"
    }

    fun downloadReport() {
        if (Build.VERSION.SDK_INT <= 28 &&
            ContextCompat.checkSelfPermission(context, Manifest.permission.WRITE_EXTERNAL_STORAGE) !=
            PackageManager.PERMISSION_GRANTED
        ) {
            storagePermission.launch(Manifest.permission.WRITE_EXTERNAL_STORAGE)
        } else {
            performDownload()
        }
    }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("گزارش و عیب‌یابی") },
        text = {
            Column(Modifier.fillMaxWidth()) {
                Text(
                    "این گزارش فقط روی دستگاه می‌ماند و به هیچ سروری ارسال نمی‌شود.",
                    color = Pamis.TextLo,
                    fontSize = 12.sp,
                )
                Spacer(Modifier.height(8.dp))
                Text(
                    safeReport.ifBlank { "گزارشی ثبت نشده است." },
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(360.dp)
                        .verticalScroll(rememberScrollState()),
                    color = Pamis.TextHi,
                    fontFamily = FontFamily.Monospace,
                    fontSize = 11.sp,
                    lineHeight = 16.sp,
                )
                if (actionMessage.isNotBlank()) {
                    Spacer(Modifier.height(6.dp))
                    Text(actionMessage, color = Pamis.Ice, fontSize = 12.sp)
                }
            }
        },
        confirmButton = {
            Row {
                TextButton(onClick = {
                    clipboard.setText(AnnotatedString(safeReport))
                    actionMessage = "در کلیپ‌بورد کپی شد"
                    DiagnosticLog.event("report", "report copied")
                }) { Text("کپی") }
                TextButton(onClick = { downloadReport() }) { Text("دانلود") }
                TextButton(onClick = {
                    try {
                        ReportFiles.share(context, safeReport)
                        actionMessage = "برای اشتراک‌گذاری باز شد"
                        DiagnosticLog.event("report", "report share opened")
                    } catch (e: Throwable) {
                        DiagnosticLog.failure("report_share", error = e)
                        actionMessage = "اشتراک‌گذاری ناموفق بود"
                        Toast.makeText(context, "اشتراک‌گذاری ناموفق بود", Toast.LENGTH_SHORT).show()
                    }
                }) { Text("اشتراک‌گذاری") }
                TextButton(onClick = {
                    DiagnosticLog.clear()
                    onClear()
                    actionMessage = "گزارش پاک شد"
                }) { Text("پاک کردن") }
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) { Text("بستن") }
        },
    )
}
