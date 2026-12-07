// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/constants.dart';
import '../../core/persian_text_filter.dart';
import '../../domain/usecases/snap_angle.dart';
import '../../l10n/app_strings.dart';
import '../../widgets/angle_arc_painter.dart';
import '../../widgets/scene_player.dart';
import '../providers.dart';

const Map<int, String> _hints = <int, String>{
  0: 'خط برش افقی و صاف؛ مناسب مدل یک‌طول. قیچی را موازی خط افق نگه دارید.',
  45: 'مورب ملایم؛ زاویه‌ای که همیشه برای شروع توصیه می‌کنم.',
  90: 'برش عمودی؛ برای لایه‌بندی و ظریف‌کاری مناسب است.',
  135: 'مورب تند؛ کم‌کم و با دقت پیش بروید.',
};

/// Interactive protractor: drag a finger to rotate the scissors, snap to 0/45/90/135.
class AngleToolPage extends ConsumerStatefulWidget {
  const AngleToolPage({super.key});

  @override
  ConsumerState<AngleToolPage> createState() => _AngleToolPageState();
}

class _AngleToolPageState extends ConsumerState<AngleToolPage> {
  double _raw = 45;

  void _update(Offset local, Size size) {
    final Offset v = AngleArcPainter.toVirtual(local, size);
    final Offset rel = v - AngleArcPainter.pivot;
    setState(() => _raw = pointToAngle(rel.dx, -rel.dy));
  }

  @override
  Widget build(BuildContext context) {
    final double threshold = ref.watch(settingsProvider).snapThreshold;
    final double angle = snapAngle(_raw, threshold: threshold);
    final bool snapped = isStandardAngle(angle);
    final String hint = _hints[angle.round()] != null && snapped
        ? _hints[angle.round()]!
        : 'زاویه آزاد؛ برای تمرین، انگشت را به نزدیک‌ترین زاویه استاندارد نزدیک کنید.';
    final TextTheme tt = Theme.of(context).textTheme;
    return Scaffold(
      appBar: AppBar(title: const Text(AppStrings.angleTool)),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: <Widget>[
            Text(
              'انگشت را روی تصویر بکشید تا زاویه قیچی و خط برش فوراً تغییر کند.',
              style: tt.bodyMedium?.copyWith(height: 1.9),
            ),
            const SizedBox(height: 12),
            ClipRRect(
              borderRadius: BorderRadius.circular(24),
              child: ColoredBox(
                color: Colors.white,
                child: AspectRatio(
                  aspectRatio: 4 / 3,
                  child: LayoutBuilder(
                    builder: (BuildContext context, BoxConstraints c) {
                      final Size size = Size(c.maxWidth, c.maxHeight);
                      return Semantics(
                        label: 'زاویه قیچی ${PersianTextFilter.plain(angle.round())} درجه',
                        slider: true,
                        child: GestureDetector(
                          behavior: HitTestBehavior.opaque,
                          onPanStart: (DragStartDetails d) => _update(d.localPosition, size),
                          onPanUpdate: (DragUpdateDetails d) => _update(d.localPosition, size),
                          onTapDown: (TapDownDetails d) => _update(d.localPosition, size),
                          child: CustomPaint(
                            size: size,
                            painter: AngleArcPainter(angle: angle, snapped: snapped),
                          ),
                        ),
                      );
                    },
                  ),
                ),
              ),
            ),
            const SizedBox(height: 8),
            const SceneLegend(),
            const SizedBox(height: 12),
            Container(
              padding: const EdgeInsets.all(14),
              decoration: BoxDecoration(
                color: const Color(0xFFFFF1F2),
                borderRadius: BorderRadius.circular(16),
              ),
              child: Text(
                '${snapped ? '🎯 ' : '↔ '}$hint',
                style: const TextStyle(color: Color(0xFF881337), height: 1.9, fontSize: 13),
              ),
            ),
            const SizedBox(height: 12),
            Row(
              children: <Widget>[
                for (final int s in AppConstants.snapAngles) ...<Widget>[
                  Expanded(
                    child: angle.round() == s
                        ? FilledButton(
                            onPressed: () => setState(() => _raw = s.toDouble()),
                            child: Text('${PersianTextFilter.plain(s)}°'),
                          )
                        : OutlinedButton(
                            onPressed: () => setState(() => _raw = s.toDouble()),
                            child: Text('${PersianTextFilter.plain(s)}°'),
                          ),
                  ),
                  if (s != AppConstants.snapAngles.last) const SizedBox(width: 8),
                ],
              ],
            ),
            const SizedBox(height: 12),
            Text(
              'آستانه Snap: ${PersianTextFilter.plain(threshold.round())} درجه (در تنظیمات قابل تغییر است)',
              style: tt.bodySmall,
            ),
          ],
        ),
      ),
    );
  }
}
