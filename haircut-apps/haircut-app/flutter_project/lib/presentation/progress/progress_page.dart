// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/constants.dart';
import '../../core/persian_text_filter.dart';
import '../../data/models.dart';
import '../../data/progress_repository.dart';
import '../../domain/entities/badge_entity.dart';
import '../../domain/usecases/compute_badges.dart';
import '../content_gate.dart';
import '../providers.dart';
import '../step_detail/step_detail_page.dart';

/// «پیشرفت من»: completion per branch, badges, daily checklist, favourites.
class ProgressPage extends ConsumerWidget {
  const ProgressPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final ProgressSnapshot progress = ref.watch(progressProvider);
    final ProgressViewModel vm = ref.read(progressProvider.notifier);
    final TextTheme tt = Theme.of(context).textTheme;
    return ContentGate(
      builder: (BuildContext context, ContentBundle content) {
        final List<BadgeEntity> badges = computeBadges(content, progress.completed);
        final List<HairStep> favs = content.allSteps
            .where((HairStep s) => progress.favorites.contains(s.id))
            .toList();
        final int dailyPct =
            ((progress.dailyDone.length / kDailyTasks.length) * 100).round();
        return ListView(
          padding: const EdgeInsets.all(16),
          children: <Widget>[
            Card(
              child: Padding(
                padding: const EdgeInsets.all(18),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: <Widget>[
                    Text('درصد تکمیل هر شاخه', style: tt.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
                    const SizedBox(height: 12),
                    for (final Branch b in content.branches) ...<Widget>[
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: <Widget>[
                          Text(b.title),
                          Text(
                            '${PersianTextFilter.plain(branchPercent(b, progress.completed))}٪',
                            style: const TextStyle(fontWeight: FontWeight.w700),
                          ),
                        ],
                      ),
                      const SizedBox(height: 4),
                      LinearProgressIndicator(
                        value: branchPercent(b, progress.completed) / 100,
                        color: Color(b.accent),
                        minHeight: 8,
                        borderRadius: BorderRadius.circular(8),
                      ),
                      const SizedBox(height: 12),
                    ],
                    Text(
                      'هر مرحله پس از فشردن «مرور کردم» در کارت نکات کلیدی تکمیل می‌شود.',
                      style: tt.bodySmall,
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 20),
            Text('نشان‌ها', style: tt.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
            const SizedBox(height: 8),
            GridView(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                crossAxisCount: 3,
                mainAxisSpacing: 10,
                crossAxisSpacing: 10,
                mainAxisExtent: 148 * MediaQuery.textScalerOf(context).scale(1.0).clamp(1.0, 2.2),
              ),
              children: <Widget>[
                for (final BadgeEntity b in badges)
                  Opacity(
                    opacity: b.earned ? 1 : 0.45,
                    child: Container(
                      padding: const EdgeInsets.all(8),
                      decoration: BoxDecoration(
                        color: b.earned ? const Color(0xFFFFFBEB) : Theme.of(context).colorScheme.surfaceContainerHighest,
                        borderRadius: BorderRadius.circular(18),
                      ),
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: <Widget>[
                          Text(b.icon, style: const TextStyle(fontSize: 28)),
                          const SizedBox(height: 4),
                          Text(b.title, maxLines: 2, overflow: TextOverflow.ellipsis, textAlign: TextAlign.center, style: const TextStyle(fontSize: 11, fontWeight: FontWeight.w700)),
                          Text(b.description, maxLines: 3, overflow: TextOverflow.ellipsis, textAlign: TextAlign.center, style: const TextStyle(fontSize: 9.5)),
                        ],
                      ),
                    ),
                  ),
              ],
            ),
            const SizedBox(height: 20),
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: <Widget>[
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: <Widget>[
                        Text('چک‌لیست روزانه مراقبت', style: tt.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
                        Text('${PersianTextFilter.plain(dailyPct)}٪', style: const TextStyle(fontWeight: FontWeight.w700)),
                      ],
                    ),
                    for (final DailyTask t in kDailyTasks)
                      CheckboxListTile(
                        contentPadding: EdgeInsets.zero,
                        controlAffinity: ListTileControlAffinity.leading,
                        value: progress.dailyDone.contains(t.id),
                        onChanged: (bool? _) => vm.toggleDaily(t.id),
                        title: Text(t.label, style: tt.bodyMedium),
                      ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 20),
            Text('علاقه‌مندی‌ها', style: tt.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
            const SizedBox(height: 8),
            if (favs.isEmpty)
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Theme.of(context).colorScheme.surfaceContainerHighest,
                  borderRadius: BorderRadius.circular(16),
                ),
                child: const Text('هنوز مرحله‌ای به علاقه‌مندی‌ها اضافه نشده است.'),
              )
            else
              for (final HairStep s in favs)
                Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: Card(
                    child: ListTile(
                      minVerticalPadding: 12,
                      leading: const Text('❤️'),
                      title: Text(s.title),
                      subtitle: Text(content.branchOfStep(s.id).title),
                      onTap: () => Navigator.of(context).push(
                        MaterialPageRoute<void>(builder: (BuildContext _) => StepDetailPage(stepId: s.id)),
                      ),
                    ),
                  ),
                ),
            const SizedBox(height: 24),
          ],
        );
      },
    );
  }
}
