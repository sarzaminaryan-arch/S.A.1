# نشست جاری — ۲۰۲۶-۱۲-۱۹ — **درخواست طراحی مالک: فوتر آبی تیره + نقطهٔ کهربایی + ستون سمت راستِ منوی همبرگری (فقط مخزن)**

## ۲۰۲۶-۱۲-۱۹ | **درخواست طراحی مالک (نشست `arena/bd906444`): فوتر آبی تیره + نقطهٔ کهربایی + ستون سمت راستِ منوی همبرگری — فقط مخزن، بدون انتشار**

- **فوتر:** `footer.php` ← کلاس `sa-footer-dark` و لاک‌آپ سفید (`sa_brand_logo_url('light', 480)`)؛ پس‌زمینه `rgb(var(--sa-brand-dark))` (#1D2D44)؛ دایرهٔ ۷px زرد کهربایی `#fbbf24` با `::before` جلوی هر `li > a` و `li > button`؛ رنگ‌های متن/سرعنوان/حاشیه/hover روشن و کهربایی — بلوک «۱۶» انتهای `assets/css/m3.css` + بازتولید `m3.min.css`. `footer-home.php` (لاک‌آپ سفید `light,480`) و `home.css` همین را برای فوتر صفحهٔ نخست با نقطهٔ کهربایی داخل چیپ‌ها اجرا می‌کنند.
- **منوی همبرگری:** `sa-mobile-glass__sheet` ← ستون سفید `right:0` با `width: min(86vw, 21rem)`، تک‌ستونه، تیتر `0.83rem/800`، بدون سرریز افقی (اسکرول عمودی داخل ستون) — بلوک «۱۷» انتهای `m3.css`. صفحهٔ نخست: `sa-fp-nav` زیر ۶۴۰px ستون سفید سمت راست (لینک‌های `13px` بولد) + بستن با کلیک بیرون در `home.js`.
- **تست/پیش‌نمایش:** `tests/test-brand-logo.php` با لاک‌آپ سفید فوتر هم‌سان شد؛ **۵۱ تست PHP-WASM سبز** (۴ شکست محیطی از پیش موجود: `test-font-loading`, `test-guide-hub` — قالب والد؛ `test-internal-links`, `test-og-card` — `STDOUT`/`STDERR` runner)؛ `minify-css.py --check`، `node --check home.js` و `test_memory_protocol.py` سبز. `docs/audit/responsive-fixture.html` مارکاپ دقیق فوتر + هر دو منو و لینک‌های `m3.css`/`home.css` را گرفت و روی پورت `8093` سرو می‌شود.
- **بدون انتشار:** نسخه/دلتا/`tools/gp-release` تغییری نکرد؛ تغییرات از اسکلت مشترک با بستهٔ بعدی `sa-gp-child` به سایت می‌رسد.
- **remaining phases: 2** — Phase `10` data-blocked و Phase `12` external/GSC (`11/13` operational phases closed).

