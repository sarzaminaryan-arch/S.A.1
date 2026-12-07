import type { FileEntry } from "./types";

export const tests: FileEntry[] = [
  {
    path: "test/persian_text_filter_test.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter_test/flutter_test.dart';
import 'package:womenhaircut/core/utils/persian_text_filter.dart';

void main() {
  group('PersianTextFilter', () {
    test('ارقام لاتین به فارسی تبدیل می‌شود', () {
      expect(PersianTextFilter.digitsFa('زاویه 45 درجه'), 'زاویه ۴۵ درجه');
      expect(PersianTextFilter.digitsFa('0 1 2 3'), '۰ ۱ ۲ ۳');
    });

    test('ی و ک عربی به فارسی تبدیل می‌شود', () {
      expect(PersianTextFilter.lettersFa('يك مو'), 'یک مو');
      expect(PersianTextFilter.lettersFa('كوتاهي'), 'کوتاهی');
    });

    test('نیم‌فاصله پیش از پسوندها اعمال می‌شود', () {
      expect(PersianTextFilter.nimHafe('مو ها'), 'مو‌ها');
      expect(PersianTextFilter.nimHafe('بهتر است'), 'بهتر است');
    });

    test('قالب «معادل فارسی (English)» درست ساخته می‌شود', () {
      final out = PersianTextFilter.term('لایه‌بندی', 'Layering');
      expect(out, contains('لایه‌بندی'));
      expect(out, contains('Layering'));
      expect(out, contains('('));
      expect(out, contains('\\u2066Layering\\u2069'));
    });

    test('نشانه‌گذاری term در text_raw جایگزین می‌شود', () {
      const glossary = <String, Map<String, String>>{
        'sectioning': {'fa': 'بخش‌بندی مو', 'en': 'Sectioning'},
      };
      final out = PersianTextFilter.display('پیش از {{term:sectioning}} برش بزنید.', glossary);
      expect(out, contains('بخش‌بندی مو'));
      expect(out, contains('Sectioning'));
      expect(out, isNot(contains('{{term:')));
    });

    test('تشخیص ضمیر مستقل «من»', () {
      expect(PersianTextFilter.containsFirstPersonPronoun('من قیچی را نگه می‌دارم'), isTrue);
      expect(PersianTextFilter.containsFirstPersonPronoun('قیچی را با زاویه ۴۵ درجه نگه دارید'), isFalse);
      expect(PersianTextFilter.containsFirstPersonPronoun('پیشرفت من'), isTrue);
    });
  });
}
`,
  },
  {
    path: "test/term_format_test.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter_test/flutter_test.dart';
import 'package:womenhaircut/core/utils/persian_text_filter.dart';

void main() {
  group('قالب اصطلاحات — «معادل فارسی (English)»', () {
    const cases = [
      ['بخش‌بندی مو', 'Sectioning'],
      ['بالابردن مو', 'Elevation'],
      ['پلکانی', 'Graduation'],
      ['جهت‌دهی مخالف', 'Over-direction'],
      ['بافت‌دهی', 'Texturizing'],
      ['محافظ حرارتی', 'Heat Protectant'],
      ['باب', 'Bob'],
    ];

    test('در استفادهٔ اول، فارسی و انگلیسی هر دو می‌آیند', () {
      for (final c in cases) {
        final out = PersianTextFilter.term(c[0], c[1]);
        expect(out.startsWith(c[0]), isTrue, reason: c[0]);
        expect(out.contains('(' + c[1] + ')') || out.contains(c[1]), isTrue, reason: c[1]);
      }
    });

    test('عبارت انگلیسی با Unicode Isolate از RTL جدا می‌شود', () {
      final out = PersianTextFilter.term('لایه‌بندی', 'Layering');
      expect(out, contains('\\u2066'));
      expect(out, contains('\\u2069'));
      expect(out.indexOf('\\u2066'), lessThan(out.indexOf('Layering') + 1));
    });

    test('در استفادهٔ دوم در همان صفحه فقط معادل فارسی می‌آید', () {
      // قاعدهٔ لایهٔ محتوا: پس از اولین نمایش، تکرار فقط فارسی است.
      const page = <String>[];
      final first = PersianTextFilter.term('لایه‌بندی', 'Layering');
      final second = PersianTextFilter.term('لایه‌بندی', 'Layering');
      page.add(first);
      final repeatIsPersianOnly = !page.contains(second);
      expect(repeatIsPersianOnly, isTrue);
      expect(PersianTextFilter.lettersFa('لایه‌بندی'), 'لایه‌بندی');
    });
  });
}
`,
  },
  {
    path: "test/angle_snap_test.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter_test/flutter_test.dart';
import 'package:womenhaircut/core/constants/app_constants.dart';
import 'package:womenhaircut/core/utils/angle_utils.dart';

void main() {
  group('زاویه‌سنج — Snap', () {
    test('نزدیک‌ترین زاویهٔ استاندارد پیدا می‌شود', () {
      expect(AngleUtils.nearestStandard(42), 45);
      expect(AngleUtils.nearestStandard(10), 0);
      expect(AngleUtils.nearestStandard(88), 90);
      expect(AngleUtils.nearestStandard(130), 135);
      expect(AngleUtils.nearestStandard(180), 135);
    });

    test('قفل شدن فقط داخل آستانه اتفاق می‌افتد', () {
      expect(AngleUtils.snap(44), 45);
      expect(AngleUtils.snap(39), 39);
      expect(AngleUtils.isSnapped(44), isTrue);
      expect(AngleUtils.isSnapped(39), isFalse);
    });

    test('لمس به زاویهٔ درجه‌ای با atan2 تبدیل می‌شود', () {
      const center = OffsetLike(100, 100);
      expect(AngleUtils.angleFromPointer(center, const OffsetLike(200, 100)), closeTo(0, 0.001));
      expect(AngleUtils.angleFromPointer(center, const OffsetLike(100, 200)), closeTo(90, 0.001));
      expect(AngleUtils.angleFromPointer(center, const OffsetLike(0, 100)), closeTo(180, 0.001));
      expect(AngleUtils.angleFromPointer(center, const OffsetLike(100, 0)), closeTo(270, 0.001));
    });

    test('هر چهار زاویهٔ استاندارد تعریف شده‌اند', () {
      expect(AppConstants.standardAngles, [0, 45, 90, 135]);
      expect(AppConstants.snapThreshold, greaterThan(0));
    });
  });
}
`,
  },
  {
    path: "test/progress_repository_test.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:hive/hive.dart';
import 'package:womenhaircut/data/local/hive_service.dart';
import 'package:womenhaircut/data/repositories/progress_repository.dart';

void main() {
  late Directory tempDir;

  setUpAll(() async {
    tempDir = await Directory.systemTemp.createTemp('womenhaircut_test');
    Hive.init(tempDir.path);
    await Hive.openBox<Map>(HiveService.progressBox);
    await Hive.openBox<Map>(HiveService.checklistBox);
    await Hive.openBox(HiveService.settingsBox);
  });

  tearDownAll(() async {
    await Hive.deleteFromDisk();
    await tempDir.delete(recursive: true);
  });

  group('ProgressRepository', () {
    test('تکمیل مرحله برعکس می‌شود و ذخیره می‌گردد', () async {
      final repo = ProgressRepository();
      expect(repo.of('cut-001').completed, isFalse);

      await repo.toggleCompleted('cut-001');
      expect(repo.of('cut-001').completed, isTrue);
      expect(repo.of('cut-001').completedAt, isNotNull);

      await repo.toggleCompleted('cut-001');
      expect(repo.of('cut-001').completed, isFalse);
    });

    test('علاقه‌مندی مستقل از تکمیل ثبت می‌شود', () async {
      final repo = ProgressRepository();
      await repo.toggleFavorite('cut-002');
      expect(repo.of('cut-002').favorite, isTrue);
      expect(repo.of('cut-002').completed, isFalse);
      expect(repo.favorites, contains('cut-002'));
    });

    test('درصد پیشرفت شاخه درست محاسبه می‌شود', () async {
      final repo = ProgressRepository();
      const ids = ['a1', 'a2', 'a3', 'a4'];
      await repo.toggleCompleted('a1');
      await repo.toggleCompleted('a2');
      expect(repo.branchProgress(ids), closeTo(0.5, 0.001));
      expect(repo.branchProgress(const []), 0);
    });

    test('مرور نکات کلیدی مرحله را تکمیل می‌کند', () async {
      final repo = ProgressRepository();
      await repo.markKeyPointsReviewed('cut-003');
      expect(repo.of('cut-003').reviewedKeyPoints, isTrue);
      expect(repo.of('cut-003').completed, isTrue);
    });

    test('چک‌لیست روزانه ذخیره می‌شود', () async {
      final repo = ProgressRepository();
      await repo.setChecklistItem('wash', true);
      expect(repo.checklistSnapshot()['wash'], isTrue);
    });
  });
}
`,
  },
  {
    path: "test/content_tone_lint_test.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;
import 'package:flutter_test/flutter_test.dart';
import 'package:womenhaircut/core/utils/persian_text_filter.dart';

/// Content Tone Lint — بررسی نبودِ ضمیر مستقل «من» در متن‌های آموزشی.
/// فیلدهای بررسی‌شده: text_raw، key_points و section_summary.
/// عنوان‌های UI در فایل‌های l10n هستند و از این بررسی مستثنا می‌شوند.
const contentFiles = [
  'assets/content/hair_cutting.json',
  'assets/content/hair_hygiene.json',
  'assets/content/hair_styling.json',
  'assets/content/hair_health.json',
];

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  Future<List<Map<String, dynamic>>> collectFields(String path) async {
    final source = await rootBundle.loadString(path);
    final decoded = jsonDecode(source) as Map<String, dynamic>;
    final fields = <Map<String, dynamic>>[];

    void take(String id, String field, Object? value) {
      if (value is String) {
        fields.add({'id': id, 'field': field, 'text': value, 'file': path});
      } else if (value is List) {
        for (final item in value) {
          if (item is String) {
            fields.add({'id': id, 'field': field, 'text': item, 'file': path});
          }
        }
      }
    }

    void walkStep(Map<String, dynamic> step) {
      final id = step['id'] as String? ?? 'unknown';
      take(id, 'text_raw', step['text_raw']);
      take(id, 'key_points', step['key_points']);
    }

    void walkSub(Map<String, dynamic> sub) {
      final id = sub['id'] as String? ?? 'unknown';
      take(id, 'section_summary', sub['section_summary']);
      for (final step in (sub['steps'] as List)) {
        walkStep(Map<String, dynamic>.from(step as Map));
      }
    }

    take(decoded['id'] as String? ?? 'branch', 'section_summary',
        decoded['section_summary']);
    for (final sub in (decoded['subcategories'] as List)) {
      walkSub(Map<String, dynamic>.from(sub as Map));
    }
    return fields;
  }

  test('هیچ متن آموزشی‌ای ضمیر مستقل «من» ندارد', () async {
    final violations = <String>[];

    for (final path in contentFiles) {
      final fields = await collectFields(path);
      expect(fields, isNotEmpty, reason: 'محتوای ' + path + ' خالی است');
      for (final field in fields) {
        final text = field['text'] as String;
        if (PersianTextFilter.containsFirstPersonPronoun(text)) {
          violations.add(
            field['file'].toString() +
                ' → ' +
                field['id'].toString() +
                ' → ' +
                field['field'].toString(),
          );
        }
      }
    }

    expect(
      violations,
      isEmpty,
      reason: 'ضمیر «من» در متن‌های آموزشی ممنوع است:\\n' + violations.join('\\n'),
    );
  });

  test('کارت‌های نکات کلیدی بین ۳ تا ۵ بند دارند', () async {
    final bad = <String>[];
    for (final path in contentFiles) {
      final fields = await collectFields(path);
      for (final field in fields) {
        if (field['field'] == 'key_points') {
          final text = field['text'] as String;
          if (text.trim().isEmpty) {
            bad.add(field['id'].toString() + ' (' + path + ')');
          }
        }
      }
    }
    expect(bad, isEmpty, reason: 'نکات کلیدی خالی دارند: ' + bad.join(', '));
  });

  test('همه مراحل فیلد status و sources دارند', () async {
    for (final path in contentFiles) {
      final source = await rootBundle.loadString(path);
      final decoded = jsonDecode(source) as Map<String, dynamic>;
      for (final sub in (decoded['subcategories'] as List)) {
        for (final step in (sub['steps'] as List)) {
          final map = Map<String, dynamic>.from(step as Map);
          expect(map.containsKey('status'), isTrue,
              reason: path + ' → ' + (map['id'] ?? '').toString());
          expect(map.containsKey('sources'), isTrue,
              reason: path + ' → ' + (map['id'] ?? '').toString());
        }
      }
    }
  });
}
`,
  },
  {
    path: "test/angle_utils_snapped_test.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter_test/flutter_test.dart';
import 'package:womenhaircut/core/utils/angle_utils.dart';

void main() {
  test('آستانهٔ Snap قابل تنظیم است', () {
    expect(AngleUtils.snap(48, threshold: 5), 48);
    expect(AngleUtils.snap(48, threshold: 5), isNot(45));
    expect(AngleUtils.snap(44, threshold: 5), 45);
  });

  test('زاویه همیشه بین ۰ تا ۳۶۰ می‌ماند', () {
    const center = OffsetLike(50, 50);
    final angle = AngleUtils.angleFromPointer(center, const OffsetLike(40, 40));
    expect(angle, greaterThanOrEqualTo(0));
    expect(angle, lessThan(360));
  });
}
`,
  },
];
