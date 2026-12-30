#!/usr/bin/env bash
# بررسی سبک سازگاری اسناد حافظه با واقعیت گیت — بدون وابستگی اضافه.
# اجرا: bash scripts/check_memory.sh   (خروج !=0 یعنی FAIL)
set -u
cd "$(dirname "$0")/.." || exit 2
fail=0

for f in SESSION-STATE.md AGENTS.md .memory/wiki/hot.md .memory/wiki/roadmap.md .memory/wiki/pitfalls.md .memory/wiki/index.md; do
  [ -f "$f" ] || { echo "MISSING: $f"; fail=1; }
done
[ $fail -eq 1 ] && { echo "MEMORY CHECK FAIL (missing files)"; exit 1; }

for k in PROJECT: SITE_PURPOSE: LAST_UPDATED: LAST_COMMIT: ACTIVE_BRANCH: STATUS:; do
  grep -q "^$k" SESSION-STATE.md || { echo "MISSING HEADER: $k"; fail=1; }
done

lc=$(awk -F': *' '/^LAST_COMMIT:/{print $2; exit}' SESSION-STATE.md | awk '{print $1}')
head=$(git rev-parse --short HEAD 2>/dev/null || echo none)
parent=$(git rev-parse --short HEAD^ 2>/dev/null || echo none)
if [ "$lc" = "$head" ]; then
  echo "OK LAST_COMMIT == HEAD ($lc)"
elif [ "$lc" = "$parent" ]; then
  echo "OK LAST_COMMIT == HEAD^ ($lc) — docs checkpoint commit on top"
else
  echo "FAIL LAST_COMMIT=$lc != HEAD=$head (parent $parent)"; fail=1
fi

ab=$(awk -F': *' '/^ACTIVE_BRANCH:/{print $2; exit}' SESSION-STATE.md | awk '{print $1}')
br=$(git branch --show-current 2>/dev/null || echo '')
if [ "$ab" = "$br" ]; then echo "OK branch $br"; else echo "WARN ACTIVE_BRANCH=$ab != current=$br"; fi

for spec in "SESSION-STATE.md 150" ".memory/wiki/hot.md 200"; do
  set -- $spec
  n=$(wc -l < "$1")
  if [ "$n" -gt "$2" ]; then echo "FAIL $1 lines=$n > $2"; fail=1; else echo "OK $1 lines=$n <= $2"; fi
done

[ $fail -eq 0 ] && echo "MEMORY CHECK PASS" || echo "MEMORY CHECK FAIL"
exit $fail
