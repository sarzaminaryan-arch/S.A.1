// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';

import '../../core/constants.dart';
import '../../core/persian_text_filter.dart';
import '../../l10n/app_strings.dart';
import '../content_gate.dart';
import '../licenses/licenses_page.dart';
import '../settings/disclaimer_page.dart';
import '../sources/sources_page.dart';

/// «درباره اپ». The fixed credit text is shown verbatim (section 2 of the brief),
/// followed — separately — by the small «مجوز و امضای اثر» block.
class AboutPage extends StatelessWidget {
  const AboutPage({super.key});

  void _push(BuildContext context, Widget page) =>
      Navigator.of(context).push(MaterialPageRoute<void>(builder: (BuildContext _) => page));

  @override
  Widget build(BuildContext context) {
    final TextTheme tt = Theme.of(context).textTheme;
    final ColorScheme cs = Theme.of(context).colorScheme;
    return SubPage(
      title: AppStrings.about,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: <Widget>[
          Card(
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(
                children: <Widget>[
                  Container(
                    width: 80,
                    height: 80,
                    alignment: Alignment.center,
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(24),
                      gradient: const LinearGradient(
                        colors: <Color>[Color(0xFFF43F5E), Color(0xFFC026D3)],
                      ),
                    ),
                    child: const Text('✂️', style: TextStyle(fontSize: 38)),
                  ),
                  const SizedBox(height: 14),
                  // FIXED TEXT — do not edit.
                  // خط درخواست‌دهنده («خانم حسن پور») طوسی و ریزتر نمایش داده می‌شود.
                  for (int i = 0; i < AppConstants.aboutLines.length; i++)
                    if (AppConstants.aboutLines[i].contains('حسن پور'))
                      Text(
                        AppConstants.aboutLines[i],
                        textAlign: TextAlign.center,
                        style: tt.bodySmall?.copyWith(
                          height: 1.9,
                          color: cs.outline,
                          fontSize: (tt.bodySmall?.fontSize ?? 12) - 1,
                        ),
                      )
                    else
                      Text(
                        AppConstants.aboutLines[i],
                        textAlign: TextAlign.center,
                        style: (i == 0 ? tt.titleLarge : tt.bodyLarge)?.copyWith(
                          height: 2,
                          fontWeight: i == 0 ? FontWeight.w700 : FontWeight.w400,
                        ),
                      ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 12),
          // Separate signature block (section 3.2).
          Container(
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(16),
              color: cs.surfaceContainerHighest,
              border: Border.all(color: cs.outlineVariant),
            ),
            child: Column(
              children: <Widget>[
                Text('مجوز و امضای اثر', style: tt.labelMedium?.copyWith(fontWeight: FontWeight.w700)),
                const SizedBox(height: 4),
                Text(
                  '© ${PersianTextFilter.plain(AppConstants.copyrightYear)} mohamadrezalak · laxpartem — '
                  '${AppStrings.signatureBlock}',
                  textAlign: TextAlign.center,
                  style: tt.bodySmall?.copyWith(height: 1.9),
                ),
              ],
            ),
          ),
          const SizedBox(height: 12),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: <Widget>[
                  Text('نسخه اپ: ${PersianTextFilter.plain(AppConstants.version)}', style: tt.bodyMedium),
                  const SizedBox(height: 6),
                  Text(
                    'هدف: آموزش گام‌به‌گام کوتاهی، بهداشت، آرایش و سلامت مو با تصویر، انیمیشن و راهنمای بصری؛ '
                    'به‌صورت کاملاً آفلاین و بدون ردیاب یا تبلیغ.',
                    style: tt.bodyMedium?.copyWith(height: 1.9),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 12),
          SizedBox(
            height: 52,
            child: OutlinedButton(
              onPressed: () => _push(context, const SourcesPage()),
              child: const Text('🔬 ${AppStrings.sources}'),
            ),
          ),
          const SizedBox(height: 8),
          SizedBox(
            height: 52,
            child: OutlinedButton(
              onPressed: () => _push(context, const DisclaimerPage()),
              child: const Text('⚕️ ${AppStrings.disclaimer}'),
            ),
          ),
          const SizedBox(height: 8),
          SizedBox(
            height: 52,
            child: OutlinedButton(
              onPressed: () => _push(context, const LicensesPage()),
              child: const Text('📄 ${AppStrings.licenses}'),
            ),
          ),
          const SizedBox(height: 12),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: <Widget>[
                  Text('اعتبارات', style: tt.titleSmall?.copyWith(fontWeight: FontWeight.w700)),
                  const SizedBox(height: 6),
                  Text(
                    'توسعه‌دهنده: mohamadrezalak\n'
                    'تیم ناظر: laxpartem\n'
                    'درخواست‌دهنده: خانم حسن پور\n'
                    'فونت: Vazirmatn (SIL Open Font License 1.1)',
                    style: tt.bodyMedium?.copyWith(height: 2),
                  ),
                  const SizedBox(height: 6),
                  Text(AppConstants.brandNotice, style: tt.bodySmall?.copyWith(height: 1.8)),
                ],
              ),
            ),
          ),
          const SizedBox(height: 24),
        ],
      ),
    );
  }
}
