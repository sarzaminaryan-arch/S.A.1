// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../core/constants.dart';
import '../../core/persian_text_filter.dart';
import '../../l10n/app_strings.dart';
import '../content_gate.dart';

class _LicenseEntry {
  const _LicenseEntry(this.name, this.license, [this.note]);
  final String name;
  final String license;
  final String? note;
}

const List<_LicenseEntry> _entries = <_LicenseEntry>[
  _LicenseEntry(
    'کد منبع و اپ WomenHaircut',
    'Proprietary — All Rights Reserved (mohamadrezalak · laxpartem)',
    'استفاده شخصی و آموزشی کاربران آزاد است؛ تکثیر، تغییر، انتشار مجدد و فروش بدون اجازه کتبی مالکان ممنوع است.',
  ),
  _LicenseEntry(
    'محتوای اورجینال (متن، SVG، Lottie)',
    'CC BY-NC-ND 4.0',
    'https://creativecommons.org/licenses/by-nc-nd/4.0/',
  ),
  _LicenseEntry('فونت Vazirmatn', 'SIL Open Font License 1.1'),
  _LicenseEntry('flutter_riverpod', 'MIT'),
  _LicenseEntry('hive / hive_flutter', 'Apache-2.0'),
  _LicenseEntry('flutter_svg', 'MIT'),
  _LicenseEntry('lottie', 'MIT'),
  _LicenseEntry('flutter_local_notifications', 'BSD-3-Clause'),
  _LicenseEntry('timezone', 'BSD-3-Clause'),
  _LicenseEntry('path_provider', 'BSD-3-Clause'),
  _LicenseEntry('Flutter SDK', 'BSD-3-Clause'),
];

/// «مجوزها»: summary of the licence layers + the automatic dependency list
/// produced by Flutter's [showLicensePage].
class LicensesPage extends StatelessWidget {
  const LicensesPage({super.key});

  @override
  Widget build(BuildContext context) {
    final TextTheme tt = Theme.of(context).textTheme;
    return SubPage(
      title: AppStrings.licenses,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: <Widget>[
          Container(
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: Theme.of(context).colorScheme.surfaceContainerHighest,
              borderRadius: BorderRadius.circular(16),
            ),
            child: Text(
              '© ${PersianTextFilter.plain(AppConstants.copyrightYear)} mohamadrezalak · laxpartem — همه حقوق محفوظ است.',
              style: tt.bodySmall?.copyWith(height: 1.9),
            ),
          ),
          const SizedBox(height: 12),
          for (final _LicenseEntry e in _entries)
            Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: Card(
                child: Padding(
                  padding: const EdgeInsets.all(14),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: <Widget>[
                      Text(e.name, style: tt.titleSmall?.copyWith(fontWeight: FontWeight.w700)),
                      const SizedBox(height: 4),
                      Text('$kLri${e.license}$kPdi', style: tt.bodyMedium),
                      if (e.note != null) ...<Widget>[
                        const SizedBox(height: 4),
                        Text(e.note!, style: tt.bodySmall?.copyWith(height: 1.8)),
                      ],
                    ],
                  ),
                ),
              ),
            ),
          const SizedBox(height: 8),
          SizedBox(
            height: 52,
            child: FilledButton.icon(
              icon: const Icon(Icons.gavel_rounded),
              label: const Text('فهرست کامل مجوز وابستگی‌ها'),
              onPressed: () => showLicensePage(
                context: context,
                applicationName: AppConstants.appNameFa,
                applicationVersion: AppConstants.version,
                applicationLegalese:
                    '© ${AppConstants.copyrightYear} mohamadrezalak · laxpartem. All rights reserved.',
              ),
            ),
          ),
          const SizedBox(height: 12),
          Text(
            'نام‌های Milady، Pivot Point، Vidal Sassoon، Wella و L\'Oréal متعلق به صاحبان آن‌هاست و '
            'هیچ وابستگی یا تأییدیه‌ای را القا نمی‌کنند. بازبینی حقوقی نهایی بر عهده مالکان است.',
            style: tt.bodySmall?.copyWith(height: 1.9),
          ),
        ],
      ),
    );
  }
}

/// Registers the Vazirmatn font licence (OFL) with Flutter's [LicenseRegistry]
/// so it appears in the automatic list. Call once from main() if desired.
void registerFontLicense() {
  LicenseRegistry.addLicense(() async* {
    final String text = await rootBundle.loadString('assets/fonts/OFL.txt');
    yield LicenseEntryWithLineBreaks(<String>['Vazirmatn font'], text);
  });
}
