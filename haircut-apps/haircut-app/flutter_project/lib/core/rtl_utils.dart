// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/widgets.dart';

import 'persian_text_filter.dart';

/// Wraps [text] in Left-to-Right isolates so Latin text keeps its order
/// inside an RTL sentence.
String isolateLtr(String text) => '$kLri$text$kPdi';

/// True when [text] contains at least one Arabic-script character.
bool containsPersian(String text) => RegExp(r'[\u0600-\u06FF]').hasMatch(text);

/// Direction helper for mixed content.
TextDirection directionFor(String text) =>
    containsPersian(text) ? TextDirection.rtl : TextDirection.ltr;

/// Alpha helper that avoids the deprecated `withOpacity`.
Color withAlphaFraction(Color color, double opacity) =>
    color.withAlpha((opacity.clamp(0.0, 1.0) * 255).round());
