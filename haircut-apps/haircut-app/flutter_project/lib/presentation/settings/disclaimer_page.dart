// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';

import '../../core/constants.dart';
import '../../l10n/app_strings.dart';
import '../content_gate.dart';

/// Educational disclaimer (also reachable from Settings and About).
class DisclaimerPage extends StatelessWidget {
  const DisclaimerPage({super.key});

  @override
  Widget build(BuildContext context) {
    final TextTheme tt = Theme.of(context).textTheme;
    return SubPage(
      title: AppStrings.disclaimer,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: <Widget>[
          Container(
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: const Color(0xFFE8F5E9),
              borderRadius: BorderRadius.circular(16),
            ),
            child: const Text(
              AppConstants.medicalDisclaimer,
              style: TextStyle(fontWeight: FontWeight.w700, color: Color(0xFF1B5E20), height: 1.9),
            ),
          ),
          const SizedBox(height: 12),
          Text(
            'هیچ دارو، مکمل با دوز مشخص یا درمان بیماری پوست و مو در این برنامه تجویز نمی‌شود. '
            'در موارد ریزش شدید، خارش، قرمزی یا مشکلات پوستی، مراجعه به پزشک متخصص ضروری است.',
            style: tt.bodyMedium?.copyWith(height: 2),
          ),
          const SizedBox(height: 12),
          Text(
            'ابزار تیز مانند قیچی و تیغ را فقط پس از آموزش و با رعایت نکات ایمنی به‌کار ببرید. '
            'تمرین ابتدا روی مانکن توصیه می‌شود.',
            style: tt.bodyMedium?.copyWith(height: 2),
          ),
          const SizedBox(height: 12),
          Text(
            'نام‌های تجاری ذکرشده فقط به‌عنوان منبع آمده‌اند و هیچ محصولی تبلیغ نمی‌شود. '
            'محتوا خلاصه و بازنویسی‌شده است و ادعای تأیید رسمی ندارد.',
            style: tt.bodyMedium?.copyWith(height: 2),
          ),
        ],
      ),
    );
  }
}
