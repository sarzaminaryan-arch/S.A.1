// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';

/// Tone lint (section 8.5): the standalone word «من» is forbidden in
/// `text_raw`, `key_points` and `section_summary`. UI titles live in l10n and
/// are exempt.
final RegExp _separators = RegExp(r'[\s\u200c.,،؛:!?؟()\[\]{}«»"\-–—/\\]+');

bool containsStandaloneMan(String text) =>
    text.split(_separators).any((String t) => t == 'من');

const List<String> _files = <String>[
  'assets/content/hair_cutting.json',
  'assets/content/hair_hygiene.json',
  'assets/content/hair_styling.json',
  'assets/content/hair_health.json',
];

Map<String, dynamic> _read(String path) =>
    jsonDecode(File(path).readAsStringSync()) as Map<String, dynamic>;

void main() {
  test('tokenizer finds the standalone word «من» only', () {
    expect(containsStandaloneMan('من پیشنهاد می‌کنم'), isTrue);
    expect(containsStandaloneMan('مطمئن، من هستم.'), isTrue);
    expect(containsStandaloneMan('منظم و ایمن'), isFalse);
    expect(containsStandaloneMan('همراه شما هستم'), isFalse);
  });

  for (final String path in _files) {
    test('no explicit «من» in $path', () {
      final Map<String, dynamic> root = _read(path);
      final List<String> violations = <String>[];
      void check(String where, Object? value) {
        if (value is String) {
          if (containsStandaloneMan(value)) violations.add('$path › $where');
        } else if (value is List<dynamic>) {
          for (int i = 0; i < value.length; i++) {
            check('$where[$i]', value[i]);
          }
        }
      }

      final Map<String, dynamic> branch = root['branch'] as Map<String, dynamic>;
      check('branch.section_summary', branch['section_summary']);
      for (final dynamic sub in root['subcategories'] as List<dynamic>) {
        final Map<String, dynamic> s = sub as Map<String, dynamic>;
        check('${s['id']}.section_summary', s['section_summary']);
        for (final dynamic st in s['steps'] as List<dynamic>) {
          final Map<String, dynamic> step = st as Map<String, dynamic>;
          check('${step['id']}.text_raw', step['text_raw']);
          check('${step['id']}.key_points', step['key_points']);
        }
      }
      expect(violations, isEmpty, reason: 'Found «من» in: ${violations.join(', ')}');
    });

    test('schema sanity for $path (3-5 key points, summaries, valid status)', () {
      final Map<String, dynamic> root = _read(path);
      final Map<String, dynamic> branch = root['branch'] as Map<String, dynamic>;
      expect((branch['section_summary'] as List<dynamic>).length, inInclusiveRange(3, 5));
      for (final dynamic sub in root['subcategories'] as List<dynamic>) {
        final Map<String, dynamic> s = sub as Map<String, dynamic>;
        expect((s['section_summary'] as List<dynamic>).length, inInclusiveRange(2, 5), reason: '${s['id']}');
        for (final dynamic st in s['steps'] as List<dynamic>) {
          final Map<String, dynamic> step = st as Map<String, dynamic>;
          expect((step['key_points'] as List<dynamic>).length, inInclusiveRange(3, 5), reason: '${step['id']}');
          expect(<String>['ready', 'needs_review', 'draft'], contains(step['status']), reason: '${step['id']}');
          expect((step['sources'] as List<dynamic>), isNotEmpty, reason: '${step['id']}');
        }
      }
    });
  }

  test('every {{term:id}} marker exists in glossary.json', () {
    final Set<String> ids = ((_read('assets/content/glossary.json')['terms']) as List<dynamic>)
        .map((dynamic e) => (e as Map<String, dynamic>)['id'] as String)
        .toSet();
    final RegExp marker = RegExp(r'\{\{term:([a-z0-9_]+)\}\}');
    for (final String path in _files) {
      final String raw = File(path).readAsStringSync();
      for (final RegExpMatch m in marker.allMatches(raw)) {
        expect(ids, contains(m[1]), reason: '$path uses unknown term ${m[1]}');
      }
    }
  });
}
