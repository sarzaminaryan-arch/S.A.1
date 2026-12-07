// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hive/hive.dart';
import 'package:womenhaircut/core/constants.dart';
import 'package:womenhaircut/data/local_db.dart';
import 'package:womenhaircut/presentation/about/about_page.dart';
import 'package:womenhaircut/presentation/angle_tool/angle_tool_page.dart';
import 'package:womenhaircut/presentation/glossary/glossary_page.dart';
import 'package:womenhaircut/presentation/main_shell.dart';
import 'package:womenhaircut/presentation/step_detail/step_detail_page.dart';

Widget _wrap(Widget child) => ProviderScope(
      child: MaterialApp(home: child),
    );

/// Lets the real asset I/O of the content provider finish, then rebuilds.
Future<void> _settle(WidgetTester tester) async {
  for (int i = 0; i < 25; i++) {
    await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 150)));
    await tester.pump(const Duration(milliseconds: 100));
    if (find.byType(CircularProgressIndicator).evaluate().isEmpty) break;
  }
}

void main() {
  late Directory dir;

  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    dir = Directory.systemTemp.createTempSync('wh_smoke_');
    Hive.init(dir.path);
    await Hive.openBox<dynamic>(LocalDb.progressBox);
    await Hive.openBox<dynamic>(LocalDb.settingsBox);
  });

  tearDownAll(() async {
    await Hive.close();
    if (dir.existsSync()) dir.deleteSync(recursive: true);
  });

  testWidgets('About page shows the fixed credits and the separate signature block', (WidgetTester tester) async {
    tester.view.physicalSize = const Size(800, 2400);
    tester.view.devicePixelRatio = 2;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(_wrap(const AboutPage()));
    await tester.pump();
    for (final String line in AppConstants.aboutLines) {
      expect(find.text(line), findsWidgets);
    }
    expect(find.text('مجوز و امضای اثر'), findsOneWidget);
    expect(find.textContaining('mohamadrezalak · laxpartem'), findsWidgets);
  });

  testWidgets('Main shell renders five tabs and every tab opens', (WidgetTester tester) async {
    tester.view.physicalSize = const Size(800, 1600);
    tester.view.devicePixelRatio = 2;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(_wrap(const MainShell()));
    await _settle(tester);
    expect(find.byType(NavigationDestination), findsNWidgets(5));
    for (int i = 1; i < 5; i++) {
      await tester.tap(find.byType(NavigationDestination).at(i));
      await _settle(tester);
      expect(tester.takeException(), isNull);
    }
  });

  testWidgets('Step detail shows the key points card for a ready step', (WidgetTester tester) async {
    tester.view.physicalSize = const Size(800, 1600);
    tester.view.devicePixelRatio = 2;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(_wrap(const StepDetailPage(stepId: 'c_sectioning')));
    await _settle(tester);
    await tester.scrollUntilVisible(find.text('نکات کلیدی این بخش'), 600);
    expect(find.text('نکات کلیدی این بخش'), findsOneWidget);
    expect(find.text('مرور کردم'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('Angle tool renders and reacts to a drag', (WidgetTester tester) async {
    tester.view.physicalSize = const Size(800, 1800);
    tester.view.devicePixelRatio = 2;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(_wrap(const AngleToolPage()));
    await tester.pump();
    await tester.drag(find.byType(CustomPaint).first, const Offset(0, -40));
    await tester.pump();
    expect(tester.takeException(), isNull);
  });

  testWidgets('Glossary search works in Persian and English', (WidgetTester tester) async {
    tester.view.physicalSize = const Size(800, 1800);
    tester.view.devicePixelRatio = 2;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(_wrap(const GlossaryPage()));
    await _settle(tester);
    await tester.enterText(find.byType(TextField), 'Layering');
    await tester.pump();
    expect(find.textContaining('لایه‌بندی'), findsWidgets);
  });
}
