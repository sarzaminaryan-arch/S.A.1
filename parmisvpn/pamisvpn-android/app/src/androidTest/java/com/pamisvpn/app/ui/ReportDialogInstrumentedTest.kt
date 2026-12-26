package com.pamisvpn.app.ui

import android.content.ClipboardManager
import android.content.ContentUris
import android.content.Context
import android.net.Uri
import android.provider.MediaStore
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.core.app.ApplicationProvider
import com.pamisvpn.app.diagnostics.DiagnosticLog
import com.pamisvpn.app.diagnostics.ReportFiles
import org.junit.After
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test

class ReportDialogInstrumentedTest {
    @get:Rule
    val composeRule = createComposeRule()

    private val context: Context = ApplicationProvider.getApplicationContext()
    private var downloaded: Uri? = null

    @Before
    fun setUp() {
        DiagnosticLog.init(context)
        DiagnosticLog.clear()
        DiagnosticLog.event("emulator_test", "report action test")
    }

    @After
    fun tearDown() {
        downloaded?.let { context.contentResolver.delete(it, null, null) }
        DiagnosticLog.clear()
    }

    @Test
    fun clearActionEmptiesTheJournal() {
        composeRule.setContent {
            ReportDialog(
                report = DiagnosticLog.reportText(),
                onDismiss = {},
                onClear = {},
            )
        }
        composeRule.onNodeWithText("پاک کردن").performClick()
        assertFalse(DiagnosticLog.reportText().contains("report action test"))
    }

    @Test
    fun copyAndMediaStoreDownloadAreAvailable() {
        composeRule.setContent {
            ReportDialog(
                report = DiagnosticLog.reportText(),
                onDismiss = {},
                onClear = {},
            )
        }
        composeRule.onNodeWithText("کپی").performClick()
        val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
        assertTrue(clipboard.primaryClip?.getItemAt(0)?.text?.contains("PamisVPN") == true)
        composeRule.onNodeWithText("دانلود").performClick()

        val projection = arrayOf(MediaStore.MediaColumns._ID, MediaStore.MediaColumns.DISPLAY_NAME)
        context.contentResolver.query(
            MediaStore.Downloads.getContentUri(MediaStore.VOLUME_EXTERNAL_PRIMARY),
            projection,
            "${MediaStore.MediaColumns.DISPLAY_NAME} = ?",
            arrayOf(ReportFiles.FILE_NAME),
            null,
        )?.use { cursor ->
            while (cursor.moveToNext()) {
                downloaded = ContentUris.withAppId(
                    MediaStore.Downloads.getContentUri(MediaStore.VOLUME_EXTERNAL_PRIMARY),
                    cursor.getLong(0),
                )
            }
        }
        assertTrue("pamisvpn-log.txt was not created in Downloads", downloaded != null)
        assertFalse(DiagnosticLog.reportText().contains("test-only-password"))
    }
}
