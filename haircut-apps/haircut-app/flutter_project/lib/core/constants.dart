// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

/// App-wide constants. The About text is FIXED and must never be edited.
class AppConstants {
  AppConstants._();

  static const String appNameFa = 'کوتاهی مو بانوان';
  static const String appNameEn = 'WomenHaircut';
  static const String applicationId = 'com.laxpartem.womenhaircut';
  static const String version = '1.0.0';
  static const int copyrightYear = 2026;

  /// Fixed credit lines (section 2 of the project brief) — shown verbatim.
  static const List<String> aboutLines = <String>[
    'کوتاهی مو بانوان',
    'توسعه‌دهنده: mohamadrezalak',
    'تحت نظارت تیم طراحی و توسعه laxpartem',
    'این اپلیکیشن به درخواست خانم حسن پور تهیه شده است.',
  ];

  static const String medicalDisclaimer =
      'محتوای این اپ آموزشی است و جایگزین مشاوره پزشک یا متخصص نیست.';

  static const String brandNotice =
      'نام‌های Milady، Pivot Point، Vidal Sassoon، Wella و L\'Oréal متعلق به صاحبان آن‌هاست. '
      'این نام‌ها فقط به‌عنوان منبع ذکر می‌شوند و هیچ وابستگی یا تأییدیه‌ای را القا نمی‌کنند.';

  static const List<int> snapAngles = <int>[0, 45, 90, 135];
  static const double defaultSnapThreshold = 6;

  static const String contentDir = 'assets/content/';
  static const List<String> branchFiles = <String>[
    'hair_cutting.json',
    'hair_hygiene.json',
    'hair_styling.json',
    'hair_health.json',
  ];

  // Colour code for illustrations.
  static const int cutLineColor = 0xFFE53935; // red: cutting line
  static const int handMoveColor = 0xFF1E88E5; // blue: hand movement
  static const int guideColor = 0xFF43A047; // green: guide lines (sectioning)
}

/// Daily care checklist (progress tab).
class DailyTask {
  const DailyTask(this.id, this.label);
  final String id;
  final String label;
}

const List<DailyTask> kDailyTasks = <DailyTask>[
  DailyTask('wash', 'شست‌وشوی ملایم یا مراقبت متناسب با برنامه'),
  DailyTask('comb', 'شانه‌کردن آرام از انتهای مو'),
  DailyTask('heat', 'کاهش یا پرهیز از ابزار داغ'),
  DailyTask('water', 'نوشیدن آب کافی'),
  DailyTask('sleep', 'خواب منظم'),
  DailyTask('tools', 'تمیزکردن ابزار استفاده‌شده'),
];
