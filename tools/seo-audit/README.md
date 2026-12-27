# tools/seo-audit — تأیید سایت‌مپ و `noindex`

دو ابزار مکمل برای بستن پرسش «آیا نشانیِ `noindex` داخل نقشهٔ سایت هست؟». هر دو فقط‌خواندنی‌اند و چیزی روی سایت تغییر نمی‌دهند.

## ۱. `sitemap_noindex_audit.php` — بررسی کد

`inc/seo.php` و `inc/helpers.php` را با لایهٔ استاب وردپرس اجرا می‌کند، فیکسچری می‌سازد که هر قاعدهٔ `noindex` قالب را فعال می‌کند، آرگومان‌های کوئری هستهٔ وردپرس را از فیلترهای واقعی (`wp_sitemaps_post_types`، `wp_sitemaps_taxonomies`، `wp_sitemaps_posts_query_args`، `wp_sitemaps_taxonomies_query_args`، `wp_sitemaps_add_provider`) با اولویت واقعی می‌گذراند و در پایان مجموعهٔ نشانی‌های سایت‌مپ را با مجموعهٔ `noindex` (خروجی واقعی `sa_seo_robots()`) تقاطع می‌دهد.

```bash
# با PHP معمولی
php tools/seo-audit/sitemap_noindex_audit.php [--theme=/path/to/sarzaminaryan-child] [--verbose]

# بدون PHP (php-wasm)
cp tools/seo-audit/sitemap_noindex_audit.php wp-content/themes/sarzaminaryan-child/tests/_sitemap-audit.php
node tools/dev/php-wasm-runner.mjs tests/_sitemap-audit.php
rm wp-content/themes/sarzaminaryan-child/tests/_sitemap-audit.php
```

کد خروج `0` = همهٔ ثابت‌ها برقرار · `1` = نشت پیدا شد. روی درخت `2.55.6` دو نشت واقعی نشان می‌دهد (`/province/…` و `/attraction/…` با `sa_noindex=1`) و روی `2.55.11` صفر.

## ۲. `live_sitemap_noindex_audit.py` — بررسی زنده

`/wp-sitemap.xml` و همهٔ فرزندها را می‌خواند، سپس هر نشانی را برای `noindex` می‌بیند — هم `<meta name="robots">` و هم هدر `X-Robots-Tag` (هدر را `sa_rankings_send_noindex_header()` می‌فرستد و در HTML دیده نمی‌شود). همان شرطی است که GSC در گزارش Sitemap با نام «Excluded by 'noindex' tag» نشان می‌دهد.

```bash
python3 tools/seo-audit/live_sitemap_noindex_audit.py                # کل نقشهٔ سایت
python3 tools/seo-audit/live_sitemap_noindex_audit.py --sample 60    # نمونهٔ سریع
python3 tools/seo-audit/live_sitemap_noindex_audit.py --json out.json
```

قواعد ایمنی: فقط GET، فقط دامنهٔ خودی، بدون query string، بدون درخواست ایندکس/اعتبارسنجی، بدون اعتبارنامه، با سقف `--max-urls` و `--workers`.

کد خروج: `0` پاک · `1` نشانیِ `noindex` داخل سایت‌مپ · `3` سایت‌مپ در دسترس/معتبر نبود · `4` آرگومان نامعتبر.

`--allow-http` و `--selftest-fixture DIR` فقط برای آزمون محلی خودِ ابزار است (`--selftest-fixture` هیچ درخواست شبکه‌ای نمی‌فرستد).

## گزارش مرجع

`docs/live-site/theme-2.55.11-sitemap-noindex-verification-2026-12-27.md`
