#!/bin/bash
# کنترل یک شهرستان پس از ادغام متن نسخهٔ ۳: ساخت، فیلتر، فا_لینت، پروز_گارد
# usage: v3_qc.sh <slug> <wp_id>  — در اولین خطا متوقف می‌شود
set -u
cd /home/user/S.A.1/tools/wp-agent/replace_src || exit 1
python3 v3_apply.py "$1" >/dev/null || { echo "APPLY FAILED $1"; exit 1; }
python3 county_page.py "$1" | tail -1 | grep -q "^OK" || { echo "BUILD FAILED $1"; exit 1; }
D=/home/user/S.A.1/tools/wp-agent/outbox/20261117-replace-$1
H=$(ls $D/*.html | head -1); M=${H%.html}.meta.json
cd /home/user/S.A.1
python3 tools/wp-agent/selected_template_filter.py --html "$H" --meta "$M" 2>&1 | grep -a "^## \|\[FAIL\]" | cut -c1-240
python3 tools/wp-agent/replace_src/fa_lint.py "$H" --quiet | tail -1
python3 tools/wp-agent/prose_guard.py "$H" | python3 -c "import json,sys;o=json.load(sys.stdin);print('prose_guard', 'ok' if o['ok'] else o['problems'], 'words', o['metrics']['words'])"
