// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';
import 'package:flutter_svg/flutter_svg.dart';

import 'scene_player.dart';

/// Static line-art version of a step (bundled SVG, offline) with the colour legend.
class StaticIllustration extends StatelessWidget {
  const StaticIllustration({super.key, required this.asset});

  final String asset;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: <Widget>[
        ClipRRect(
          borderRadius: BorderRadius.circular(20),
          child: ColoredBox(
            color: Colors.white,
            child: AspectRatio(
              aspectRatio: 4 / 3,
              child: SvgPicture.asset(
                asset,
                fit: BoxFit.contain,
                semanticsLabel: 'تصویر ایستای آموزشی',
              ),
            ),
          ),
        ),
        const SizedBox(height: 8),
        const SceneLegend(),
      ],
    );
  }
}
