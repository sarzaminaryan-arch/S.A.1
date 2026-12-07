// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../core/constants.dart';
import '../core/persian_text_filter.dart';
import 'paint_utils.dart';
import 'scissors_painter.dart';

/// Interactive protractor painter (virtual canvas 400 x 300).
/// Pivot is at (200, 235). Angle is measured counter-clockwise from +x.
class AngleArcPainter extends CustomPainter {
  const AngleArcPainter({required this.angle, required this.snapped});

  final double angle;
  final bool snapped;

  static const Offset pivot = Offset(200, 235);

  /// Converts a local touch position to virtual canvas coordinates.
  static Offset toVirtual(Offset local, Size size) =>
      Offset(local.dx / size.width * 400, local.dy / size.height * 300);

  @override
  void paint(Canvas canvas, Size size) {
    canvas.save();
    canvas.scale(size.width / 400, size.height / 300);

    // Hair lock.
    canvas.drawRRect(
      RRect.fromRectAndRadius(const Rect.fromLTWH(188, 20, 24, 270), const Radius.circular(12)),
      fillP(alpha(kHair, 0.85)),
    );

    // Baseline + standard-angle ticks.
    drawDashedLine(canvas, const Offset(40, 235), const Offset(360, 235), strokeP(kGuide, 3));
    for (final int s in AppConstants.snapAngles) {
      final double c = math.cos(rad(s.toDouble()));
      final double sn = math.sin(rad(s.toDouble()));
      canvas.drawLine(
        pivot + Offset(150 * c, -150 * sn),
        pivot + Offset(166 * c, -166 * sn),
        strokeP(kGuide, 3),
      );
      drawLabel(
        canvas,
        '${PersianTextFilter.toPersianDigits('$s')}°',
        pivot + Offset(186 * c, -186 * sn),
        size: 12,
        color: const Color(0xFF2E7D32),
        bold: true,
      );
    }

    // Cut line.
    final double dx = math.cos(rad(angle));
    final double dy = -math.sin(rad(angle));
    drawDashedLine(
      canvas,
      pivot - Offset(dx * 150, dy * 150),
      pivot + Offset(dx * 150, dy * 150),
      strokeP(kCut, 4),
      dash: 10,
      gap: 6,
    );

    // Degree arc (counter-clockwise from the baseline).
    drawArcArrow(canvas, pivot, 56, 0, -angle, strokeP(kSteel, 3));

    // Scissors follow the cut line.
    ScissorsPainter.draw(canvas, pivot, -angle, 20, 1.15);

    // Handle.
    final Offset handle = pivot + Offset(dx * 128, dy * 128);
    canvas.drawCircle(handle, 14, fillP(snapped ? kGuide : kMove));
    canvas.drawCircle(handle, 14, strokeP(Colors.white, 3));

    // Value badge.
    final RRect badge = RRect.fromRectAndRadius(
      const Rect.fromLTWH(16, 16, 112, 48),
      const Radius.circular(14),
    );
    canvas.drawRRect(badge, fillP(Colors.white));
    canvas.drawRRect(badge, strokeP(snapped ? kGuide : kCut, 2.5));
    drawLabel(
      canvas,
      '${PersianTextFilter.toPersianDigits('${angle.round()}')}°',
      const Offset(72, 40),
      size: 26,
      color: snapped ? const Color(0xFF2E7D32) : kCut,
      bold: true,
    );
    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant AngleArcPainter oldDelegate) =>
      oldDelegate.angle != angle || oldDelegate.snapped != snapped;
}
