package com.pamisvpn.app.diagnostics

import java.io.PrintWriter
import java.io.StringWriter
import java.nio.ByteBuffer
import java.nio.charset.CharacterCodingException
import java.nio.charset.CodingErrorAction

/**
 * Central, fail-closed redaction for every value that can enter the diagnostic report.
 *
 * The report is deliberately not a dump of Profile or Xray JSON. This class is a second
 * boundary of defence for exception messages, parser errors and Go/core callbacks, where
 * a server value can appear inside an otherwise innocent-looking string.
 */
object LogRedactor {
    const val REDACTED = "[redacted]"

    private val uri = Regex("(?i)\\b[a-z][a-z0-9+.-]*://[^\\s<>]+")
    private val uuid = Regex(
        "(?i)(?<![0-9a-f])[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(?![0-9a-f])"
    )
    private val ipv4 = Regex(
        "(?<![0-9.])(?:[0-9]{1,3}\\.){3}[0-9]{1,3}(?::[0-9]{1,5})?(?![0-9.])"
    )
    private val ipv6 = Regex(
        "(?i)(?<![0-9a-f:])(?:[0-9a-f]{0,4}:){2,}[0-9a-f:.]+(?::[0-9]{1,5})?"
    )
    private val userInfo = Regex("[^\\s@]+@[^\\s@]+")
    private val assignment = Regex(
        "(?i)(\\b(?:password|passwd|secret|uuid|token|api[_-]?key|access[_-]?key|private[_-]?key|" +
            "public[_-]?key|key|pbk|sid|shortid|spx|spiderx|authorization|credential|id|address|servername|sni|" +
            "host|hostname|url|uri|subscription|link)\\b[\"']?)(\\s*[:=]\\s*)" +
            "(\"[^\"]*\"|'[^']*'|[^\\s,;}]+)"
    )
    // A credential can appear without an assignment (for example in an exception message).
    // Redact the whole suspicious token as a fail-closed fallback; ordinary diagnostics do
    // not need to retain words such as "password" or "token" verbatim.
    private val credentialToken = Regex(
        "(?i)(?<![A-Za-z0-9_])[A-Za-z0-9_+/_-]*" +
            "(?:password|passwd|secret|token|credential|private[_-]?key|public[_-]?key|api[_-]?key|access[_-]?key)" +
            "[A-Za-z0-9_+/_-]*(?:\\s*[:=]\\s*[^\\s,;}]+)?"
    )
    private val domain = Regex(
        "(?<![A-Za-z0-9_.-])(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\\.)+" +
            "[A-Za-z]{2,63}(?::[0-9]{1,5})?"
    )
    private val localhost = Regex("(?i)\\blocalhost\\b")
    private val unknownHost = Regex("(?i)(UnknownHostException\\s*:\\s*)(\\S+)")
    private val longToken = Regex("(?<![A-Za-z0-9_+/=-])[A-Za-z0-9+/_-]{32,}={0,2}(?![A-Za-z0-9_+/=-])")
    private val longHex = Regex("(?i)(?<![0-9a-f])[0-9a-f]{32,}(?![0-9a-f])")
    private val shortHex = Regex("(?i)(?<![0-9a-f])[0-9a-f]{16,31}(?![0-9a-f])")

    /** Remove credentials, links, network locations and high-entropy key material. */
    fun sanitize(value: String?): String {
        if (value.isNullOrEmpty()) return ""
        var text = value
        text = text.replace(uri, REDACTED)
        text = text.replace(uuid, REDACTED)
        text = text.replace(ipv4, REDACTED)
        text = text.replace(ipv6, REDACTED)
        text = text.replace(userInfo, REDACTED)
        text = text.replace(unknownHost) { it.groupValues[1] + REDACTED }
        text = text.replace(assignment) { match ->
            match.groupValues[1] + match.groupValues[2] + REDACTED
        }
        text = text.replace(credentialToken, REDACTED)
        text = text.replace(domain, REDACTED)
        text = text.replace(localhost, REDACTED)
        text = text.replace(longToken, REDACTED)
        text = text.replace(longHex, REDACTED)
        text = text.replace(shortHex, REDACTED)
        return text
    }

    /** A bounded, single-line representation for metadata fields. */
    fun field(value: Any?): String = sanitize(value?.toString())
        .replace(Regex("\\s+"), " ")
        .trim()
        .take(500)
        .ifEmpty { "unknown" }

    /** Truncate without splitting a UTF-8 code point, and always include the suffix in the budget. */
    fun boundedUtf8(value: String, maxBytes: Int): String {
        if (maxBytes <= 0) return ""
        val bytes = value.toByteArray(Charsets.UTF_8)
        if (bytes.size <= maxBytes) return value
        val suffix = "\n[truncated]"
        val suffixBytes = suffix.toByteArray(Charsets.UTF_8).size
        // The suffix is ASCII; this also keeps tiny-budget callers within their byte cap.
        if (maxBytes <= suffixBytes) return suffix.take(maxBytes)
        val target = maxBytes - suffixBytes
        val decoder = Charsets.UTF_8.newDecoder()
            .onMalformedInput(CodingErrorAction.REPORT)
            .onUnmappableCharacter(CodingErrorAction.REPORT)
        var end = target
        while (end > 0) {
            try {
                decoder.reset()
                decoder.decode(ByteBuffer.wrap(bytes, 0, end))
                return String(bytes, 0, end, Charsets.UTF_8) + suffix
            } catch (_: CharacterCodingException) {
                end--
            }
        }
        return suffix
    }

    /**
     * Keep the complete Throwable chain/stack trace, but never hand the raw text to storage.
     * The simple class name is prepended because a strict domain redactor may also redact a
     * Java package name in a stack frame; this keeps the useful error type identifiable.
     */
    fun exceptionText(error: Throwable?): String {
        if (error == null) return "no exception supplied"
        val raw = StringWriter()
        PrintWriter(raw).use { error.printStackTrace(it) }
        val type = sanitize(error.javaClass.simpleName).ifEmpty { "Throwable" }
        return (type + "\n" + sanitize(raw.toString())).take(12_000)
    }
}
