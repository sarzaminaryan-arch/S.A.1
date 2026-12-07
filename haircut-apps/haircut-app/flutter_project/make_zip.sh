#!/usr/bin/env bash
# © 2026 mohamadrezalak · laxpartem. All rights reserved.
# WomenHaircut — see LICENSE for terms.
#
# Builds WomenHaircut_Project.zip from the project root.
# Usage: bash make_zip.sh
set -euo pipefail
cd "$(dirname "$0")"
OUT="../WomenHaircut_Project.zip"
rm -f "$OUT"
zip -r "$OUT" . \
  -x "*.DS_Store" \
  -x "build/*" ".dart_tool/*" "android/*" \
  -x "*.jks" "*.keystore" "key.properties" "local.properties"
echo "Created $OUT"
unzip -l "$OUT" | tail -n 3
