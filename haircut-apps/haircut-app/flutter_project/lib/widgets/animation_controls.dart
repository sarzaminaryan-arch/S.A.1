// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';

import '../core/persian_text_filter.dart';

/// Playback controls: play/pause, restart, frame back/forward, loop, speed.
class AnimationControls extends StatelessWidget {
  const AnimationControls({
    super.key,
    required this.playing,
    required this.loop,
    required this.speed,
    required this.value,
    required this.onPlayPause,
    required this.onRestart,
    required this.onStepBack,
    required this.onStepForward,
    required this.onToggleLoop,
    required this.onCycleSpeed,
    required this.onSeek,
  });

  final bool playing;
  final bool loop;
  final double speed;
  final double value;
  final VoidCallback onPlayPause;
  final VoidCallback onRestart;
  final VoidCallback onStepBack;
  final VoidCallback onStepForward;
  final VoidCallback onToggleLoop;
  final VoidCallback onCycleSpeed;
  final ValueChanged<double> onSeek;

  @override
  Widget build(BuildContext context) {
    final ColorScheme cs = Theme.of(context).colorScheme;
    return Directionality(
      textDirection: TextDirection.ltr,
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: <Widget>[
          Slider(
            value: value.clamp(0.0, 1.0),
            onChanged: onSeek,
            semanticFormatterCallback: (double v) => 'موقعیت انیمیشن',
          ),
          Wrap(
            alignment: WrapAlignment.center,
            spacing: 6,
            runSpacing: 6,
            children: <Widget>[
              IconButton.outlined(
                tooltip: 'بازگشت به ابتدا',
                onPressed: onRestart,
                icon: const Icon(Icons.skip_previous_rounded),
              ),
              IconButton.outlined(
                tooltip: 'فریم قبل',
                onPressed: onStepBack,
                icon: const Icon(Icons.fast_rewind_rounded),
              ),
              IconButton.filled(
                tooltip: playing ? 'توقف' : 'پخش',
                onPressed: onPlayPause,
                icon: Icon(playing ? Icons.pause_rounded : Icons.play_arrow_rounded),
              ),
              IconButton.outlined(
                tooltip: 'فریم بعد',
                onPressed: onStepForward,
                icon: const Icon(Icons.fast_forward_rounded),
              ),
              IconButton.outlined(
                tooltip: 'تکرار',
                isSelected: loop,
                onPressed: onToggleLoop,
                icon: Icon(Icons.repeat_rounded, color: loop ? cs.primary : null),
              ),
              SizedBox(
                height: 48,
                child: OutlinedButton(
                  onPressed: onCycleSpeed,
                  child: Text(
                    '${PersianTextFilter.toPersianDigits(speed == speed.roundToDouble() ? '${speed.toInt()}' : '$speed')}×',
                  ),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}
