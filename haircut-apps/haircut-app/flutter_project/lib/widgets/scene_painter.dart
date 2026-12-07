// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../core/persian_text_filter.dart';
import 'paint_utils.dart';
import 'scissors_painter.dart';

/// Interpolates between the standard angles of a step as [t] goes 0 -> 1.
double angleAtProgress(double t, List<int> angles) {
  List<double> arr = angles.isEmpty ? <double>[0, 45] : angles.map((int a) => a.toDouble()).toList();
  if (arr.first != 0) arr = <double>[0, ...arr];
  if (arr.length == 1) arr = <double>[0, 45];
  final double pos = clamp01(t) * (arr.length - 1);
  final int i = math.min(arr.length - 2, pos.floor());
  final double f = easeInOut(pos - i);
  return arr[i] + (arr[i + 1] - arr[i]) * f;
}

class _Profile {
  const _Profile(this.points, this.label);
  final List<Offset> points;
  final String label;
}

const Map<String, _Profile> _profiles = <String, _Profile>{
  'profile_onelength': _Profile(<Offset>[Offset(196, 220), Offset(150, 220), Offset(112, 220)], 'یک‌طول'),
  'profile_layered': _Profile(
    <Offset>[Offset(196, 228), Offset(172, 196), Offset(150, 214), Offset(128, 186), Offset(108, 200)],
    'لایه‌بندی',
  ),
  'profile_graduated': _Profile(<Offset>[Offset(196, 214), Offset(160, 198), Offset(124, 172)], 'پلکانی'),
  'profile_bob': _Profile(<Offset>[Offset(196, 168), Offset(150, 182), Offset(104, 196)], 'باب'),
};

/// Original vector scenes (virtual canvas 400 x 300), animated by [t] in 0..1.
class ScenePainter extends CustomPainter {
  const ScenePainter({required this.scene, required this.angles, required this.t});

  final String scene;
  final List<int> angles;
  final double t;

  @override
  void paint(Canvas canvas, Size size) {
    canvas.save();
    canvas.scale(size.width / 400, size.height / 300);
    if (scene == 'sectioning') {
      _sectioning(canvas);
    } else if (scene == 'angle') {
      _angle(canvas);
    } else if (scene == 'elevation') {
      _elevation(canvas);
    } else if (scene == 'overdirection') {
      _overDirection(canvas);
    } else if (scene.startsWith('profile_')) {
      _profile(canvas);
    } else if (scene == 'growth') {
      _growth(canvas);
    } else if (scene == 'structure') {
      _structure(canvas);
    } else if (scene == 'wash') {
      _wash(canvas);
    } else if (scene == 'dryer') {
      _dryer(canvas);
    } else if (scene == 'heat') {
      _heat(canvas);
    } else if (scene == 'plate') {
      _plate(canvas);
    } else {
      _tools(canvas);
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant ScenePainter oldDelegate) =>
      oldDelegate.t != t || oldDelegate.scene != scene || oldDelegate.angles != angles;

  // ------------------------------------------------------------ helpers

  void _head(Canvas canvas, Offset c, {double hairR = 68}) {
    canvas.drawCircle(c, hairR, fillP(kHair));
    canvas.drawCircle(c, hairR, strokeP(kOutline, 2));
  }

  void _face(Canvas canvas, Offset c, double rx, double ry) {
    final Rect r = Rect.fromCenter(center: c, width: rx * 2, height: ry * 2);
    canvas.drawOval(r, fillP(kSkin));
    canvas.drawOval(r, strokeP(kOutline, 2));
  }

  // ------------------------------------------------------------ scenes

  void _tools(Canvas canvas) {
    final double open = 10 + 24 * math.sin(t * math.pi * 4).abs();
    ScissorsPainter.draw(canvas, const Offset(150, 120), -8, open, 1.15);
    drawDashedLine(canvas, const Offset(245, 112), const Offset(285, 108), strokeP(kCut, 3));
    final Path arc = Path()
      ..moveTo(118, 80)
      ..quadraticBezierTo(92, 88, 114, 114);
    canvas.drawPath(arc, strokeP(kMove, 3)..strokeCap = StrokeCap.round);
    drawArrowHead(canvas, const Offset(114, 114), math.pi / 2, kMove);
    drawLabel(canvas, 'قیچی کوتاهی', const Offset(150, 176), color: kCut, bold: true);

    // Comb.
    final RRect body = RRect.fromRectAndRadius(
      const Rect.fromLTWH(240, 190, 120, 22),
      const Radius.circular(6),
    );
    canvas.drawRRect(body, fillP(const Color(0xFFFFCC80)));
    canvas.drawRRect(body, strokeP(kHairLight, 2));
    for (int i = 0; i < 16; i++) {
      final double x = 246 + i * 7.2;
      canvas.drawLine(Offset(x, 212), Offset(x, i > 7 ? 231 : 236), strokeP(kHairLight, 2.5));
    }
    drawLabel(canvas, 'شانه', const Offset(300, 250), bold: true);

    // Clip.
    final double dy = math.sin(t * 6.28) * 3;
    final RRect clip = RRect.fromRectAndRadius(
      Rect.fromLTWH(70, 196 + dy, 86, 16),
      const Radius.circular(8),
    );
    canvas.drawRRect(clip, fillP(const Color(0xFFB39DDB)));
    canvas.drawRRect(clip, strokeP(const Color(0xFF5E35B1), 2));
    drawLabel(canvas, 'گیره', const Offset(113, 250), bold: true);
    drawLabel(canvas, 'ابزار را با نوک رو به پایین جابه‌جا کنید', const Offset(200, 30), size: 12);
  }

  void _sectioning(Canvas canvas) {
    final double p1 = clamp01(t * 3);
    final double p2 = clamp01(t * 3 - 1);
    final double show = clamp01((t - 0.62) * 4);
    canvas.drawOval(Rect.fromCenter(center: const Offset(102, 150), width: 22, height: 40), fillP(kSkin));
    canvas.drawOval(Rect.fromCenter(center: const Offset(298, 150), width: 22, height: 40), fillP(kSkin));
    canvas.drawCircle(const Offset(200, 150), 96, fillP(kHairLight));
    canvas.drawCircle(const Offset(200, 150), 96, strokeP(kOutline, 2.5));
    final Path nose = Path()
      ..moveTo(188, 56)
      ..lineTo(200, 36)
      ..lineTo(212, 56)
      ..close();
    canvas.drawPath(nose, fillP(kSkin));
    final Paint g = strokeP(kGuide, 4);
    drawDashedLine(canvas, const Offset(200, 54), Offset(200, 54 + 192 * p1), g, dash: 10, gap: 6);
    drawDashedLine(canvas, const Offset(104, 150), Offset(104 + 192 * p2, 150), g, dash: 10, gap: 6);
    const List<List<Object>> labels = <List<Object>>[
      <Object>[158.0, 108.0, '۱'],
      <Object>[242.0, 108.0, '۲'],
      <Object>[158.0, 200.0, '۳'],
      <Object>[242.0, 200.0, '۴'],
    ];
    for (final List<Object> l in labels) {
      final Offset c = Offset(l[0] as double, (l[1] as double) - 5);
      canvas.drawCircle(c, 15, fillP(alpha(Colors.white, show)));
      canvas.drawCircle(c, 15, strokeP(alpha(kGuide, show), 2.5));
      drawLabel(canvas, l[2] as String, c, size: 16, color: alpha(const Color(0xFF2E7D32), show), bold: true);
    }
    final double sweep = 90 * clamp01((t - 0.7) / 0.3);
    if (sweep > 1) {
      drawArcArrow(canvas, const Offset(200, 150), 62, -90, sweep, strokeP(kMove, 4));
    }
    drawLabel(canvas, 'جلو', const Offset(200, 22), size: 12);
    drawLabel(canvas, 'پشت سر', const Offset(200, 280), size: 12);
  }

  void _angle(Canvas canvas) {
    final double th = angleAtProgress(t, angles);
    const Offset p = Offset(200, 165);
    final double dx = math.cos(rad(th));
    final double dy = -math.sin(rad(th));
    final double open = 8 + 14 * math.sin(t * 40).abs();
    canvas.drawRRect(
      RRect.fromRectAndRadius(const Rect.fromLTWH(186, 40, 28, 230), const Radius.circular(14)),
      fillP(alpha(kHair, 0.85)),
    );
    drawDashedLine(canvas, const Offset(40, 165), const Offset(360, 165), strokeP(kGuide, 3));
    drawLabel(canvas, 'خط افق', const Offset(320, 185), size: 12, color: const Color(0xFF2E7D32));
    drawDashedLine(canvas, p - Offset(dx * 130, dy * 130), p + Offset(dx * 130, dy * 130), strokeP(kCut, 3.5), dash: 9, gap: 6);
    drawArcDeg(canvas, p, 52, 0, -th, strokeP(kSteel, 2.5));
    drawArcDeg(canvas, p, 78, -th - 6, -34, strokeP(kMove, 3.5));
    ScissorsPainter.draw(canvas, p, -th, open, 0.95);
    final RRect box = RRect.fromRectAndRadius(const Rect.fromLTWH(236, 46, 108, 42), const Radius.circular(12));
    canvas.drawRRect(box, fillP(Colors.white));
    canvas.drawRRect(box, strokeP(kCut, 2));
    drawLabel(canvas, '${PersianTextFilter.toPersianDigits('${th.round()}')}°', const Offset(290, 67), size: 24, color: kCut, bold: true);
  }

  void _elevation(Canvas canvas) {
    final double e = angleAtProgress(t, angles.isEmpty ? <int>[0, 90] : angles);
    const Offset root = Offset(188, 120);
    const double len = 120;
    final double dirx = math.sin(rad(e));
    final double diry = math.cos(rad(e));
    final Offset end = root + Offset(len * dirx, len * diry);
    _head(canvas, const Offset(120, 125));
    _face(canvas, const Offset(108, 135), 50, 56);
    canvas.drawRRect(
      RRect.fromRectAndRadius(const Rect.fromLTWH(132, 185, 30, 60), const Radius.circular(10)),
      fillP(kSkin),
    );
    drawDashedLine(canvas, root, root + const Offset(0, len), strokeP(kGuide, 2.5), dash: 6, gap: 5);
    canvas.drawLine(root, end, strokeP(kHair, 9));
    drawArcDeg(canvas, root, 62, 90 - e, e, strokeP(kMove, 3.5));
    final Offset finger = root + Offset(len * 0.55 * dirx, len * 0.55 * diry);
    canvas.drawCircle(finger, 11, fillP(const Color(0xFFFFCCBC)));
    canvas.drawCircle(finger, 11, strokeP(const Color(0xFFD84315), 2));
    final Offset perp = Offset(-diry, dirx) * 26;
    drawDashedLine(canvas, end - perp, end + perp, strokeP(kCut, 3.5), dash: 7, gap: 5);
    final RRect box = RRect.fromRectAndRadius(const Rect.fromLTWH(262, 40, 108, 42), const Radius.circular(12));
    canvas.drawRRect(box, fillP(Colors.white));
    canvas.drawRRect(box, strokeP(kMove, 2));
    drawLabel(canvas, '${PersianTextFilter.toPersianDigits('${e.round()}')}°', const Offset(316, 61), size: 24, color: kMove, bold: true);
    drawLabel(canvas, 'بالابردن مو', const Offset(316, 98), size: 12);
  }

  void _overDirection(Canvas canvas) {
    final double k = easeInOut(clamp01(t * 1.4));
    _head(canvas, const Offset(110, 130));
    _face(canvas, const Offset(98, 140), 48, 54);
    const List<double> roots = <double>[80, 105, 130, 155, 180];
    for (int i = 0; i < roots.length; i++) {
      final Offset a = Offset(178, roots[i]);
      final Offset target = Offset(310, 140.0 + (i - 2) * 6);
      canvas.drawLine(a, a + (target - a) * k, strokeP(kHair, 7));
    }
    drawDashedLine(canvas, const Offset(312, 95), const Offset(312, 190), strokeP(kCut, 3.5), dash: 7, gap: 5);
    drawArrowLine(canvas, const Offset(200, 215), const Offset(300, 215), strokeP(kMove, 4));
    drawLabel(canvas, 'جهت کشش مو', const Offset(250, 240), size: 12, color: kMove);
    drawLabel(canvas, 'خط برش', const Offset(312, 82), size: 12, color: kCut);
  }

  ({Offset pos, double ang}) _pointOn(List<Offset> pts, double u) {
    final List<double> segs = <double>[
      for (int i = 1; i < pts.length; i++) (pts[i] - pts[i - 1]).distance,
    ];
    final double total = segs.fold(0.0, (double a, double b) => a + b);
    double d = clamp01(u) * total;
    for (int i = 0; i < segs.length; i++) {
      if (d <= segs[i] || i == segs.length - 1) {
        final double f = segs[i] == 0 ? 0 : clamp01(d / segs[i]);
        final Offset p = pts[i] + (pts[i + 1] - pts[i]) * f;
        final Offset diff = pts[i + 1] - pts[i];
        return (pos: p, ang: math.atan2(diff.dy, diff.dx) * 180 / math.pi);
      }
      d -= segs[i];
    }
    return (pos: pts.first, ang: 180);
  }

  void _profile(Canvas canvas) {
    final _Profile def = _profiles[scene] ?? _profiles['profile_onelength']!;
    final List<Offset> pts = def.points;
    final double u = easeInOut(t);
    final ({Offset pos, double ang}) cur = _pointOn(pts, u);

    final Path hair = Path()
      ..moveTo(66, 120)
      ..cubicTo(66, 40, 186, 38, 198, 118);
    for (final Offset p in pts) {
      hair.lineTo(p.dx, p.dy);
    }
    hair
      ..lineTo(98, pts.last.dy - 10)
      ..close();
    canvas.drawPath(hair, fillP(kHair));
    canvas.drawPath(hair, strokeP(kOutline, 2));
    _face(canvas, const Offset(116, 130), 50, 58);
    canvas.drawRRect(
      RRect.fromRectAndRadius(const Rect.fromLTWH(128, 182, 30, 40), const Radius.circular(10)),
      fillP(kSkin),
    );

    final Path cut = Path()..moveTo(pts.first.dx, pts.first.dy);
    for (final Offset p in pts.skip(1)) {
      cut.lineTo(p.dx, p.dy);
    }
    canvas.drawPath(cut, strokeP(alpha(kCut, 0.45), 3.5));

    final Path done = Path()..moveTo(pts.first.dx, pts.first.dy);
    for (int i = 1; i < pts.length; i++) {
      final double reach = i / (pts.length - 1);
      if (reach <= u + 0.0001) {
        done.lineTo(pts[i].dx, pts[i].dy);
      }
    }
    canvas.drawPath(done, strokeP(kCut, 3.5));
    canvas.drawCircle(cur.pos, 4, fillP(kCut));
    ScissorsPainter.draw(canvas, cur.pos, cur.ang + 180, 10 + 18 * math.sin(t * 50).abs(), 0.6);

    drawArrowLine(canvas, const Offset(232, 100), const Offset(232, 160), strokeP(kMove, 3.5));
    drawDashedLine(canvas, const Offset(214, 70), Offset(214, pts.first.dy), strokeP(kGuide, 2), dash: 5, gap: 5);
    drawLabel(canvas, def.label, const Offset(300, 56), size: 15, bold: true);
  }

  void _growth(Canvas canvas) {
    const Offset c = Offset(200, 150);
    const double r = 84;
    final List<List<Object>> segs = <List<Object>>[
      <Object>[-90.0, 162.0, const Color(0xFF43A047), 'رشد', 'Anagen'],
      <Object>[162.0, 198.0, const Color(0xFFFB8C00), 'گذار', 'Catagen'],
      <Object>[198.0, 270.0, const Color(0xFF90A4AE), 'استراحت', 'Telogen'],
    ];
    final double cur = -90 + 360 * t;
    List<Object> active = segs.last;
    for (final List<Object> s in segs) {
      if (cur >= (s[0] as double) && cur < (s[1] as double)) active = s;
    }
    for (final List<Object> s in segs) {
      final bool on = identical(s, active);
      final Paint p = Paint()
        ..color = alpha(s[2] as Color, on ? 1 : 0.55)
        ..style = PaintingStyle.stroke
        ..strokeWidth = on ? 30 : 22;
      drawArcDeg(canvas, c, r, (s[0] as double) + 1, (s[1] as double) - (s[0] as double) - 2, p);
    }
    final Offset m = c + Offset(r * math.cos(rad(cur)), r * math.sin(rad(cur)));
    canvas.drawCircle(m, 9, fillP(Colors.white));
    canvas.drawCircle(m, 9, strokeP(kMove, 3.5));
    drawLabel(canvas, active[3] as String, const Offset(200, 146), size: 20, color: const Color(0xFF37474F), bold: true);
    drawLabel(canvas, '$kLri${active[4]}$kPdi', const Offset(200, 172), size: 13);
    drawLabel(canvas, 'نمای ساده‌شده؛ زمان‌ها در افراد متفاوت است', const Offset(200, 284), size: 11);
  }

  void _structure(Canvas canvas) {
    final int layer = (clamp01(t) * 2.999).floor();
    const Offset c = Offset(140, 150);
    Paint ring(int i) => strokeP(layer == i ? kMove : kOutline, layer == i ? 6 : 2);
    canvas.drawCircle(c, 88, fillP(const Color(0xFFA1887F)));
    canvas.drawCircle(c, 88, ring(0));
    canvas.drawCircle(c, 66, fillP(const Color(0xFFC8A58F)));
    canvas.drawCircle(c, 66, ring(1));
    canvas.drawCircle(c, 24, fillP(const Color(0xFFEFD9C8)));
    canvas.drawCircle(c, 24, ring(2));
    const List<List<String>> labels = <List<String>>[
      <String>['کوتیکول مو', 'Cuticle'],
      <String>['قشر مو', 'Cortex'],
      <String>['مغز مو', 'Medulla'],
    ];
    for (int i = 0; i < labels.length; i++) {
      final double y = 80.0 + i * 70;
      final double a = i == layer ? 1 : 0.55;
      canvas.drawLine(Offset(236, y), c + Offset(70.0 - i * 28, -20.0 + i * 20), strokeP(alpha(kGuide, a), 2));
      drawLabel(canvas, labels[i][0], Offset(300, y), size: 14, color: alpha(const Color(0xFF37474F), a), bold: true);
      drawLabel(canvas, '$kLri${labels[i][1]}$kPdi', Offset(300, y + 20), size: 11, color: alpha(const Color(0xFF455A64), a));
    }
    drawLabel(canvas, 'برش عرضی ساده‌شده ساقه مو', const Offset(140, 272), size: 12);
  }

  void _wash(Canvas canvas) {
    final Path scalp = Path()
      ..moveTo(90, 190)
      ..arcToPoint(const Offset(310, 190), radius: const Radius.circular(110))
      ..close();
    canvas.drawPath(scalp, fillP(kSkin));
    canvas.drawPath(scalp, strokeP(kOutline, 2.5));
    for (int i = 0; i < 15; i++) {
      final double a = 180 + i * 180 / 14;
      final Offset s = Offset(200 + 110 * math.cos(rad(a)), 190 + 110 * math.sin(rad(a)));
      canvas.drawLine(s, s + Offset((s.dx - 200) * 0.18, 70), strokeP(kHair, 4));
    }
    for (int i = 0; i < 12; i++) {
      final double p = (t * 3 + i / 12) % 1;
      final double x = 90.0 + ((i * 53) % 220);
      final double y = 20 + p * 210;
      final Path drop = Path()
        ..moveTo(x, y)
        ..quadraticBezierTo(x - 5, y + 8, x, y + 12)
        ..quadraticBezierTo(x + 5, y + 8, x, y);
      canvas.drawPath(drop, fillP(alpha(kMove, 1 - p * 0.5)));
    }
    final Offset f = Offset(200 + 14 * math.cos(t * math.pi * 8), 96 + 10 * math.sin(t * math.pi * 8));
    canvas.drawCircle(f, 10, fillP(const Color(0xFFFFCCBC)));
    canvas.drawCircle(f, 10, strokeP(const Color(0xFFD84315), 2));
    drawLabel(canvas, 'ماساژ با نوک انگشت و آب ولرم', const Offset(200, 276), size: 12);
  }

  void _dryer(Canvas canvas) {
    final double a = 18 * (1 - easeInOut(clamp01(t * 1.2)));
    final double by = 70 + 150 * easeInOut(t);
    canvas.save();
    canvas.translate(34, 110);
    canvas.rotate(rad(8));
    final RRect body = RRect.fromRectAndRadius(const Rect.fromLTWH(0, 0, 70, 42), const Radius.circular(14));
    canvas.drawRRect(body, fillP(const Color(0xFFF48FB1)));
    canvas.drawRRect(body, strokeP(const Color(0xFFAD1457), 2));
    final RRect noz = RRect.fromRectAndRadius(const Rect.fromLTWH(70, 10, 34, 22), const Radius.circular(4));
    canvas.drawRRect(noz, fillP(const Color(0xFFCE93D8)));
    canvas.drawRRect(noz, strokeP(const Color(0xFF6A1B9A), 2));
    canvas.restore();
    for (int i = 0; i < 3; i++) {
      drawDashedLine(
        canvas,
        Offset(150 + (t * 24) % 24, 128.0 + i * 14),
        Offset(262, 118.0 + i * 22),
        strokeP(kMove, 3.5),
        dash: 14,
        gap: 10,
      );
      drawArrowHead(canvas, Offset(262, 118.0 + i * 22), math.atan2(-10 + i * 8, 112), kMove);
    }
    final Path lock = Path()
      ..moveTo(300, 40)
      ..cubicTo(300 + a, 110, 300 - a, 180, 300, 260);
    canvas.drawPath(lock, strokeP(kHair, 14));
    final Offset brush = Offset(300, by);
    canvas.drawCircle(brush, 17, fillP(const Color(0xFFFFE0B2)));
    canvas.drawCircle(brush, 17, strokeP(kHairLight, 2.5));
    for (int i = 0; i < 10; i++) {
      canvas.drawLine(brush, brush + Offset(17 * math.cos(rad(i * 36.0)), 17 * math.sin(rad(i * 36.0))), strokeP(kHairLight, 1.5));
    }
    drawArrowLine(canvas, const Offset(338, 70), const Offset(338, 240), strokeP(kMove, 3.5));
    drawLabel(canvas, 'جهت هوا: از ریشه به سمت انتها', const Offset(200, 282), size: 12);
  }

  void _heat(Canvas canvas) {
    final double pulse = 1 + 0.12 * math.sin(t * math.pi * 8);
    final RRect body = RRect.fromRectAndRadius(const Rect.fromLTWH(28, 112, 60, 36), const Radius.circular(12));
    canvas.drawRRect(body, fillP(const Color(0xFFF48FB1)));
    canvas.drawRRect(body, strokeP(const Color(0xFFAD1457), 2));
    final RRect noz = RRect.fromRectAndRadius(const Rect.fromLTWH(88, 120, 26, 20), const Radius.circular(4));
    canvas.drawRRect(noz, fillP(const Color(0xFFCE93D8)));
    canvas.drawRRect(noz, strokeP(const Color(0xFF6A1B9A), 2));
    for (int i = 0; i < 3; i++) {
      final Path w = Path()
        ..moveTo(122, 122.0 + i * 12)
        ..quadraticBezierTo(136, 114.0 + i * 12, 150, 122.0 + i * 12)
        ..quadraticBezierTo(164, 130.0 + i * 12, 178, 122.0 + i * 12);
      canvas.drawPath(w, strokeP(alpha(const Color(0xFFFB8C00), 0.4 + 0.6 * ((t * 3 + i * 0.3) % 1)), 3));
    }
    drawArrowLine(canvas, const Offset(116, 190), const Offset(234, 190), strokeP(kGuide, 3));
    drawArrowLine(canvas, const Offset(234, 190), const Offset(116, 190), strokeP(kGuide, 3));
    drawLabel(canvas, 'حدود ۱۵ سانتی‌متر', const Offset(175, 212), size: 13, color: const Color(0xFF2E7D32), bold: true);
    final Path lock = Path()
      ..moveTo(250, 50)
      ..cubicTo(262, 110, 238, 180, 250, 250);
    canvas.drawPath(lock, strokeP(kHair, 14));
    final RRect gauge = RRect.fromRectAndRadius(const Rect.fromLTWH(320, 50, 26, 190), const Radius.circular(13));
    canvas.drawRRect(gauge, fillP(const Color(0xFFECEFF1)));
    canvas.drawRect(const Rect.fromLTWH(320, 63, 26, 50), fillP(alpha(const Color(0xFFEF5350), 0.85)));
    canvas.drawRect(const Rect.fromLTWH(320, 113, 26, 64), fillP(alpha(const Color(0xFFFFCA28), 0.9)));
    canvas.drawRect(const Rect.fromLTWH(320, 177, 26, 50), fillP(alpha(const Color(0xFF66BB6A), 0.85)));
    canvas.drawRRect(gauge, strokeP(const Color(0xFF90A4AE), 2));
    final Offset marker = Offset(333, 145 - 6 * math.sin(t * math.pi * 4));
    canvas.drawCircle(marker, 9 * pulse, fillP(Colors.white));
    canvas.drawCircle(marker, 9 * pulse, strokeP(kMove, 3.5));
    drawLabel(canvas, 'بالا', const Offset(296, 86), size: 11);
    drawLabel(canvas, 'متوسط', const Offset(296, 150), size: 11, bold: true);
    drawLabel(canvas, 'پایین', const Offset(296, 214), size: 11);
  }

  void _plate(Canvas canvas) {
    const Offset c = Offset(200, 150);
    canvas.drawCircle(c, 108, fillP(const Color(0xFFFAFAFA)));
    canvas.drawCircle(c, 108, strokeP(const Color(0xFFB0BEC5), 3));
    const List<List<Object>> items = <List<Object>>[
      <Object>['پروتئین', Color(0xFFEF9A9A)],
      <Object>['آهن', Color(0xFFCE93D8)],
      <Object>['روی', Color(0xFF90CAF9)],
      <Object>['آب و سبزیجات', Color(0xFFA5D6A7)],
    ];
    final int active = (clamp01(t) * 3.999).floor();
    for (int i = 0; i < items.length; i++) {
      final double a0 = -90.0 + i * 90 + 2;
      final double mid = rad(a0 + 43);
      final Offset off = i == active ? Offset(8 * math.cos(mid), 8 * math.sin(mid)) : Offset.zero;
      final Rect rect = Rect.fromCircle(center: c + off, radius: 92);
      canvas.drawArc(rect, rad(a0), rad(86), true, fillP(items[i][1] as Color));
      canvas.drawArc(rect, rad(a0), rad(86), true, strokeP(Colors.white, 3));
      drawLabel(
        canvas,
        items[i][0] as String,
        c + off + Offset(56 * math.cos(mid), 56 * math.sin(mid)),
        size: 12,
        color: const Color(0xFF37474F),
        bold: true,
      );
    }
    drawLabel(canvas, 'تنوع غذایی؛ نمای آموزشی ساده', const Offset(200, 284), size: 12);
  }
}
