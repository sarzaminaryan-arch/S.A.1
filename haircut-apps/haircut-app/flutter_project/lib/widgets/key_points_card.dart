// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';

import '../core/constants.dart';
import '../core/rtl_utils.dart';
import '../l10n/app_strings.dart';

/// «نکات کلیدی این بخش» — shown at the end of every step, subcategory and branch.
class KeyPointsCard extends StatelessWidget {
  const KeyPointsCard({
    super.key,
    required this.points,
    required this.reviewed,
    required this.onReview,
    this.footer,
    this.accent = const Color(0xFFBE185D),
    this.showMedicalNote = false,
  });

  final List<String> points;
  final bool reviewed;
  final VoidCallback onReview;
  final String? footer;
  final Color accent;
  final bool showMedicalNote;

  @override
  Widget build(BuildContext context) {
    final TextTheme tt = Theme.of(context).textTheme;
    return Card(
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(24),
        side: BorderSide(color: withAlphaFraction(accent, 0.35)),
      ),
      child: Padding(
        padding: const EdgeInsets.all(18),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: <Widget>[
            Row(
              children: <Widget>[
                const Text('📌'),
                const SizedBox(width: 8),
                Text(
                  AppStrings.keyPointsTitle,
                  style: tt.titleMedium?.copyWith(color: accent, fontWeight: FontWeight.w700),
                ),
              ],
            ),
            const SizedBox(height: 10),
            for (final String p in points)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 4),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: <Widget>[
                    Padding(
                      padding: const EdgeInsetsDirectional.only(top: 10, end: 8),
                      child: Container(
                        width: 8,
                        height: 8,
                        decoration: BoxDecoration(color: accent, shape: BoxShape.circle),
                      ),
                    ),
                    Expanded(child: Text(p, style: tt.bodyMedium?.copyWith(height: 1.8))),
                  ],
                ),
              ),
            if (footer != null) ...<Widget>[
              const SizedBox(height: 8),
              Text(footer!, style: tt.bodySmall),
            ],
            if (showMedicalNote) ...<Widget>[
              const SizedBox(height: 10),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: const Color(0xFFE8F5E9),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: const Text(
                  AppConstants.medicalDisclaimer,
                  style: TextStyle(fontSize: 12, color: Color(0xFF1B5E20), height: 1.7),
                ),
              ),
            ],
            const SizedBox(height: 14),
            SizedBox(
              width: double.infinity,
              child: FilledButton(
                style: FilledButton.styleFrom(
                  backgroundColor: accent,
                  disabledBackgroundColor: const Color(0xFF2E7D32),
                  disabledForegroundColor: Colors.white,
                ),
                onPressed: reviewed ? null : onReview,
                child: Text(reviewed ? '✓ ${AppStrings.reviewedDone}' : AppStrings.reviewed),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
