// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter_test/flutter_test.dart';
import 'package:womenhaircut/domain/usecases/snap_angle.dart';

void main() {
  group('snapAngle', () {
    test('snaps to 0, 45, 90 and 135 inside the threshold', () {
      expect(snapAngle(3, threshold: 6), 0);
      expect(snapAngle(41, threshold: 6), 45);
      expect(snapAngle(94, threshold: 6), 90);
      expect(snapAngle(139, threshold: 6), 135);
    });

    test('keeps free angles outside the threshold', () {
      expect(snapAngle(60, threshold: 6), 60);
      expect(snapAngle(112.5, threshold: 6), 112.5);
    });

    test('threshold is configurable', () {
      expect(snapAngle(52, threshold: 3), 52);
      expect(snapAngle(52, threshold: 8), 45);
      expect(snapAngle(10, threshold: 0), 10);
    });

    test('isStandardAngle detects exact standard angles only', () {
      expect(isStandardAngle(45), isTrue);
      expect(isStandardAngle(45.4), isFalse);
    });
  });

  group('pointToAngle', () {
    test('uses atan2 and counter-clockwise degrees from +x', () {
      expect(pointToAngle(10, 0), closeTo(0, 0.001));
      expect(pointToAngle(10, 10), closeTo(45, 0.001));
      expect(pointToAngle(0, 10), closeTo(90, 0.001));
      expect(pointToAngle(-10, 10), closeTo(135, 0.001));
    });

    test('clamps touches below the baseline to 0 or 180', () {
      expect(pointToAngle(10, -5), 0);
      expect(pointToAngle(-10, -5), 180);
    });
  });
}
