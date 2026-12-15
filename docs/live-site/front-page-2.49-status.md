# صفحهٔ نخست — وضعیت تثبیت‌شده (۲.۴۹.۲، ۲۵ آذر ۱۴۰۵ / ۱۵ دسامبر ۲۰۲۶)

**تصمیم مالک:** صفحهٔ نخست از صفر، مینیمال، سفید/روشن، بدون تصویر (جز لوگو)، بدون بنر/CTA/خبرنامه، معیار = تأیید گوگل. «عالی شد» → تثبیت روی همین مدل. تغییرات بعدی فقط با دستور صریح.

## نسخهٔ زنده
- سایت: **sa-gp-child 2.49.2** (GeneratePress 3.5.x رایگان، فقط child theme). زنجیرهٔ نصب مالک: ۲.۴۷.۹ → ۲.۴۹.۰ → ۲.۴۹.۱ → ۲.۴۹.۲ (همه با دلتا).
- main مخزن = ۲.۴۹.۲ (PR #466, #467, #468).

## فایل‌های صفحهٔ نخست (`wp-content/themes/sarzaminaryan-child/`)
| فایل | نقش |
|---|---|
| `front-page.php` | `get_header('home')` … `<main id="main" class="sa-fp">` … `get_footer('home')` |
| `header-home.php` | هدر مینیمال: لوگو + نقطهٔ قرمز، `wp_nav_menu(primary)`، دکمهٔ منوی موبایل (زیر 640px فقط ۲ آیتم اول) |
| `footer-home.php` | خط، لوگو، چیپ‌های منوی `footer`→`primary`، یک جمله |
| `assets/home.css` | توکن‌های `--sa-*` روی `.sa-fp`؛ **فقط روشن** (تیره فقط با `html[data-theme="dark"]` صریح)؛ صفر `!important` |
| `assets/home.js` | count-up آمار (۱٫۴s easeOutCubic، ارقام فارسی) + toggle منو؛ defer، بدون jQuery |
| `functions.php` | `sa_home_front_assets`, `sa_home_strip_gp_credits`, `sa_home_strip_gp_chrome`, `sa_home_sidebar_layout` |

ساختار: هیرو (h1 «دانشنامه سفر و شناخت ایران زمین» + جست‌وجوی pill + صحنهٔ سه‌بعدی CSS با سه لایهٔ استان/شهرستان/جاذبه) → ۴ آمار از `wp_count_posts` → چهار مسیر اصلی (ردیف لینک `.sa-fp-row`) + چیپ نقشه/ترین‌ها → ۶ دیدنی منتخب → پهنه‌های استانی با چیپ → ۶ مقالهٔ تازه با زمان مطالعه → فوتر.

## قواعد ثابت (نشکنید)
1. کلاس‌های صفحهٔ نخست همه با پیشوند `sa-fp-`؛ `.sa-home`, `.sa-hero`, `.sa-card`, `.sa-stats`, `.sa-section` در `child.css` اشغال‌اند (قاب سفید، پس‌زمینهٔ آبی با خطوط مورب) — استفاده نشود.
2. هیچ `prefers-color-scheme: dark` در CSS خانه (گوشی مالک تیره است؛ باعث کنتراست خراب شد).
3. منوی همبرگری سراسری (`header.php`): فقط تیتر، بدون توضیح. فوتر سراسری: لینک‌ها بولد، بدون زیرخط، فشرده (`m3.css` ۲.۴۹.۲).
4. Hookهای GP تأییدشده از سورس 3.5.1: `generate_header/generate_construct_header`, `generate_after_header/generate_add_navigation_after_header(5)`, `generate_footer/generate_construct_footer`, `generate_credits/generate_add_footer_info`, فیلترهای `generate_copyright`, `generate_sidebar_layout`.
5. آزمون‌های پین‌کننده: `tests/test-design-2026.php` (بدون `<img>`، توکن‌ها، reduced-motion)، `test-home-v232.php`, `test-home-rails.php`, `test-dashboard-home.php`, `test-tarin-ha.php`.

## روش برگشت
حذف `front-page.php`, `header-home.php`, `footer-home.php`, `assets/home.css`, `assets/home.js` و چهار تابع `sa_home_*` در `functions.php`. چیزی در دیتابیس/Customizer تغییر نکرده.

## تحویل‌ها (درایو، پوشهٔ `1bIiDR-TxvYuB2_kpNzcL06sj9Nmh1M_h`)
| فایل | شناسهٔ درایو | SHA-256 |
|---|---|---|
| sa-gp-child-2.49.0.zip | 12MV4YXRsfMnB2a-PZ7oNh-jwtdEHMiUX | fc6094eba10c97afdc621e24dbc15e3075aea7439b4bc1128197d3e11244923e |
| sa-delta-2.47.9-to-2.49.0.zip | 1bf1pPvWkJ0uuez4k2h9DaThgRC1b7S3t | 73b4830eeb16b8ba5a073ed53cb1c234820772592647b97aa033eac726db1a5b |
| sa-delta-2.47.7-to-2.49.0.zip | 1CpiG6ImbFgHRha9PKdyIN2wWNvxhUkin | bf2142ce6f3aa218b7ecfe30a7adeae81b4cf24e68c1403e6004a6e1e80c18ce |
| sa-delta-2.47.5-to-2.49.0.zip | 1_mxkIhEOeVrxAzfBfJUqJQWsR1iEgKCL | 7ce75a52f0b8507dcb7b3ff800b01b54f57dd793d4606f19f832bdf137a5a114 |
| sa-delta-2.49.0-to-2.49.1.zip | 1bGLMpSlWLhgnhb7ZPSeOqkT5NT92R1fD | af89097cfc11c2f7304ed20bf9798608bf5a529b11b35502135125d906d27257 |
| sa-delta-2.49.1-to-2.49.2.zip | 1vlOdI88FXFV6ZxWANTgDbnObnng1oaXN | bfd906c4c40b716fbd3085693e4acce99ea0599c057363df1011e72023d7f536 |
| sa-gp-child-2.49.2.zip (محلی) | — | dd6287e1cdea15775f8543e1e2718315f791f003a4a9471088a732cb8f7e9995 |

مبناهای دلتا: `tools/gp-release/baselines/2.49.1.json` (نصب فعلی = ۲.۴۹.۲ → برای نسخهٔ بعد ابتدا `baselines/2.49.2.json` از ZIP کامل ۲.۴۹.۲ بسازید).

## کار باز
- گرفتن PSI موبایل خانه روی ۲.۴۹.۲ و ثبت نتیجه در همین فایل (معیار پذیرش مالک).
- خارج از قالب: GTM (۷۵KiB بلااستفاده)، TTFB سرور ۱٫۸s در CrUX، لوگوی ۵۰KiB (نسخهٔ ۲۰۰px در رسانه).
