// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'dart:convert';

import 'package:flutter/services.dart';

import '../core/constants.dart';
import 'models.dart';

/// Loads every content JSON from the bundled assets (fully offline).
class ContentRepository {
  ContentRepository({AssetBundle? bundle}) : _bundle = bundle ?? rootBundle;

  final AssetBundle _bundle;

  Future<Map<String, dynamic>> _readJson(String file) async {
    final String raw = await _bundle.loadString('${AppConstants.contentDir}$file');
    return jsonDecode(raw) as Map<String, dynamic>;
  }

  Future<ContentBundle> load() async {
    final List<Branch> branches = <Branch>[];
    for (final String file in AppConstants.branchFiles) {
      branches.add(Branch.fromJson(await _readJson(file)));
    }
    final Map<String, dynamic> glossary = await _readJson('glossary.json');
    final Map<String, dynamic> sources = await _readJson('sources.json');
    return ContentBundle(
      branches: branches,
      glossary: (glossary['terms'] as List<dynamic>)
          .map((dynamic e) => GlossaryTerm.fromJson(e as Map<String, dynamic>))
          .toList(),
      sources: (sources['sources'] as List<dynamic>)
          .map((dynamic e) => SourceItem.fromJson(e as Map<String, dynamic>))
          .toList(),
      sourcesNotice: sources['notice'] as String? ?? AppConstants.brandNotice,
    );
  }
}
