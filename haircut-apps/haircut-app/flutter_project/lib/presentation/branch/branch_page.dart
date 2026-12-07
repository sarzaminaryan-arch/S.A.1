// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/constants.dart';
import '../../core/persian_text_filter.dart';
import '../../data/models.dart';
import '../../data/progress_repository.dart';
import '../../domain/usecases/compute_badges.dart';
import '../../widgets/key_points_card.dart';
import '../../widgets/scene_player.dart';
import '../content_gate.dart';
import '../providers.dart';
import '../step_detail/step_detail_page.dart';

/// Numbered step cards grouped by subcategory, each group ending with a
/// «نکات کلیدی این بخش» card, and the branch summary at the end.
class BranchPage extends ConsumerWidget {
  const BranchPage({super.key, required this.branchId});

  final String branchId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final ProgressSnapshot progress = ref.watch(progressProvider);
    final ProgressViewModel vm = ref.read(progressProvider.notifier);
    final TextTheme tt = Theme.of(context).textTheme;
    return ContentGate(
      builder: (BuildContext context, ContentBundle content) {
        final Branch branch = content.branchById(branchId);
        final Color accent = Color(branch.accent);
        final bool isHealth = branch.id == 'health';
        final List<List<String>> disp = displayGroups(content, <List<String>>[
          for (final Subcategory s in branch.subcategories) s.sectionSummary,
          branch.sectionSummary,
        ]);
        final int pct = branchPercent(branch, progress.completed);
        int counter = 0;
        return ListView(
          padding: const EdgeInsets.all(16),
          children: <Widget>[
            Container(
              padding: const EdgeInsets.all(20),
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(24),
                gradient: LinearGradient(colors: <Color>[accent, accent.withAlpha(190)]),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: <Widget>[
                  Text(branch.title, style: const TextStyle(color: Colors.white, fontSize: 20, fontWeight: FontWeight.w700)),
                  const SizedBox(height: 4),
                  Text(branch.subtitle, style: const TextStyle(color: Color(0xE6FFFFFF), fontSize: 13)),
                  const SizedBox(height: 14),
                  Row(
                    children: <Widget>[
                      Expanded(
                        child: LinearProgressIndicator(
                          value: pct / 100,
                          minHeight: 8,
                          borderRadius: BorderRadius.circular(8),
                          backgroundColor: const Color(0x4DFFFFFF),
                          valueColor: const AlwaysStoppedAnimation<Color>(Colors.white),
                        ),
                      ),
                      const SizedBox(width: 12),
                      Text('${PersianTextFilter.plain(pct)}٪', style: const TextStyle(color: Colors.white, fontWeight: FontWeight.w700)),
                    ],
                  ),
                ],
              ),
            ),
            if (isHealth) ...<Widget>[
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: const Color(0xFFE8F5E9),
                  borderRadius: BorderRadius.circular(16),
                  border: Border.all(color: const Color(0xFFA5D6A7)),
                ),
                child: const Text(
                  '⚕️ ${AppConstants.medicalDisclaimer}',
                  style: TextStyle(color: Color(0xFF1B5E20), height: 1.8, fontSize: 13),
                ),
              ),
            ],
            for (int si = 0; si < branch.subcategories.length; si++) ...<Widget>[
              const SizedBox(height: 22),
              Text(branch.subcategories[si].title, style: tt.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
              Text(branch.subcategories[si].description, style: tt.bodySmall),
              const SizedBox(height: 10),
              for (final HairStep step in branch.subcategories[si].steps)
                Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: _StepTile(
                    step: step,
                    number: ++counter,
                    accent: accent,
                    done: progress.completed.contains(step.id),
                    favorite: progress.favorites.contains(step.id),
                  ),
                ),
              KeyPointsCard(
                points: disp[si],
                accent: accent,
                showMedicalNote: isHealth,
                reviewed: progress.reviewed.contains('sub:${branch.subcategories[si].id}'),
                onReview: () => vm.markReviewed('sub:${branch.subcategories[si].id}'),
              ),
            ],
            const SizedBox(height: 22),
            KeyPointsCard(
              points: disp.last,
              accent: accent,
              showMedicalNote: isHealth,
              reviewed: progress.reviewed.contains('branch:${branch.id}'),
              onReview: () => vm.markReviewed('branch:${branch.id}'),
            ),
            const SizedBox(height: 24),
          ],
        );
      },
    );
  }
}

class _StepTile extends StatelessWidget {
  const _StepTile({
    required this.step,
    required this.number,
    required this.accent,
    required this.done,
    required this.favorite,
  });

  final HairStep step;
  final int number;
  final Color accent;
  final bool done;
  final bool favorite;

  @override
  Widget build(BuildContext context) {
    final TextTheme tt = Theme.of(context).textTheme;
    return Card(
      child: InkWell(
        borderRadius: BorderRadius.circular(20),
        onTap: () => Navigator.of(context).push(
          MaterialPageRoute<void>(builder: (BuildContext _) => StepDetailPage(stepId: step.id)),
        ),
        child: ConstrainedBox(
          constraints: const BoxConstraints(minHeight: 88),
          child: Padding(
            padding: const EdgeInsets.all(8),
            child: Row(
              children: <Widget>[
                SizedBox(
                  width: 96,
                  child: ClipRRect(
                    borderRadius: BorderRadius.circular(12),
                    child: SceneThumb(scene: step.media.scene, angles: step.angles),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: <Widget>[
                      Row(
                        children: <Widget>[
                          CircleAvatar(
                            radius: 12,
                            backgroundColor: accent,
                            child: Text(
                              PersianTextFilter.plain(number),
                              style: const TextStyle(color: Colors.white, fontSize: 11, fontWeight: FontWeight.w700),
                            ),
                          ),
                          const SizedBox(width: 8),
                          Expanded(
                            child: Text(
                              step.title,
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: tt.titleSmall?.copyWith(fontWeight: FontWeight.w700),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 6),
                      Wrap(
                        spacing: 8,
                        children: <Widget>[
                          Text(step.level, style: tt.bodySmall?.copyWith(fontSize: 11)),
                          Text('⏱ ${PersianTextFilter.plain((step.durationSec / 60).round())} دقیقه', style: tt.bodySmall?.copyWith(fontSize: 11)),
                          if (step.status != StepStatus.ready)
                            Text(statusLabel(step.status), style: tt.bodySmall?.copyWith(fontSize: 11, color: const Color(0xFFB45309))),
                          if (favorite) const Text('❤️', style: TextStyle(fontSize: 11)),
                        ],
                      ),
                    ],
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 6),
                  child: Icon(
                    done ? Icons.check_circle_rounded : Icons.radio_button_unchecked,
                    color: done ? const Color(0xFF2E7D32) : Colors.grey,
                    semanticLabel: done ? 'تکمیل‌شده' : 'تکمیل‌نشده',
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
