// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import '../../data/models.dart';
import '../entities/badge_entity.dart';

/// Completion percentage (0..100) of a branch.
int branchPercent(Branch branch, Iterable<String> completed) {
  final List<HairStep> steps = branch.allSteps;
  if (steps.isEmpty) return 0;
  final Set<String> done = completed.toSet();
  final int n = steps.where((HairStep s) => done.contains(s.id)).length;
  return ((n / steps.length) * 100).round();
}

/// Computes the badge list from the completed steps.
List<BadgeEntity> computeBadges(ContentBundle content, Iterable<String> completed) {
  final Set<String> done = completed.toSet();
  final List<BadgeEntity> list = <BadgeEntity>[
    BadgeEntity(
      id: 'first',
      title: 'اولین قدم',
      description: 'تکمیل نخستین مرحله',
      icon: '🌱',
      earned: done.isNotEmpty,
    ),
    BadgeEntity(
      id: 'five',
      title: 'پیگیر',
      description: 'تکمیل ۵ مرحله',
      icon: '✂️',
      earned: done.length >= 5,
    ),
    BadgeEntity(
      id: 'ten',
      title: 'هنرجوی ثابت‌قدم',
      description: 'تکمیل ۱۰ مرحله',
      icon: '🏅',
      earned: done.length >= 10,
    ),
  ];
  for (final Branch b in content.branches) {
    final List<HairStep> steps = b.allSteps;
    list.add(
      BadgeEntity(
        id: 'branch_${b.id}',
        title: 'شاخه ${b.title}',
        description: 'تکمیل همه مراحل این شاخه',
        icon: '⭐',
        earned: steps.isNotEmpty && steps.every((HairStep s) => done.contains(s.id)),
      ),
    );
  }
  return list;
}
