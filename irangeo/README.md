# `irangeo` — زیرساخت داده و رجیستری جغرافیایی ایران

> فازهای `0` تا `3` نقشهٔ راه (`docs/iran-city-ranking/03-ROADMAP.md`) — هم‌تراز با معماری **بدون پلاگین** (`DEC-20261217-07`).

تمام محاسبات و داده‌های رتبه‌بندی **خارج از وردپرس** و با Python 3.11+ (بدون وابستگی اجباری؛ `PyYAML` اختیاری است و در صورت نصب خودکار به‌کار می‌رود) نگهداری می‌شوند. قالب زندهٔ `sa-gp-child` صرفاً لایه‌های خروجی روی `/rankings/` را می‌خواند.

## ساختار

- `registry/` — رجیستری مرجع (`masters.json`: ۳۱ استان + ۴۸۳ شهرستان = ۵۱۴ موجودیت؛ مجموع جمعیت `79,926,270` و مجموع مساحت رسمی `1,628,771` کم²)، جدول نگاشت دقیق (`aliases.json` — **بدون تطبیق تقریبی/fuzzy**)، بارگذار (`__init__.py`) و سازندهٔ بازتولیدپذیر (`build.py`).
- `specs/` — مشخصات YAML هر شاخص (الگوی `_template.yaml` + ۱۶ شاخص زندهٔ کنونی: ۱۴ شاخص سرشماری ۱۳۹۵، ۱ شاخص نیروی کار تابستان ۱۴۰۴ و ۱ شاخص پایلوت `population_density`).
- `engine/` — موتور رتبه‌بندی و امتیازدهی `0..100` (فاز `1`): ۵ روش نرمال‌سازی (`percentile`، `log_minmax`، `winsor_minmax`، `target`، `year_age`)، ۸ قانون سند ۱۲، تجمیع استانی از مجموع خام، درجهٔ اطمینان `A/B/C` و هشدار پرت غیرمخرب MAD.
- `scripts/` — ابزارهای خط فرمان (`validate.py`، `rank.py`، `export_php.py`) قابل فراخوانی با `python3 -m irangeo <rank|export-php|diff|validate|build-registry>`.
- `raw/` و `data/out/` — ورودی‌های خامِ دارای منبع و خروجی‌های JSON/CSV بازتولیدپذیر (بدون برچسب زمان، بایت‌به‌بایت تکرارپذیر؛ شامل `lfs_unemployment_province.json`، `population_province.json` و پایلوت `population_density_province.{json,csv}`).
- `tests/` — آزمون‌های واحد (سازگار با هر دو `unittest` و `pytest`).

## قرارداد `geo_id`

- **استان‌ها (۳۱):** `IR-<کد ۲ رقمی مرکز آمار>` (مثلاً `IR-23` برای تهران، `IR-07` برای فارس).
- **شهرستان‌های سرشماری ۱۳۹۵ (۴۲۹):** `IR-<کد ۴ رقمی مرکز آمار>` (مثلاً `IR-2301` برای تهران).
- **شهرستان‌های ایجادشده پس از ۱۳۹۵ (۵۴):** `IR-<کد استان>-<slug>` با `official_code: null` و `is_new: true` (هیچ کد آماری ساختگی ثبت نمی‌شود).
- اسلاگ در سطح `(level, slug)` یکتاست؛ سه اسلاگ `kerman`، `kermanshah` و `yazd` در هر دو سطح استان و شهرستان وجود دارند.
- برای `canonical_slug` پسوندهای `-city` و `-county` طبق `docs/county-slug-convention.md` حذف می‌شوند.

## فرمان‌ها

```bash
# بازسازی masters.json و aliases.json از منابع مخزن
python3 -m irangeo.registry.build

# رتبه‌بندی و امتیازدهی یک شاخص از CSV به JSON/CSV
python3 -m irangeo rank \
  --spec lfs_unemployment --level province \
  --input irangeo/raw/lfs_unemployment_1404_q2.csv \
  --out irangeo/data/out/lfs_unemployment_province.json \
  --strict-coverage

# اعتبارسنجی کامل رجیستری، همگامی ساخت، نگاشت‌ها، لایهٔ PHP و ۱۶ شاخص زنده
python3 -m irangeo.scripts.validate --check-build

# تولید لایهٔ قطعی وردپرس و راستی‌آزمایی صفر اختلاف (پایتون ↔ PHP)
python3 -m irangeo export-php
python3 -m irangeo diff

# اجرای آزمون‌ها (آفلاین با unittest یا با pytest)
python3 -m unittest discover -s irangeo/tests -v
python3 -m pytest -q irangeo/tests

# لینت (در صورت نصب ruff)
ruff check irangeo --config irangeo/pyproject.toml
```
