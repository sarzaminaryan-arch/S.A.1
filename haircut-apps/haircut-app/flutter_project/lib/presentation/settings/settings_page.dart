// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/persian_text_filter.dart';
import '../../data/progress_repository.dart';
import '../../l10n/app_strings.dart';
import '../about/about_page.dart';
import '../glossary/glossary_page.dart';
import '../licenses/licenses_page.dart';
import '../providers.dart';
import '../sources/sources_page.dart';
import 'disclaimer_page.dart';

/// Settings: theme, font size, snap threshold, reminders, and links to
/// glossary, sources, disclaimer, licenses and About.
class SettingsPage extends ConsumerWidget {
  const SettingsPage({super.key});

  void _push(BuildContext context, Widget page) =>
      Navigator.of(context).push(MaterialPageRoute<void>(builder: (BuildContext _) => page));

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final SettingsSnapshot s = ref.watch(settingsProvider);
    final SettingsViewModel vm = ref.read(settingsProvider.notifier);
    final TextTheme tt = Theme.of(context).textTheme;
    return Scaffold(
      appBar: AppBar(title: const Text(AppStrings.settings)),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: <Widget>[
            Card(
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                child: Column(
                  children: <Widget>[
                    SwitchListTile(
                      contentPadding: EdgeInsets.zero,
                      title: const Text('🌙 حالت تاریک'),
                      value: s.dark,
                      onChanged: (bool v) => vm.update(s.copyWith(dark: v)),
                    ),
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      title: Text('🔤 اندازه فونت (${PersianTextFilter.plain((s.fontScale * 100).round())}٪)'),
                      subtitle: Slider(
                        min: 0.85,
                        max: 1.4,
                        divisions: 11,
                        value: s.fontScale.clamp(0.85, 1.4),
                        onChanged: (double v) => vm.update(s.copyWith(fontScale: v)),
                      ),
                    ),
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      title: Text('🧲 آستانه Snap زاویه‌سنج (${PersianTextFilter.plain(s.snapThreshold.round())}°)'),
                      subtitle: Slider(
                        min: 0,
                        max: 15,
                        divisions: 15,
                        value: s.snapThreshold.clamp(0, 15),
                        onChanged: (double v) => vm.update(s.copyWith(snapThreshold: v)),
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 12),
            Card(
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: <Widget>[
                    SwitchListTile(
                      contentPadding: EdgeInsets.zero,
                      title: const Text('🔔 یادآور مراقبت از مو'),
                      value: s.reminders,
                      onChanged: (bool v) async {
                        final ScaffoldMessengerState messenger = ScaffoldMessenger.of(context);
                        final bool ok = await vm.setReminders(v);
                        if (!ok) {
                          messenger.showSnackBar(
                            const SnackBar(content: Text('برای یادآور، اجازه اعلان لازم است.')),
                          );
                        }
                      },
                    ),
                    if (s.reminders)
                      ListTile(
                        contentPadding: EdgeInsets.zero,
                        title: const Text('ساعت یادآوری'),
                        trailing: OutlinedButton(
                          onPressed: () async {
                            final TimeOfDay? t = await showTimePicker(
                              context: context,
                              initialTime: TimeOfDay(hour: s.reminderHour, minute: s.reminderMinute),
                            );
                            if (t != null) await vm.setReminderTime(t.hour, t.minute);
                          },
                          child: Text(
                            '${PersianTextFilter.plain(s.reminderHour.toString().padLeft(2, '0'))}:${PersianTextFilter.plain(s.reminderMinute.toString().padLeft(2, '0'))}',
                          ),
                        ),
                      ),
                    Padding(
                      padding: const EdgeInsets.only(bottom: 8),
                      child: Text(
                        'یادآور به‌صورت اعلان محلی و بدون اینترنت زمان‌بندی می‌شود.',
                        style: tt.bodySmall,
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 12),
            _NavTile(label: '📖 ${AppStrings.glossary}', onTap: () => _push(context, const GlossaryPage())),
            _NavTile(label: '🔬 ${AppStrings.sources}', onTap: () => _push(context, const SourcesPage())),
            _NavTile(label: '⚕️ ${AppStrings.disclaimer}', onTap: () => _push(context, const DisclaimerPage())),
            _NavTile(label: '📄 ${AppStrings.licenses}', onTap: () => _push(context, const LicensesPage())),
            _NavTile(label: 'ℹ️ ${AppStrings.about}', onTap: () => _push(context, const AboutPage())),
            _NavTile(
              label: '🗑 پاک‌کردن پیشرفت',
              color: Colors.red,
              onTap: () async {
                final bool? ok = await showDialog<bool>(
                  context: context,
                  builder: (BuildContext ctx) => AlertDialog(
                    content: const Text('همه پیشرفت‌ها، علاقه‌مندی‌ها و نشان‌ها پاک شود؟'),
                    actions: <Widget>[
                      TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('انصراف')),
                      TextButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('پاک شود')),
                    ],
                  ),
                );
                if (ok == true) await ref.read(progressProvider.notifier).reset();
              },
            ),
          ],
        ),
      ),
    );
  }
}

class _NavTile extends StatelessWidget {
  const _NavTile({required this.label, required this.onTap, this.color});

  final String label;
  final VoidCallback onTap;
  final Color? color;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Card(
        child: ListTile(
          minVerticalPadding: 14,
          title: Text(label, style: TextStyle(fontWeight: FontWeight.w700, color: color)),
          trailing: const Icon(Icons.chevron_left_rounded),
          onTap: onTap,
        ),
      ),
    );
  }
}
