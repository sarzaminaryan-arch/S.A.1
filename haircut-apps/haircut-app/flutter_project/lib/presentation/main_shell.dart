// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'package:flutter/material.dart';

import '../l10n/app_strings.dart';
import 'branch/branch_page.dart';
import 'content_gate.dart';
import 'home/home_page.dart';
import 'progress/progress_page.dart';
import 'settings/settings_page.dart';

/// Bottom navigation with five tabs:
/// خانه | کوتاهی مو | بهداشت مو | آرایش و سلامت مو (two sub-tabs) | پیشرفت من
class MainShell extends StatefulWidget {
  const MainShell({super.key});

  @override
  State<MainShell> createState() => _MainShellState();
}

class _MainShellState extends State<MainShell> {
  int _index = 0;
  String _acSub = 'styling';

  void openTab(int index, {String? acSub}) {
    setState(() {
      _index = index;
      if (acSub != null) _acSub = acSub;
    });
  }

  static const List<String> _titles = <String>[
    AppStrings.home,
    AppStrings.cutting,
    AppStrings.hygiene,
    AppStrings.acHealth,
    AppStrings.myProgress,
  ];

  Widget _body() {
    switch (_index) {
      case 0:
        return HomePage(onOpenTab: openTab);
      case 1:
        return const BranchPage(branchId: 'cutting', key: ValueKey<String>('cutting'));
      case 2:
        return const BranchPage(branchId: 'hygiene', key: ValueKey<String>('hygiene'));
      case 3:
        return Column(
          children: <Widget>[
            Padding(
              padding: const EdgeInsets.all(12),
              child: SegmentedButton<String>(
                showSelectedIcon: false,
                segments: const <ButtonSegment<String>>[
                  ButtonSegment<String>(value: 'styling', label: Text(AppStrings.styling)),
                  ButtonSegment<String>(value: 'health', label: Text(AppStrings.health)),
                ],
                selected: <String>{_acSub},
                onSelectionChanged: (Set<String> s) => setState(() => _acSub = s.first),
              ),
            ),
            Expanded(child: BranchPage(branchId: _acSub, key: ValueKey<String>(_acSub))),
          ],
        );
      default:
        return const ProgressPage();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(_titles[_index]),
        actions: <Widget>[
          IconButton(
            tooltip: AppStrings.settings,
            icon: const Icon(Icons.settings_rounded),
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute<void>(builder: (BuildContext _) => const SettingsPage()),
            ),
          ),
        ],
      ),
      body: ContentGate(builder: (BuildContext context, _) => _body()),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _index,
        onDestinationSelected: (int i) => setState(() => _index = i),
        destinations: const <NavigationDestination>[
          NavigationDestination(icon: Icon(Icons.home_outlined), selectedIcon: Icon(Icons.home_rounded), label: AppStrings.home),
          NavigationDestination(icon: Icon(Icons.content_cut_rounded), label: AppStrings.cutting),
          NavigationDestination(icon: Icon(Icons.clean_hands_outlined), selectedIcon: Icon(Icons.clean_hands_rounded), label: AppStrings.hygiene),
          NavigationDestination(icon: Icon(Icons.spa_outlined), selectedIcon: Icon(Icons.spa_rounded), label: AppStrings.acHealthShort),
          NavigationDestination(icon: Icon(Icons.emoji_events_outlined), selectedIcon: Icon(Icons.emoji_events_rounded), label: AppStrings.myProgress),
        ],
      ),
    );
  }
}
