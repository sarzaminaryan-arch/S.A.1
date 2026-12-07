// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import '../data/models.dart';

/// Unicode isolates used to keep English terms inside parentheses from
/// flipping the RTL layout (LRI = U+2066, PDI = U+2069).
const String kLri = '\u2066';
const String kPdi = '\u2069';
const String kZwnj = '\u200c';

/// Remembers which glossary terms were already shown in the current page.
/// First use => «فارسی (English)», later uses => «فارسی» only.
class TermTracker {
  final Set<String> _seen = <String>{};

  /// Returns true only the first time [id] is requested.
  bool firstUse(String id) => _seen.add(id);

  void reset() => _seen.clear();
}

/// Persian text filter (section 7 of the brief).
class PersianTextFilter {
  PersianTextFilter(Map<String, GlossaryTerm> glossary) : _glossary = glossary;

  final Map<String, GlossaryTerm> _glossary;

  static final RegExp _termPattern = RegExp(r'\{\{term:([a-z0-9_]+)\}\}');
  static final RegExp _miPrefix = RegExp(r'(^|[\s(«])(ن?می)[ \u00a0]+(?=[\u0600-\u06FF])');
  static final RegExp _suffixes =
      RegExp(r'([\u0600-\u06FF])[ \u00a0]+(ها|های|ترین)(?=[\s.،؛:!؟)»]|$)');

  static const String _faDigits = '۰۱۲۳۴۵۶۷۸۹';

  /// ASCII and Arabic-Indic digits -> Persian digits.
  static String toPersianDigits(String input) {
    final StringBuffer sb = StringBuffer();
    for (final int rune in input.runes) {
      if (rune >= 0x30 && rune <= 0x39) {
        sb.write(_faDigits[rune - 0x30]);
      } else if (rune >= 0x0660 && rune <= 0x0669) {
        sb.write(_faDigits[rune - 0x0660]);
      } else {
        sb.writeCharCode(rune);
      }
    }
    return sb.toString();
  }

  /// Arabic yeh/kaf -> Persian yeh/kaf.
  static String normalizeLetters(String input) =>
      input.replaceAll('\u064A', '\u06CC').replaceAll('\u0643', '\u06A9');

  /// Applies zero-width non-joiners for «می‌» / «نمی‌» and «‌ها / ‌های / ‌ترین».
  static String applyHalfSpaces(String input) {
    String out = input.replaceAllMapped(
      _miPrefix,
      (Match m) => '${m[1]}${m[2]}$kZwnj',
    );
    out = out.replaceAllMapped(
      _suffixes,
      (Match m) => '${m[1]}$kZwnj${m[2]}',
    );
    return out;
  }

  /// Replaces `{{term:id}}` markers (first use: full form, afterwards Persian only).
  String applyTerms(String raw, TermTracker tracker) {
    return raw.replaceAllMapped(_termPattern, (Match m) {
      final GlossaryTerm? term = _glossary[m[1]];
      if (term == null) return '';
      return tracker.firstUse(term.id)
          ? '${term.fa} ($kLri${term.en}$kPdi)'
          : term.fa;
    });
  }

  /// Full pipeline: raw text -> display text.
  String toDisplay(String raw, TermTracker tracker) {
    String out = applyTerms(raw, tracker);
    out = normalizeLetters(out);
    out = applyHalfSpaces(out);
    out = toPersianDigits(out);
    return out;
  }

  /// Display for plain UI strings (no glossary markers).
  static String plain(Object? value) =>
      toPersianDigits(applyHalfSpaces(normalizeLetters('$value')));
}
