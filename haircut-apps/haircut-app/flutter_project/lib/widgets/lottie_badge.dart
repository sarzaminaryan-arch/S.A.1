// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';
import 'package:lottie/lottie.dart';

/// Small looping Lottie accent (bundled asset, works offline).
/// Falls back silently if the asset cannot be rendered.
class LottieBadge extends StatelessWidget {
  const LottieBadge({super.key, required this.asset, this.size = 48});

  final String asset;
  final double size;

  @override
  Widget build(BuildContext context) {
    return ExcludeSemantics(
      child: Lottie.asset(
        asset,
        width: size,
        height: size,
        repeat: true,
        errorBuilder: (BuildContext context, Object error, StackTrace? stack) =>
            SizedBox(width: size, height: size),
      ),
    );
  }
}
