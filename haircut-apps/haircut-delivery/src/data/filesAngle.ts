import type { FileEntry } from "./types";

export const angleUtils: FileEntry[] = [
  {
    path: "lib/core/utils/angle_utils.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'dart:math' as math;

import '../constants/app_constants.dart';

/// منطق خالص زاویه‌سنج — بدون وابستگی به UI تا قابل تست باشد.
abstract final class AngleUtils {
  /// نزدیک‌ترین زاویهٔ استاندارد به مقدار ورودی
  static double nearestStandard(double angle) {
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

  /// قفل شدن روی زوایای استاندارد با آستانهٔ قابل تنظیم
  static double snap(double angle,
      {double threshold = AppConstants.snapThreshold}) {
    final candidate = nearestStandard(angle);
    return (angle - candidate).abs() <= threshold ? candidate : angle;
  }

  /// آیا مقدار فعلی روی یکی از زوایای استاندارد قفل شده است
  static bool isSnapped(double angle,
      {double threshold = AppConstants.snapThreshold}) {
    return (angle - nearestStandard(angle)).abs() <= threshold;
  }

  /// تبدیل لمس به زاویهٔ درجه‌ای با atan2
  /// صفر درجه = راست و حرکت در جهت عقربه‌های ساعت است
  static double angleFromPointer(OffsetLike center, OffsetLike point) {
    final dx = point.dx - center.dx;
    final dy = point.dy - center.dy;
    var angle = math.atan2(dy, dx) * 180 / math.pi;
    if (angle < 0) angle += 360;
    return angle;
  }
}

/// ساختار حداقلی مختصات برای جداسازی منطق از رندر
class OffsetLike {
  const OffsetLike(this.dx, this.dy);

  final double dx;
  final double dy;
}
` ,
  },
];
