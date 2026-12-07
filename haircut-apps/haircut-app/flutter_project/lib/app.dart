// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'core/constants.dart';
import 'core/theme.dart';
import 'data/progress_repository.dart';
import 'presentation/providers.dart';
import 'presentation/splash/splash_page.dart';

class WomenHaircutApp extends ConsumerWidget {
  const WomenHaircutApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final SettingsSnapshot settings = ref.watch(settingsProvider);
    return MaterialApp(
      title: AppConstants.appNameFa,
      debugShowCheckedModeBanner: false,
      theme: AppTheme.light(),
      darkTheme: AppTheme.dark(),
      themeMode: settings.dark ? ThemeMode.dark : ThemeMode.light,
      locale: const Locale('fa', 'IR'),
      supportedLocales: const <Locale>[Locale('fa', 'IR')],
      localizationsDelegates: const <LocalizationsDelegate<dynamic>>[
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      builder: (BuildContext context, Widget? child) {
        final MediaQueryData mq = MediaQuery.of(context);
        // Respect the system text scale and multiply by the in-app font setting.
        final double system = mq.textScaler.scale(1.0);
        return Directionality(
          textDirection: TextDirection.rtl,
          child: MediaQuery(
            data: mq.copyWith(
              textScaler: TextScaler.linear((system * settings.fontScale).clamp(0.8, 2.2)),
            ),
            child: child ?? const SizedBox.shrink(),
          ),
        );
      },
      home: const SplashPage(),
    );
  }
}
