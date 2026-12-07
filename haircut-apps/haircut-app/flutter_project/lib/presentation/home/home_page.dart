// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/constants.dart';
import '../../core/persian_text_filter.dart';
import '../../core/rtl_utils.dart';
import '../../data/models.dart';
import '../../data/progress_repository.dart';
import '../../domain/usecases/compute_badges.dart';
import '../../l10n/app_strings.dart';
import '../../widgets/scene_player.dart';
import '../angle_tool/angle_tool_page.dart';
import '../content_gate.dart';
import '../glossary/glossary_page.dart';
import '../providers.dart';
import '../step_detail/step_detail_page.dart';

typedef OpenTab = void Function(int index, {String? acSub});

const Map<String, String> _icons = <String, String>{
  'cutting': '✂️',
  'hygiene': '🧼',
  'styling': '💇‍♀️',
  'health': '🌿',
};

class HomePage extends ConsumerWidget {
  const HomePage({super.key, required this.onOpenTab});

  final OpenTab onOpenTab;

  void _openBranch(String id) {
    switch (id) {
      case 'cutting':
        onOpenTab(1);
      case 'hygiene':
        onOpenTab(2);
      default:
        onOpenTab(3, acSub: id);
    }
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final ProgressSnapshot progress = ref.watch(progressProvider);
    final TextTheme tt = Theme.of(context).textTheme;
    return ContentGate(
      builder: (BuildContext context, ContentBundle content) {
        final List<HairStep> all = content.allSteps;
        final HairStep last = content.stepById(progress.lastStep ?? '') ??
            all.firstWhere(
              (HairStep s) => !progress.completed.contains(s.id),
              orElse: () => all.first,
            );
        final Branch lastBranch = content.branchOfStep(last.id);
        return ListView(
          padding: const EdgeInsets.all(16),
          children: <Widget>[
            Container(
              padding: const EdgeInsets.all(22),
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(28),
                gradient: const LinearGradient(
                  colors: <Color>[Color(0xFFE11D48), Color(0xFFDB2777), Color(0xFFA21CAF)],
                ),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: <Widget>[
                  const Text(
                    'سلام هنرجوی عزیز 👋',
                    style: TextStyle(color: Colors.white, fontSize: 22, fontWeight: FontWeight.w700),
                  ),
                  const SizedBox(height: 8),
                  const Text(
                    'بیایید قدم‌به‌قدم کوتاهی، بهداشت و آرایش مو را با تصویر و انیمیشن مرور کنیم.',
                    style: TextStyle(color: Color(0xF2FFFFFF), height: 1.8, fontSize: 13),
                  ),
                  const SizedBox(height: 14),
                  Row(
                    children: <Widget>[
                      Expanded(
                        child: ClipRRect(
                          borderRadius: BorderRadius.circular(8),
                          child: LinearProgressIndicator(
                            minHeight: 8,
                            value: all.isEmpty ? 0 : progress.completed.length / all.length,
                            backgroundColor: const Color(0x4DFFFFFF),
                            valueColor: const AlwaysStoppedAnimation<Color>(Colors.white),
                          ),
                        ),
                      ),
                      const SizedBox(width: 12),
                      Text(
                        '${PersianTextFilter.plain(progress.completed.length)} از ${PersianTextFilter.plain(all.length)} مرحله',
                        style: const TextStyle(color: Colors.white, fontSize: 12, fontWeight: FontWeight.w700),
                      ),
                    ],
                  ),
                ],
              ),
            ),
            const SizedBox(height: 20),
            Text(AppStrings.continueLearning, style: tt.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
            const SizedBox(height: 8),
            Card(
              child: InkWell(
                borderRadius: BorderRadius.circular(24),
                onTap: () => Navigator.of(context).push(
                  MaterialPageRoute<void>(
                    builder: (BuildContext _) => StepDetailPage(stepId: last.id),
                  ),
                ),
                child: Padding(
                  padding: const EdgeInsets.all(12),
                  child: Row(
                    children: <Widget>[
                      SizedBox(
                        width: 112,
                        child: ClipRRect(
                          borderRadius: BorderRadius.circular(16),
                          child: SceneThumb(scene: last.media.scene, angles: last.angles),
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: <Widget>[
                            Text(lastBranch.title, style: tt.bodySmall),
                            Text(last.title, style: tt.titleSmall?.copyWith(fontWeight: FontWeight.w700)),
                            const SizedBox(height: 4),
                            Text('ادامه ‹', style: tt.bodySmall?.copyWith(color: Theme.of(context).colorScheme.primary)),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
            const SizedBox(height: 20),
            Text('دسترسی سریع به شاخه‌ها', style: tt.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
            const SizedBox(height: 8),
            GridView(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                crossAxisCount: 2,
                mainAxisSpacing: 12,
                crossAxisSpacing: 12,
                // Height follows the text scale so labels never overflow.
                mainAxisExtent: 176 * MediaQuery.textScalerOf(context).scale(1.0).clamp(1.0, 2.2),
              ),
              children: <Widget>[
                for (final Branch b in content.branches)
                  Card(
                    child: InkWell(
                      borderRadius: BorderRadius.circular(24),
                      onTap: () => _openBranch(b.id),
                      child: Padding(
                        padding: const EdgeInsets.all(14),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: <Widget>[
                            Container(
                              width: 44,
                              height: 44,
                              alignment: Alignment.center,
                              decoration: BoxDecoration(
                                color: withAlphaFraction(Color(b.accent), 0.14),
                                borderRadius: BorderRadius.circular(14),
                              ),
                              child: Text(_icons[b.id] ?? '✂️', style: const TextStyle(fontSize: 24)),
                            ),
                            Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: <Widget>[
                                Text(b.title, maxLines: 2, overflow: TextOverflow.ellipsis, style: tt.titleSmall?.copyWith(fontWeight: FontWeight.w700)),
                                Text(b.subtitle, style: tt.bodySmall?.copyWith(fontSize: 11), maxLines: 2, overflow: TextOverflow.ellipsis),
                                const SizedBox(height: 6),
                                LinearProgressIndicator(
                                  value: branchPercent(b, progress.completed) / 100,
                                  color: Color(b.accent),
                                  minHeight: 6,
                                  borderRadius: BorderRadius.circular(6),
                                ),
                              ],
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
              ],
            ),
            const SizedBox(height: 16),
            Row(
              children: <Widget>[
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: () => Navigator.of(context).push(
                      MaterialPageRoute<void>(builder: (BuildContext _) => const AngleToolPage()),
                    ),
                    icon: const Icon(Icons.architecture_rounded),
                    label: const Text(AppStrings.angleTool),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: () => Navigator.of(context).push(
                      MaterialPageRoute<void>(builder: (BuildContext _) => const GlossaryPage()),
                    ),
                    icon: const Icon(Icons.menu_book_rounded),
                    label: const Text(AppStrings.glossary),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            Text(
              AppConstants.medicalDisclaimer,
              textAlign: TextAlign.center,
              style: tt.bodySmall?.copyWith(fontSize: 11),
            ),
          ],
        );
      },
    );
  }
}
