import type { FileEntry } from "./types";

export const libWidgets: FileEntry[] = [
  {
    path: "lib/widgets/scissors_painter.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../core/theme/app_theme.dart';

/// ترسیم دستهٔ مو، خط برش و قیچی با زاویهٔ قابل تغییر
class ScissorsPainter extends CustomPainter {
  ScissorsPainter({required this.angle, required this.snapped});

  final double angle;
  final bool snapped;

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height * 0.58);
    final radius = math.min(size.width, size.height) * 0.34;

    // پس‌زمینهٔ کاغذ
    final paper = Paint()..color = AppColors.paper;
    canvas.drawRect(Offset.zero & size, paper);

    _drawGuide(canvas, center, radius);
    _drawHairStrand(canvas, center, radius);
    _drawCutLine(canvas, center, radius);
    _drawScissors(canvas, center, radius);
    _drawDirectionArrow(canvas, center, radius);
  }

  void _drawGuide(Canvas canvas, Offset center, double radius) {
    final guide = Paint()
      ..color = AppColors.guideGreen
      ..strokeWidth = 1.4
      ..style = PaintingStyle.stroke;

    // خط افق و عمود راهنما
    canvas.drawLine(
      Offset(center.dx - radius * 1.6, center.dy),
      Offset(center.dx + radius * 1.6, center.dy),
      guide,
    );
    canvas.drawLine(
      Offset(center.dx, center.dy - radius * 1.5),
      Offset(center.dx, center.dy + radius * 1.5),
      guide..strokeWidth = 1.0,
    );
  }

  void _drawHairStrand(Canvas canvas, Offset center, double radius) {
    final hair = Paint()
      ..color = AppColors.ink
      ..strokeWidth = 7
      ..strokeCap = StrokeCap.round
      ..style = PaintingStyle.stroke;

    for (var i = -3; i <= 3; i++) {
      final start = Offset(center.dx + i * 14.0, center.dy - radius * 1.35);
      final end = Offset(center.dx + i * 16.0, center.dy + radius * 1.15);
      final path = Path()
        ..moveTo(start.dx, start.dy)
        ..quadraticBezierTo(
          start.dx + i * 3.0,
          center.dy,
          end.dx,
          end.dy,
        );
      canvas.drawPath(path, hair..strokeWidth = 6 + (i.isEven ? 1 : 0));
    }
  }

  void _drawCutLine(Canvas canvas, Offset center, double radius) {
    final rad = angle * math.pi / 180;
    final dx = math.cos(rad) * radius * 1.5;
    final dy = math.sin(rad) * radius * 1.5;

    final cut = Paint()
      ..color = AppColors.cutRed
      ..strokeWidth = snapped ? 4.5 : 3
      ..strokeCap = StrokeCap.round;

    canvas.drawLine(
      Offset(center.dx - dx, center.dy - dy),
      Offset(center.dx + dx, center.dy + dy),
      cut,
    );

    // نقطهٔ تقاطع خط برش با دستهٔ مو
    final dot = Paint()..color = AppColors.cutRed;
    canvas.drawCircle(center, snapped ? 7 : 5, dot);
  }

  void _drawScissors(Canvas canvas, Offset center, double radius) {
    final rad = angle * math.pi / 180;
    final pivot = center +
        Offset(math.cos(rad) * radius * 1.05, math.sin(rad) * radius * 1.05);

    canvas.save();
    canvas.translate(pivot.dx, pivot.dy);
    canvas.rotate(rad);

    final steel = Paint()
      ..color = const Color(0xFF5B6068)
      ..strokeWidth = 5
      ..strokeCap = StrokeCap.round
      ..style = PaintingStyle.stroke;

    // دو تیغه
    canvas.drawLine(const Offset(0, 0), const Offset(-58, -14), steel);
    canvas.drawLine(const Offset(0, 0), const Offset(-58, 14), steel);

    // دسته‌ها
    final handle = Paint()
      ..color = AppColors.ink
      ..strokeWidth = 4
      ..style = PaintingStyle.stroke;
    canvas.drawCircle(const Offset(16, -16), 12, handle);
    canvas.drawCircle(const Offset(16, 16), 12, handle);
    canvas.drawLine(const Offset(0, 0), const Offset(6, -8), handle);

    canvas.restore();
  }

  void _drawDirectionArrow(Canvas canvas, Offset center, double radius) {
    final rad = (angle + 90) * math.pi / 180;
    final from = Offset(
      center.dx + math.cos(rad) * radius * 0.6,
      center.dy + math.sin(rad) * radius * 0.6,
    );
    final to = Offset(
      center.dx + math.cos(rad) * radius * 1.35,
      center.dy + math.sin(rad) * radius * 1.35,
    );

    final arrow = Paint()
      ..color = AppColors.directionBlue
      ..strokeWidth = 3
      ..strokeCap = StrokeCap.round;

    canvas.drawLine(from, to, arrow);

    final angle2 = math.atan2(to.dy - from.dy, to.dx - from.dx);
    final head = Path()
      ..moveTo(to.dx, to.dy)
      ..lineTo(
        to.dx - 12 * math.cos(angle2 - 0.4),
        to.dy - 12 * math.sin(angle2 - 0.4),
      )
      ..lineTo(
        to.dx - 12 * math.cos(angle2 + 0.4),
        to.dy - 12 * math.sin(angle2 + 0.4),
      )
      ..close();
    canvas.drawPath(head, Paint()..color = AppColors.directionBlue);
  }

  @override
  bool shouldRepaint(ScissorsPainter oldDelegate) =>
      oldDelegate.angle != angle || oldDelegate.snapped != snapped;
}
`,
  },
  {
    path: "lib/widgets/angle_arc_painter.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../core/constants/app_constants.dart';
import '../core/theme/app_theme.dart';

/// قوس درجه‌نما، تیک‌های زاویه‌های استاندارد و نشان Snap
class AngleArcPainter extends CustomPainter {
  AngleArcPainter({
    required this.angle,
    required this.snapped,
    required this.pulse,
  });

  final double angle;
  final bool snapped;
  final double pulse;

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height * 0.58);
    final radius = math.min(size.width, size.height) * 0.34;
    final rect = Rect.fromCircle(center: center, radius: radius);

    // قوس اصلی
    final arc = Paint()
      ..color = AppColors.ink.withOpacity(0.25)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2;
    canvas.drawArc(rect, 0, math.pi * 2, false, arc);

    // نشانگر زاویهٔ فعلی
    final rad = angle * math.pi / 180;
    final pointer = Offset(
      center.dx + math.cos(rad) * radius,
      center.dy + math.sin(rad) * radius,
    );
    final indicator = Paint()
      ..color = snapped ? AppColors.guideGreen : AppColors.ink
      ..strokeWidth = snapped ? 4 : 3;
    canvas.drawLine(center, pointer, indicator);

    // تیک زوایای استاندارد
    for (final a in AppConstants.standardAngles) {
      final t = a * math.pi / 180;
      final inner = Offset(
        center.dx + math.cos(t) * (radius - 9),
        center.dy + math.sin(t) * (radius - 9),
      );
      final outer = Offset(
        center.dx + math.cos(t) * (radius + 9),
        center.dy + math.sin(t) * (radius + 9),
      );
      final isCurrent = snapped && (a - angle).abs() < 0.5;
      final tick = Paint()
        ..color = isCurrent ? AppColors.guideGreen : AppColors.warmNeutral
        ..strokeWidth = isCurrent ? 4 : 2;
      canvas.drawLine(inner, outer, tick);
    }

    // حلقهٔ Snap هنگام قفل شدن
    if (snapped && pulse > 0) {
      final ring = Paint()
        ..color = AppColors.guideGreen.withOpacity(1 - pulse)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 3;
      canvas.drawCircle(center, radius * (0.3 + pulse * 0.9), ring);
    }
  }

  @override
  bool shouldRepaint(AngleArcPainter oldDelegate) =>
      oldDelegate.angle != angle ||
      oldDelegate.snapped != snapped ||
      oldDelegate.pulse != pulse;
}
`,
  },
  {
    path: "lib/widgets/animation_controls.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/material.dart';

import '../core/constants/app_constants.dart';

/// کنترل‌های انیمیشن: پخش/توقف، تکرار، تغییر سرعت و حرکت قدم‌به‌قدم
class AnimationControls extends StatelessWidget {
  const AnimationControls({
    super.key,
    required this.playing,
    required this.speed,
    required this.onToggle,
    required this.onReplay,
    required this.onSpeed,
    required this.onStepBack,
    required this.onStepForward,
  });

  final bool playing;
  final double speed;
  final VoidCallback onToggle;
  final VoidCallback onReplay;
  final ValueChanged<double> onSpeed;
  final VoidCallback onStepBack;
  final VoidCallback onStepForward;

  static const _speeds = [0.5, 1.0, 1.5, 2.0];

  @override
  Widget build(BuildContext context) {
    return Wrap(
      spacing: 8,
      runSpacing: 8,
      alignment: WrapAlignment.center,
      children: [
        _btn(Icons.arrow_forward, 'قدم بعدی', onStepForward),
        _btn(Icons.play_pause, playing ? 'توقف' : 'پخش', onToggle),
        _btn(Icons.replay, 'تکرار', onReplay),
        _btn(Icons.arrow_back, 'قدم قبلی', onStepBack),
        for (final s in _speeds)
          ChoiceChip(
            label: Text(s.toStringAsFixed(1) + '×'),
            selected: (s - speed).abs() < 0.01,
            onSelected: (_) => onSpeed(s),
            visualDensity: VisualDensity.compact,
          ),
      ],
    );
  }

  Widget _btn(IconData icon, String label, VoidCallback onTap) {
    return SizedBox(
      height: AppConstants.minTouchTarget,
      child: OutlinedButton.icon(
        onPressed: onTap,
        icon: Icon(icon, size: 20),
        label: Text(label),
      ),
    );
  }
}
`,
  },
  {
    path: "lib/widgets/key_points_card.dart",
    lang: "dart",
    content: `// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.
import 'package:flutter/material.dart';

import '../core/theme/app_theme.dart';

/// کارت «نکات کلیدی این بخش» در پایان مرحله، زیردسته و شاخه
class KeyPointsCard extends StatelessWidget {
  const KeyPointsCard({
    super.key,
    required this.title,
    required this.bullets,
    required this.onReviewed,
    this.reviewed = false,
  });

  final String title;
  final List<String> bullets;
  final VoidCallback onReviewed;
  final bool reviewed;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surfaceContainerHighest,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: AppColors.guideGreen.withOpacity(0.55)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              const Icon(Icons.checklist, color: AppColors.guideGreen),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  title,
                  style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 16),
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          for (final bullet in bullets)
            Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Container(
                    margin: const EdgeInsets.only(top: 9, left: 10, right: 2),
                    width: 6,
                    height: 6,
                    decoration: const BoxDecoration(
                      color: AppColors.cutRed,
                      shape: BoxShape.circle,
                    ),
                  ),
                  Expanded(
                    child: Text(
                      bullet,
                      style: const TextStyle(height: 1.8, fontSize: 14),
                    ),
                  ),
                ],
              ),
            ),
          const SizedBox(height: 8),
          SizedBox(
            width: double.infinity,
            height: AppConstants48.height,
            child: FilledButton.icon(
              onPressed: onReviewed,
              icon: Icon(reviewed ? Icons.check : Icons.task_alt),
              label: Text(reviewed ? 'مرور شد' : 'مرور کردم'),
            ),
          ),
        ],
      ),
    );
  }
}

abstract final class AppConstants48 {
  static const height = 48.0;
}
`,
  },
];
