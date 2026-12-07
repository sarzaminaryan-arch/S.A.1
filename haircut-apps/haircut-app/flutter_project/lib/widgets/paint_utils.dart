// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../core/constants.dart';

/// Colour code: red = cutting line, blue = hand movement, green = guides.
const Color kCut = Color(AppConstants.cutLineColor);
const Color kMove = Color(AppConstants.handMoveColor);
const Color kGuide = Color(AppConstants.guideColor);

const Color kHair = Color(0xFF6D4C41);
const Color kHairLight = Color(0xFF8D6E63);
const Color kSkin = Color(0xFFF3D9C8);
const Color kOutline = Color(0xFF5D4037);
const Color kSteel = Color(0xFF546E7A);

double rad(double degrees) => degrees * math.pi / 180;

double clamp01(double v) => v.clamp(0.0, 1.0).toDouble();

double easeInOut(double x) => x * x * (3 - 2 * x);

Paint strokeP(Color color, double width, {StrokeCap cap = StrokeCap.round}) => Paint()
  ..color = color
  ..style = PaintingStyle.stroke
  ..strokeWidth = width
  ..strokeCap = cap;

Paint fillP(Color color) => Paint()
  ..color = color
  ..style = PaintingStyle.fill;

Color alpha(Color c, double opacity) =>
    c.withAlpha((clamp01(opacity) * 255).round());

void drawLabel(
  Canvas canvas,
  String text,
  Offset center, {
  double size = 13,
  Color color = const Color(0xFF455A64),
  bool bold = false,
  TextAlign align = TextAlign.center,
}) {
  final TextPainter tp = TextPainter(
    text: TextSpan(
      text: text,
      style: TextStyle(
        fontFamily: 'Vazirmatn',
        fontSize: size,
        color: color,
        fontWeight: bold ? FontWeight.w700 : FontWeight.w400,
      ),
    ),
    textDirection: TextDirection.rtl,
    textAlign: align,
  )..layout();
  tp.paint(canvas, center - Offset(tp.width / 2, tp.height / 2));
}

void drawDashedLine(
  Canvas canvas,
  Offset a,
  Offset b,
  Paint paint, {
  double dash = 8,
  double gap = 6,
}) {
  final double total = (b - a).distance;
  if (total == 0) return;
  final Offset dir = (b - a) / total;
  double d = 0;
  while (d < total) {
    final double end = math.min(d + dash, total);
    canvas.drawLine(a + dir * d, a + dir * end, paint);
    d += dash + gap;
  }
}

void drawArrowHead(Canvas canvas, Offset tip, double angleRad, Color color, {double size = 10}) {
  final Path p = Path()
    ..moveTo(tip.dx, tip.dy)
    ..lineTo(tip.dx - size * math.cos(angleRad - 0.45), tip.dy - size * math.sin(angleRad - 0.45))
    ..lineTo(tip.dx - size * math.cos(angleRad + 0.45), tip.dy - size * math.sin(angleRad + 0.45))
    ..close();
  canvas.drawPath(p, fillP(color));
}

void drawArrowLine(Canvas canvas, Offset a, Offset b, Paint paint) {
  canvas.drawLine(a, b, paint);
  drawArrowHead(canvas, b, math.atan2(b.dy - a.dy, b.dx - a.dx), paint.color);
}

/// Arc given in screen degrees (clockwise from +x). Positive sweep = clockwise.
void drawArcDeg(Canvas canvas, Offset c, double r, double startDeg, double sweepDeg, Paint paint) {
  canvas.drawArc(Rect.fromCircle(center: c, radius: r), rad(startDeg), rad(sweepDeg), false, paint);
}

void drawArcArrow(Canvas canvas, Offset c, double r, double startDeg, double sweepDeg, Paint paint) {
  drawArcDeg(canvas, c, r, startDeg, sweepDeg, paint);
  final double endDeg = startDeg + sweepDeg;
  final Offset tip = c + Offset(r * math.cos(rad(endDeg)), r * math.sin(rad(endDeg)));
  final double tangent = rad(endDeg + (sweepDeg >= 0 ? 90 : -90));
  drawArrowHead(canvas, tip, tangent, paint.color);
}
