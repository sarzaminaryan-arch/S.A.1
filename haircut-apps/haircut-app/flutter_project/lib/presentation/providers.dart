// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hive/hive.dart';

import '../core/persian_text_filter.dart';
import '../data/content_repository.dart';
import '../data/local_db.dart';
import '../data/models.dart';
import '../data/notification_service.dart';
import '../data/progress_repository.dart';

/// Content (JSON assets) — loaded once.
final FutureProvider<ContentBundle> contentProvider =
    FutureProvider<ContentBundle>((Ref ref) => ContentRepository().load());

final Provider<ProgressRepository> progressRepositoryProvider =
    Provider<ProgressRepository>(
  (Ref ref) => ProgressRepository(Hive.box<dynamic>(LocalDb.progressBox)),
);

final Provider<SettingsRepository> settingsRepositoryProvider =
    Provider<SettingsRepository>(
  (Ref ref) => SettingsRepository(Hive.box<dynamic>(LocalDb.settingsBox)),
);

/// ViewModel for the learner's progress.
class ProgressViewModel extends StateNotifier<ProgressSnapshot> {
  ProgressViewModel(this._repo) : super(_repo.read());

  final ProgressRepository _repo;

  Future<void> _refresh() async => state = _repo.read();

  Future<void> completeStep(String id) async {
    await _repo.markCompleted(id);
    await _repo.markReviewed('step:$id');
    await _refresh();
  }

  Future<void> markReviewed(String key) async {
    await _repo.markReviewed(key);
    await _refresh();
  }

  Future<void> toggleFavorite(String id) async {
    await _repo.toggleFavorite(id);
    await _refresh();
  }

  Future<void> setLastStep(String id) async {
    await _repo.setLastStep(id);
    await _refresh();
  }

  Future<void> toggleDaily(String id) async {
    await _repo.toggleDaily(id);
    await _refresh();
  }

  Future<void> reset() async {
    await _repo.reset();
    await _refresh();
  }
}

final StateNotifierProvider<ProgressViewModel, ProgressSnapshot> progressProvider =
    StateNotifierProvider<ProgressViewModel, ProgressSnapshot>(
  (Ref ref) => ProgressViewModel(ref.read(progressRepositoryProvider)),
);

/// ViewModel for user settings (theme, font size, reminders, snap threshold).
class SettingsViewModel extends StateNotifier<SettingsSnapshot> {
  SettingsViewModel(this._repo) : super(_repo.read());

  final SettingsRepository _repo;

  Future<void> update(SettingsSnapshot next) async {
    state = next;
    await _repo.write(next);
  }

  Future<bool> setReminders(bool on) async {
    final NotificationService svc = NotificationService.instance;
    if (on) {
      final bool granted = await svc.requestPermission();
      if (!granted) {
        await update(state.copyWith(reminders: false));
        return false;
      }
      await svc.scheduleDaily(hour: state.reminderHour, minute: state.reminderMinute);
    } else {
      await svc.cancelDaily();
    }
    await update(state.copyWith(reminders: on));
    return true;
  }

  Future<void> setReminderTime(int hour, int minute) async {
    await update(state.copyWith(reminderHour: hour, reminderMinute: minute));
    if (state.reminders) {
      await NotificationService.instance.scheduleDaily(hour: hour, minute: minute);
    }
  }
}

final StateNotifierProvider<SettingsViewModel, SettingsSnapshot> settingsProvider =
    StateNotifierProvider<SettingsViewModel, SettingsSnapshot>(
  (Ref ref) => SettingsViewModel(ref.read(settingsRepositoryProvider)),
);

/// Converts groups of raw strings to display text in page order, so a glossary
/// term is shown as «فارسی (English)» only at its first use in the page.
List<List<String>> displayGroups(ContentBundle content, List<List<String>> groups) {
  final PersianTextFilter filter = PersianTextFilter(content.glossaryMap);
  final TermTracker tracker = TermTracker();
  return groups
      .map((List<String> g) =>
          g.map((String s) => filter.toDisplay(s, tracker)).toList())
      .toList();
}
