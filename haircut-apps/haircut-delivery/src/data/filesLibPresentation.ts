import type { FileEntry } from "./types";

export const libPresentation: FileEntry[] = [
  {
    path: "lib/presentation/home/home_screen.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/constants/app_constants.dart';
import '../../core/theme/app_theme.dart';
import '../../data/models/content_models.dart';
import '../../data/repositories/content_repository.dart';
import '../branch/branch_screen.dart';
import '../settings/settings_screen.dart';
import '../step/step_detail_screen.dart';

final _branchesProvider = FutureProvider<List<Branch>>((ref) {
  return ref.watch(contentRepositoryProvider).loadAll();
});

class HomeScreen extends ConsumerWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final branches = ref.watch(_branchesProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text(
          AppConstants.appNameFa,
          style: TextStyle(fontWeight: FontWeight.w800),
        ),
        actions: [
          IconButton(
            tooltip: 'تنظیمات',
            iconSize: AppConstants.minTouchTarget,
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute<void>(builder: (_) => const SettingsScreen()),
            ),
            icon: const Icon(Icons.settings_outlined),
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
        children: [
          const _ContinueCard(),
          const SizedBox(height: 20),
          Text('شاخه‌های یادگیری',
              style: Theme.of(context)
                  .textTheme
                  .titleLarge
                  ?.copyWith(fontWeight: FontWeight.w800)),
          const SizedBox(height: 12),
          branches.when(
            data: (list) => Column(
              children: [
                for (final branch in list)
                  _BranchTile(branch: branch, index: list.indexOf(branch)),
              ],
            ),
            loading: () => const Padding(
              padding: EdgeInsets.all(24),
              child: Center(child: CircularProgressIndicator()),
            ),
            error: (e, _) => Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Text('بارگذاری محتوا از assets ممکن نشد: ' + e.toString()),
              ),
            ),
          ),
          const SizedBox(height: 20),
          const _LegendCard(),
        ],
      ),
    );
  }
}

class _ContinueCard extends StatelessWidget {
  const _ContinueCard();

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: AppColors.blueprint,
        borderRadius: BorderRadius.circular(20),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('ادامه یادگیری',
              style: Theme.of(context)
                  .textTheme
                  .labelLarge
                  ?.copyWith(color: Colors.white70)),
          const SizedBox(height: 8),
          const Text(
            'بیایید از مرحلهٔ بخش‌بندی مو (Sectioning) ادامه دهیم؛ '
            'پیش از هر برش، مو را به چهار بخش تقسیم کنید.',
            style: TextStyle(color: Colors.white, height: 1.7, fontSize: 15),
          ),
          const SizedBox(height: 16),
          FilledButton.icon(
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute<void>(
                builder: (_) => const StepDetailScreen(
                    branchId: 'hair_cutting', stepId: 'cut-003'),
              ),
            ),
            style: FilledButton.styleFrom(backgroundColor: AppColors.cutRed),
            icon: const Icon(Icons.play_arrow),
            label: const Text('ادامه'),
          ),
        ],
      ),
    );
  }
}

class _BranchTile extends StatelessWidget {
  const _BranchTile({required this.branch, required this.index});

  final Branch branch;
  final int index;

  static const _icons = [
    Icons.content_cut,
    Icons.water_drop,
    Icons.brush,
    Icons.favorite_outline,
  ];

  @override
  Widget build(BuildContext context) {
    return Card(
      elevation: 0,
      margin: const EdgeInsets.only(bottom: 12),
      color: Theme.of(context).colorScheme.surfaceContainerHighest,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
      child: InkWell(
        borderRadius: BorderRadius.circular(18),
        onTap: () => Navigator.of(context).push(
          MaterialPageRoute<void>(
            builder: (_) => BranchScreen(branchId: branch.id),
          ),
        ),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Row(
            children: [
              CircleAvatar(
                radius: 26,
                backgroundColor: [
                  AppColors.cutRed,
                  AppColors.guideGreen,
                  AppColors.directionBlue,
                  AppColors.warmNeutral,
                ][index % 4],
                child: Icon(_icons[index % 4], color: Colors.white),
              ),
              const SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(branch.title,
                        style: const TextStyle(
                            fontWeight: FontWeight.w800, fontSize: 16)),
                    const SizedBox(height: 4),
                    Text(
                      branch.subtitle,
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(
                        fontSize: 13,
                        color: Theme.of(context).textTheme.bodySmall?.color,
                      ),
                    ),
                    const SizedBox(height: 8),
                    Text(branch.stepCount.toString() + ' مرحله',
                        style: TextStyle(
                            fontSize: 12,
                            color: Theme.of(context).colorScheme.primary)),
                  ],
                ),
              ),
              const Icon(Icons.chevron_left),
            ],
          ),
        ),
      ),
    );
  }
}

class _LegendCard extends StatelessWidget {
  const _LegendCard();

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        border: Border.all(color: AppColors.warmNeutral.withOpacity(0.5)),
        borderRadius: BorderRadius.circular(18),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text('راهنمای رنگ‌ها در تصاویر',
              style: TextStyle(fontWeight: FontWeight.w700)),
          const SizedBox(height: 10),
          _row(AppColors.cutRed, 'خط برش'),
          _row(AppColors.directionBlue, 'جهت حرکت دست'),
          _row(AppColors.guideGreen, 'خطوط راهنما و بخش‌بندی (Sectioning)'),
        ],
      ),
    );
  }

  Widget _row(Color color, String label) => Padding(
        padding: const EdgeInsets.symmetric(vertical: 4),
        child: Row(
          children: [
            Container(width: 22, height: 4, color: color),
            const SizedBox(width: 10),
            Text(label, style: const TextStyle(fontSize: 13)),
          ],
        ),
      );
}

/// ورودی صفحهٔ تنظیمات از آیکون هدر خانه
class SettingsEntryScreen extends StatelessWidget {
  const SettingsEntryScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('تنظیمات')),
      body: const Center(child: Text('صفحهٔ تنظیمات از تب پیشرفت من در دسترس است.')),
    );
  }
}
`,
  },
  {
    path: "lib/presentation/branch/branch_screen.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/theme/app_theme.dart';
import '../../data/models/content_models.dart';
import '../../data/repositories/content_repository.dart';
import '../../widgets/key_points_card.dart';
import '../step/step_detail_screen.dart';

final branchProvider = FutureProvider.family<Branch, String>((ref, id) {
  return ref.watch(contentRepositoryProvider).loadBranch(id);
});

class BranchScreen extends ConsumerWidget {
  const BranchScreen({super.key, required this.branchId});

  final String branchId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final async = ref.watch(branchProvider(branchId));

    return async.when(
      loading: () => const Scaffold(body: Center(child: CircularProgressIndicator())),
      error: (e, _) => Scaffold(
        appBar: AppBar(),
        body: Center(child: Text('خطا در بارگذاری: ' + e.toString())),
      ),
      data: (branch) => Scaffold(
        appBar: AppBar(title: Text(branch.title)),
        body: ListView(
          padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
          children: [
            Text(
              branch.subtitle,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(height: 1.8),
            ),
            const SizedBox(height: 16),
            for (final sub in branch.subcategories) ...[
              Padding(
                padding: const EdgeInsets.only(top: 12, bottom: 8),
                child: Text(
                  sub.title,
                  style: Theme.of(context)
                      .textTheme
                      .titleMedium
                      ?.copyWith(fontWeight: FontWeight.w800),
                ),
              ),
              for (final step in sub.steps)
                _StepCard(branchId: branchId, step: step),
              if (sub.sectionSummary.isNotEmpty) ...[
                const SizedBox(height: 8),
                KeyPointsCard(
                  title: 'نکات کلیدی این بخش',
                  bullets: sub.sectionSummary,
                  onReviewed: () {},
                ),
              ],
            ],
            if (branch.sectionSummary.isNotEmpty) ...[
              const SizedBox(height: 16),
              KeyPointsCard(
                title: 'نکات کلیدی این بخش',
                bullets: branch.sectionSummary,
                onReviewed: () {},
              ),
            ],
          ],
        ),
      ),
    );
  }
}

class _StepCard extends StatelessWidget {
  const _StepCard({required this.branchId, required this.step});

  final String branchId;
  final Step step;

  @override
  Widget build(BuildContext context) {
    final ready = step.status == 'ready';
    return Card(
      elevation: 0,
      margin: const EdgeInsets.only(bottom: 10),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      color: Theme.of(context).colorScheme.surfaceContainerHighest,
      child: InkWell(
        borderRadius: BorderRadius.circular(16),
        onTap: () => Navigator.of(context).push(
          MaterialPageRoute<void>(
            builder: (_) => StepDetailScreen(branchId: branchId, stepId: step.id),
          ),
        ),
        child: Padding(
          padding: const EdgeInsets.all(14),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Container(
                width: 40,
                height: 40,
                alignment: Alignment.center,
                decoration: BoxDecoration(
                  color: ready ? AppColors.cutRed : AppColors.warmNeutral,
                  shape: BoxShape.circle,
                ),
                child: Text(
                  PersianDigits.of(step.id.split('-').last),
                  style: const TextStyle(
                      color: Colors.white, fontWeight: FontWeight.w800),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(step.title,
                        style: const TextStyle(
                            fontWeight: FontWeight.w700, fontSize: 15)),
                    const SizedBox(height: 6),
                    Text(
                      ready ? 'آماده' : 'نیازمند بازبینی متخصص',
                      style: TextStyle(
                        fontSize: 12,
                        color: ready
                            ? AppColors.guideGreen
                            : AppColors.warmNeutral,
                      ),
                    ),
                  ],
                ),
              ),
              const Icon(Icons.chevron_left),
            ],
          ),
        ),
      ),
    );
  }
}

/// نمایش ارقام فارسی در شمارهٔ مراحل
abstract final class PersianDigits {
  static String of(String input) {
    const map = {
      '0': '۰', '1': '۱', '2': '۲', '3': '۳', '4': '۴',
      '5': '۵', '6': '۶', '7': '۷', '8': '۸', '9': '۹',
    };
    final buffer = StringBuffer();
    for (final ch in input.split('')) {
      buffer.write(map[ch] ?? ch);
    }
    return buffer.toString();
  }
}
`,
  },
  {
    path: "lib/presentation/step/step_detail_screen.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/material.dart';
import 'package:flutter/services.dart' show rootBundle;
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:lottie/lottie.dart';

import '../../core/constants/app_constants.dart';
import '../../core/theme/app_theme.dart';
import '../../core/utils/persian_text_filter.dart';
import '../../data/repositories/content_repository.dart';
import '../../data/repositories/progress_repository.dart';
import '../../widgets/animation_controls.dart';
import '../../widgets/key_points_card.dart';
import '../angle/angle_tool_screen.dart';
import '../branch/branch_screen.dart';

class StepDetailScreen extends ConsumerStatefulWidget {
  const StepDetailScreen(
      {super.key, required this.branchId, required this.stepId});

  final String branchId;
  final String stepId;

  @override
  ConsumerState<StepDetailScreen> createState() => _StepDetailScreenState();
}

class _StepDetailScreenState extends ConsumerState<StepDetailScreen> {
  bool _playing = true;
  double _speed = 1.0;

  @override
  Widget build(BuildContext context) {
    final branchAsync = ref.watch(branchProvider(widget.branchId));
    final progress = ref.watch(progressStateProvider);

    return branchAsync.when(
      loading: () =>
          const Scaffold(body: Center(child: CircularProgressIndicator())),
      error: (e, _) => Scaffold(
        appBar: AppBar(),
        body: Center(child: Text('خطا: ' + e.toString())),
      ),
      data: (branch) {
        final steps = branch.subcategories
            .expand((s) => s.steps)
            .toList(growable: false);
        final index = steps.indexWhere((s) => s.id == widget.stepId);
        if (index < 0) {
          return Scaffold(
            appBar: AppBar(),
            body: const Center(child: Text('مرحله پیدا نشد.')),
          );
        }
        final step = steps[index];
        final previous = index > 0 ? steps[index - 1] : null;
        final next = index < steps.length - 1 ? steps[index + 1] : null;
        final state = progress[step.id];
        final isFavorite = state?.favorite ?? false;

        return Scaffold(
          appBar: AppBar(
            title: Text(step.title),
            actions: [
              IconButton(
                tooltip: 'علاقه‌مندی',
                iconSize: AppConstants.minTouchTarget,
                onPressed: () =>
                    ref.read(progressStateProvider.notifier).toggleFavorite(step.id),
                icon: Icon(isFavorite ? Icons.favorite : Icons.favorite_border,
                    color: isFavorite ? AppColors.cutRed : null),
              ),
            ],
          ),
          body: ListView(
            padding: const EdgeInsets.fromLTRB(16, 0, 16, 32),
            children: [
              _MediaPlate(
                media: step.media,
                playing: _playing,
                speed: _speed,
                angles: step.angles,
              ),
              const SizedBox(height: 8),
              AnimationControls(
                playing: _playing,
                speed: _speed,
                onToggle: () => setState(() => _playing = !_playing),
                onSpeed: (v) => setState(() => _speed = v),
                onReplay: () => setState(() {
                  _playing = true;
                  _speed = 1.0;
                }),
              ),
              const SizedBox(height: 16),
              FutureBuilder<String>(
                future: ref.read(contentRepositoryProvider).display(step.textRaw),
                builder: (context, snapshot) => Text(
                  snapshot.data ?? step.textRaw,
                  style: const TextStyle(height: 2.0, fontSize: 15.5),
                ),
              ),
              const SizedBox(height: 16),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  for (final t in step.terms)
                    Chip(
                      label: Text(PersianTextFilter.term(t.fa, t.en)),
                      visualDensity: VisualDensity.compact,
                    ),
                ],
              ),
              const SizedBox(height: 16),
              if (step.angles.isNotEmpty)
                SizedBox(
                  height: 48,
                  child: FilledButton.tonalIcon(
                    onPressed: () => Navigator.of(context).push(
                      MaterialPageRoute<void>(
                        builder: (_) => AngleToolScreen(initialAngle: step.angles.first),
                      ),
                    ),
                    icon: const Icon(Icons.crop_rotate),
                    label: const Text('تمرین با زاویه‌سنج'),
                  ),
                ),
              const SizedBox(height: 16),
              if (step.keyPoints.isNotEmpty)
                KeyPointsCard(
                  title: 'نکات کلیدی این بخش',
                  bullets: step.keyPoints,
                  reviewed: state?.reviewedKeyPoints ?? false,
                  onReviewed: () => ref
                      .read(progressStateProvider.notifier)
                      .markReviewed(step.id),
                ),
              if (step.sources.isNotEmpty) ...[
                const SizedBox(height: 16),
                Text('منابع',
                    style: Theme.of(context)
                        .textTheme
                        .titleSmall
                        ?.copyWith(fontWeight: FontWeight.w700)),
                const SizedBox(height: 6),
                for (final s in step.sources)
                  Text(
                    '— ' + s.name + '، ' + s.title +
                        (s.year != null ? ' (' + s.year! + ')' : ''),
                    style: const TextStyle(fontSize: 12.5, height: 1.7),
                  ),
              ],
              if (step.status != 'ready') ...[
                const SizedBox(height: 12),
                Text(
                  'این مرحله در انتظار بازبینی متخصص است (CONTENT_REVIEW.md).',
                  style: TextStyle(
                      fontSize: 12, color: AppColors.warmNeutral),
                ),
              ],
              const SizedBox(height: 20),
              Row(
                children: [
                  Expanded(
                    child: OutlinedButton(
                      onPressed: previous == null
                          ? null
                          : () => Navigator.of(context).pushReplacement(
                                MaterialPageRoute<void>(
                                  builder: (_) => StepDetailScreen(
                                    branchId: widget.branchId,
                                    stepId: previous.id,
                                  ),
                                ),
                              ),
                      child: const Text('مرحله قبل'),
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: FilledButton(
                      onPressed: next == null
                          ? null
                          : () => Navigator.of(context).pushReplacement(
                                MaterialPageRoute<void>(
                                  builder: (_) => StepDetailScreen(
                                    branchId: widget.branchId,
                                    stepId: next.id,
                                  ),
                                ),
                              ),
                      child: const Text('مرحله بعد'),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              SizedBox(
                height: AppConstants.minTouchTarget,
                child: TextButton.icon(
                  onPressed: () => ref
                      .read(progressStateProvider.notifier)
                      .toggleCompleted(step.id),
                  icon: Icon((state?.completed ?? false)
                      ? Icons.check_circle
                      : Icons.radio_button_unchecked),
                  label: Text((state?.completed ?? false)
                      ? 'تکمیل شد'
                      : 'ثبت تکمیل مرحله'),
                ),
              ),
            ],
          ),
        );
      },
    );
  }
}

class _MediaPlate extends StatelessWidget {
  const _MediaPlate({
    required this.media,
    required this.playing,
    required this.speed,
    required this.angles,
  });

  final List<String> media;
  final bool playing;
  final double speed;
  final List<double> angles;

  /// بررسی وجود فایل در assets بدون پرتاب خطا
  Future<bool> _exists(String path) async {
    if (path.isEmpty) return false;
    try {
      await rootBundle.load(path);
      return true;
    } catch (_) {
      return false;
    }
  }

  @override
  Widget build(BuildContext context) {
    final path = media.isNotEmpty ? media.first : '';

    return Container(
      height: 240,
      decoration: BoxDecoration(
        color: AppColors.paper,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: AppColors.warmNeutral.withOpacity(0.4)),
      ),
      clipBehavior: Clip.antiAlias,
      child: Stack(
        fit: StackFit.expand,
        children: [
          FutureBuilder<bool>(
            future: _exists(path),
            builder: (context, snapshot) {
              final available = snapshot.data ?? false;
              if (available && path.endsWith('.svg')) {
                return Padding(
                  padding: const EdgeInsets.all(20),
                  child: SvgPicture.asset(path, fit: BoxFit.contain),
                );
              }
              if (available && path.endsWith('.json')) {
                return Lottie.asset(
                  path,
                  repeat: playing,
                  animate: playing,
                  reverse: speed < 1,
                );
              }
              // حالت جایگزین: پلاک تشریحی ساده تا اپ بدون فایل رسانه هم اجرا شود
              return const Center(
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(Icons.image_outlined,
                        size: 44, color: AppColors.warmNeutral),
                    SizedBox(height: 8),
                    Text(
                      'تصویر این مرحله در انتظار تولید است',
                      style:
                          TextStyle(fontSize: 13, color: AppColors.warmNeutral),
                    ),
                  ],
                ),
              );
            },
          ),
          Positioned(
            right: 12,
            top: 12,
            child: _Legend(),
          ),
        ],
      ),
    );
  }
}

class _Legend extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 8),
      decoration: BoxDecoration(
        color: Colors.white.withOpacity(0.92),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: const [
          _Dot(AppColors.cutRed, 'خط برش'),
          _Dot(AppColors.directionBlue, 'جهت دست'),
          _Dot(AppColors.guideGreen, 'راهنما'),
        ],
      ),
    );
  }
}

class _Dot extends StatelessWidget {
  const _Dot(this.color, this.label);

  final Color color;
  final String label;

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Container(width: 14, height: 3, color: color),
        const SizedBox(width: 6),
        Text(label, style: const TextStyle(fontSize: 11)),
      ],
    );
  }
}
`,
  },
  {
    path: "lib/presentation/angle/angle_tool_screen.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../core/constants/app_constants.dart';
import '../../core/theme/app_theme.dart';
import '../../widgets/angle_arc_painter.dart';
import '../../widgets/scissors_painter.dart';

class AngleToolScreen extends StatefulWidget {
  const AngleToolScreen({super.key, this.initialAngle = 45});

  final double initialAngle;

  @override
  State<AngleToolScreen> createState() => _AngleToolScreenState();
}

class _AngleToolScreenState extends State<AngleToolScreen>
    with SingleTickerProviderStateMixin {
  late double _angle = widget.initialAngle;
  bool _snapped = false;
  late final AnimationController _controller = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 600),
  );

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _updateFromPointer(Offset localPosition, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final delta = localPosition - center;
    // atan2 برای تبدیل لمس به زاویه
    var angle = math.atan2(delta.dy, delta.dx) * 180 / math.pi;
    if (angle < 0) angle += 360;

    final snapped = _nearestStandard(angle);
    final didSnap = (angle - snapped).abs() <= AppConstants.snapThreshold;
    setState(() {
      _angle = didSnap ? snapped : angle;
      _snapped = didSnap;
    });
    if (didSnap) {
      _controller.forward(from: 0);
    }
  }

  double _nearestStandard(double angle) {
    var best = AppConstants.standardAngles.first;
    var bestDelta = (angle - best).abs();
    for (final candidate in AppConstants.standardAngles) {
      final delta = (angle - candidate).abs();
      if (delta < bestDelta) {
        best = candidate;
        bestDelta = delta;
      }
    }
    return best;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('زاویه‌سنج قیچی')),
      body: LayoutBuilder(
        builder: (context, constraints) {
          final size = Size(constraints.maxWidth, constraints.maxHeight);
          return Column(
            children: [
              Expanded(
                child: GestureDetector(
                  onPanStart: (d) => _updateFromPointer(d.localPosition, size),
                  onPanUpdate: (d) => _updateFromPointer(d.localPosition, size),
                  onTapDown: (d) => _updateFromPointer(d.localPosition, size),
                  child: Stack(
                    fit: StackFit.expand,
                    children: [
                      CustomPaint(
                        painter: ScissorsPainter(
                          angle: _angle,
                          snapped: _snapped,
                        ),
                      ),
                      CustomPaint(
                        painter: AngleArcPainter(
                          angle: _angle,
                          snapped: _snapped,
                          pulse: _controller.value,
                        ),
                      ),
                      Positioned(
                        left: 16,
                        top: 16,
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              PersianAngle.of(_angle) + ' درجه',
                              style: Theme.of(context)
                                  .textTheme
                                  .displaySmall
                                  ?.copyWith(fontWeight: FontWeight.w800),
                            ),
                            Text(
                              _snapped ? 'روی زاویهٔ استاندارد قفل شد' : 'بکشید تا زاویه تغییر کند',
                              style: const TextStyle(fontSize: 13),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              Padding(
                padding: const EdgeInsets.all(16),
                child: Wrap(
                  spacing: 8,
                  children: [
                    for (final a in AppConstants.standardAngles)
                      ActionChip(
                        label: Text(PersianAngle.of(a) + ' درجه'),
                        onPressed: () => setState(() {
                          _angle = a;
                          _snapped = true;
                        }),
                      ),
                  ],
                ),
              ),
              const Padding(
                padding: EdgeInsets.fromLTRB(16, 0, 16, 20),
                child: Text(
                  'قیچی را با زاویهٔ انتخابی نسبت به خط افق نگه دارید؛ '
                  'این زاویه را همیشه توصیه می‌کنم.',
                  textAlign: TextAlign.center,
                  style: TextStyle(height: 1.8, fontSize: 14),
                ),
              ),
            ],
          );
        },
      ),
    );
  }
}

abstract final class PersianAngle {
  static String of(double value) {
    final rounded = value.round();
    const map = {
      '0': '۰', '1': '۱', '2': '۲', '3': '۳', '4': '۴',
      '5': '۵', '6': '۶', '7': '۷', '8': '۸', '9': '۹',
    };
    final buffer = StringBuffer();
    for (final ch in rounded.toString().split('')) {
      buffer.write(map[ch] ?? ch);
    }
    return buffer.toString();
  }
}
`,
  },
  {
    path: "lib/presentation/progress/progress_screen.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/theme/app_theme.dart';
import '../../data/local/hive_service.dart';
import '../../data/models/content_models.dart';
import '../../data/repositories/content_repository.dart';
import '../../data/repositories/progress_repository.dart';
import '../settings/settings_screen.dart';

final _allBranchesProvider = FutureProvider<List<Branch>>((ref) {
  return ref.watch(contentRepositoryProvider).loadAll();
});

const _checklistItems = <String, String>{
  'wash': 'شست‌وشوی ملایم مو',
  'protect': 'استفاده از محافظ حرارتی (Heat Protectant)',
  'dry': 'خشک‌کردن کامل ریشه پیش از خواب',
  'comb': 'شانه‌زدن با دندانهٔ پهن',
  'water': 'نوشیدن آب کافی در طول روز',
};

class ProgressScreen extends ConsumerStatefulWidget {
  const ProgressScreen({super.key});

  @override
  ConsumerState<ProgressScreen> createState() => _ProgressScreenState();
}

class _ProgressScreenState extends ConsumerState<ProgressScreen> {
  late Map<String, dynamic> _checklist;

  @override
  void initState() {
    super.initState();
    _checklist = HiveService.checklistSnapshot();
  }

  @override
  Widget build(BuildContext context) {
    final branches = ref.watch(_allBranchesProvider);
    final completed = ref.watch(progressStateProvider).length;

    return Scaffold(
      appBar: AppBar(
        title: const Text('پیشرفت من'),
        actions: [
          IconButton(
            tooltip: 'تنظیمات',
            iconSize: 48,
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute<void>(builder: (_) => const SettingsScreen()),
            ),
            icon: const Icon(Icons.settings_outlined),
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
        children: [
          Card(
            color: AppColors.blueprint,
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
            child: const Padding(
              padding: EdgeInsets.all(20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('نشان‌ها',
                      style: TextStyle(color: Colors.white70, fontSize: 13)),
                  SizedBox(height: 10),
                  Row(
                    children: [
                      Icon(Icons.emoji_events, color: Color(0xFFF0C24B)),
                      SizedBox(width: 10),
                      Expanded(
                        child: Text(
                          'با هر مرحلهٔ تکمیل‌شده یک نشان دریافت می‌شود؛ '
                          'ادامه دهید تا نشان «حرفه‌ای» باز شود.',
                          style: TextStyle(color: Colors.white, height: 1.7),
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 20),
          branches.when(
            loading: () => const Center(child: CircularProgressIndicator()),
            error: (e, _) => Text('خطا: ' + e.toString()),
            data: (list) => Column(
              children: [
                for (final branch in list) _BranchProgressTile(branch: branch),
              ],
            ),
          ),
          const SizedBox(height: 24),
          Text('چک‌لیست روزانهٔ مراقبت',
              style: Theme.of(context)
                  .textTheme
                  .titleLarge
                  ?.copyWith(fontWeight: FontWeight.w800)),
          const SizedBox(height: 12),
          for (final entry in _checklistItems.entries)
            CheckboxListTile(
              value: _checklist[entry.key] as bool? ?? false,
              onChanged: (v) {
                HiveService.checklist.put(entry.key, v ?? false);
                setState(() => _checklist[entry.key] = v ?? false);
              },
              title: Text(entry.value),
              controlAffinity: ListTileControlAffinity.trailing,
              contentPadding: EdgeInsets.zero,
            ),
          const SizedBox(height: 16),
          const Card(
            child: Padding(
              padding: EdgeInsets.all(16),
              child: Text(
                'محتوای این اپ آموزشی است و جایگزین مشاوره پزشک یا متخصص نیست. '
                'در موارد ریزش شدید یا مشکلات پوستی، مراجعه به پزشک توصیه می‌شود.',
                style: TextStyle(height: 1.8, fontSize: 13),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _BranchProgressTile extends ConsumerWidget {
  const _BranchProgressTile({required this.branch});

  final Branch branch;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final allIds = branch.subcategories
        .expand((s) => s.steps)
        .map((s) => s.id)
        .toList(growable: false);
    final repo = ref.watch(progressRepositoryProvider);
    final ratio = repo.branchProgress(allIds);

    return Padding(
      padding: const EdgeInsets.only(bottom: 14),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(branch.title,
                    style: const TextStyle(fontWeight: FontWeight.w700)),
              ),
              Text(
                (ratio * 100).round().toString() + '٪',
                style: const TextStyle(fontWeight: FontWeight.w800),
              ),
            ],
          ),
          const SizedBox(height: 8),
          ClipRRect(
            borderRadius: BorderRadius.circular(8),
            child: LinearProgressIndicator(
              value: ratio,
              minHeight: 10,
              backgroundColor: AppColors.warmNeutral.withOpacity(0.3),
              color: AppColors.guideGreen,
            ),
          ),
        ],
      ),
    );
  }
}

abstract final class AppConstantsMin {
  static const touch = 48.0;
}
`,
  },
  {
    path: "lib/presentation/settings/settings_screen.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app.dart';
import '../../core/constants/app_constants.dart';
import '../about/about_screen.dart';
import '../glossary/glossary_screen.dart';
import '../licenses/licenses_screen.dart';
import '../sources/sources_screen.dart';

class SettingsScreen extends ConsumerWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final themeMode = ref.watch(themeModeProvider);
    final scale = ref.watch(textScaleProvider);

    return Scaffold(
      appBar: AppBar(title: const Text('تنظیمات')),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
        children: [
          SwitchListTile(
            title: const Text('حالت تاریک'),
            subtitle: const Text('تم روشن و تاریک'),
            value: themeMode == ThemeMode.dark,
            onChanged: (v) => ref.read(themeModeProvider.notifier).state =
                v ? ThemeMode.dark : ThemeMode.light,
            contentPadding: EdgeInsets.zero,
          ),
          const SizedBox(height: 8),
          Text('اندازهٔ فونت',
              style: Theme.of(context).textTheme.titleMedium),
          Slider(
            value: scale,
            min: 0.9,
            max: 1.4,
            divisions: 5,
            label: scale.toStringAsFixed(1) + '×',
            onChanged: (v) => ref.read(textScaleProvider.notifier).state = v,
          ),
          const Divider(height: 32),
          _tile(context, Icons.alarm, 'یادآورها',
              'یادآور محلی مراقبت روزانهٔ مو', () {
            _showReminderSheet(context);
          }),
          _tile(context, Icons.menu_book, 'واژه‌نامه',
              'جست‌وجوی فارسی و انگلیسی اصطلاحات', () {
            Navigator.of(context).push(
              MaterialPageRoute<void>(builder: (_) => const GlossaryScreen()),
            );
          }),
          _tile(context, Icons.science, 'منابع علمی',
              'فهرست منابع ارجاع‌شده', () {
            Navigator.of(context).push(
              MaterialPageRoute<void>(builder: (_) => const SourcesScreen()),
            );
          }),
          _tile(context, Icons.gpp_bad, 'سلب مسئولیت آموزشی',
              'متن کامل هشدار آموزشی', () {
            _showDisclaimer(context);
          }),
          _tile(context, Icons.description, 'مجوزها',
              'نمایش خودکار مجوز وابستگی‌ها', () {
            Navigator.of(context).push(
              MaterialPageRoute<void>(
                builder: (_) => const LicensesScreen(),
              ),
            );
          }),
          _tile(context, Icons.info_outline, 'درباره اپ',
              'اعتبارات، نسخه و امضای اثر', () {
            Navigator.of(context).push(
              MaterialPageRoute<void>(builder: (_) => const AboutScreen()),
            );
          }),
        ],
      ),
    );
  }

  Widget _tile(BuildContext context, IconData icon, String title,
          String subtitle, VoidCallback onTap) =>
      ListTile(
        contentPadding: EdgeInsets.zero,
        leading: Icon(icon),
        title: Text(title),
        subtitle: Text(subtitle, style: const TextStyle(fontSize: 12.5)),
        trailing: const Icon(Icons.chevron_left),
        onTap: onTap,
        minTileHeight: AppConstants.minTouchTarget,
      );

  void _showDisclaimer(BuildContext context) {
    showModalBottomSheet<void>(
      context: context,
      builder: (_) => Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('سلب مسئولیت آموزشی',
                style: TextStyle(fontWeight: FontWeight.w800, fontSize: 18)),
            const SizedBox(height: 12),
            const Text(AppConstants.disclaimer, style: TextStyle(height: 1.9)),
            const SizedBox(height: 12),
            const Text(
              'این اپ تجویز دارویی یا درمانی ارائه نمی‌دهد. '
              'در موارد ریزش شدید یا مشکلات پوستی، مراجعه به پزشک توصیه می‌شود.',
              style: TextStyle(height: 1.9, fontSize: 13.5),
            ),
            const SizedBox(height: 16),
            SizedBox(
              width: double.infinity,
              child: FilledButton(
                onPressed: () => Navigator.of(context).pop(),
                child: const Text('بستن'),
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _showReminderSheet(BuildContext context) {
    showModalBottomSheet<void>(
      context: context,
      builder: (_) => Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('یادآور مراقبت از مو',
                style: TextStyle(fontWeight: FontWeight.w800, fontSize: 18)),
            const SizedBox(height: 12),
            const Text(
              'یادآور روزانه برای چک‌لیست مراقبت با flutter_local_notifications '
              'به‌صورت کاملاً محلی ثبت می‌شود و هیچ داده‌ای از دستگاه خارج نمی‌شود.',
              style: TextStyle(height: 1.9),
            ),
            const SizedBox(height: 16),
            SizedBox(
              width: double.infinity,
              child: FilledButton(
                onPressed: () => Navigator.of(context).pop(),
                child: const Text('متوجه شدم'),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
`,
  },
  {
    path: "lib/presentation/about/about_screen.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/material.dart';

import '../../core/constants/app_constants.dart';
import '../../core/theme/app_theme.dart';
import '../glossary/glossary_screen.dart';
import '../licenses/licenses_screen.dart';
import '../sources/sources_screen.dart';

class AboutScreen extends StatelessWidget {
  const AboutScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('درباره اپ')),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(20, 12, 20, 40),
        children: [
          const Text(
            AppConstants.aboutText,
            style: TextStyle(height: 2.1, fontSize: 16),
          ),
          const SizedBox(height: 16),
          // بلوک «مجوز و امضای اثر» — جدا از متن ثابت بالا
          Container(
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: AppColors.blueprint,
              borderRadius: BorderRadius.circular(14),
            ),
            child: const Text(
              AppConstants.signatureBlock,
              style: TextStyle(color: Colors.white, height: 1.8, fontSize: 13.5),
            ),
          ),
          const SizedBox(height: 24),
          _row(context, 'نسخه اپ', AppConstants.version),
          const Divider(height: 28),
          const Text(
            'این اپ برای آموزش مرحله‌به‌مرحلهٔ کوتاهی مو، بهداشت مو، '
            'آرایش و استایلینگ و سلامت مو ساخته شده است؛ '
            'محتوا کاملاً آفلاین است و همهٔ تصاویر و انیمیشن‌ها اورجینال‌اند.',
            style: TextStyle(height: 2),
          ),
          const SizedBox(height: 24),
          FilledButton.tonalIcon(
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute<void>(builder: (_) => const SourcesScreen()),
            ),
            icon: const Icon(Icons.science),
            label: const Text('منابع علمی'),
          ),
          const SizedBox(height: 10),
          FilledButton.tonalIcon(
            onPressed: () => _showDisclaimer(context),
            icon: const Icon(Icons.gpp_bad),
            label: const Text('سلب مسئولیت آموزشی'),
          ),
          const SizedBox(height: 10),
          FilledButton.tonalIcon(
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute<void>(builder: (_) => const LicensesScreen()),
            ),
            icon: const Icon(Icons.description),
            label: const Text('مجوزها'),
          ),
          const SizedBox(height: 10),
          FilledButton.tonalIcon(
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute<void>(builder: (_) => const GlossaryScreen()),
            ),
            icon: const Icon(Icons.menu_book),
            label: const Text('واژه‌نامه'),
          ),
          const SizedBox(height: 28),
          Text(
            'اعتبارات',
            style: Theme.of(context)
                .textTheme
                .titleMedium
                ?.copyWith(fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 8),
          const Text(
            'توسعه‌دهنده: mohamadrezalak\\n'
            'تحت نظارت تیم طراحی و توسعه laxpartem\\n'
            'درخواست‌دهنده: خانم حسن پور\\n'
            '© ۲۰۲۶ mohamadrezalak · laxpartem',
            style: TextStyle(height: 2),
          ),
        ],
      ),
    );
  }

  Widget _row(BuildContext context, String label, String value) => Row(
        children: [
          Text(label, style: const TextStyle(fontWeight: FontWeight.w700)),
          const Spacer(),
          Text(value),
        ],
      );

  void _showDisclaimer(BuildContext context) {
    showDialog<void>(
      context: context,
      builder: (_) => AlertDialog(
        title: const Text('سلب مسئولیت آموزشی'),
        content: const Text(
          AppConstants.disclaimer +
              '\\n\\nاین اپ تجویز دارویی یا درمانی ارائه نمی‌دهد. '
              'در موارد ریزش شدید یا مشکلات پوستی، مراجعه به پزشک توصیه می‌شود.',
          style: TextStyle(height: 1.9),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(),
            child: const Text('بستن'),
          ),
        ],
      ),
    );
  }
}
`,
  },
  {
    path: "lib/presentation/glossary/glossary_screen.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/utils/persian_text_filter.dart';
import '../../data/repositories/content_repository.dart';

class GlossaryScreen extends ConsumerStatefulWidget {
  const GlossaryScreen({super.key});

  @override
  ConsumerState<GlossaryScreen> createState() => _GlossaryScreenState();
}

class _GlossaryScreenState extends ConsumerState<GlossaryScreen> {
  String _query = '';

  @override
  Widget build(BuildContext context) {
    final future = ref.watch(
      FutureProvider<List<Map<String, String>>>((ref) async {
        final glossary = await ref.watch(contentRepositoryProvider).loadGlossary();
        return glossary.entries
            .map((e) => <String, String>{
                  'key': e.key,
                  'fa': e.value['fa'] ?? '',
                  'en': e.value['en'] ?? '',
                  'definition_fa': e.value['definition_fa'] ?? '',
                })
            .toList();
      }),
    );

    return Scaffold(
      appBar: AppBar(title: const Text('واژه‌نامه')),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 8),
            child: TextField(
              decoration: const InputDecoration(
                prefixIcon: Icon(Icons.search),
                hintText: 'جست‌وجوی فارسی یا انگلیسی…',
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.all(Radius.circular(14)),
                ),
              ),
              onChanged: (v) => setState(() => _query = v.trim()),
            ),
          ),
          Expanded(
            child: future.when(
              loading: () => const Center(child: CircularProgressIndicator()),
              error: (e, _) => Center(child: Text('خطا: ' + e.toString())),
              data: (rows) {
                final q = _query.toLowerCase();
                final filtered = rows.where((r) {
                  if (q.isEmpty) return true;
                  return r['fa']!.contains(_query) ||
                      r['en']!.toLowerCase().contains(q) ||
                      r['definition_fa']!.contains(_query);
                }).toList(growable: false);

                if (filtered.isEmpty) {
                  return const Center(
                    child: Text('موردی با این جست‌وجو پیدا نشد.'),
                  );
                }

                return ListView.separated(
                  padding: const EdgeInsets.fromLTRB(16, 0, 16, 24),
                  itemCount: filtered.length,
                  separatorBuilder: (_, __) => const Divider(height: 1),
                  itemBuilder: (context, i) {
                    final row = filtered[i];
                    return ListTile(
                      contentPadding: const EdgeInsets.symmetric(vertical: 8),
                      title: Text(
                        PersianTextFilter.term(row['fa']!, row['en']!),
                        style: const TextStyle(fontWeight: FontWeight.w700),
                      ),
                      subtitle: Text(
                        row['definition_fa']!,
                        style: const TextStyle(height: 1.8),
                      ),
                    );
                  },
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}
`,
  },
  {
    path: "lib/presentation/sources/sources_screen.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/constants/app_constants.dart';
import '../../data/repositories/content_repository.dart';

class SourcesScreen extends ConsumerWidget {
  const SourcesScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final sources = ref.watch(
      FutureProvider<List<dynamic>>((ref) {
        return ref.watch(contentRepositoryProvider).loadSources();
      }),
    );

    return Scaffold(
      appBar: AppBar(title: const Text('منابع علمی')),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
        children: [
          sources.when(
            loading: () => const Padding(
              padding: EdgeInsets.all(24),
              child: Center(child: CircularProgressIndicator()),
            ),
            error: (e, _) => Text('خطا: ' + e.toString()),
            data: (rows) => Column(
              children: [
                for (final row in rows)
                  Card(
                    elevation: 0,
                    margin: const EdgeInsets.only(bottom: 10),
                    child: ListTile(
                      title: Text(
                        (row['name'] ?? '') as String,
                        style: const TextStyle(fontWeight: FontWeight.w700),
                      ),
                      subtitle: Text(
                        (row['title'] ?? '') as String +
                            ((row['year'] ?? '') != ''
                                ? ' — ' + (row['year'] ?? '') as String
                                : ''),
                        style: const TextStyle(height: 1.7),
                      ),
                    ),
                  ),
              ],
            ),
          ),
          const SizedBox(height: 16),
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              border: Border.all(color: Colors.grey.withOpacity(0.4)),
              borderRadius: BorderRadius.circular(14),
            ),
            child: const Text(
              AppConstants.brandNotice,
              style: TextStyle(height: 1.9, fontSize: 13.5),
            ),
          ),
          const SizedBox(height: 16),
          const Text(
            'مطالب این اپ بازنویسی و خلاصه‌شده‌اند؛ کپی مستقیم متن، عکس یا ویدیو '
            'دارای حق نشر استفاده نشده است. در صورت نیاز به جزئیات کامل، '
            'مراجعه به منبع اصلی توصیه می‌شود.',
            style: TextStyle(height: 1.9, fontSize: 13.5),
          ),
        ],
      ),
    );
  }
}
`,
  },
  {
    path: "lib/presentation/licenses/licenses_screen.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/material.dart';

class LicensesScreen extends StatelessWidget {
  const LicensesScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('مجوزها')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const Text(
            'مجوزهای وابستگی‌های Flutter به‌صورت خودکار از داخل خود فریم‌ورک '
            'خوانده و نمایش داده می‌شوند.',
            style: TextStyle(height: 1.9),
          ),
          const SizedBox(height: 16),
          SizedBox(
            height: 48,
            child: FilledButton.icon(
              onPressed: () => showLicensePage(
                context: context,
                applicationName: 'کوتاهی مو بانوان',
                applicationVersion: '۱٫۰٫۰',
                applicationLegalese:
                    '© ۲۰۲۶ mohamadrezalak · laxpartem — همه حقوق محفوظ است.',
              ),
              icon: const Icon(Icons.description),
              label: const Text('نمایش مجوزهای وابستگی‌ها'),
            ),
          ),
          const SizedBox(height: 12),
          const Text(
            'کد منبع: مجوز اختصاصی «همه حقوق محفوظ» (LICENSE).\\n'
            'محتوای اورجینال: CC BY-NC-ND 4.0 (LICENSE-CONTENT.md).\\n'
            'فونت Vazirmatn: SIL Open Font License 1.1 (assets/fonts/OFL.txt).\\n'
            'پکیج‌های Flutter: THIRD_PARTY_LICENSES.md.',
            style: TextStyle(height: 2, fontSize: 13.5),
          ),
        ],
      ),
    );
  }
}
`,
  },
];
