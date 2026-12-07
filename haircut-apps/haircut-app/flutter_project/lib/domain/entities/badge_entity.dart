// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

/// A learner achievement badge.
class BadgeEntity {
  const BadgeEntity({
    required this.id,
    required this.title,
    required this.description,
    required this.icon,
    required this.earned,
  });

  final String id;
  final String title;
  final String description;
  final String icon;
  final bool earned;
}
