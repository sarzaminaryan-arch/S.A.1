// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';

import '../../core/persian_text_filter.dart';
import '../../data/models.dart';
import '../../l10n/app_strings.dart';
import '../content_gate.dart';

/// «منابع علمی»: lists every source referenced by the content.
class SourcesPage extends StatelessWidget {
  const SourcesPage({super.key});

  @override
  Widget build(BuildContext context) {
    final TextTheme tt = Theme.of(context).textTheme;
    return SubPage(
      title: AppStrings.sources,
      child: ContentGate(
        builder: (BuildContext context, ContentBundle content) {
          return ListView(
            padding: const EdgeInsets.all(16),
            children: <Widget>[
              Container(
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: const Color(0xFFFFFBEB),
                  borderRadius: BorderRadius.circular(16),
                ),
                child: Text(
                  content.sourcesNotice,
                  style: const TextStyle(fontSize: 12, height: 1.8, color: Color(0xFF78350F)),
                ),
              ),
              const SizedBox(height: 12),
              for (final SourceItem s in content.sources)
                Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: Card(
                    child: Padding(
                      padding: const EdgeInsets.all(14),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: <Widget>[
                          Text(
                            '$kLri${s.title}$kPdi',
                            style: tt.titleSmall?.copyWith(fontWeight: FontWeight.w700),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            '${s.name}${s.edition != null ? ' — ${s.edition}' : ''}',
                            style: tt.bodySmall,
                          ),
                          const SizedBox(height: 4),
                          Text(s.note, style: tt.bodySmall),
                        ],
                      ),
                    ),
                  ),
                ),
              const SizedBox(height: 8),
              Text(
                'همه متن‌ها بازنویسی و خلاصه‌شده‌اند. تصاویر و انیمیشن‌ها اورجینال و برداری‌اند.',
                style: tt.bodySmall?.copyWith(height: 1.8),
              ),
            ],
          );
        },
      ),
    );
  }
}
