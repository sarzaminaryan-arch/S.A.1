import type { FileEntry } from "./types";

export const libCore: FileEntry[] = [
  {
    path: "lib/main.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hive_flutter/hive_flutter.dart';

import 'app.dart';
import 'data/local/hive_service.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Hive.initFlutter();
  await HiveService.open();
  runApp(const ProviderScope(child: WomenHaircutApp()));
}
`,
  },
  {
    path: "lib/app.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'core/constants/app_constants.dart';
import 'core/theme/app_theme.dart';
import 'core/utils/persian_text_filter.dart';
import 'presentation/branch/branch_screen.dart';
import 'presentation/home/home_screen.dart';
import 'presentation/progress/progress_screen.dart';
import 'presentation/settings/settings_screen.dart';
import 'presentation/step/step_detail_screen.dart';

class WomenHaircutApp extends ConsumerWidget {
  const WomenHaircutApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final themeMode = ref.watch(themeModeProvider);
    final textScale = ref.watch(textScaleProvider);

    return MaterialApp(
      title: AppConstants.appNameFa,
      debugShowCheckedModeBanner: false,
      theme: AppTheme.light,
      darkTheme: AppTheme.dark,
      themeMode: themeMode,
      locale: const Locale('fa'),
      supportedLocales: const [Locale('fa')],
      localizationsDelegates: const [
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      builder: (context, child) => Directionality(
        textDirection: TextDirection.rtl,
        child: MediaQuery(
          data: MediaQuery.of(context).copyWith(
            textScaler: TextScaler.linear(textScale),
          ),
          child: child ?? const SizedBox.shrink(),
        ),
      ),
      home: const RootShell(),
    );
  }
}

final themeModeProvider = StateProvider<ThemeMode>((ref) => ThemeMode.system);
final textScaleProvider = StateProvider<double>((ref) => 1.0);

class RootShell extends StatefulWidget {
  const RootShell({super.key});

  @override
  State<RootShell> createState() => _RootShellState();
}

class _RootShellState extends State<RootShell> {
  int _index = 0;

  static const _titles = [
    'خانه',
    'کوتاهی مو',
    'بهداشت مو',
    'آرایش و سلامت مو',
    'پیشرفت من',
  ];

  @override
  Widget build(BuildContext context) {
    final pages = [
      const HomeScreen(),
      const BranchScreen(branchId: 'hair_cutting'),
      const BranchScreen(branchId: 'hair_hygiene'),
      const StylingHealthShell(),
      const ProgressScreen(),
    ];

    return Scaffold(
      body: IndexedStack(index: _index, children: pages),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _index,
        onDestinationSelected: (i) => setState(() => _index = i),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.home_outlined), selectedIcon: Icon(Icons.home), label: 'خانه'),
          NavigationDestination(icon: Icon(Icons.content_cut_outlined), selectedIcon: Icon(Icons.content_cut), label: 'کوتاهی مو'),
          NavigationDestination(icon: Icon(Icons.water_drop_outlined), selectedIcon: Icon(Icons.water_drop), label: 'بهداشت مو'),
          NavigationDestination(icon: Icon(Icons.brush_outlined), selectedIcon: Icon(Icons.brush), label: 'آرایش و سلامت مو'),
          NavigationDestination(icon: Icon(Icons.insights_outlined), selectedIcon: Icon(Icons.insights), label: 'پیشرفت من'),
        ],
      ),
    );
  }
}

/// زیرتب‌های «آرایش و استایلینگ» و «سلامت مو»
class StylingHealthShell extends StatefulWidget {
  const StylingHealthShell({super.key});

  @override
  State<StylingHealthShell> createState() => _StylingHealthShellState();
}

class _StylingHealthShellState extends State<StylingHealthShell>
    with SingleTickerProviderStateMixin {
  late final TabController _tab = TabController(length: 2, vsync: this);

  @override
  void dispose() {
    _tab.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Material(
          color: Theme.of(context).colorScheme.surfaceContainerHighest,
          child: TabBar(
            controller: _tab,
            tabs: const [
              Tab(text: 'آرایش و استایلینگ'),
              Tab(text: 'سلامت مو'),
            ],
          ),
        ),
        Expanded(
          child: TabBarView(
            controller: _tab,
            children: const [
              BranchScreen(branchId: 'hair_styling'),
              BranchScreen(branchId: 'hair_health'),
            ],
          ),
        ),
      ],
    );
  }
}

/// نمایش قالب «معادل فارسی (English)» برای تست‌های رابط
String termLabel(String fa, String en) => PersianTextFilter.term(fa, en);
`,
  },
  {
    path: "lib/core/constants/app_constants.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/material.dart';

abstract final class AppConstants {
  static const appNameFa = 'کوتاهی مو بانوان';
  static const appNameEn = 'WomenHaircut';
  static const applicationId = 'com.laxpartem.womenhaircut';
  static const version = '۱٫۰٫۰';

  static const copyrightYear = '۲۰۲۶';
  static const developer = 'mohamadrezalak';
  static const supervisingTeam = 'laxpartem';

  /// متن ثابت بخش «درباره اپ» — بدون هیچ تغییری
  static const aboutText = 'کوتاهی مو بانوان\\n'
      'توسعه‌دهنده: mohamadrezalak\\n'
      'تحت نظارت تیم طراحی و توسعه laxpartem\\n'
      'این اپلیکیشن به درخواست خانم حسن پور تهیه شده است.';

  static const signatureBlock =
      '© ۲۰۲۶ mohamadrezalak · laxpartem — همه حقوق محفوظ است. جزئیات در بخش مجوزها.';

  static const disclaimer =
      'محتوای این اپ آموزشی است و جایگزین مشاوره پزشک یا متخصص نیست.';

  static const brandNotice =
      'نام‌هایی مثل Milady، Pivot Point، Vidal Sassoon، Wella و L\\'Oréal متعلق به '
      'صاحبان آن‌هاست و فقط به‌عنوان منبع ذکر می‌شوند؛ هیچ وابستگی یا تأییدیه‌ای را القا نمی‌کند.';

  /// زاویه‌های استاندارد برای Snap در زاویه‌سنج
  static const standardAngles = <double>[0, 45, 90, 135];
  static const snapThreshold = 8.0;

  static const minTouchTarget = 48.0;
}
`,
  },
  {
    path: "lib/core/theme/app_theme.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/material.dart';

import '../constants/app_constants.dart';

abstract final class AppColors {
  static const paper = Color(0xFFF4EFE6);
  static const ink = Color(0xFF1B1A17);
  static const cutRed = Color(0xFFC43D2E);
  static const guideGreen = Color(0xFF2F7A5B);
  static const directionBlue = Color(0xFF2B5FA8);
  static const warmNeutral = Color(0xFF8A8375);
  static const blueprint = Color(0xFF141A22);
}

abstract final class AppTheme {
  static ThemeData get light => _base(Brightness.light);
  static ThemeData get dark => _base(Brightness.dark);

  static ThemeData _base(Brightness brightness) {
    final scheme = ColorScheme.fromSeed(
      seedColor: AppColors.cutRed,
      brightness: brightness,
    );
    final base = ThemeData(
      useMaterial3: true,
      brightness: brightness,
      colorScheme: scheme,
      fontFamily: 'Vazirmatn',
    );

    return base.copyWith(
      scaffoldBackgroundColor:
          brightness == Brightness.light ? AppColors.paper : AppColors.ink,
      appBarTheme: const AppBarTheme(
        centerTitle: false,
        elevation: 0,
        scrolledUnderElevation: 0,
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          minimumSize: const Size(AppConstants.minTouchTarget,
              AppConstants.minTouchTarget),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(14),
          ),
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          minimumSize: const Size(AppConstants.minTouchTarget,
              AppConstants.minTouchTarget),
        ),
      ),
      navigationBarTheme: NavigationBarThemeData(
        height: 68,
        labelBehavior: NavigationDestinationLabelBehavior.alwaysShow,
        labelTextStyle: WidgetStatePropertyAll(
          base.textTheme.labelMedium?.copyWith(fontWeight: FontWeight.w600),
        ),
      ),
      textTheme: base.textTheme.apply(fontFamily: 'Vazirmatn'),
    );
  }
}

/// پس‌زمینهٔ پلاک تصویری: کاغذ گرم با دانهٔ نرم
class PaperBackground extends StatelessWidget {
  const PaperBackground({super.key, required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context) {
    return DecoratedBox(
      decoration: BoxDecoration(
        color: Theme.of(context).scaffoldBackgroundColor,
        gradient: LinearGradient(
          begin: Alignment.topRight,
          end: Alignment.bottomLeft,
          colors: [
            Theme.of(context).scaffoldBackgroundColor,
            Theme.of(context).scaffoldBackgroundColor.withValues(alpha: 0.94),
          ],
        ),
      ),
      child: child,
    );
  }
}
`,
  },
  {
    path: "lib/core/utils/persian_text_filter.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'dart:convert';

/// فیلتر فارسی لایهٔ محتوا:
/// ارقام فارسی، ی/ک فارسی، نیم‌فاصله، قالب «معادل فارسی (English)»
/// و جداسازی عبارت انگلیسی با Unicode Isolate تا پرانتزها جابه‌جا نشوند.
abstract final class PersianTextFilter {
  static const _isoStart = '\\u2066'; // LRI
  static const _isoEnd = '\\u2069'; // PDI

  static const _arabicToPersian = {
    'ي': 'ی',
    'ى': 'ی',
    'ك': 'ک',
    'ة': 'ه',
    'إ': 'ا',
    'أ': 'ا',
    'ٱ': 'ا',
  };

  static const _digitMap = {
    '0': '۰',
    '1': '۱',
    '2': '۲',
    '3': '۳',
    '4': '۴',
    '5': '۵',
    '6': '۶',
    '7': '۷',
    '8': '۸',
    '9': '۹',
  };

  static const _zwnj = '\\u200c';

  /// تبدیل ارقام لاتین به فارسی
  static String digitsFa(String input) {
    final buffer = StringBuffer();
    for (final ch in input.split('')) {
      buffer.write(_digitMap[ch] ?? ch);
    }
    return buffer.toString();
  }

  /// تبدیل ی/ک عربی و همزه‌های عربی به معادل فارسی
  static String lettersFa(String input) {
    var out = input;
    _arabicToPersian.forEach((from, to) {
      out = out.replaceAll(from, to);
    });
    return out;
  }

  /// اعمال نیم‌فاصله پیش از پسوندها و شمارنده‌ها
  static String nimHafe(String input) {
    var out = input;
    const suffixes = ['تر', 'ترین', 'ها', 'های', 'ای', 'ام', 'ات', 'شان', 'مان', 'تان'];
    for (final s in suffixes) {
      out = out.replaceAll(' $s', _zwnj + s);
    }
    out = out.replaceAll(' ها', _zwnj + 'ها');
    return out;
  }

  /// قالب اصطلاح: «معادل فارسی (English)» با جداسازی جهتی
  static String term(String fa, String en) {
    final english = '($_isoStart$en$_isoEnd)';
    return digitsFa(lettersFa(fa)) + ' ' + english;
  }

  /// پردازش نشانه‌گذاری {{term:key}} با واژه‌نامه
  static String display(String textRaw, Map<String, Map<String, String>> glossary) {
    final pattern = RegExp(r'\\{\\{term:([a-z0-9_]+)\\}\\}');
    var out = textRaw.replaceAllMapped(pattern, (m) {
      final key = m.group(1)!;
      final entry = glossary[key];
      if (entry == null) return key;
      return term(entry['fa']!, entry['en']!);
    });
    return nimHafe(digitsFa(lettersFa(out)));
  }

  /// بارگذاری واژه‌نامه از JSON
  static Map<String, Map<String, String>> glossaryFromJson(String source) {
    final decoded = jsonDecode(source) as List<dynamic>;
    final map = <String, Map<String, String>>{};
    for (final item in decoded) {
      final row = item as Map<String, dynamic>;
      map[row['key'] as String] = {
        'fa': row['fa'] as String,
        'en': row['en'] as String,
        'definition_fa': (row['definition_fa'] as String?) ?? '',
      };
    }
    return map;
  }

  /// حذف ضمیر صریح «من» از متن‌های آموزشی (کمکی برای Content Tone Lint)
  static bool containsFirstPersonPronoun(String text) {
    final normalized = lettersFa(text)
        .replaceAll('،', ' ')
        .replaceAll('.', ' ')
        .replaceAll(';', ' ')
        .replaceAll(':', ' ')
        .replaceAll('!', ' ')
        .replaceAll('؟', ' ');
    final tokens = normalized
        .split(RegExp(r'[\\\\s\\\\u200c]+'))
        .where((t) => t.isNotEmpty);
    return tokens.contains('من');
  }
}
`,
  },
  {
    path: "lib/data/models/content_models.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/foundation.dart';

@immutable
class ContentSource {
  const ContentSource({required this.name, required this.title, this.year});

  final String name;
  final String title;
  final String? year;

  factory ContentSource.fromJson(Map<String, dynamic> json) => ContentSource(
        name: json['name'] as String,
        title: json['title'] as String,
        year: json['year'] as String?,
      );
}

@immutable
class TermRef {
  const TermRef({required this.fa, required this.en});

  final String fa;
  final String en;

  factory TermRef.fromJson(Map<String, dynamic> json) => TermRef(
        fa: json['fa'] as String,
        en: json['en'] as String,
      );
}

@immutable
class Step {
  const Step({
    required this.id,
    required this.title,
    required this.textRaw,
    required this.level,
    required this.durationSec,
    required this.media,
    required this.angles,
    required this.tags,
    required this.terms,
    required this.keyPoints,
    required this.sources,
    required this.status,
  });

  final String id;
  final String title;
  final String textRaw;
  final String level; // beginner | professional
  final int durationSec;
  final List<String> media; // svg | lottie paths
  final List<double> angles;
  final List<String> tags;
  final List<TermRef> terms;
  final List<String> keyPoints;
  final List<ContentSource> sources;
  final String status; // ready | needs_review | draft

  factory Step.fromJson(Map<String, dynamic> json) => Step(
        id: json['id'] as String,
        title: json['title'] as String,
        textRaw: json['text_raw'] as String,
        level: json['level'] as String,
        durationSec: (json['duration_sec'] as num?)?.toInt() ?? 120,
        media: (json['media'] as List?)?.cast<String>() ?? const [],
        angles: (json['angles'] as List?)
                ?.map((e) => (e as num).toDouble())
                .toList() ??
            const [],
        tags: (json['tags'] as List?)?.cast<String>() ?? const [],
        terms: (json['terms'] as List?)
                ?.map((e) => TermRef.fromJson(e as Map<String, dynamic>))
                .toList() ??
            const [],
        keyPoints: (json['key_points'] as List?)?.cast<String>() ?? const [],
        sources: (json['sources'] as List?)
                ?.map((e) => ContentSource.fromJson(e as Map<String, dynamic>))
                .toList() ??
            const [],
        status: json['status'] as String? ?? 'draft',
      );
}

@immutable
class Subcategory {
  const Subcategory({
    required this.id,
    required this.title,
    required this.steps,
    required this.sectionSummary,
  });

  final String id;
  final String title;
  final List<Step> steps;
  final List<String> sectionSummary;

  factory Subcategory.fromJson(Map<String, dynamic> json) => Subcategory(
        id: json['id'] as String,
        title: json['title'] as String,
        steps: (json['steps'] as List)
            .map((e) => Step.fromJson(e as Map<String, dynamic>))
            .toList(),
        sectionSummary:
            (json['section_summary'] as List?)?.cast<String>() ?? const [],
      );
}

@immutable
class Branch {
  const Branch({
    required this.id,
    required this.title,
    required this.subtitle,
    required this.subcategories,
    required this.sectionSummary,
    required this.thumbnail,
  });

  final String id;
  final String title;
  final String subtitle;
  final List<Subcategory> subcategories;
  final List<String> sectionSummary;
  final String thumbnail;

  int get stepCount =>
      subcategories.fold(0, (sum, s) => sum + s.steps.length);

  factory Branch.fromJson(Map<String, dynamic> json) => Branch(
        id: json['id'] as String,
        title: json['title'] as String,
        subtitle: (json['subtitle'] as String?) ?? '',
        subcategories: (json['subcategories'] as List)
            .map((e) => Subcategory.fromJson(e as Map<String, dynamic>))
            .toList(),
        sectionSummary:
            (json['section_summary'] as List?)?.cast<String>() ?? const [],
        thumbnail: (json['thumbnail'] as String?) ?? '',
      );
}
`,
  },
  {
    path: "lib/data/models/progress_models.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/foundation.dart';

@immutable
class StepProgress {
  const StepProgress({
    required this.stepId,
    this.completed = false,
    this.favorite = false,
    this.reviewedKeyPoints = false,
    this.completedAt,
  });

  final String stepId;
  final bool completed;
  final bool favorite;
  final bool reviewedKeyPoints;
  final DateTime? completedAt;

  StepProgress copyWith({
    bool? completed,
    bool? favorite,
    bool? reviewedKeyPoints,
    DateTime? completedAt,
  }) =>
      StepProgress(
        stepId: stepId,
        completed: completed ?? this.completed,
        favorite: favorite ?? this.favorite,
        reviewedKeyPoints: reviewedKeyPoints ?? this.reviewedKeyPoints,
        completedAt: completedAt ?? this.completedAt,
      );

  Map<String, dynamic> toMap() => {
        'stepId': stepId,
        'completed': completed,
        'favorite': favorite,
        'reviewedKeyPoints': reviewedKeyPoints,
        'completedAt': completedAt?.toIso8601String(),
      };

  factory StepProgress.fromMap(Map<String, dynamic> map) => StepProgress(
        stepId: map['stepId'] as String,
        completed: map['completed'] as bool? ?? false,
        favorite: map['favorite'] as bool? ?? false,
        reviewedKeyPoints: map['reviewedKeyPoints'] as bool? ?? false,
        completedAt: map['completedAt'] != null
            ? DateTime.tryParse(map['completedAt'] as String)
            : null,
      );
}

@immutable
class Badge {
  const Badge({required this.id, required this.title, required this.hint});

  final String id;
  final String title;
  final String hint;
}
`,
  },
  {
    path: "lib/data/local/hive_service.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:hive_flutter/hive_flutter.dart';

abstract final class HiveService {
  static const progressBox = 'progress';
  static const checklistBox = 'checklist';
  static const settingsBox = 'settings';

  static Future<void> open() async {
    await Hive.openBox<Map>(progressBox);
    await Hive.openBox<Map>(checklistBox);
    await Hive.openBox(settingsBox);
  }

  static Box<Map> get progress => Hive.box<Map>(progressBox);
  static Box<Map> get checklist => Hive.box<Map>(checklistBox);
  static Box get settings => Hive.box(settingsBox);
}
`,
  },
  {
    path: "lib/data/repositories/content_repository.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/utils/persian_text_filter.dart';
import '../models/content_models.dart';

const kBranchFiles = <String, String>{
  'hair_cutting': 'assets/content/hair_cutting.json',
  'hair_hygiene': 'assets/content/hair_hygiene.json',
  'hair_styling': 'assets/content/hair_styling.json',
  'hair_health': 'assets/content/hair_health.json',
};

/// بارگذاری کاملاً آفلاین محتوا از assets
class ContentRepository {
  ContentRepository();

  final _cache = <String, Branch>{};
  List<dynamic>? _glossaryRaw;
  List<dynamic>? _sourcesRaw;

  Future<Branch> loadBranch(String branchId) async {
    final cached = _cache[branchId];
    if (cached != null) return cached;
    final path = kBranchFiles[branchId];
    if (path == null) {
      throw ArgumentError.value(branchId, 'branchId', 'شاخه نامعتبر است');
    }
    final source = await rootBundle.loadString(path);
    final branch = Branch.fromJson(jsonDecode(source) as Map<String, dynamic>);
    _cache[branchId] = branch;
    return branch;
  }

  Future<List<Branch>> loadAll() async {
    final list = <Branch>[];
    for (final id in kBranchFiles.keys) {
      list.add(await loadBranch(id));
    }
    return list;
  }

  Future<Map<String, Map<String, String>>> loadGlossary() async {
    _glossaryRaw ??= jsonDecode(
      await rootBundle.loadString('assets/content/glossary.json'),
    ) as List<dynamic>;
    return PersianTextFilter.glossaryFromJson(jsonEncode(_glossaryRaw));
  }

  Future<List<dynamic>> loadSources() async {
    _sourcesRaw ??= jsonDecode(
      await rootBundle.loadString('assets/content/sources.json'),
    ) as List<dynamic>;
    return _sourcesRaw!;
  }

  Future<String> display(String textRaw) async {
    final glossary = await loadGlossary();
    return PersianTextFilter.display(textRaw, glossary);
  }
}

final contentRepositoryProvider = Provider<ContentRepository>((ref) {
  return ContentRepository();
});
`,
  },
  {
    path: "lib/data/repositories/progress_repository.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../local/hive_service.dart';
import '../models/progress_models.dart';

/// اندازه‌گیری پیشرفت، علاقه‌مندی و چک‌لیست روزانه (Hive)
class ProgressRepository {
  ProgressRepository();

  Map<String, StepProgress> _all() {
    final out = <String, StepProgress>{};
    HiveService.progress.toMap().forEach((key, value) {
      final map = Map<String, dynamic>.from(value as Map);
      final item = StepProgress.fromMap(map);
      out[item.stepId] = item;
    });
    return out;
  }

  StepProgress of(String stepId) =>
      _all()[stepId] ?? StepProgress(stepId: stepId);

  Future<void> toggleCompleted(String stepId) async {
    final current = of(stepId);
    final next = current.copyWith(
      completed: !current.completed,
      completedAt: !current.completed ? DateTime.now() : null,
    );
    await HiveService.progress.put(stepId, next.toMap());
  }

  Future<void> toggleFavorite(String stepId) async {
    final current = of(stepId);
    await HiveService.progress
        .put(stepId, current.copyWith(favorite: !current.favorite).toMap());
  }

  Future<void> markKeyPointsReviewed(String stepId) async {
    final current = of(stepId);
    await HiveService.progress.put(
      stepId,
      current.copyWith(reviewedKeyPoints: true, completed: true).toMap(),
    );
  }

  double branchProgress(List<String> stepIds) {
    if (stepIds.isEmpty) return 0;
    final done = stepIds.where((id) => of(id).completed).length;
    return done / stepIds.length;
  }

  List<String> get favorites => _all()
      .entries
      .where((e) => e.value.favorite)
      .map((e) => e.key)
      .toList(growable: false);

  Future<void> setChecklistItem(String key, bool value) =>
      HiveService.checklist.put(key, value);

  Map<String, dynamic> checklistSnapshot() =>
      Map<String, dynamic>.from(HiveService.checklist.toMap());

  int get completedCount =>
      _all().values.where((p) => p.completed).length;

  Map<String, StepProgress> snapshotAll() => _all();
}

final progressRepositoryProvider = Provider<ProgressRepository>((ref) {
  return ProgressRepository();
});

final progressStateProvider =
    StateNotifierProvider<ProgressController, Map<String, StepProgress>>(
        (ref) => ProgressController(ref.read(progressRepositoryProvider)));

class ProgressController extends StateNotifier<Map<String, StepProgress>> {
  ProgressController(this._repo) : super(const {});

  final ProgressRepository _repo;

  void refresh() => state = _repo.snapshotAll();

  void toggleCompleted(String stepId) {
    _repo.toggleCompleted(stepId);
    refresh();
  }

  void toggleFavorite(String stepId) {
    _repo.toggleFavorite(stepId);
    refresh();
  }

  void markReviewed(String stepId) {
    _repo.markKeyPointsReviewed(stepId);
    refresh();
  }
}
`,
  },
  {
    path: "lib/domain/entities/learning_progress.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/foundation.dart';

@immutable
class BranchProgress {
  const BranchProgress({
    required this.branchId,
    required this.completedSteps,
    required this.totalSteps,
  });

  final String branchId;
  final int completedSteps;
  final int totalSteps;

  double get ratio => totalSteps == 0 ? 0 : completedSteps / totalSteps;

  int get percent => (ratio * 100).round();
}
`,
  },
  {
    path: "lib/domain/usecases/usecases.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import '../entities/learning_progress.dart';

/// محاسبهٔ پیشرفت یک شاخه
BranchProgress calculateBranchProgress(
  String branchId,
  List<String> completedIds,
  List<String> allIds,
) {
  final completed = completedIds.where(allIds.contains).toSet().length;
  return BranchProgress(
    branchId: branchId,
    completedSteps: completed,
    totalSteps: allIds.length,
  );
}

/// تعیین نشان (Badge) بر اساس تعداد مراحل تکمیل‌شده
String badgeForCompletedSteps(int completed) {
  if (completed >= 20) return 'star';
  if (completed >= 12) return 'advanced';
  if (completed >= 6) return 'steady';
  if (completed >= 1) return 'starter';
  return '';
}

/// درصد کلی چهار شاخه
int overallPercent(List<BranchProgress> items) {
  final total = items.fold<int>(0, (sum, b) => sum + b.totalSteps);
  if (total == 0) return 0;
  final done = items.fold<int>(0, (sum, b) => sum + b.completedSteps);
  return ((done / total) * 100).round();
}
`,
  },
];
