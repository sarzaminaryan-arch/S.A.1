package com.pamisvpn.app.diagnostics

import android.Manifest
import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import androidx.core.content.FileProvider
import java.io.File
import java.io.IOException

/** User-initiated export/share only. There is no upload or background network operation. */
object ReportFiles {
    const val FILE_NAME = "pamisvpn-log.txt"

    private fun safeText(text: String): String {
        val clean = LogRedactor.sanitize(text)
        val bytes = clean.toByteArray(Charsets.UTF_8)
        if (bytes.size <= DiagnosticLog.MAX_BYTES) return clean
        val suffix = "\n[truncated]"
        val keep = (DiagnosticLog.MAX_BYTES - suffix.toByteArray(Charsets.UTF_8).size).coerceAtLeast(0)
        return String(bytes, 0, keep, Charsets.UTF_8) + suffix
    }

    /** Save to the public Downloads collection (MediaStore on Android 10+). */
    fun download(context: Context, text: String) {
        val bytes = safeText(text).toByteArray(Charsets.UTF_8)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            val values = ContentValues().apply {
                put(MediaStore.MediaColumns.DISPLAY_NAME, FILE_NAME)
                put(MediaStore.MediaColumns.MIME_TYPE, "text/plain")
                put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS)
            }
            val resolver = context.contentResolver
            val uri = resolver.insert(
                MediaStore.Downloads.getContentUri(MediaStore.VOLUME_EXTERNAL_PRIMARY),
                values,
            ) ?: throw IOException("Downloads provider returned no URI")
            try {
                val output = resolver.openOutputStream(uri, "w")
                    ?: throw IOException("Downloads provider returned no stream")
                output.use { it.write(bytes) }
            } catch (e: Throwable) {
                resolver.delete(uri, null, null)
                throw e
            }
            return
        }

        // Android 9 and older: public Downloads requires legacy storage permission.
        if (context.checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE) !=
            PackageManager.PERMISSION_GRANTED
        ) {
            throw SecurityException("legacy storage permission is required")
        }
        val directory = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS)
        if (!directory.exists() && !directory.mkdirs()) throw IOException("Cannot create Downloads")
        File(directory, FILE_NAME).writeBytes(bytes)
    }

    /** Share a sanitized file through a narrowly scoped FileProvider URI. */
    fun share(context: Context, text: String) {
        val directory = File(context.cacheDir, "reports").apply { mkdirs() }
        val file = File(directory, FILE_NAME)
        file.writeText(safeText(text), Charsets.UTF_8)
        val uri: Uri = FileProvider.getUriForFile(
            context,
            "${context.packageName}.fileprovider",
            file,
        )
        val send = Intent(Intent.ACTION_SEND)
            .setType("text/plain")
            .putExtra(Intent.EXTRA_STREAM, uri)
            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        val chooser = Intent.createChooser(send, "اشتراک‌گذاری گزارش")
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        context.startActivity(chooser)
    }
}
