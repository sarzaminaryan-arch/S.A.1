// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter_test/flutter_test.dart';
import 'package:womenhaircut/core/persian_text_filter.dart';
import 'package:womenhaircut/data/models.dart';

void main() {
  const Map<String, GlossaryTerm> glossary = <String, GlossaryTerm>{
    'layering': GlossaryTerm(id: 'layering', fa: 'لایه‌بندی', en: 'Layering', definitionFa: 'تعریف'),
    'sectioning': GlossaryTerm(id: 'sectioning', fa: 'بخش‌بندی مو', en: 'Sectioning', definitionFa: 'تعریف'),
  };

  group('term format «فارسی (English)»', () {
    test('first use is Persian first, English in parentheses with LTR isolates', () {
      final PersianTextFilter f = PersianTextFilter(glossary);
      final String out = f.applyTerms('{{term:layering}} حجم می دهد', TermTracker());
      expect(out, startsWith('لایه‌بندی ($kLri'));
      expect(out, contains('Layering'));
      expect(out.indexOf('لایه‌بندی'), lessThan(out.indexOf('Layering')));
      expect(out, contains('$kPdi)'));
    });

    test('second use in the same page is Persian only', () {
      final PersianTextFilter f = PersianTextFilter(glossary);
      final TermTracker tracker = TermTracker();
      final String first = f.applyTerms('{{term:layering}}', tracker);
      final String second = f.applyTerms('{{term:layering}}', tracker);
      expect(first, contains('Layering'));
      expect(second, 'لایه‌بندی');
    });

    test('a new page (new tracker) shows the full form again', () {
      final PersianTextFilter f = PersianTextFilter(glossary);
      f.applyTerms('{{term:sectioning}}', TermTracker());
      final String again = f.applyTerms('{{term:sectioning}}', TermTracker());
      expect(again, contains('Sectioning'));
    });

    test('unknown terms are removed instead of crashing', () {
      final PersianTextFilter f = PersianTextFilter(glossary);
      expect(f.applyTerms('الف {{term:nope}} ب', TermTracker()), 'الف  ب');
    });
  });
}
