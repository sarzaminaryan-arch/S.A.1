# راهنمای اجرای نشستهای آینده — برنامهٔ متادیتای لایهای

> **اول بخوان:** [`docs/live-site/content-metadata-pipeline-plan.md`](../../docs/live-site/content-metadata-pipeline-plan.md)
> **بعد بخوان:** `program-state.json` — تکمنبع وضعیت لحظهای بین نشستها.

## ترتیب ثابت هر نشست

1. `SESSION-STATE.md` → `.memory/wiki/hot.md` → `.memory/wiki/roadmap.md` → `AGENTS.md` → `program-state.json`.
2. لایهٔ `active_layer` و فاز `phase` را از state بگیر؛ هیچ لایهای را جلو نزن.
3. اگر فاز `extract` است: `GET /wp-json/sa-meta/v1/export?layer=<L>&page=<N>&per_page=100` تا `X-WP-TotalPages`.
4. خروجی را به `snapshots/<L>-<YYYY-MM-DD>.csv` (بدون بدنهٔ کامل مقاله) و `runs/<batch>.json` بنویس؛ فایل خام ۳ MBای را تکراری کامیت نکن.
5. در Google Sheets حتماً بازههای ۱۲۰ ردیفی بخوان/بنویس (`A1:L120`, `A121:L240`, …) تا وسط JSON بریده نشود.
6. فقط ستون `J=new_value` و `K=status` آزادند؛ `A:I` و `M:Q` محافظتشده.
7. پیش از `apply`: `POST /preview` → بررسی diff → تأیید مالک → پشتیبان → `apply` ≤۵۰ ردیف → `verify` → `cache-purge` → probe HTML.
8. در پایان نشست، `program-state.json` + چهار فایل حافظه (`SESSION-STATE.md`, `hot.md`, `roadmap.md`, `log.md`) + Linear/Notion را همزمان بهروز کن.

## ساختار پیشنهادی پوشهها

```
tools/content-metadata/
├── README.md              ← این فایل
├── program-state.json     ← وضعیت ماشینی
├── snapshots/             ← CSV/JSONL کوچک و نسخهپذیر هر لایه
├── runs/                  ← نتیجهٔ dry-run / apply / verify هر بچ
└── schemas/               ← تعریف ستونها و issue_codeها
```

## یادآوری تلهها

- `google_sheets:get_values` روی >۱۵۰ ردیف وسط خروجی را میبُرد.
- پارامترها در کانکتورها حتماً داخل `{"input": {...}}` و فیلدهای بیکار `null` باشند.
- `per_page` وردپرس حداکثر ۱۰۰ است؛ `per_page=101` → ۴۰۰.
- `200 OK` وردپرس اثبات ذخیرهٔ متا نیست؛ حتماً دوباره بخوان.
- منبع سئو `sa_*` است؛ به `rank_math_*` ننویس.
- `county-waves.json` مال رودمپ ۳۴۶/۴۸۳ شهرستان است، نه ۶۲۲ رکورد کل سایت.
