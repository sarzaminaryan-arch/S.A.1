// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';

import '../l10n/app_strings.dart';
import 'animation_controls.dart';
import 'paint_utils.dart';
import 'scene_painter.dart';

/// Colour legend shown on every illustration page.
class SceneLegend extends StatelessWidget {
  const SceneLegend({super.key});

  @override
  Widget build(BuildContext context) {
    const List<(Color, String)> items = <(Color, String)>[
      (kCut, AppStrings.legendCut),
      (kMove, AppStrings.legendMove),
      (kGuide, AppStrings.legendGuide),
    ];
    return Wrap(
      alignment: WrapAlignment.center,
      spacing: 16,
      runSpacing: 4,
      children: <Widget>[
        for (final (Color c, String l) in items)
          Row(
            mainAxisSize: MainAxisSize.min,
            children: <Widget>[
              Container(
                width: 20,
                height: 6,
                decoration: BoxDecoration(color: c, borderRadius: BorderRadius.circular(3)),
              ),
              const SizedBox(width: 6),
              Text(l, style: Theme.of(context).textTheme.bodySmall),
            ],
          ),
      ],
    );
  }
}

/// Static thumbnail of a scene.
class SceneThumb extends StatelessWidget {
  const SceneThumb({super.key, required this.scene, required this.angles});

  final String scene;
  final List<int> angles;

  @override
  Widget build(BuildContext context) {
    return ColoredBox(
      color: Colors.white,
      child: AspectRatio(
        aspectRatio: 4 / 3,
        child: CustomPaint(painter: ScenePainter(scene: scene, angles: angles, t: 0.6)),
      ),
    );
  }
}

/// 8-second looping animation of a scene with full user control.
class ScenePlayer extends StatefulWidget {
  const ScenePlayer({super.key, required this.scene, required this.angles});

  final String scene;
  final List<int> angles;

  @override
  State<ScenePlayer> createState() => _ScenePlayerState();
}

class _ScenePlayerState extends State<ScenePlayer> with SingleTickerProviderStateMixin {
  static const List<double> _speeds = <double>[0.5, 1, 2];
  late final AnimationController _c;
  bool _playing = true;
  bool _loop = true;
  double _speed = 1;

  @override
  void initState() {
    super.initState();
    _c = AnimationController(vsync: this, duration: const Duration(seconds: 8))
      ..addStatusListener((AnimationStatus s) {
        if (s == AnimationStatus.completed && !_loop && mounted) {
          setState(() => _playing = false);
        }
      });
    _start();
  }

  @override
  void didUpdateWidget(covariant ScenePlayer old) {
    super.didUpdateWidget(old);
    if (old.scene != widget.scene || old.angles != widget.angles) {
      _c.value = 0;
      _playing = true;
      _start();
    }
  }

  void _start() {
    _c.duration = Duration(milliseconds: (8000 / _speed).round());
    if (_loop) {
      _c.repeat();
    } else {
      _c.forward(from: _c.value >= 1 ? 0 : _c.value);
    }
  }

  void _seek(double v) => setState(() => _c.value = v.clamp(0.0, 1.0));

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: <Widget>[
        ClipRRect(
          borderRadius: BorderRadius.circular(24),
          child: ColoredBox(
            color: Colors.white,
            child: AspectRatio(
              aspectRatio: 4 / 3,
              child: AnimatedBuilder(
                animation: _c,
                builder: (BuildContext context, Widget? child) => CustomPaint(
                  painter: ScenePainter(scene: widget.scene, angles: widget.angles, t: _c.value),
                ),
              ),
            ),
          ),
        ),
        const SizedBox(height: 8),
        const SceneLegend(),
        AnimatedBuilder(
          animation: _c,
          builder: (BuildContext context, Widget? child) => AnimationControls(
            playing: _playing,
            loop: _loop,
            speed: _speed,
            value: _c.value,
            onSeek: (double v) {
              _c.stop();
              setState(() => _playing = false);
              _seek(v);
            },
            onRestart: () => _seek(0),
            onStepBack: () {
              _c.stop();
              setState(() => _playing = false);
              _seek(_c.value - 0.05);
            },
            onStepForward: () {
              _c.stop();
              setState(() => _playing = false);
              _seek(_c.value + 0.05);
            },
            onPlayPause: () {
              setState(() => _playing = !_playing);
              if (_playing) {
                if (_c.value >= 1) _c.value = 0;
                _start();
              } else {
                _c.stop();
              }
            },
            onToggleLoop: () {
              setState(() => _loop = !_loop);
              if (_playing) _start();
            },
            onCycleSpeed: () {
              setState(() => _speed = _speeds[(_speeds.indexOf(_speed) + 1) % _speeds.length]);
              if (_playing) _start();
            },
          ),
        ),
      ],
    );
  }
}
