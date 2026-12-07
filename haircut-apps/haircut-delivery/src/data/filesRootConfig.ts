import type { FileEntry } from "./types";

export const rootConfig: FileEntry[] = [
  {
    path: "pubspec.yaml",
    lang: "yaml",
    content: `name: womenhaircut
description: >-
  کوتاهی مو بانوان — WomenHaircut. آموزش مرحله‌به‌مرحله کوتاهی مو، بهداشت مو،
  آرایش و استایلینگ و سلامت مو، آفلاین و با زبان فارسی.
  توسعه‌دهنده: mohamadrezalak — تحت نظارت تیم طراحی و توسعه laxpartem —
  به درخواست خانم حسن پور.
maintainer: mohamadrezalak <mohamadrezalak@users.noreply.github.com>
publish_to: "none"
version: 1.0.0+1

environment:
  sdk: ">=3.4.0 <4.0.0"

dependencies:
  flutter:
    sdk: flutter
  flutter_localizations:
    sdk: flutter
  flutter_riverpod: 2.6.1
  hive: 2.2.3
  hive_flutter: 1.1.0
  path_provider: 2.1.5
  flutter_local_notifications: 18.0.1
  flutter_svg: 2.0.16
  lottie: 3.1.3
  shared_preferences: 2.3.4
  intl: 0.19.0
  cupertino_icons: 1.0.8

dev_dependencies:
  flutter_test:
    sdk: flutter
  flutter_lints: 5.0.0
  hive_generator: 2.0.1
  build_runner: 2.4.13

flutter:
  uses-material-design: true

  assets:
    - assets/content/
    - assets/images/
    - assets/images/hair_cutting/
    - assets/images/hair_hygiene/
    - assets/images/hair_styling/
    - assets/images/hair_health/
    - assets/animations/

  fonts:
    - family: Vazirmatn
      fonts:
        - asset: assets/fonts/Vazirmatn-Regular.ttf
          weight: 400
        - asset: assets/fonts/Vazirmatn-SemiBold.ttf
          weight: 600
        - asset: assets/fonts/Vazirmatn-Bold.ttf
          weight: 700
        - asset: assets/fonts/Vazirmatn-ExtraBold.ttf
          weight: 800
`,
  },
  {
    path: "analysis_options.yaml",
    lang: "yaml",
    content: `include: package:flutter_lints/flutter.yaml

analyzer:
  exclude:
    - build/**
  errors:
    unused_import: warning

linter:
  rules:
    prefer_single_quotes: true
    always_declare_return_types: true
    avoid_empty_else: true
    avoid_print: true
    prefer_const_constructors: true
    prefer_final_locals: true
    sized_box_for_whitespace: true
    sort_child_properties_last: true
    use_build_context_synchronously: true
`,
  },
  {
    path: ".gitignore",
    lang: "text",
    content: `# Dart / Flutter
.dart_tool/
.packages
build/
.flutter-plugins
.flutter-plugins-dependencies
pubspec.lock

# IDE
.idea/
*.iml
.vscode/

# Android
android/.gradle/
android/app/debug/
android/app/profile/
android/app/release/
*.apk
*.aab

# Secrets — هیچ کلید یا رمزی نباید وارد مخزن شود
key.properties
*.jks
*.keystore
local.properties

# سیستم
.DS_Store
*.log
`,
  },
  {
    path: ".github/workflows/android-build.yml",
    lang: "yaml",
    content: `name: Android Build

on:
  push:
    branches: [main]
    tags: ["v*"]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    permissions:
      contents: read

    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Setup Java
        uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: "17"

      - name: Setup Flutter
        uses: subosito/flutter-action@v2
        with:
          channel: stable
          cache: true

      - name: Flutter version
        run: flutter --version

      - name: Pub get
        run: flutter pub get

      - name: Analyze
        run: flutter analyze

      - name: Test
        run: flutter test

      - name: Prepare Android platform if missing
        run: |
          if [ ! -d android ]; then
            flutter create --platforms=android --org com.laxpartem --project-name womenhaircut .
          fi

      - name: Configure signing from Secrets (optional)
        env:
          ANDROID_KEYSTORE_BASE64: \${{ secrets.ANDROID_KEYSTORE_BASE64 }}
          ANDROID_KEYSTORE_PASSWORD: \${{ secrets.ANDROID_KEYSTORE_PASSWORD }}
          ANDROID_KEY_ALIAS: \${{ secrets.ANDROID_KEY_ALIAS }}
          ANDROID_KEY_PASSWORD: \${{ secrets.ANDROID_KEY_PASSWORD }}
        run: |
          if [ -n "$ANDROID_KEYSTORE_BASE64" ]; then
            echo "$ANDROID_KEYSTORE_BASE64" | base64 -d > android/upload-keystore.jks
            cat > android/key.properties <<EOF
          storePassword=$ANDROID_KEYSTORE_PASSWORD
          keyPassword=$ANDROID_KEYSTORE_PASSWORD
          keyAlias=$ANDROID_KEY_ALIAS
          storeFile=../upload-keystore.jks
          EOF
            echo "Release signing configured from Secrets."
          else
            echo "::warning::Secrets تنظیم نشده است؛ خروجی Debug/Unsigned ساخته می‌شود."
          fi

      - name: Build APK
        run: |
          if [ -f android/key.properties ]; then
            flutter build apk --release
          else
            flutter build apk --debug
          fi

      - name: Build App Bundle
        run: |
          if [ -f android/key.properties ]; then
            flutter build appbundle --release
          else
            echo "::warning::AAB فقط با Secrets امضا می‌شود؛ از رد شدن Build جلوگیری شد."
          fi

      - name: Checksums (SHA-256)
        run: |
          mkdir -p dist
          find build -name "*.apk" -o -name "*.aab" | while read -r f; do
            cp "$f" dist/
          done
          cd dist
          sha256sum * > checksums.txt || true
          cat checksums.txt

      - name: Upload artifacts
        uses: actions/upload-artifact@v4
        with:
          name: womenhaircut-build
          path: dist/
          if-no-files-found: warn

      - name: Upload checksums
        uses: actions/upload-artifact@v4
        with:
          name: checksums
          path: dist/checksums.txt
          if-no-files-found: warn
`,
  },
  {
    path: "make_zip.sh",
    lang: "bash",
    content: `#!/usr/bin/env bash
# © 2026 mohamadrezalak · laxpartem. All rights reserved.
# WomenHaircut — see LICENSE for terms.
#
# ساخت فایل WomenHaircut_Project.zip از فایل‌های پروژه.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
OUT="$ROOT/WomenHaircut_Project.zip"

command -v zip >/dev/null 2>&1 || { echo "zip نصب نیست"; exit 1; }

rm -f "$OUT"

zip -r "$OUT" \\
  README.md \\
  GITHUB_AGENT_TASK.md \\
  CONTENT_REVIEW.md \\
  LICENSE \\
  LICENSE-CONTENT.md \\
  THIRD_PARTY_LICENSES.md \\
  NOTICE \\
  CREDITS.md \\
  SIGNATURE.md \\
  pubspec.yaml \\
  analysis_options.yaml \\
  .gitignore \\
  make_zip.sh \\
  .github \\
  lib \\
  assets \\
  test \\
  docs

echo "ساخته شد: $OUT"
sha256sum "$OUT"
`,
  },
  {
    path: "assets/fonts/OFL.txt",
    lang: "text",
    content: `Copyright 2022 The Vazirmatn Project Authors (https://github.com/rastikerdar/vazirmatn)

This Font Software is licensed under the SIL Open Font License, Version 1.1.
This license is available with a FAQ at: https://openfontlicense.org

-----------------------------------------------------------
SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007
-----------------------------------------------------------

PREAMBLE
The goals of the Open Font License (OFL) are to stimulate worldwide
development of collaborative font projects, to support the font creation
efforts of academic and linguistic communities, and to provide a free and
open framework in which fonts may be shared and improved in partnership
with others.

The OFL allows the licensed fonts to be used, studied, modified and
redistributed freely as long as they are not sold by themselves. The
fonts, including any derivative works, can be bundled, embedded,
redistributed and/or sold with any software provided that any reserved
names are not used by derivative works. The fonts and derivatives,
however, cannot be released under any other type of license. The
requirement for fonts to remain under this license does not apply
to any document created using the fonts or their derivatives.

DEFINITIONS
"Font Software" refers to the set of files released by the Copyright
Holder(s) under this license and clearly marked as such. This may
include source files, build scripts and documentation.

"Reserved Font Name" refers to any names specified as such after the
copyright statement(s).

"Original Version" refers to the collection of Font Software components as
distributed by the Copyright Holder(s).

"Modified Version" refers to any derivative made by adding to, deleting,
or substituting -- in part or in whole -- any of the components of the
Original Version, by changing formats or by porting the Font Software to a
new environment.

"Author" refers to any designer, engineer, programmer, technical writer
or other person who contributed to the Font Software.

PERMISSION & CONDITIONS
Permission is hereby granted, free of charge, to any person obtaining
a copy of the Font Software, to use, study, copy, merge, embed, modify,
redistribute, and sell modified and unmodified copies of the Font
Software, subject to the following conditions:

1) Neither the Font Software nor any of its individual components,
in Original or Modified Versions, may be sold by itself.

2) Original or Modified Versions of the Font Software may be bundled,
redistributed and/or sold with any software, provided that each copy
contains the above copyright notice and this license. These can be
included either as stand-alone text files, human-readable headers or
in the appropriate machine-readable metadata fields within text or
binary files as long as those fields can be easily viewed by the user.

3) No Modified Version of the Font Software may use the Reserved Font
Name(s) unless explicit written permission is granted by the corresponding
Copyright Holder. This restriction only applies to the primary font name as
presented to the users.

4) The name(s) of the Copyright Holder(s) or the Author(s) of the Font
Software shall not be used to promote, endorse or advertise any
Modified Version, except to acknowledge the contribution(s) of the
Copyright Holder(s) and the Author(s) or with their explicit written
permission.

5) The Font Software, modified or unmodified, in part or in whole,
must be distributed entirely under this license, and must not be
distributed under any other license. The requirement for fonts to
remain under this license does not apply to any document created
using the Font Software.

TERMINATION
This license becomes null and void if any of the above conditions are
not met.

DISCLAIMER
THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT
OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL THE
COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL
DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM
OTHER DEALINGS IN THE FONT SOFTWARE.
`,
  },
];
