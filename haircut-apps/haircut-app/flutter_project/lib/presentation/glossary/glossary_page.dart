// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';

import '../../core/persian_text_filter.dart';
import '../../data/models.dart';
import '../../l10n/app_strings.dart';
import '../content_gate.dart';

/// Searchable glossary (Persian and English).
class GlossaryPage extends StatefulWidget {
  const GlossaryPage({super.key});

  @override
  State<GlossaryPage> createState() => _GlossaryPageState();
}

/// Filters [terms] by a Persian or English query. Exposed for unit tests.
List<GlossaryTerm> filterGlossary(List<GlossaryTerm> terms, String query) {
  final String q = PersianTextFilter.normalizeLetters(query.trim()).toLowerCase();
  if (q.isEmpty) return terms;
  return terms
      .where((GlossaryTerm t) =>
          t.fa.contains(q) ||
          t.en.toLowerCase().contains(q) ||
          t.definitionFa.contains(q))
      .toList();
}

class _GlossaryPageState extends State<GlossaryPage> {
  String _q = '';

  @override
  Widget build(BuildContext context) {
    final TextTheme tt = Theme.of(context).textTheme;
    return SubPage(
      title: AppStrings.glossary,
      child: ContentGate(
        builder: (BuildContext context, ContentBundle content) {
          final List<GlossaryTerm> list = filterGlossary(content.glossary, _q);
          return ListView(
            padding: const EdgeInsets.all(16),
            children: <Widget>[
              TextField(
                onChanged: (String v) => setState(() => _q = v),
                decoration: InputDecoration(
                  hintText: 'جست‌وجو (فارسی یا English)',
                  prefixIcon: const Icon(Icons.search_rounded),
                  border: OutlineInputBorder(borderRadius: BorderRadius.circular(16)),
                ),
              ),
              const SizedBox(height: 8),
              Text('${PersianTextFilter.plain(list.length)} اصطلاح', style: tt.bodySmall),
              const SizedBox(height: 8),
              for (final GlossaryTerm t in list)
                Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: Card(
                    child: Padding(
                      padding: const EdgeInsets.all(14),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: <Widget>[
                          Text(
                            '${t.fa} ($kLri${t.en}$kPdi)',
                            style: tt.titleSmall?.copyWith(fontWeight: FontWeight.w700),
                          ),
                          const SizedBox(height: 4),
                          Text(PersianTextFilter.plain(t.definitionFa), style: tt.bodyMedium?.copyWith(height: 1.8)),
                        ],
                      ),
                    ),
                  ),
                ),
              if (list.isEmpty) const Text('موردی پیدا نشد.'),
            ],
          );
        },
      ),
    );
  }
}
