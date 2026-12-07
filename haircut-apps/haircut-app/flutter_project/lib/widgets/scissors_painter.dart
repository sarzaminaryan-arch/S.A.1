// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';

import 'paint_utils.dart';

/// Draws stylised scissors. [rotDeg] is a screen rotation (clockwise, degrees),
/// [open] is the opening angle between the two blades in degrees.
class ScissorsPainter extends CustomPainter {
  const ScissorsPainter({this.rotDeg = 0, this.open = 20, this.scale = 1});

  final double rotDeg;
  final double open;
  final double scale;

  /// Reusable drawing routine used by the scene and angle painters.
  static void draw(Canvas canvas, Offset pos, double rotDeg, double open, double scale) {
    canvas.save();
    canvas.translate(pos.dx, pos.dy);
    canvas.rotate(rad(rotDeg));
    canvas.scale(scale);
    for (final int sign in <int>[-1, 1]) {
      canvas.save();
      canvas.rotate(rad(sign * open / 2));
      final Path blade = Path()
        ..moveTo(0, 0)
        ..lineTo(84, -2.5)
        ..lineTo(84, 0)
        ..close();
      canvas.drawPath(blade, fillP(const Color(0xFFCFD8DC)));
      canvas.drawPath(blade, strokeP(kSteel, 1.5));
      canvas.drawLine(Offset.zero, Offset(-14, sign * 5.0), strokeP(kSteel, 4));
      canvas.drawOval(
        Rect.fromCenter(center: Offset(-24, sign * 9.0), width: 22, height: 16),
        strokeP(kSteel, 3.5),
      );
      canvas.restore();
    }
    canvas.drawCircle(Offset.zero, 3.5, fillP(const Color(0xFF37474F)));
    canvas.restore();
  }

  @override
  void paint(Canvas canvas, Size size) {
    draw(canvas, Offset(size.width * 0.3, size.height / 2), rotDeg, open, scale);
  }

  @override
  bool shouldRepaint(covariant ScissorsPainter oldDelegate) =>
      oldDelegate.rotDeg != rotDeg || oldDelegate.open != open || oldDelegate.scale != scale;
}
