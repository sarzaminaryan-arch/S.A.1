// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/constants.dart';
import '../../core/persian_text_filter.dart';
import '../../data/models.dart';
import '../../data/progress_repository.dart';
import '../../l10n/app_strings.dart';
import '../../widgets/key_points_card.dart';
import '../../widgets/lottie_badge.dart';
import '../../widgets/scene_player.dart';
import '../../widgets/static_illustration.dart';
import '../angle_tool/angle_tool_page.dart';
import '../content_gate.dart';
import '../providers.dart';

/// Step detail: animation, guidance text, key points, prev/next/favourite.
class StepDetailPage extends ConsumerStatefulWidget {
  const StepDetailPage({super.key, required this.stepId});

  final String stepId;

  @override
  ConsumerState<StepDetailPage> createState() => _StepDetailPageState();
}

class _StepDetailPageState extends ConsumerState<StepDetailPage> {
  late String _id = widget.stepId;

  @override
  void initState() {
    super.initState();
    Future<void>.microtask(() => ref.read(progressProvider.notifier).setLastStep(_id));
  }

  void _go(String id) {
    setState(() => _id = id);
    ref.read(progressProvider.notifier).setLastStep(id);
  }

  @override
  Widget build(BuildContext context) {
    final ProgressSnapshot progress = ref.watch(progressProvider);
    final ProgressViewModel vm = ref.read(progressProvider.notifier);
    final TextTheme tt = Theme.of(context).textTheme;
    return Scaffold(
      appBar: AppBar(title: const Text('جزئیات مرحله')),
      body: SafeArea(
        child: ContentGate(
          builder: (BuildContext context, ContentBundle content) {
            final HairStep step = content.stepById(_id)!;
            final Branch branch = content.branchOfStep(_id);
            final Subcategory sub = branch.subcategories.firstWhere(
              (Subcategory s) => s.steps.any((HairStep x) => x.id == _id),
            );
            final List<HairStep> list = branch.allSteps;
            final int idx = list.indexWhere((HairStep s) => s.id == _id);
            final HairStep? prev = idx > 0 ? list[idx - 1] : null;
            final HairStep? next = idx < list.length - 1 ? list[idx + 1] : null;
            final bool fav = progress.favorites.contains(_id);
            final bool isHealth = branch.id == 'health';
            final Color accent = Color(branch.accent);
            final List<List<String>> disp = displayGroups(content, <List<String>>[
              <String>[step.textRaw],
              step.keyPoints,
            ]);
            final List<GlossaryTerm> terms = step.terms
                .map((String t) => content.glossaryMap[t])
                .whereType<GlossaryTerm>()
                .toList();
            return ListView(
              key: ValueKey<String>(_id),
              padding: const EdgeInsets.all(16),
              children: <Widget>[
                Text(
                  '${branch.title} › ${sub.title} › مرحله ${PersianTextFilter.plain(idx + 1)} از ${PersianTextFilter.plain(list.length)}',
                  style: tt.bodySmall,
                ),
                const SizedBox(height: 4),
                Row(
                  children: <Widget>[
                    Expanded(
                      child: Text(step.title, style: tt.titleLarge?.copyWith(fontWeight: FontWeight.w700)),
                    ),
                    if (step.media.lottie.isNotEmpty) LottieBadge(asset: step.media.lottie),
                  ],
                ),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 8,
                  runSpacing: 4,
                  children: <Widget>[
                    Chip(label: Text(step.level)),
                    Chip(label: Text('⏱ ${PersianTextFilter.plain((step.durationSec / 60).round())} دقیقه')),
                    if (step.status != StepStatus.ready)
                      Chip(label: Text(statusLabel(step.status))),
                  ],
                ),
                if (step.status != StepStatus.ready) ...<Widget>[
                  const SizedBox(height: 8),
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: const Color(0xFFFFFBEB),
                      borderRadius: BorderRadius.circular(16),
                      border: Border.all(color: const Color(0xFFFDE68A)),
                    ),
                    child: const Text(
                      'این مرحله هنوز در انتظار بازبینی متخصص است و ممکن است تغییر کند.',
                      style: TextStyle(fontSize: 12, height: 1.7, color: Color(0xFF78350F)),
                    ),
                  ),
                ],
                const SizedBox(height: 14),
                ScenePlayer(scene: step.media.scene, angles: step.angles),
                if (step.media.svg.isNotEmpty)
                  ExpansionTile(
                    tilePadding: EdgeInsets.zero,
                    title: const Text('تصویر ایستا (خطی)'),
                    children: <Widget>[StaticIllustration(asset: step.media.svg)],
                  ),
                if (step.angles.isNotEmpty) ...<Widget>[
                  const SizedBox(height: 10),
                  OutlinedButton.icon(
                    onPressed: () => Navigator.of(context).push(
                      MaterialPageRoute<void>(builder: (BuildContext _) => const AngleToolPage()),
                    ),
                    icon: const Icon(Icons.architecture_rounded),
                    label: const Text('تمرین با زاویه‌سنج'),
                  ),
                ],
                const SizedBox(height: 14),
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(18),
                    child: Text(disp[0][0], style: tt.bodyMedium?.copyWith(height: 2)),
                  ),
                ),
                if (isHealth) ...<Widget>[
                  const SizedBox(height: 12),
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: const Color(0xFFE8F5E9),
                      borderRadius: BorderRadius.circular(16),
                    ),
                    child: const Text(
                      '⚕️ ${AppConstants.medicalDisclaimer}',
                      style: TextStyle(fontSize: 12, height: 1.7, color: Color(0xFF1B5E20)),
                    ),
                  ),
                ],
                if (terms.isNotEmpty) ...<Widget>[
                  const SizedBox(height: 12),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: <Widget>[
                          Text('اصطلاحات این مرحله', style: tt.titleSmall?.copyWith(fontWeight: FontWeight.w700)),
                          const SizedBox(height: 8),
                          for (final GlossaryTerm t in terms)
                            Padding(
                              padding: const EdgeInsets.symmetric(vertical: 3),
                              child: Text(
                                '${t.fa} (\u2066${t.en}\u2069) — ${PersianTextFilter.plain(t.definitionFa)}',
                                style: tt.bodySmall?.copyWith(height: 1.8),
                              ),
                            ),
                        ],
                      ),
                    ),
                  ),
                ],
                const SizedBox(height: 14),
                KeyPointsCard(
                  points: disp[1],
                  accent: accent,
                  showMedicalNote: isHealth,
                  footer: isHealth ? null : 'قدم‌به‌قدم پیش بروید؛ مسیر درست است.',
                  reviewed: progress.completed.contains(_id),
                  onReview: () => vm.completeStep(_id),
                ),
                const SizedBox(height: 14),
                Row(
                  children: <Widget>[
                    Expanded(
                      child: OutlinedButton(
                        onPressed: next == null ? null : () => _go(next.id),
                        child: const Text('‹ ${AppStrings.nextStep}'),
                      ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: fav
                          ? FilledButton.icon(
                              onPressed: () => vm.toggleFavorite(_id),
                              icon: const Icon(Icons.favorite_rounded),
                              label: const Text(AppStrings.favorite),
                            )
                          : OutlinedButton.icon(
                              onPressed: () => vm.toggleFavorite(_id),
                              icon: const Icon(Icons.favorite_border_rounded),
                              label: const Text(AppStrings.favorite),
                            ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: OutlinedButton(
                        onPressed: prev == null ? null : () => _go(prev.id),
                        child: const Text('${AppStrings.prevStep} ›'),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 14),
                Container(
                  padding: const EdgeInsets.all(14),
                  decoration: BoxDecoration(
                    color: Theme.of(context).colorScheme.surfaceContainerHighest,
                    borderRadius: BorderRadius.circular(16),
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: <Widget>[
                      Text('منابع این مرحله', style: tt.labelLarge?.copyWith(fontWeight: FontWeight.w700)),
                      const SizedBox(height: 4),
                      for (final SourceRef r in step.sources)
                        Padding(
                          padding: const EdgeInsets.symmetric(vertical: 2),
                          child: Text(
                            '• \u2066${content.sourceById(r.id)?.title ?? r.id}\u2069'
                            '${r.edition != null ? ' — ${r.edition}' : ''}',
                            style: tt.bodySmall,
                          ),
                        ),
                    ],
                  ),
                ),
                const SizedBox(height: 24),
              ],
            );
          },
        ),
      ),
    );
  }
}
