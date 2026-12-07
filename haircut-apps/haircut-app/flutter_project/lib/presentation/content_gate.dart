// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../data/models.dart';
import 'providers.dart';

/// Waits for the bundled JSON content, then builds [builder].
class ContentGate extends ConsumerWidget {
  const ContentGate({super.key, required this.builder});

  final Widget Function(BuildContext context, ContentBundle content) builder;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final AsyncValue<ContentBundle> async = ref.watch(contentProvider);
    return async.when(
      data: (ContentBundle c) => builder(context, c),
      loading: () => const Center(child: CircularProgressIndicator()),
      error: (Object e, StackTrace s) => Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Text('بارگذاری محتوا ناموفق بود.\n$e', textAlign: TextAlign.center),
        ),
      ),
    );
  }
}

/// Shared page scaffold for pushed (non-tab) screens.
class SubPage extends StatelessWidget {
  const SubPage({super.key, required this.title, required this.child});

  final String title;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(title)),
      body: SafeArea(child: child),
    );
  }
}
