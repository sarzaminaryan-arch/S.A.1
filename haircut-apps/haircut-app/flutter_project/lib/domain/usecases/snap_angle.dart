// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'dart:math' as math;

import '../../core/constants.dart';

/// Converts a touch offset (relative to the pivot, y pointing UP) into an
/// angle in degrees within 0..180 measured counter-clockwise from +x.
double pointToAngle(double dx, double dyUp) {
  if (dyUp < 0) return dx >= 0 ? 0 : 180;
  final double a = math.atan2(dyUp, dx) * 180 / math.pi;
  return a.clamp(0, 180).toDouble();
}

/// Snaps [angle] to 0/45/90/135 when it is within [threshold] degrees.
double snapAngle(
  double angle, {
  double threshold = AppConstants.defaultSnapThreshold,
}) {
  for (final int s in AppConstants.snapAngles) {
    if ((angle - s).abs() <= threshold) return s.toDouble();
  }
  return angle;
}

/// True if [angle] is exactly one of the standard angles.
bool isStandardAngle(double angle) =>
    AppConstants.snapAngles.contains(angle.round()) &&
    (angle - angle.round()).abs() < 0.001;
