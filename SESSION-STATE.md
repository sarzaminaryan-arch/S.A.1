# SESSION-STATE — اتاق فرمان (Command Room)

PROJECT: S.A.1 — سایت مقالات رنکینگ/تحلیلی ایران (سرزمین آریان)
SITE_PURPOSE: ۱۰۰ مقالهٔ رقابتی تحلیلی RNK-001..100 با خروجی آمادهٔ انتشار وردپرس؛ هر عدد فقط از دادهٔ مخزن، صفر عدد ساختگی.
LAST_UPDATED: 2026-12-30T00:29:50Z
LAST_COMMIT: df7a2d9
ACTIVE_BRANCH: arena/6a4acf20-s-a-1
STATUS: COMPLETE_100_ARTICLES_READY_FOR_PUBLISH
CURRENT_STAGE: PUBLICATION_AND_LIVE_QA_PENDING
NEXT_ACTION: انتشار ۱۰۰ مقاله توسط کاربر؛ پس از نصب قالب ۲.۵۵.۴۰، QA زندهٔ بصری
BLOCKERS: نصب قالب توسط کاربر (برای QA زنده) — چیز دیگری مسدود نیست

## Quick Context (۵ بولت)

- **سایت چیست:** مخزن S.A.1 — قالب فرزند وردپرس + ابزارها + ۱۰۰ مقالهٔ رنکینگ تحلیلی ایران (RNK-001..100) در ۱۰ بچ.
- **هدف:** انتشار ۱۰۰ مقالهٔ سئومحور آمادهٔ وردپرس (هر مقاله: article.json + تصاویر WebP چهارسایز + اسکیما)؛ داده فقط از مخزن (`irangeo/`، `content-catalog/`).
- **وضعیت تولید:** هر ۱۰۰ مقاله کامل است؛ هر ۱۰ بچ 12/12 PASS (ANTI_DUP بچ ۹ ≤۹، بچ ۱۰ ≤۶) و در پوشهٔ درایو تحویل شده‌اند.
- **محل خروجی نهایی:** پوشهٔ «۱۰۰ مقاله رنکینگ» `1ruHWgKk6zyffAobVMrpwuY5Dv0RIPVo_` (عمومی) — CSV نهایی v11: https://drive.google.com/file/d/1mMfIsycqAqmGsZsmiwNm76R3LuGyk5qC/view
- **کار باز:** فقط انتشار توسط کاربر + QA زندهٔ قالب ۲.۵۵.۴۰ پس از نصب. هیچ بچ جدید (RNK-101+) بدون دستور صریح کاربر شروع نشود.

```mermaid
flowchart LR
  A["RNK-001..100<br/>۱۰۰ مقاله ✅"] --> B["بچ‌های ۱ تا ۱۰ تحویل درایو ✅"]
  B --> C["انتشار توسط کاربر 🚧"]
  C --> D["QA زندهٔ قالب ۲.۵۵.۴۰ ⛔ در انتظار نصب کاربر"]
  A -. "CSV نهایی v11" .-> B
```

## جدول بچ‌ها (آرشیو تحویل — همه ✅ 12/12 PASS)

| بچ | بازه | ZIP درایو (file id) | حجم | CSV |
|---|---|---|---|---|
| ۰۱ | 001–010 | `13M57AYbXFrGuy-qmbDEJ6n41wPRyp0zj` | 628,956 B | v6 یکپارچه |
| ۰۲ | 011–020 | `1DXy451kPyl5IZtwC5niTQdRvpvr06vzq` | 671,388 B | 〃 |
| ۰۳ | 021–030 | `1GVIL-a1KNDnBVP8n7UP7ulHhQ3bNLflc` | 644,233 B | 〃 |
| ۰۴ | 031–040 | `1bi0qMv1qEejgR9e9Z1ohc3yyARlxjEOB` + `1-j0MZeUx2PNusWmG0DY1cDW40WkgqQ86` | 317,490 + 297,841 B | v4 |
| ۰۵ | 041–050 | `1j9vNf71X1rfCmd4a7_SOV6IC9hGjOHru` + `1e0ivQJYT6tbwT_cGQXNXH6XvYMrpRlta` | 322,307 + 297,046 B | v5 |
| ۰۶ | 051–060 | `1yrF90Hf3C7EZnRw7cWPrl3UFhg9yLSlL` | 573,405 B | v7 |
| ۰۷ | 061–070 | `1UE-sqKXSxoxMbAdux9lKMEn6moos_ste` | 609,178 B | v8 |
| ۰۸ | 071–080 | `1RZEZewuFjpwEjnZ6sMDwJXxtcJx_ygON` | 603,696 B | v9 |
| ۰۹ | 081–090 | `1onD4SPfi9wRKNHZCn0CFaFgjvSj8WHmA` | 708,560 B | v10 |
| ۱۰ | 091–100 | `1Ehqk0S4tOW1JDzHof2UoPXUVLAM1oL1Y` | 651,846 B | v11 |

- واژه‌ها/ANTI_DUP بچ ۹ و ۱۰ + نکته‌های صادقانهٔ هر بچ در کامیت‌های `d9643f7` و `9194f4a` و همین جدول خلاصه شده‌اند؛ برای جزئیات به git log همان بچ مراجعه شود (اینجا کپی نمی‌شود).
- CSV یکپارچهٔ v6 (بچ‌های ۱–۵): `1p4eCc-YPi_KMK-iOvOJhWA7N_i1f79OM`. قالب مرجع ساخت (اگر روزی بچ تازه‌ای خواسته شود): بچ ۱۰ — `tools/ranking-articles/build_batch10.py` + `batch10_prose_a..e.py` + `assets-batch10/`؛ خروجی محلی (gitignore): `deliverables/rnk-batchNN/`.

## ۱۰ تلهٔ ممنوعه (خلاصه — جزئیات: `.memory/wiki/pitfalls.md`)

1. JSON ایران‌ژئو را list فرض نکن؛ dict با `rows` است (P1).
2. پارسر PHP بلوک provinces کاذب دارد؛ گارد بگذار (P2).
3. ویرایش موازی روی یک فایل ممنوع؛ ترتیبی و اتمیک (P3).
4. KW دقیق باید در lead/H2/alt/meta باشد (P4).
5. استاب prose پاس داده می‌شود ولی سر ZIP می‌میرد؛ متن کامل قبل از بیلد (P5).
6. اختلاف تصویر/داده را صادقانه در متن بگو؛ عدد نساز (P6/P7/P9).
7. هیچ لاتین ≥۳حرفی در خروجی — حتی در رشته‌های بیلدر/نام فایل (P8).
8. ANTI_DUP >12 یعنی بازنویسی جملهٔ مشترک، نه حذف داده (P10).
9. انکر پچ از متن واقعی فایل، نه حدس؛ assert روی هر انکر (P10).
10. کلیدواژهٔ لاتین‌دار (SIS) را فارسی کن؛ KW و FA_LINT هم‌زمان پاس شوند (P11).

## فقط ۳ کار بعدی

1. ⏳ **انتشار ۱۰۰ مقاله** — مالک: کاربر (خروجی در پوشهٔ درایو بالا و CSV v11).
2. ⛔ **QA زندهٔ قالب ۲.۵۵.۴۰** — شرط: نصب توسط کاربر؛ سپس بررسی 360/390/414/768/1280px. قالب بسته است و باز نمی‌شود مگر درخواست مالک.
3. 🔒 **هیچ کار جدیدی** (از جمله RNK-101 به بعد) بدون تأیید صریح کاربر شروع نشود.

## ارجاع عمیق (اینجا کپی نمی‌شود)

- کار باز و ۷ روز اخیر: `.memory/wiki/hot.md` | نقشهٔ راه: `.memory/wiki/roadmap.md` | تله‌ها: `.memory/wiki/pitfalls.md` | دفتر عملیات ایجنت: `.memory/wiki/agent-playbook.md` | رودمپ رشد سه‌فازی: `.memory/wiki/growth-roadmap.md`
- قوانین اجرایی نشست: `AGENTS.md` (بالا) | نقشهٔ خواندن: `.memory/wiki/index.md` | بررسی سلامت حافظه: `bash scripts/check_memory.sh`
- موضوع بچ‌ها و داده: `content-catalog/ranking-articles/topics-100.json`، `tools/ranking-articles/`، `irangeo/data/out/`
