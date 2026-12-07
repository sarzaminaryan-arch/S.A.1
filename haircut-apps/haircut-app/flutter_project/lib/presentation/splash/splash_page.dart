// © 2026 mohamadrezalak · laxpartem. All rights reserved.
// WomenHaircut — see LICENSE for terms.

import 'dart:async';

import 'package:flutter/material.dart';

import '../../core/constants.dart';
import '../main_shell.dart';

/// Simple splash: app name and a small, unobtrusive credit at the bottom.
class SplashPage extends StatefulWidget {
  const SplashPage({super.key});

  @override
  State<SplashPage> createState() => _SplashPageState();
}

class _SplashPageState extends State<SplashPage> {
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    _timer = Timer(const Duration(milliseconds: 1500), () {
      if (!mounted) return;
      Navigator.of(context).pushReplacement(
        MaterialPageRoute<void>(builder: (BuildContext _) => const MainShell()),
      );
    });
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        width: double.infinity,
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: <Color>[Color(0xFFE11D48), Color(0xFFDB2777), Color(0xFFA21CAF)],
          ),
        ),
        child: SafeArea(
          child: Column(
            children: <Widget>[
              const Spacer(),
              Container(
                width: 96,
                height: 96,
                alignment: Alignment.center,
                decoration: BoxDecoration(
                  color: const Color(0x33FFFFFF),
                  borderRadius: BorderRadius.circular(28),
                ),
                child: const Text('✂️', style: TextStyle(fontSize: 48)),
              ),
              const SizedBox(height: 20),
              const Text(
                AppConstants.appNameFa,
                style: TextStyle(color: Colors.white, fontSize: 30, fontWeight: FontWeight.w700),
              ),
              const SizedBox(height: 8),
              const Text(
                'آموزش، بهداشت، آرایش و سلامت مو',
                style: TextStyle(color: Color(0xE6FFFFFF), fontSize: 14),
              ),
              const Spacer(),
              Padding(
                padding: const EdgeInsets.fromLTRB(24, 0, 24, 16),
                child: Text(
                  '${AppConstants.aboutLines[1]} · ${AppConstants.aboutLines[2]}',
                  textAlign: TextAlign.center,
                  style: const TextStyle(color: Color(0xCCFFFFFF), fontSize: 10, height: 1.6),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
