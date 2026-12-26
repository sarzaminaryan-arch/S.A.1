package com.pamisvpn.app.diagnostics

import android.content.Context
import android.os.Build
import com.pamisvpn.app.BuildConfig
import com.pamisvpn.app.model.Health
import com.pamisvpn.app.model.Profile
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.security.MessageDigest

/**
 * Local-only diagnostic journal. No method in this object performs network I/O.
 *
 * Entries are sanitized before they enter memory, and again while loading/persisting. The
 * JSON state and the human-readable export are both capped at MAX_BYTES. Error entries with
 * the same sanitized identity are kept once and their count is increased.
 */
object DiagnosticLog {
    const val MAX_BYTES: Int = 1024 * 1024
    private const val MAX_ENTRIES = 300
    private const val MAX_MESSAGE_CHARS = 12_000
    private const val STATE_FILE = "diagnostics/report.json"
    private const val EXPORT_FILE = "diagnostics/pamisvpn-log.txt"
    private val volatileIdentityFields = setOf("count", "detail", "bytes_read", "mirror", "attempt")

    private data class Entry(
        val key: String,
        val at: Long,
        val updatedAt: Long,
        val level: String,
        val category: String,
        val message: String,
        val count: Int,
        val fields: LinkedHashMap<String, String>,
    )

    private val lock = Any()
    private val entries = LinkedHashMap<String, Entry>()
    private var appContext: Context? = null
    private var initialized = false
    private var eventSequence = 0L
    private var dirty = false
    private var lastPersistAt = 0L
    private var appVersion = "unknown"
    private var versionCode = 0
    private var commit = "unknown"
    private var deviceModel = "unknown"
    private var androidVersion = "unknown"
    private var sdk = 0
    private var abi = "unknown"

    /** Called once from Application.onCreate, before CoreManager or any scanner starts. */
    fun init(context: Context) {
        val appCtx = context.applicationContext
        synchronized(lock) {
            if (initialized) return
            appContext = appCtx
            appVersion = BuildConfig.VERSION_NAME
            versionCode = BuildConfig.VERSION_CODE
            // A short VCS id is sufficient in a report and is not treated as key material by
            // the high-entropy redactor. The full id remains available in Git/PR metadata.
            commit = BuildConfig.PAMIS_VCS_COMMIT.take(12).ifEmpty { "unknown" }
            deviceModel = "${Build.MANUFACTURER} ${Build.MODEL}".trim()
            androidVersion = Build.VERSION.RELEASE
            sdk = Build.VERSION.SDK_INT
            abi = Build.SUPPORTED_ABIS.joinToString(",")
            loadLocked()
            installCrashHandler()
            initialized = true
        }
        event(
            "app",
            "application started",
            mapOf(
                "version" to appVersion,
                "version_code" to versionCode.toString(),
                "commit" to commit,
                "device" to deviceModel,
                "android" to androidVersion,
                "sdk" to sdk.toString(),
                "abi" to abi,
            ),
        )
    }

    /** General event. All keys and values pass through LogRedactor before storage. */
    fun event(
        category: String,
        message: String,
        fields: Map<String, String> = emptyMap(),
        deduplicate: Boolean = false,
        flush: Boolean = false,
    ) {
        val now = System.currentTimeMillis()
        val safeCategory = LogRedactor.field(category).take(80)
        val safeMessage = LogRedactor.sanitize(message).take(MAX_MESSAGE_CHARS)
        val safeFields = LinkedHashMap<String, String>()
        fields.entries.take(16).forEach { (key, value) ->
            safeFields[LogRedactor.field(key).take(60)] = LogRedactor.field(value)
        }
        val identity = if (deduplicate) {
            val identityFields = safeFields.filterKeys { it !in volatileIdentityFields }
            digest(listOf(safeCategory, safeMessage, identityFields.toSortedMap().toString()).joinToString("\u001f"))
        } else {
            val sequence = synchronized(lock) {
                eventSequence += 1
                eventSequence
            }
            digest("$now:$sequence:${safeCategory}:${safeMessage}")
        }
        synchronized(lock) {
            val previous = entries[identity]
            if (previous != null && deduplicate) {
                val mergedFields = LinkedHashMap(previous.fields)
                val previousCount = mergedFields["count"]?.toIntOrNull()
                val incomingCount = safeFields["count"]?.toIntOrNull()
                if (previousCount != null && incomingCount != null) {
                    mergedFields["count"] = (previousCount + incomingCount).toString()
                }
                entries[identity] = previous.copy(
                    updatedAt = now,
                    count = previous.count + 1,
                    fields = mergedFields,
                )
            } else {
                if (entries.size >= MAX_ENTRIES) entries.remove(entries.keys.first())
                entries[identity] = Entry(
                    key = identity,
                    at = now,
                    updatedAt = now,
                    level = if (safeCategory == "failure" || safeCategory == "crash") "ERROR" else "INFO",
                    category = safeCategory,
                    message = safeMessage,
                    count = 1,
                    fields = safeFields,
                )
            }
            dirty = true
            persistLocked(force = flush || safeFields["stage"] == "crash")
        }
    }

    /**
     * Record a failure without ever accepting a Profile's host, title, raw link, credentials,
     * SNI or keys. Only protocol/transport/security metadata is copied from Profile.
     */
    fun failure(
        stage: String,
        error: Throwable? = null,
        profile: Profile? = null,
        reason: String? = null,
        extra: Map<String, String> = emptyMap(),
    ) {
        val fields = LinkedHashMap<String, String>()
        fields["stage"] = stage
        profile?.let {
            fields["protocol"] = it.proto.name
            fields["transport"] = it.network
            fields["security"] = it.security
        }
        error?.let { fields["error_type"] = it.javaClass.simpleName }
        reason?.let { fields["detail"] = it }
        fields.putAll(extra)
        val message = if (error != null) {
            LogRedactor.exceptionText(error)
        } else {
            LogRedactor.sanitize(reason ?: "operation failed")
        }
        event("failure", message, fields, deduplicate = true)
    }

    fun scanStarted(total: Int) {
        event("scan", "scan started", mapOf("total" to total.toString()))
    }

    fun scanFinished(startedAt: Long, profiles: List<Profile>) {
        val good = profiles.count { it.health.isGood }
        val bad = profiles.count { it.health.isBad }
        val unknown = profiles.size - good - bad
        event(
            "scan",
            "scan finished",
            mapOf(
                "duration_ms" to (System.currentTimeMillis() - startedAt).coerceAtLeast(0).toString(),
                "good" to good.toString(),
                "bad" to bad.toString(),
                "unknown" to unknown.toString(),
                "total" to profiles.size.toString(),
            ),
            flush = true,
        )
    }

    /** Aggregate parser outcomes without retaining any rejected link or profile. */
    fun parseResult(source: String, parsed: Int, rejected: Map<String, Int>, skipped: Int) {
        event(
            "subscription_parse",
            "parse completed",
            mapOf(
                "source" to source,
                "parsed" to parsed.toString(),
                "rejected" to rejected.values.sum().toString(),
                "skipped" to skipped.toString(),
            ),
        )
        rejected.toSortedMap().forEach { (reason, count) ->
            event(
                "subscription_reject",
                "parse rejected by reason",
                mapOf(
                    "source" to source,
                    "reason" to reason,
                    "count" to count.toString(),
                ),
                deduplicate = true,
            )
        }
    }

    fun clear() {
        synchronized(lock) {
            entries.clear()
            dirty = false
            lastPersistAt = 0L
            appContext?.let { ctx ->
                File(ctx.filesDir, STATE_FILE).delete()
                File(ctx.filesDir, EXPORT_FILE).delete()
                File(ctx.cacheDir, "reports/pamisvpn-log.txt").delete()
            }
        }
    }

    /** Human-readable, bounded report used by the dialog, clipboard and share sheet. */
    fun reportText(): String {
        val snapshot = synchronized(lock) { entries.values.map { it.copy(fields = LinkedHashMap(it.fields)) } }
        val header = buildString {
            append("PamisVPN diagnostic report\n")
            append("privacy=local-only; no automatic upload; sensitive values redacted\n")
            append("app_version=").append(LogRedactor.field(appVersion)).append('\n')
            append("version_code=").append(versionCode).append('\n')
            append("commit=").append(LogRedactor.field(commit)).append('\n')
            append("device=").append(LogRedactor.field(deviceModel)).append('\n')
            append("android=").append(LogRedactor.field(androidVersion))
            append(" sdk=").append(sdk).append('\n')
            append("abi=").append(LogRedactor.field(abi)).append('\n')
            append("generated_at=").append(System.currentTimeMillis()).append('\n')
        }
        val rendered = snapshot.map(::renderEntry)
        val selected = ArrayList<String>(rendered.size)
        var bytes = header.toByteArray(Charsets.UTF_8).size
        val suffix = "\n[truncated: older entries removed to keep report below 1 MB]\n"
        val suffixBytes = suffix.toByteArray(Charsets.UTF_8).size
        for (index in rendered.indices.reversed()) {
            val nextBytes = rendered[index].toByteArray(Charsets.UTF_8).size
            if (bytes + nextBytes + suffixBytes > MAX_BYTES && selected.isNotEmpty()) break
            if (bytes + nextBytes > MAX_BYTES && selected.isEmpty() && rendered.size > 1) break
            selected.add(0, rendered[index])
            bytes += nextBytes
        }
        val truncated = selected.size < rendered.size
        return boundedUtf8(header + selected.joinToString("") + if (truncated) suffix else "")
    }

    /** Write the exact report shown to the user to the app-private export file. */
    fun exportFile(): File {
        val ctx = appContext ?: throw IllegalStateException("DiagnosticLog is not initialized")
        val file = File(ctx.filesDir, EXPORT_FILE)
        synchronized(lock) { persistLocked(force = true) }
        val text = reportText()
        synchronized(lock) { writeText(file, text) }
        return file
    }

    private fun renderEntry(entry: Entry): String = buildString {
        append('[').append(entry.updatedAt).append("] ")
        append(entry.level).append(' ').append(entry.category)
        entry.fields.forEach { (key, value) -> append(' ').append(key).append('=').append(value) }
        if (entry.count > 1) append(" count=").append(entry.count)
        append('\n')
        entry.message.lineSequence().forEach { append("  ").append(it).append('\n') }
    }

    private fun loadLocked() {
        val ctx = appContext ?: return
        val file = File(ctx.filesDir, STATE_FILE)
        if (!file.isFile) return
        try {
            val root = JSONObject(file.readText(Charsets.UTF_8))
            val array = root.optJSONArray("entries") ?: return
            for (index in 0 until array.length()) {
                val item = array.optJSONObject(index) ?: continue
                val fields = LinkedHashMap<String, String>()
                item.optJSONObject("fields")?.let { objectFields ->
                    val names = objectFields.keys()
                    while (names.hasNext()) {
                        val key = names.next()
                        fields[LogRedactor.field(key)] = LogRedactor.field(objectFields.optString(key))
                    }
                }
                val message = LogRedactor.sanitize(item.optString("message")).take(MAX_MESSAGE_CHARS)
                val category = LogRedactor.field(item.optString("category")).take(80)
                val loadedAt = item.optLong("at", 0L)
                val key = if (category == "failure" || category == "subscription_reject") {
                    val identityFields = fields.filterKeys { it !in volatileIdentityFields }
                    digest(listOf(category, message, identityFields.toSortedMap().toString()).joinToString("\u001f"))
                } else {
                    // Non-deduplicated entries get a fresh safe identity after a process restart.
                    digest("loaded:$index:$loadedAt:$category:$message")
                }
                val entry = Entry(
                    key = key,
                    at = item.optLong("at", System.currentTimeMillis()),
                    updatedAt = item.optLong("updatedAt", item.optLong("at", System.currentTimeMillis())),
                    level = LogRedactor.field(item.optString("level", "INFO")),
                    category = category,
                    message = message,
                    count = item.optInt("count", 1).coerceAtLeast(1),
                    fields = fields,
                )
                val previous = entries[key]
                if (previous == null) entries[key] = entry
                else entries[key] = previous.copy(count = previous.count + entry.count, updatedAt = entry.updatedAt)
            }
            while (entries.size > MAX_ENTRIES) entries.remove(entries.keys.first())
        } catch (_: Exception) {
            // Never export an unparseable/legacy file verbatim; start with a clean journal.
            file.delete()
            entries.clear()
        }
    }

    private fun persistLocked(force: Boolean = false) {
        if (!dirty && !force) return
        val ctx = appContext ?: return
        val now = System.currentTimeMillis()
        if (!force && now - lastPersistAt < 250) return
        try {
            var json = stateJson()
            while (json.toByteArray(Charsets.UTF_8).size > MAX_BYTES && entries.isNotEmpty()) {
                entries.remove(entries.keys.first())
                json = stateJson()
            }
            writeText(File(ctx.filesDir, STATE_FILE), json)
            dirty = false
            lastPersistAt = now
        } catch (_: Exception) {
            // Diagnostics must never crash the app or trigger a network fallback.
        }
    }

    private fun stateJson(): String {
        val array = JSONArray()
        entries.values.forEach { entry ->
            val fields = JSONObject()
            entry.fields.forEach { (key, value) -> fields.put(key, value) }
            array.put(
                JSONObject()
                    .put("key", entry.key)
                    .put("at", entry.at)
                    .put("updatedAt", entry.updatedAt)
                    .put("level", entry.level)
                    .put("category", entry.category)
                    .put("message", entry.message)
                    .put("count", entry.count)
                    .put("fields", fields),
            )
        }
        return JSONObject().put("version", 1).put("entries", array).toString()
    }

    private fun installCrashHandler() {
        val previous = Thread.getDefaultUncaughtExceptionHandler()
        Thread.setDefaultUncaughtExceptionHandler { thread, error ->
            try {
                failure("crash", error = error, extra = mapOf("thread" to thread.name))
            } catch (_: Throwable) {
                // The original handler must still run if storage is unavailable.
            }
            previous?.uncaughtException(thread, error)
        }
    }

    private fun writeText(file: File, text: String) {
        file.parentFile?.mkdirs()
        val temporary = File(file.parentFile, file.name + ".tmp")
        temporary.writeText(text, Charsets.UTF_8)
        if (file.exists() && !file.delete()) {
            temporary.delete()
            return
        }
        if (!temporary.renameTo(file)) {
            file.writeText(text, Charsets.UTF_8)
            temporary.delete()
        }
    }

    private fun boundedUtf8(text: String): String {
        val bytes = text.toByteArray(Charsets.UTF_8)
        if (bytes.size <= MAX_BYTES) return text
        val suffix = "\n[truncated]"
        val keep = (MAX_BYTES - suffix.toByteArray(Charsets.UTF_8).size).coerceAtLeast(0)
        return String(bytes, 0, keep, Charsets.UTF_8) + suffix
    }

    private fun digest(value: String): String = MessageDigest.getInstance("SHA-256")
        .digest(value.toByteArray(Charsets.UTF_8))
        .joinToString("") { "%02x".format(it) }
}
