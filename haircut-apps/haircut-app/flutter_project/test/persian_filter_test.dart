// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter_test/flutter_test.dart';
import 'package:womenhaircut/core/persian_text_filter.dart';
import 'package:womenhaircut/data/models.dart';

Map<String, GlossaryTerm> _glossary() => const <String, GlossaryTerm>{
      'layering': GlossaryTerm(id: 'layering', fa: 'لایه‌بندی', en: 'Layering', definitionFa: 'تعریف'),
    };

void main() {
  group('PersianTextFilter', () {
    test('converts ASCII and Arabic-Indic digits to Persian digits', () {
      expect(PersianTextFilter.toPersianDigits('45 درجه'), '۴۵ درجه');
      expect(PersianTextFilter.toPersianDigits('٠١٢'), '۰۱۲');
      expect(PersianTextFilter.toPersianDigits('135'), '۱۳۵');
    });

    test('normalises Arabic yeh and kaf', () {
      expect(PersianTextFilter.normalizeLetters('كوتاهي'), 'کوتاهی');
    });

    test('applies half-spaces for می and plural suffixes', () {
      expect(PersianTextFilter.applyHalfSpaces('می کنیم'), 'می\u200cکنیم');
      expect(PersianTextFilter.applyHalfSpaces('نمی شود'), 'نمی\u200cشود');
      expect(PersianTextFilter.applyHalfSpaces('ابزار ها'), 'ابزار\u200cها');
      expect(PersianTextFilter.applyHalfSpaces('بهترین'), 'بهترین');
    });

    test('full pipeline: digits, letters and half-spaces together', () {
      final PersianTextFilter f = PersianTextFilter(_glossary());
      final String out = f.toDisplay('قیچی را با زاویه 45 درجه نگه می دارید', TermTracker());
      expect(out, 'قیچی را با زاویه ۴۵ درجه نگه می\u200cدارید');
    });

    test('plain() formats numbers', () {
      expect(PersianTextFilter.plain(2026), '۲۰۲۶');
    });
  });
}
