// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:hive/hive.dart';

/// Immutable snapshot of the learner's progress.
class ProgressSnapshot {
  const ProgressSnapshot({
    this.completed = const <String>[],
    this.favorites = const <String>[],
    this.reviewed = const <String>[],
    this.lastStep,
    this.dailyDate = '',
    this.dailyDone = const <String>[],
  });

  final List<String> completed;
  final List<String> favorites;
  final List<String> reviewed;
  final String? lastStep;
  final String dailyDate;
  final List<String> dailyDone;
}

String todayKey([DateTime? now]) {
  final DateTime d = now ?? DateTime.now();
  final String m = d.month.toString().padLeft(2, '0');
  final String day = d.day.toString().padLeft(2, '0');
  return '${d.year}-$m-$day';
}

/// Hive-backed repository for completed steps, favourites, reviews and the
/// daily checklist. The box is injected so tests can use a temporary one.
class ProgressRepository {
  ProgressRepository(this._box);

  final Box<dynamic> _box;

  List<String> _list(String key) =>
      (_box.get(key, defaultValue: <dynamic>[]) as List<dynamic>)
          .map((dynamic e) => e as String)
          .toList();

  ProgressSnapshot read({DateTime? now}) {
    final String today = todayKey(now);
    final String storedDate = _box.get('dailyDate', defaultValue: '') as String;
    return ProgressSnapshot(
      completed: _list('completed'),
      favorites: _list('favorites'),
      reviewed: _list('reviewed'),
      lastStep: _box.get('lastStep') as String?,
      dailyDate: today,
      dailyDone: storedDate == today ? _list('dailyDone') : <String>[],
    );
  }

  Future<void> markCompleted(String stepId) async {
    final List<String> list = _list('completed');
    if (!list.contains(stepId)) {
      list.add(stepId);
      await _box.put('completed', list);
    }
  }

  Future<void> markReviewed(String key) async {
    final List<String> list = _list('reviewed');
    if (!list.contains(key)) {
      list.add(key);
      await _box.put('reviewed', list);
    }
  }

  Future<void> toggleFavorite(String stepId) async {
    final List<String> list = _list('favorites');
    if (!list.remove(stepId)) list.add(stepId);
    await _box.put('favorites', list);
  }

  Future<void> setLastStep(String stepId) => _box.put('lastStep', stepId);

  Future<void> toggleDaily(String taskId, {DateTime? now}) async {
    final String today = todayKey(now);
    final String storedDate = _box.get('dailyDate', defaultValue: '') as String;
    final List<String> list = storedDate == today ? _list('dailyDone') : <String>[];
    if (!list.remove(taskId)) list.add(taskId);
    await _box.put('dailyDate', today);
    await _box.put('dailyDone', list);
  }

  Future<void> reset() => _box.clear();
}

/// Persisted user settings.
class SettingsSnapshot {
  const SettingsSnapshot({
    this.dark = false,
    this.fontScale = 1.0,
    this.snapThreshold = 6.0,
    this.reminders = false,
    this.reminderHour = 20,
    this.reminderMinute = 0,
  });

  final bool dark;
  final double fontScale;
  final double snapThreshold;
  final bool reminders;
  final int reminderHour;
  final int reminderMinute;

  SettingsSnapshot copyWith({
    bool? dark,
    double? fontScale,
    double? snapThreshold,
    bool? reminders,
    int? reminderHour,
    int? reminderMinute,
  }) =>
      SettingsSnapshot(
        dark: dark ?? this.dark,
        fontScale: fontScale ?? this.fontScale,
        snapThreshold: snapThreshold ?? this.snapThreshold,
        reminders: reminders ?? this.reminders,
        reminderHour: reminderHour ?? this.reminderHour,
        reminderMinute: reminderMinute ?? this.reminderMinute,
      );
}

class SettingsRepository {
  SettingsRepository(this._box);

  final Box<dynamic> _box;

  SettingsSnapshot read() => SettingsSnapshot(
        dark: _box.get('dark', defaultValue: false) as bool,
        fontScale: (_box.get('fontScale', defaultValue: 1.0) as num).toDouble(),
        snapThreshold: (_box.get('snap', defaultValue: 6.0) as num).toDouble(),
        reminders: _box.get('reminders', defaultValue: false) as bool,
        reminderHour: _box.get('reminderHour', defaultValue: 20) as int,
        reminderMinute: _box.get('reminderMinute', defaultValue: 0) as int,
      );

  Future<void> write(SettingsSnapshot s) async {
    await _box.put('dark', s.dark);
    await _box.put('fontScale', s.fontScale);
    await _box.put('snap', s.snapThreshold);
    await _box.put('reminders', s.reminders);
    await _box.put('reminderHour', s.reminderHour);
    await _box.put('reminderMinute', s.reminderMinute);
  }
}
