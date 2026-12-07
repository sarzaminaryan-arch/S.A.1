// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:hive/hive.dart';
import 'package:womenhaircut/data/progress_repository.dart';

void main() {
  late Directory dir;
  late Box<dynamic> box;
  late ProgressRepository repo;

  setUp(() async {
    dir = Directory.systemTemp.createTempSync('wh_hive_');
    Hive.init(dir.path);
    box = await Hive.openBox<dynamic>('progress_test');
    repo = ProgressRepository(box);
  });

  tearDown(() async {
    await box.deleteFromDisk();
    await Hive.close();
    if (dir.existsSync()) dir.deleteSync(recursive: true);
  });

  test('marks steps completed once (no duplicates)', () async {
    await repo.markCompleted('c_tools');
    await repo.markCompleted('c_tools');
    expect(repo.read().completed, <String>['c_tools']);
  });

  test('toggles favourites on and off', () async {
    await repo.toggleFavorite('c_angle');
    expect(repo.read().favorites, contains('c_angle'));
    await repo.toggleFavorite('c_angle');
    expect(repo.read().favorites, isEmpty);
  });

  test('stores reviewed keys and last step', () async {
    await repo.markReviewed('sub:cutting_basics');
    await repo.setLastStep('c_grip');
    final ProgressSnapshot s = repo.read();
    expect(s.reviewed, contains('sub:cutting_basics'));
    expect(s.lastStep, 'c_grip');
  });

  test('daily checklist resets on a new day', () async {
    final DateTime day1 = DateTime(2026, 1, 10);
    final DateTime day2 = DateTime(2026, 1, 11);
    await repo.toggleDaily('wash', now: day1);
    expect(repo.read(now: day1).dailyDone, <String>['wash']);
    expect(repo.read(now: day2).dailyDone, isEmpty);
    await repo.toggleDaily('comb', now: day2);
    expect(repo.read(now: day2).dailyDone, <String>['comb']);
  });

  test('reset clears everything', () async {
    await repo.markCompleted('a');
    await repo.toggleFavorite('a');
    await repo.reset();
    final ProgressSnapshot s = repo.read();
    expect(s.completed, isEmpty);
    expect(s.favorites, isEmpty);
  });
}
