// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

// Pure-Dart content models (no Flutter imports, easy to unit-test).

enum StepStatus { ready, needsReview, draft }

StepStatus parseStatus(String? value) {
  switch (value) {
    case 'ready':
      return StepStatus.ready;
    case 'needs_review':
      return StepStatus.needsReview;
    default:
      return StepStatus.draft;
  }
}

String statusLabel(StepStatus s) {
  switch (s) {
    case StepStatus.ready:
      return 'آماده';
    case StepStatus.needsReview:
      return 'نیازمند بازبینی';
    case StepStatus.draft:
      return 'پیش‌نویس';
  }
}

List<String> _strings(Object? v) =>
    (v as List<dynamic>? ?? <dynamic>[]).map((dynamic e) => e as String).toList();

class GlossaryTerm {
  const GlossaryTerm({
    required this.id,
    required this.fa,
    required this.en,
    required this.definitionFa,
  });

  factory GlossaryTerm.fromJson(Map<String, dynamic> j) => GlossaryTerm(
        id: j['id'] as String,
        fa: j['fa'] as String,
        en: j['en'] as String,
        definitionFa: j['definition_fa'] as String,
      );

  final String id;
  final String fa;
  final String en;
  final String definitionFa;
}

class SourceRef {
  const SourceRef({required this.id, this.edition});

  factory SourceRef.fromJson(Map<String, dynamic> j) =>
      SourceRef(id: j['id'] as String, edition: j['edition'] as String?);

  final String id;
  final String? edition;
}

class SourceItem {
  const SourceItem({
    required this.id,
    required this.name,
    required this.title,
    required this.kind,
    required this.note,
    this.edition,
  });

  factory SourceItem.fromJson(Map<String, dynamic> j) => SourceItem(
        id: j['id'] as String,
        name: j['name'] as String,
        title: j['title'] as String,
        kind: j['kind'] as String? ?? '',
        note: j['note'] as String? ?? '',
        edition: j['edition'] as String?,
      );

  final String id;
  final String name;
  final String title;
  final String kind;
  final String note;
  final String? edition;
}

class StepMedia {
  const StepMedia({required this.scene, required this.svg, required this.lottie});

  factory StepMedia.fromJson(Map<String, dynamic> j) => StepMedia(
        scene: j['scene'] as String,
        svg: j['svg'] as String? ?? '',
        lottie: j['lottie'] as String? ?? '',
      );

  final String scene;
  final String svg;
  final String lottie;
}

class HairStep {
  const HairStep({
    required this.id,
    required this.title,
    required this.textRaw,
    required this.level,
    required this.durationSec,
    required this.media,
    required this.angles,
    required this.tags,
    required this.terms,
    required this.keyPoints,
    required this.sources,
    required this.status,
  });

  factory HairStep.fromJson(Map<String, dynamic> j) => HairStep(
        id: j['id'] as String,
        title: j['title'] as String,
        textRaw: j['text_raw'] as String,
        level: j['level'] as String,
        durationSec: (j['duration_sec'] as num).toInt(),
        media: StepMedia.fromJson(j['media'] as Map<String, dynamic>),
        angles: (j['angles'] as List<dynamic>? ?? <dynamic>[])
            .map((dynamic e) => (e as num).toInt())
            .toList(),
        tags: _strings(j['tags']),
        terms: _strings(j['terms']),
        keyPoints: _strings(j['key_points']),
        sources: (j['sources'] as List<dynamic>? ?? <dynamic>[])
            .map((dynamic e) => SourceRef.fromJson(e as Map<String, dynamic>))
            .toList(),
        status: parseStatus(j['status'] as String?),
      );

  final String id;
  final String title;
  final String textRaw;
  final String level;
  final int durationSec;
  final StepMedia media;
  final List<int> angles;
  final List<String> tags;
  final List<String> terms;
  final List<String> keyPoints;
  final List<SourceRef> sources;
  final StepStatus status;
}

class Subcategory {
  const Subcategory({
    required this.id,
    required this.title,
    required this.description,
    required this.sectionSummary,
    required this.steps,
  });

  factory Subcategory.fromJson(Map<String, dynamic> j) => Subcategory(
        id: j['id'] as String,
        title: j['title'] as String,
        description: j['description'] as String? ?? '',
        sectionSummary: _strings(j['section_summary']),
        steps: (j['steps'] as List<dynamic>)
            .map((dynamic e) => HairStep.fromJson(e as Map<String, dynamic>))
            .toList(),
      );

  final String id;
  final String title;
  final String description;
  final List<String> sectionSummary;
  final List<HairStep> steps;
}

class Branch {
  const Branch({
    required this.id,
    required this.title,
    required this.subtitle,
    required this.accent,
    required this.sectionSummary,
    required this.subcategories,
    this.disclaimer,
  });

  factory Branch.fromJson(Map<String, dynamic> root) {
    final Map<String, dynamic> b = root['branch'] as Map<String, dynamic>;
    final String hex = (b['accent'] as String? ?? '#BE185D').replaceFirst('#', '');
    return Branch(
      id: b['id'] as String,
      title: b['title'] as String,
      subtitle: b['subtitle'] as String? ?? '',
      accent: int.parse('FF$hex', radix: 16),
      disclaimer: b['disclaimer'] as String?,
      sectionSummary: _strings(b['section_summary']),
      subcategories: (root['subcategories'] as List<dynamic>)
          .map((dynamic e) => Subcategory.fromJson(e as Map<String, dynamic>))
          .toList(),
    );
  }

  final String id;
  final String title;
  final String subtitle;
  final int accent;
  final String? disclaimer;
  final List<String> sectionSummary;
  final List<Subcategory> subcategories;

  List<HairStep> get allSteps =>
      subcategories.expand((Subcategory s) => s.steps).toList();
}

/// All loaded content.
class ContentBundle {
  const ContentBundle({
    required this.branches,
    required this.glossary,
    required this.sources,
    required this.sourcesNotice,
  });

  final List<Branch> branches;
  final List<GlossaryTerm> glossary;
  final List<SourceItem> sources;
  final String sourcesNotice;

  Map<String, GlossaryTerm> get glossaryMap =>
      <String, GlossaryTerm>{for (final GlossaryTerm t in glossary) t.id: t};

  Branch branchById(String id) => branches.firstWhere((Branch b) => b.id == id);

  SourceItem? sourceById(String id) {
    for (final SourceItem s in sources) {
      if (s.id == id) return s;
    }
    return null;
  }

  List<HairStep> get allSteps =>
      branches.expand((Branch b) => b.allSteps).toList();

  Branch branchOfStep(String stepId) => branches.firstWhere(
        (Branch b) => b.allSteps.any((HairStep s) => s.id == stepId),
      );

  HairStep? stepById(String id) {
    for (final HairStep s in allSteps) {
      if (s.id == id) return s;
    }
    return null;
  }
}
