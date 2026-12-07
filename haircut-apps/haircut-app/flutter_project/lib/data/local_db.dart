// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:hive_flutter/hive_flutter.dart';

/// Names of the Hive boxes used by the app.
class LocalDb {
  LocalDb._();

  static const String progressBox = 'progress';
  static const String settingsBox = 'settings';

  /// Initialises Hive for Flutter and opens every box. Call once from main().
  static Future<void> init() async {
    await Hive.initFlutter();
    await Hive.openBox<dynamic>(progressBox);
    await Hive.openBox<dynamic>(settingsBox);
  }
}
