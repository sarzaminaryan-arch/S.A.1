"""صندوق ابزار — منبع دادهٔ یگانه.

هر ابزار، فایل یا برگهٔ تازه را اینجا اضافه کنید؛ سپس:

    python3 tools/toolbox/build_toolbox.py

که این‌ها را بازتولید می‌کند:
    docs/toolbox/tools.csv
    docs/toolbox/drive.csv
    docs/toolbox/sheets.csv
    docs/toolbox/supabase.csv
    docs/toolbox/linear.csv
    docs/toolbox/notion.csv
    docs/toolbox/README.md      (نمایهٔ مسیرها)

قاعده: هیچ ردیفی حذف نمی‌شود. ردیف بی‌مصرف ⇒ status = "بازنشسته".
"""
from __future__ import annotations

# ---------------------------------------------------------------------------
# فرادادهٔ سند
# ---------------------------------------------------------------------------
META = {
    "title": "صندوق ابزار — سرزمین آریان",
    "version": "1.0",
    "updated": "2026-12-11",
    "repo": "sarzaminaryan-arch/S.A.1",
    "sheet_id": "1VgdnSoflpzhtMs8RRHkjN7kB6jvl6FD7KplmowjmJCo",
    "dashboard_id": "1Rq2yTaGz_-Pa5_4aI-yE-e1Tsg3vNkPlygOJkBoeRxg",
}

# ---------------------------------------------------------------------------
# TOOLS — هر ربات پایتون و افزونهٔ وردپرس
# کلیدها: kind, name, path, version, status, capability, usage
# ---------------------------------------------------------------------------
TOOLS = [
    # --- افزونه‌های وردپرس ---------------------------------------------------
    ("افزونه", "sa-live-article-audit", "wp-content/plugins/sa-live-article-audit", "1.2.1", "فعال",
     "استخراج کامل مقاله‌های زنده و تطبیق فیلدبه‌فیلد با مخزن؛ کاملاً فقط‌خواندنی؛ خروجی JSON/CSV + گزارش یکسان/اختلاف",
     "پیشخوان ← ممیزی مقالات زنده"),
    ("افزونه", "sa-ai-sentence-cleaner", "wp-content/plugins/sa-ai-sentence-cleaner", "1.1.0", "فعال",
     "اسکن جمله‌های پیش‌نویس/هوش مصنوعی/تکراری و حذف فقط جمله با پشتیبان و بازگردانی",
     "پیشخوان ← پاک‌سازی جمله‌ها"),
    ("افزونه", "sa-link-desk", "wp-content/plugins/sa-link-desk", "1.0.0", "فعال",
     "صفحهٔ آمار پیوندها: فهرست لینک داخلی/بیرونی هر صفحه با شمارش",
     "ابزارها ← آمار پیوندها"),
    ("افزونه", "sa-content-metadata", "wp-content/plugins/sa-content-metadata", "0.1.0", "نصب‌نشده",
     "نسخهٔ ۰٫۱ فقط‌خواندنی: /status و /export لایه‌ای شناسنامه/سئو/OG/کانونیکال",
     "REST: /wp-json/sa-content-metadata/v1/"),
    ("افزونه", "sa-editorial-fix", "wp-content/plugins/sa-editorial-fix", "1.0.0", "یک‌بارمصرف",
     "حذف یادداشت‌های تولیدی از متن منتشرشده؛ بیش از ۸٪ افت حجم ⇒ دست نمی‌زند",
     "ZIP: sa-editorial-fix-1.0.0.zip"),
    ("افزونه", "sa-faq-restore", "wp-content/plugins/sa-faq-restore", "1.0.2", "یک‌بارمصرف",
     "بازگرداندن متای sa_faq هشت راهنما فقط وقتی خالی باشد",
     "python3 tools/build-faq-restore-plugin.py"),
    ("افزونه", "sa-refs-tables-fix", "wp-content/plugins/sa-refs-tables-fix", "1.0.0", "یک‌بارمصرف",
     "حذف نشانگر پانویس درون‌متن + تبدیل جدول به فهرست گلوله‌ای؛ پشتیبان + بازگردانی",
     "python3 tools/build-refs-tables-fix-plugin.py"),
    ("افزونه", "sa-seo-meta-fix", "wp-content/plugins/sa-seo-meta-fix", "1.0.0", "یک‌بارمصرف",
     "همگام‌سازی sa_seo_title/description شش راهنما با نگهبان مقدار مورد انتظار",
     "python3 tools/build-seo-meta-fix-plugin.py"),
    # --- پل وردپرس ----------------------------------------------------------
    ("ربات", "wp_agent.py", "tools/wp-agent/wp_agent.py", "-", "فعال",
     "خط مستقیم ایجنت به وردپرس: خواندن، پیش‌نویس، انتشار، بازگردانی؛ تنها راه تغییر post_content",
     "python3 tools/wp-agent/wp_agent.py probe"),
    ("ربات", "prose_guard.py", "tools/wp-agent/prose_guard.py", "-", "فعال",
     "هشت سنجهٔ کیفیت نثر؛ پیش از هر نوشتن اجرا می‌شود", "درون زنجیرهٔ نوشتن"),
    ("ربات", "content_fix.py", "tools/wp-agent/content_fix.py", "-", "فعال",
     "موتور مرجع ترمیم یادداشت‌های ویرایشی (قلب sa-editorial-fix)",
     "python3 tools/wp-agent/content_fix.py --dry-run"),
    ("ربات", "content_audit.py", "tools/wp-agent/content_audit.py", "-", "فعال",
     "ممیزی محتوا با قواعد تحریریه", "python3 tools/wp-agent/content_audit.py"),
    ("ربات", "county_run.py", "tools/wp-agent/county_run.py", "-", "فعال",
     "پروتکل الزام‌آور اجرای شهرستان: یک استان در هر نوبت، ۱۲ گام ثابت",
     "python3 tools/wp-agent/county_run.py"),
    ("ربات", "county_ledger.py", "tools/wp-agent/county_ledger.py", "-", "فعال",
     "دفتر ۱۱۷ شهرستان: منبع مرجع، وضعیت تجربهٔ مسافران، وضعیت بدنه",
     "python3 tools/wp-agent/county_ledger.py build"),
    ("ربات", "county_waves.py", "tools/wp-agent/county_waves.py", "-", "فعال",
     "برنامه‌ریزی موج شهرستان", "python3 tools/wp-agent/county_waves.py"),
    ("ربات", "county_workshop.py", "tools/wp-agent/county_workshop.py", "-", "فعال",
     "کارگاه تولید مقالهٔ شهرستان", "python3 tools/wp-agent/county_workshop.py"),
    ("ربات", "changed_counties.py", "tools/wp-agent/changed_counties.py", "-", "فعال",
     "شهرستان‌های تغییرکرده نسبت به مبنای قبلی", "python3 tools/wp-agent/changed_counties.py"),
    ("ربات", "make_county_zip.py", "tools/wp-agent/make_county_zip.py", "-", "فعال",
     "بستهٔ ZIP دادهٔ شهرستان", "python3 tools/wp-agent/make_county_zip.py"),
    ("ربات", "check_build_gate.py", "tools/wp-agent/check_build_gate.py", "-", "فعال",
     "گیت ساخت: هیچ بسته‌ای بدون عبور از این منتشر نمی‌شود",
     "python3 tools/wp-agent/check_build_gate.py"),
    ("ربات", "check_workflows_yaml.py", "tools/wp-agent/check_workflows_yaml.py", "-", "فعال",
     "اعتبارسنجی ۲۱ گردش‌کار پیش از merge", "python3 tools/wp-agent/check_workflows_yaml.py"),
    ("ربات", "write_verification.py", "tools/wp-agent/write_verification.py", "-", "فعال",
     "تأیید دوطرفهٔ نوشتن (قبل/بعد)", "درون زنجیرهٔ نوشتن"),
    ("ربات", "wait_run.py", "tools/wp-agent/wait_run.py", "-", "فعال",
     "انتظار برای پایان یک اجرای GitHub Actions", "python3 tools/wp-agent/wait_run.py <run-id>"),
    ("ربات", "job_state.py", "tools/wp-agent/job_state.py", "-", "فعال",
     "وضعیت پایدار کارها با بازیابی از خطا", "کتابخانه‌ای"),
    ("ربات", "build_link_graph.py", "tools/wp-agent/build_link_graph.py", "-", "فعال",
     "ساخت گراف لینک درونی از دیتابیس", "python3 tools/wp-agent/build_link_graph.py"),
    ("ربات", "build_manifest.py", "tools/wp-agent/build_manifest.py", "-", "فعال",
     "مالنیفست دارایی‌ها و هش‌ها", "python3 tools/wp-agent/build_manifest.py"),
    ("ربات", "cluster_ops.py", "tools/wp-agent/cluster_ops.py", "-", "فعال",
     "عملیات خوشه‌ای روی گروه‌های مقاله", "python3 tools/wp-agent/cluster_ops.py"),
    ("ربات", "template_census.py", "tools/wp-agent/template_census.py", "-", "فعال",
     "سرشماری قالب مقالات", "python3 tools/wp-agent/template_census.py"),
    ("ربات", "template_worklist.py", "tools/wp-agent/template_worklist.py", "-", "فعال",
     "فهرست کار قالب — ترتیب اجرای شهرستان‌ها", "python3 tools/wp-agent/template_worklist.py"),
    ("ربات", "selected_template_filter.py", "tools/wp-agent/selected_template_filter.py", "-", "فعال",
     "فیلتر قالب‌های انتخاب‌شده", "کتابخانه‌ای"),
    ("ربات", "semantic_value.py", "tools/wp-agent/semantic_value.py", "-", "فعال",
     "سنجش ارزش معنایی مقاله", "کتابخانه‌ای"),
    ("ربات", "thin_queue.py", "tools/wp-agent/thin_queue.py", "-", "فعال",
     "صف مقاله‌های نازک", "python3 tools/wp-agent/thin_queue.py"),
    ("ربات", "wave_report.py", "tools/wp-agent/wave_report.py", "-", "فعال",
     "گزارش هر موج انتشار", "python3 tools/wp-agent/wave_report.py"),
    ("ربات", "sections_bulk.py", "tools/wp-agent/sections_bulk.py", "-", "فعال",
     "تولید انبوه بخش‌های مقاله", "python3 tools/wp-agent/sections_bulk.py"),
    ("ربات", "build_*_batch.py", "tools/wp-agent/build_*_batch.py", "-", "فعال",
     "سازندهٔ بستهٔ جایگزینی/بخش/اصلاح (۵ فایل)", "python3 tools/wp-agent/build_replace_batch.py"),
    ("ربات", "build_*_attractions.py", "tools/wp-agent/build_*_attractions.py", "-", "فعال",
     "سازندهٔ بستهٔ جاذبه برای استان‌های تهران/خراسان رضوی", "python3 tools/wp-agent/build_tehran_attractions.py"),
    ("ربات", "build_tehran_counties.py", "tools/wp-agent/build_tehran_counties.py", "-", "فعال",
     "سازندهٔ بستهٔ شهرستان‌های تهران", "python3 tools/wp-agent/build_tehran_counties.py"),
    ("ربات", "tehran_county_expansions.py", "tools/wp-agent/tehran_county_expansions.py", "-", "فعال",
     "گسترش محتوای شهرستان‌های تهران", "python3 tools/wp-agent/tehran_county_expansions.py"),
    ("ربات", "w25_authored.py", "tools/wp-agent/w25_authored.py", "-", "فعال",
     "محتوای دست‌نویس موج ۲۵", "python3 tools/wp-agent/w25_authored.py"),
    ("ربات", "w25_upgrade.py", "tools/wp-agent/w25_upgrade.py", "-", "فعال",
     "ارتقای موج ۲۵", "python3 tools/wp-agent/w25_upgrade.py"),
    # --- خط تولید متادیتا ---------------------------------------------------
    ("ربات", "import_csv.py", "tools/content-metadata/import_csv.py", "-", "فعال",
     "دریافت IR_posts.csv از Drive و ارسال به Supabase از راه RPC؛ بدون رمز در مخزن",
     "python3 tools/content-metadata/import_csv.py --batch 40"),
    ("ربات", "analyze_links.py", "tools/content-metadata/analyze_links.py", "-", "فعال",
     "استخراج لینک‌های داخلی از CSV و بررسی HTTP هر مقصد + ثبت در Supabase",
     "python3 tools/content-metadata/analyze_links.py --check --all-links --workers 8"),
    ("ربات", "dup_check.py", "tools/content-metadata/dup_check.py", "-", "فعال",
     "تشخیص محتوای تکراری با شی‌نگل ۴ واژه‌ای + جاکارد؛ جایگزین similarity() که تایم‌اوت می‌خورد",
     "python3 tools/content-metadata/dup_check.py --push"),
    ("ربات", "arm_ingest.py", "tools/content-metadata/arm_ingest.py", "-", "فعال",
     "باز/بسته کردن پنجرهٔ نوشتن Supabase (ingest_open)",
     "python3 tools/content-metadata/arm_ingest.py --open"),
    ("ربات", "extract.py", "tools/content-metadata/extract.py", "-", "فعال",
     "استخراج فقط‌خواندنی یک لایه از افزونهٔ sa-content-metadata",
     "python3 tools/content-metadata/extract.py --layer seo"),
    ("ربات", "seo_audit.py", "tools/content-metadata/seo_audit.py", "-", "فعال",
     "ممیزی فاز ۳: یتیم، نازک، H1، OG، لینک شکسته، طول متا با امتیاز اولویت",
     "python3 tools/content-metadata/seo_audit.py --out runs/seo-audit.json"),
    # --- عملیات -------------------------------------------------------------
    ("ربات", "site_health.py", "tools/ops/site_health.py", "-", "فعال",
     "سنجش سلامت دامنه و وب‌سرور بدون وابستگی بیرونی", "python3 tools/ops/site_health.py"),
    ("ربات", "probe_urls.py", "tools/ops/probe_urls.py", "-", "فعال",
     "کاوش فقط‌خواندنی آدرس‌ها با کد وضعیت واقعی", "python3 tools/ops/probe_urls.py --from-db"),
    ("ربات", "read_link_report.py", "tools/ops/read_link_report.py", "-", "فعال",
     "خواندن گزارش Broken Link Checker و بیرون‌کشیدن یافته‌های قابل اقدام",
     "python3 tools/ops/read_link_report.py"),
    ("ربات", "site_structure.py", "tools/ops/site_structure.py", "-", "فعال",
     "سنجش ساختار دامپ SQL وردپرس با sqlite3 استاندارد",
     "python3 tools/ops/site_structure.py dump.sql"),
    ("ربات", "sync_county_status.py", "tools/ops/sync_county_status.py", "-", "فعال",
     "همگام‌سازی وضعیت واقعی شهرستان‌ها با سایت زنده", "python3 tools/ops/sync_county_status.py"),
    ("ربات", "gsc_wave_index_audit.py", "tools/ops/gsc_wave_index_audit.py", "-", "فعال",
     "پایش ایندکس موج‌های منتشرشده در Google Search Console",
     "python3 tools/ops/gsc_wave_index_audit.py"),
    ("ربات", "domain_typo_fix.py", "tools/ops/domain_typo_fix.py", "-", "فعال",
     "سازندهٔ SQL اصلاح تایپوی دامنه در پایگاه‌دادهٔ وردپرس",
     "python3 tools/ops/domain_typo_fix.py"),
    # --- تصاویر -------------------------------------------------------------
    ("ربات", "import_photos.py", "tools/photos/import_photos.py", "-", "فعال",
     "واردکردن تصاویر مجاز مکان‌ها از راه پل ایجنت (قالب 2.22.98+)",
     "python3 tools/photos/import_photos.py"),
    ("ربات", "review_originals.py", "tools/photos/review_originals.py", "-", "فعال",
     "ساخت اثبات بصری موقت و برچسب‌دار پیش از تأیید ویراستار",
     "python3 tools/photos/review_originals.py"),
    ("ربات", "make_featured_cards.py", "tools/images/make_featured_cards.py", "-", "فعال",
     "ساخت کارت تصویر شاخص دو‌نیمه ۱۲۰۰×۶۰۰ برای دیدنی‌ها",
     "python3 tools/images/make_featured_cards.py"),
    ("ربات", "make_topic_cards.py", "tools/images/make_topic_cards.py", "-", "فعال",
     "کارت موضوعی برای راهنماها", "python3 tools/images/make_topic_cards.py"),
    ("سبک", "featured_card_art.py", "tools/images/featured_card_art.py", "-", "فعال",
     "سبک اول تولید کارت", "کتابخانه‌ای"),
    ("سبک", "featured_card_scenes.py", "tools/images/featured_card_scenes.py", "-", "فعال",
     "سبک دوم: صحنه‌سازی", "کتابخانه‌ای"),
    ("سبک", "featured_card_watercolor.py", "tools/images/featured_card_watercolor.py", "-", "فعال",
     "سبک سوم: آبرنگ", "کتابخانه‌ای"),
    # --- محتوای تخصصی -------------------------------------------------------
    ("ربات", "chain.py", "tools/attraction-pipeline/chain.py", "-", "فعال",
     "زنجیرهٔ خودکار پیش‌نویس ← انتشار برای مقاله‌های جاذبه",
     "python3 tools/attraction-pipeline/chain.py"),
    ("ربات", "md_to_attraction_html.py", "tools/attraction-pipeline/md_to_attraction_html.py", "-", "فعال",
     "تبدیل مارک‌داون به HTML ساختارمند جاذبه",
     "python3 tools/attraction-pipeline/md_to_attraction_html.py"),
    ("ربات", "readability_fa.py", "tools/attraction-pipeline/readability_fa.py", "-", "فعال",
     "سنجهٔ خوانایی فارسی", "کتابخانه‌ای"),
    ("ربات", "gsc_watch.py", "tools/attraction-pipeline/gsc_watch.py", "-", "فعال",
     "پایش GSC برای مقاله‌های جاذبه", "python3 tools/attraction-pipeline/gsc_watch.py"),
    ("ربات", "content_lint.py", "tools/content-lint/content_lint.py", "-", "فعال",
     "فیلتر محتوای آموزش کمپینگ و بقا؛ جایگزین بازبینی انسانی",
     "python3 tools/content-lint/content_lint.py"),
    ("ربات", "ai_patterns.py", "tools/content-lint/ai_patterns.py", "-", "فعال",
     "الگوهای شناسایی متن هوش مصنوعی", "کتابخانه‌ای"),
    ("ربات", "article_model.py", "tools/content-lint/article_model.py", "-", "فعال",
     "مدل دادهٔ مقاله و اعتبارسنجی", "کتابخانه‌ای"),
    ("ربات", "schema_build.py", "tools/content-lint/schema_build.py", "-", "فعال",
     "ساخت schema دادهٔ قالب", "python3 tools/content-lint/schema_build.py"),
    ("ربات", "gdoc_convert.py", "tools/content-lint/gdoc_convert.py", "-", "فعال",
     "تبدیل خروجی Google Docs", "python3 tools/content-lint/gdoc_convert.py"),
    ("ربات", "gdoc_normalize.py", "tools/content-lint/gdoc_normalize.py", "-", "فعال",
     "نرمال‌سازی خروجی Google Docs", "python3 tools/content-lint/gdoc_normalize.py"),
    ("ربات", "build_theme_data.py", "tools/content-lint/build_theme_data.py", "-", "فعال",
     "آماده‌سازی دادهٔ قالب", "python3 tools/content-lint/build_theme_data.py"),
    ("ربات", "prepare_26.py", "tools/content-lint/prepare_26.py", "-", "فعال",
     "آماده‌سازی بستهٔ ۲۶", "python3 tools/content-lint/prepare_26.py"),
    ("ربات", "build_catalog.py", "tools/catalog/build_catalog.py", "-", "فعال",
     "سازندهٔ کاتالوگ یکپارچهٔ محتوا و سئو", "python3 tools/catalog/build_catalog.py"),
    ("ربات", "county_insights.py", "tools/county-insights/county_insights.py", "-", "فعال",
     "اعتبارسنجی و ادغام خروجی «از تجربهٔ مسافرها» (CU-1/CU-2)",
     "python3 tools/county-insights/county_insights.py"),
    ("ربات", "seed.py", "tools/county-insights/seed.py", "-", "فعال",
     "تبدیل رکوردهای تأییدشده به ورودی seed قالب", "python3 tools/county-insights/seed.py"),
    ("ربات", "sync_county_meta.py", "tools/county-sync/sync_county_meta.py", "-", "فعال",
     "نوشتن کلیدهای شناسنامهٔ شهرستان روی وردپرس از راه REST",
     "python3 tools/county-sync/sync_county_meta.py"),
    ("ربات", "score.py", "tools/season-priority/score.py", "-", "فعال",
     "رتبه‌بندی شهرستان‌ها برای بخش فصل‌های سفر", "python3 tools/season-priority/score.py"),
    ("ربات", "update_live_registry.py", "tools/live-site/update_live_registry.py", "-", "فعال",
     "به‌روزرسانی شبیه‌سازی سایت زنده از خروجی افزونهٔ ممیزی",
     "python3 tools/live-site/update_live_registry.py"),
    # --- اینستاگرام ---------------------------------------------------------
    ("ربات", "render_posts.py", "tools/instagram/render_posts.py", "-", "فعال",
     "رندر کاروسل اینستاگرام ۱۰۸۰×۱۳۵۰ با PIL", "python3 tools/instagram/render_posts.py"),
    ("ربات", "render_story.py", "tools/instagram/render_story.py", "-", "فعال",
     "رندر استوری", "python3 tools/instagram/render_story.py"),
    ("ربات", "render_v2.py", "tools/instagram/render_v2.py", "-", "فعال",
     "نسخهٔ دوم رندر کاروسل", "python3 tools/instagram/render_v2.py"),
    ("ربات", "build*.py (۵ نسل)", "tools/instagram/", "-", "فعال",
     "سازندهٔ پست: build / build_v2 / build_wave2 / build_wave3 / build_wave4",
     "python3 tools/instagram/build_wave4.py"),
    ("ربات", "captions.py", "tools/instagram/captions.py", "-", "فعال",
     "تولید کپشن", "کتابخانه‌ای"),
    ("ربات", "cities.py", "tools/instagram/cities.py", "-", "فعال",
     "بانک دادهٔ شهرها", "کتابخانه‌ای"),
    ("ربات", "people.py", "tools/instagram/people.py", "-", "فعال",
     "بانک دادهٔ افراد", "کتابخانه‌ای"),
    ("ربات", "databank.py", "tools/instagram/databank.py", "-", "فعال",
     "بانک دادهٔ عمومی", "کتابخانه‌ای"),
    ("ربات", "iran_stats_bank.py", "tools/instagram/iran_stats_bank.py", "-", "فعال",
     "بانک آمار ایران", "کتابخانه‌ای"),
    ("ربات", "records_iran.py", "tools/instagram/records_iran.py", "-", "فعال",
     "بانک رکوردهای ایران", "کتابخانه‌ای"),
    ("ربات", "fetch_places.py", "tools/instagram/fetch_places.py", "-", "فعال",
     "دریافت دادهٔ مکان", "python3 tools/instagram/fetch_places.py"),
    ("ربات", "parse_places.py", "tools/instagram/parse_places.py", "-", "فعال",
     "تجزیهٔ دادهٔ مکان", "python3 tools/instagram/parse_places.py"),
    ("ربات", "post_faces_cities.py", "tools/instagram/post_faces_cities.py", "-", "فعال",
     "پست چهره‌های شهرها", "python3 tools/instagram/post_faces_cities.py"),
    ("ربات", "pilot.py", "tools/instagram/pilot.py", "-", "فعال",
     "اجرای آزمایشی", "python3 tools/instagram/pilot.py"),
    # --- تحلیل بازار ---------------------------------------------------------
    ("ربات", "btc-intraday/server.py", "tools/btc-intraday/", "1.0.0", "فعال",
     "نمودار شمعی تعاملی + تحلیل کمی BTCUSDT در تایم‌فریم ۱ دقیقه تا روزانه برای هر برش زمانی (دادهٔ ۱-دقیقه از آینهٔ گیت‌هابی، بدون API صرافی)",
     "python3 tools/btc-intraday/server.py --port 8787"),
    ("ربات", "btc-intraday/analysis.py", "tools/btc-intraday/", "1.0.0", "فعال",
     "گزارش فارسی یک برش زمانی: روند، مومنتوم، نوسان، حجم/تیکر، سطوح کلیدی، سشن‌ها و امتیاز جهت‌دار شفاف",
     "python3 tools/btc-intraday/analysis.py --tf 15m --last 3d"),
    ("ربات", "btc-intraday/fetch_btc_1m.py", "tools/btc-intraday/", "1.0.0", "فعال",
     "دانلود/کش فایل‌های ماهانهٔ ۱-دقیقهٔ BTCUSDT از مخزن آینه + بررسی شکاف؛ داده در data/market (خارج از Git)",
     "python3 tools/btc-intraday/fetch_btc_1m.py --from 2026-01 --to 2026-12"),
    ("ربات", "btc-intraday/chart_image.py", "tools/btc-intraday/", "1.0.0", "فعال",
     "رندر PNG هر برش زمانی: کندل، EMA20/50/200، مقاومت/حمایت، POC حجم، پنل‌های RSI/MACD و سرنویس اعداد کلیدی (نیازمند matplotlib)",
     "python3 tools/btc-intraday/chart_image.py --tf 1d --last 365d --out year.png"),
    ("ربات", "btc-intraday/trend_stats.py", "tools/btc-intraday/", "1.0.0", "فعال",
     "آمار روند: زیگزاگ دو لایه، عمق برگشت، احتمال ادامه، منحنی بقا، اعتبار شکست ساختار برحسب ATR، نرخ فیک‌اوت، حساسیت آستانه؛ خروجی مارک‌داون + JSON",
     "python3 tools/btc-intraday/trend_stats.py --struct 3 --micro 0.8 --md report.md"),
    ("ربات", "btc-intraday/trend_stats_charts.py", "tools/btc-intraday/", "1.0.0", "فعال",
     "شش پنل نمودار برای خروجی trend_stats (عمق برگشت، ادامه برحسب عمق، بقا، فیک‌اوت، حساسیت)",
     "python3 tools/btc-intraday/trend_stats.py --charts-dir samples/"),
    ("ربات", "btc-intraday/hedge_sim.py", "tools/btc-intraday/", "1.0.0", "فعال",
     "شبیه‌سازی لانگ+شورت هم‌زمان با کارمزد و اسلیپیج: چهار حالت (هج خالص، TP/SL متقارن، فقط TP، جهت‌دار)، منحنی سرمایه، افت حداکثر، نقطهٔ سربه‌سر",
     "python3 tools/btc-intraday/hedge_sim.py --days 90 --notional 100 --md report.md"),
    ("ربات", "btc-intraday/hedge_sim_charts.py", "tools/btc-intraday/", "1.0.0", "فعال",
     "سه پنل نمودار برای hedge_sim: منحنی سرمایه، سود ناخالص/هزینه/خالص، هیستوگرام معامله‌ها",
     "python3 tools/btc-intraday/hedge_sim.py --charts-dir samples/"),
    # --- پاک‌کننده -----------------------------------------------------------
    ("پکیج", "ai_cleaner.cli", "ai_cleaner/cli.py", "-", "فعال",
     "خط فرمان: scan | next | status | revert",
     "python3 -m ai_cleaner scan"),
    ("پکیج", "ai_cleaner.cleaner", "ai_cleaner/cleaner.py", "-", "فعال",
     "موتور اصلی: تطبیق الگو و حذف کل جمله (نه بخشی از آن)", "کتابخانه‌ای"),
    ("پکیج", "ai_cleaner.patterns", "ai_cleaner/patterns.py", "-", "فعال",
     "بارگذاری patterns.yaml بدون وابستگی بیرونی", "کتابخانه‌ای"),
    ("پکیج", "ai_cleaner.protection", "ai_cleaner/protection.py", "-", "فعال",
     "نواحی محافظت‌شده (تیتر، جدول، منبع، لینک)", "کتابخانه‌ای"),
    ("پکیج", "ai_cleaner.report", "ai_cleaner/report.py", "-", "فعال",
     "report.csv + report.html راست‌به‌چپ با diff رنگی", "کتابخانه‌ای"),
    ("پکیج", "ai_cleaner.sources", "ai_cleaner/sources.py", "-", "فعال",
     "پاک‌سازی utm_source=chatgpt.com و مرتب‌سازی منابع", "کتابخانه‌ای"),
    ("پکیج", "ai_cleaner.github_ops", "ai_cleaner/github_ops.py", "-", "فعال",
     "branch + commit + PR + Release — هرگز merge، هرگز force", "کتابخانه‌ای"),
    ("پکیج", "ai_cleaner.batch", "ai_cleaner/batch.py", "-", "فعال",
     "دسته‌بندی الفبایی، progress.json و پردازش یک دسته", "کتابخانه‌ای"),
    ("پکیج", "ai_cleaner.normalize", "ai_cleaner/normalize.py", "-", "فعال",
     "نرمال‌سازی فارسی فقط برای پیدا کردن جمله‌ها", "کتابخانه‌ای"),
    # --- ساخت بسته‌ها --------------------------------------------------------
    ("اسکریپت", "build-ai-cleaner-plugin.py", "tools/build-ai-cleaner-plugin.py", "-", "فعال",
     "ساخت ZIP افزونهٔ sa-ai-sentence-cleaner", "python3 tools/build-ai-cleaner-plugin.py"),
    ("اسکریپت", "build-content-metadata-plugin.py", "tools/build-content-metadata-plugin.py", "-", "فعال",
     "ساخت ZIP افزونهٔ sa-content-metadata", "python3 tools/build-content-metadata-plugin.py"),
    ("اسکریپت", "build-faq-restore-plugin.py", "tools/build-faq-restore-plugin.py", "-", "فعال",
     "ساخت ZIP افزونهٔ sa-faq-restore", "python3 tools/build-faq-restore-plugin.py"),
    ("اسکریپت", "build-link-desk-plugin.py", "tools/build-link-desk-plugin.py", "-", "فعال",
     "ساخت ZIP افزونهٔ sa-link-desk", "python3 tools/build-link-desk-plugin.py"),
    ("اسکریپت", "build-live-article-audit-plugin.py", "tools/build-live-article-audit-plugin.py", "-", "فعال",
     "ساخت ZIP افزونهٔ sa-live-article-audit", "python3 tools/build-live-article-audit-plugin.py"),
    ("اسکریپت", "build-refs-tables-fix-plugin.py", "tools/build-refs-tables-fix-plugin.py", "-", "فعال",
     "ساخت ZIP افزونهٔ sa-refs-tables-fix", "python3 tools/build-refs-tables-fix-plugin.py"),
    ("اسکریپت", "build-seo-meta-fix-plugin.py", "tools/build-seo-meta-fix-plugin.py", "-", "فعال",
     "ساخت ZIP افزونهٔ sa-seo-meta-fix", "python3 tools/build-seo-meta-fix-plugin.py"),
    # --- تاریخ‌مصرف ---------------------------------------------------------
    ("اسکریپت", "replace_src/ (≈۹۰ فایل)", "tools/wp-agent/replace_src/", "-", "تاریخ‌مصرف",
     "هر اسکریپت یک جایگزینی متن مشخص در یک یا چند مقاله؛ اجرا شده‌اند و بازاجرا نمی‌شوند",
     "—"),
]

# ---------------------------------------------------------------------------
# DRIVE — فایل‌ها و پوشه‌های مرتبط
# کلیدها: section, name, id, kind, size, date
# ---------------------------------------------------------------------------
DRIVE = [
    ("پوشهٔ اسنپشات", "اسنپشات", "1WD3X2ZwSxZdkAYdMbLSAUDgRtrpOP99j", "پوشه", "", "2026-12-11"),
    ("اسنپشات", "IR_posts.csv", "1D1UTNKWjhi__qJkG-QMXSxcSTkQfM7Ll", "CSV", "13301721", "2026-12-11"),
    ("اسنپشات", "iran.sql", "1TCcj-NVibAB0rRtWVMVacNxMwtq0yW9v", "SQL", "", ""),
    ("اسنپشات", "haftpair_SA.sql", "1ndAeJmXy_0hBBLkJ3QnsKaUmUyONFg5T", "SQL", "", ""),
    ("اسنپشات", "haftpair_SA.sql.gz", "1wuyIvz8pQoXSrxIR6Vlw4UAYy0tDDxzA", "GZIP", "", ""),
    ("اسنپشات", "information_schema.sql", "1Y933fgUBP2T8w02A-Oog0J0HxNvo4kuJ", "SQL", "", ""),
    ("اسنپشات", "information_schema (1).sql", "1fLHPQPg3rFNJUrOBouCmG2NWVT4_FgsL", "SQL", "", ""),
    ("اسنپشات", "localhost.sql.zip", "1YZ8yC8c-da_J8ns1vLrUBa9eTC9eeAkb", "ZIP", "", ""),
    ("اسنپشات", "iran.json", "1La4plHRDgEm-3nLOSg2URJx7K8iY_WDq", "JSON", "", ""),
    ("اسنپشات", "places.json", "1sqUJTjeXiH0ipk_Rez52vDF-XTFpaHsR", "JSON", "", ""),
    ("اسنپشات", "places.json (۲)", "19ovbAtPwOtgZyN1nQeQoJ0YUmyanJNW5", "JSON", "", ""),
    ("اسنپشات", "backup-sarzaminaryan.ir-12-10-2026.tar.gz",
     "18uye4Rg5tsuaVh5SWY7dR6e2rhtSi4s_", "TAR.GZ", "", "2026-12-10"),
    ("اسنپشات", "site-analysis-sanitized-20261210.zip",
     "1Mdr0Kq3Kj5m6ydo8wGlUIlwosk_LeNLn", "ZIP", "", "2026-12-10"),
    ("اسنپشات", "audit-report-20261209-181719.json",
     "1KnFse7qjqwVbMDCoKebyIeaRXAjDEeci", "JSON", "", "2026-12-09"),
    ("اسنپشات", "audit-report-20261209-181725.csv",
     "1LTy96WcWAMYVuIHWXgDKZIcKOY0scyQ-", "CSV", "", "2026-12-09"),
    ("اسنپشات", "live-articles-20261209-181737.json",
     "1NFj5o3KLDu0WHCLT_g-0_bGOe9zlmWfw", "JSON", "", "2026-12-09"),
    ("اسنپشات", "live-articles-20261209-181755.csv",
     "1nrJS5FnZ8AqDOOdKnWStmv6YHn3wv5Hp", "CSV", "", "2026-12-09"),
    ("اسنپشات", "audit-report-20261207-130729.json",
     "11nVs3TlNhsVot2QX2vOOxV81xPtijU-Z", "JSON", "", "2026-12-07"),
    ("اسنپشات", "audit-report-20261207-130737.csv",
     "1m6krUIo_59dlwFhe-_dcrFkHtwAbCPbo", "CSV", "", "2026-12-07"),
    ("اسنپشات", "live-articles-20261207-130753.json",
     "15g3-EvIQkITO8E08af1ORMy7X1PGfito", "JSON", "", "2026-12-07"),
    ("اسنپشات", "live-articles-20261207-130806.csv",
     "1dc3fObr7K83ycvpHABLGiIRLZASuQqVf", "CSV", "", "2026-12-07"),
    ("اسنپشات", "شیت فهرست تحلیلی محتوا", "177Ln18f9yZ_IZ95djuhieFKq_EgNPcJtyZwinMzx4wQ",
     "شیت", "", "2026-12-10"),
    ("اسنپشات", "شیت فهرست اسنپ‌شات ۱۲-۰۸", "1O1NisQDD5f0d33BBCOKGR_8Q0DNprJOoEYZIXeK0oLE",
     "شیت", "", "2026-12-08"),
    ("اسنپشات", "Screenshot 2026-12-09", "16O377Q3GYW8DvgXy6JTLyt97Fmrko0Ew", "JPG", "", "2026-12-09"),
    ("ZIP افزونه", "sa-editorial-fix-1.0.0.zip", "11Qm8IlNIq9AROesEQPs3k1mIQKA0Kadt", "ZIP", "", ""),
    ("ZIP افزونه", "sa-live-article-audit-1.2.1.zip", "1AwW8RGoDtc4J_iSybF5oiAbssOtKsZo6", "ZIP", "", ""),
    ("ZIP افزونه", "sa-live-article-audit-1.2.0.zip", "1VJTjB7lJq6qDFkpzqSj0mL__6b9MkzZu", "ZIP", "", ""),
    ("ZIP افزونه", "sa-province-covers-1.0.0.zip", "1ey5dF-UuesLw7A2F87in-CW6vNucHqat", "ZIP", "", ""),
    ("ZIP افزونه", "sa-link-desk-1.0.0.zip", "14DFvm4QgNGS2cY9Zs6dyeL6sy7vxMb7_", "ZIP", "", ""),
    ("پوشه", "اطلاعات اولیه شهرستان‌ها", "1U3UdLclKTwZHGKTyiL1ma_NVi-fgnzU9", "پوشه", "", "2026-12-10"),
    ("پوشه", "Site Structure", "1byXCAvARSYfcMXzKGHEYdIuZ_KBrnug1", "پوشه", "", ""),
    ("پوشه", "S.A.1 — پشتیبانی", "1OFhZs1yJ9ZSM3m-_fgakFuJOojKIkjjJ", "پوشه (خالی)", "", ""),
    ("پوشه", "S.A.1-transfer-2.18.12", "1O3amP0kVpcPDbnhveGwowEmixexCHc-k", "پوشه", "", ""),
    ("پوشه", "S.A.1-batches-6-7-images-and-recovery",
     "1UuLp1M5Co1nSVvsEw5XdKfPRBBw6i2GY", "پوشه", "", ""),
    ("پوشه", "UpdraftPlus", "11P-cJ_Pt1u0TwAM0HyVA5NBdfmz1p4ct", "پوشه", "", ""),
    ("پوشه", "UpdraftPlus (۲)", "1-oMZzvIWLXpOIk8kSljnl5DK8GcFYaKS", "پوشه", "", ""),
    ("پوشه", "Noindex", "1pF3aIPnXSN40quoO-7hX_fb78mLsJwnf", "پوشه", "", ""),
    ("پوشه", "Index console google", "1h4e9RUllsYLwGOkYkK21MAbz6_HvEQIw", "پوشه", "", ""),
    ("GSC", "Performance-on-Search-2026-12-04.zip",
     "1Ep_LV66llcTxIBfLw49jwPJ2LwuP_6UG", "ZIP", "", "2026-12-04"),
    ("GSC", "Breadcrumbs-Valid-2026-12-04.zip",
     "1RmN3Oa2M5O9u0DgvtuvWwxy1I5FguFGl", "ZIP", "", "2026-12-04"),
    ("بسته", "sa1-stage-tools-through-batch7.tar.gz",
     "1rsvB1UNCHWtJXobyBjmLOdqNcFnV_FyA", "TAR.GZ", "", ""),
    ("بسته", "sa1-batches-6-7.bundle", "1iDOSnyua8gRNzeOKk9mJ7pPZNfGOqlUd", "BUNDLE", "", ""),
    ("بسته", "sa1-batches-2-5-v2.18.12.bundle", "1B6HSrf_qQZkLR-mfAWcmv8uZavEXLDGM", "BUNDLE", "", ""),
    ("ممیزی", "sa-site-audit-2026-10-16.json", "1u9VPwZ8A51gSgUDVCpi2lr8cwseIFEA5", "JSON", "", "2026-10-16"),
    ("ممیزی", "sa-site-rendered-audit-2026-10-16.json",
     "1-7hkCNbDZ-E77vw_Ji81YkruiHlUHs6B", "JSON", "", "2026-10-16"),
]

# ---------------------------------------------------------------------------
# SHEETS
# کلیدها: sheet, id, tab, tab_id, content, date
# ---------------------------------------------------------------------------
SHEETS = [
    ("داشبورد اصلی", "1Rq2yTaGz_-Pa5_4aI-yE-e1Tsg3vNkPlygOJkBoeRxg", "OVERVIEW", "1980908397",
     "۱۸ سنجهٔ کلیدی A4:C21؛ زیرعنوان A2؛ جدول میزبان A23:E30؛ مهر زمان A33", "2026-12-11"),
    ("داشبورد اصلی", "1Rq2yTaGz_-Pa5_4aI-yE-e1Tsg3vNkPlygOJkBoeRxg", "BROKEN_LINKS", "1017895802",
     "خلاصهٔ ۷ ردیفی A3:D9 (۵+۳۰+۲۸+۳۳+۱۴=۱۱۰)؛ جدول A12:G17؛ یادداشت A20 و A22", "2026-12-11"),
    ("داشبورد اصلی", "1Rq2yTaGz_-Pa5_4aI-yE-e1Tsg3vNkPlygOJkBoeRxg", "DUPLICATES", "1628666796",
     "خلاصه A2:B8؛ جدول جفت‌ها A12:I21", "2026-12-11"),
    ("داشبورد اصلی", "1Rq2yTaGz_-Pa5_4aI-yE-e1Tsg3vNkPlygOJkBoeRxg", "POST_TYPES", "438266515",
     "۴۸۳ شهر / ۹۳ دیدنی / ۶۷ راهنما / ۳۱ استان / ۷ صفحه", "2026-12-11"),
    ("داشبورد اصلی", "1Rq2yTaGz_-Pa5_4aI-yE-e1Tsg3vNkPlygOJkBoeRxg", "SEO", "397786020",
     "بازنویسی فاز ۳: ۱۹ سنجهٔ تأییدشده A1:C19؛ جدول اولویت A21:C28؛ چهار ادعای ردشده A30:C35؛ "
     "قاعدهٔ روش A37؛ منابع A39", "2026-12-11"),
    ("داشبورد اصلی", "1Rq2yTaGz_-Pa5_4aI-yE-e1Tsg3vNkPlygOJkBoeRxg", "README", "813819178",
     "راهنمای برگه‌ها A3:C14", "2026-12-11"),
    ("میز کار ویرایش متا", "1qYfzP2KKvxnMQJ1tCyRTyy3siluvr64j6Pzsh2HXPEg", "(تک‌برگه)", "-",
     "۲۵ ردیف نمونهٔ استخراج ← ویرایش ← جایگزاری امن؛ ستون A row_id تا L approved_by", "2026-12-11"),
    ("فهرست اطلاعات اولیه شهرستان‌ها", "1b16j6X4QikfsBCjy0tFzqt8h5Dna_MbUwlue5gCCx9I",
     "(تک‌برگه)", "-", "دادهٔ اولیهٔ شهرستان‌ها — 17928 بایت", "2026-12-10"),
    ("فهرست تحلیلی محتوا (در اسنپشات)", "177Ln18f9yZ_IZ95djuhieFKq_EgNPcJtyZwinMzx4wQ",
     "(تک‌برگه)", "-", "تحلیل محتوای سایت", "2026-12-10"),
    ("فهرست اسنپ‌شات (در اسنپشات)", "1O1NisQDD5f0d33BBCOKGR_8Q0DNprJOoEYZIXeK0oLE",
     "(تک‌برگه)", "-", "فهرست اسنپ‌شات و وضعیت بررسی", "2026-12-08"),
    ("صندوق ابزار (همین شیت)", "1VgdnSoflpzhtMs8RRHkjN7kB6jvl6FD7KplmowjmJCo", "۷ برگه",
     "README/TOOLS/DRIVE/SHEETS/SUPABASE/LINEAR/NOTION", "فهرست یگانهٔ ابزارها و داده‌ها", "2026-12-11"),
]

# ---------------------------------------------------------------------------
# SUPABASE
# کلیدها: section, name, kind, rows, columns, note
# ---------------------------------------------------------------------------
SUPABASE = [
    ("پروژه", "yesseutgyatmxsaswghb", "PostgreSQL 17.11", "-",
     "https://yesseutgyatmxsaswghb.supabase.co", "کلید فقط در هدر apikey"),
    ("جدول", "cm_posts", "جدول", "681",
     "wp_id, post_type, post_title, post_name, post_date, thumbnail_id, content_html, content_text, "
     "word_count, content_hash, import_id, imported_at", "کل مقاله‌ها با متن کامل و شمارش واژه"),
    ("جدول", "cm_post_meta", "جدول", "681",
     "wp_id, yoast_title, yoast_desc, rank_title, rank_desc, import_id, imported_at",
     "متای وردپرس؛ ستون sa_* اینجا نیست"),
    ("جدول", "cm_links", "جدول", "4330",
     "id, from_wp_id, href, url, link_type, target_wp_id, occurrences",
     "لینک درونی (4025) و بیرونی (305)"),
    ("جدول", "cm_dups", "جدول", "0", "—", "هیچ جفت ≥۰٫۷۰ نیست"),
    ("جدول", "cm_imports", "جدول", "1", "—", "لاگ ورود داده"),
    ("جدول", "cm_config", "جدول کلید-مقدار", "-", "key, value",
     "ingest_open / ingest_budget — پنجرهٔ نوشتن"),
    ("ویو", "cm_overview", "ویو", "-", "—", "خلاصهٔ کلی"),
    ("ویو", "cm_dup_report", "ویو", "-", "—", "گزارش جفت‌های تکراری"),
    ("ویو", "cm_slug_map", "ویو", "-", "-",
     "ساخته‌شده در فاز ۳: post_name, wp_id=min, n, types — برای پرکردن target_wp_id"),
    ("RPC", "cm_ingest_csv", "security definer", "-", "-", "ورود دسته‌ای CSV"),
    ("RPC", "cm_ingest_links", "security definer", "-", "-", "ثبت لینک‌ها"),
    ("RPC", "cm_ingest_dups", "security definer", "-", "(p_pairs jsonb, p_key text, p_clear bool)",
     "ثبت جفت‌های تکراری؛ خطا 42501 اگر پنجره بسته باشد"),
    ("RPC", "cm_close_ingest", "security definer", "-", "()", "بستن پنجرهٔ نوشتن"),
    ("RPC (متروک)", "cm_compute_dups / _trgm", "security definer", "-", "-",
     "متروک — تایم‌اوت می‌خورد؛ از dup_check.py استفاده کنید"),
    ("آمار", "کل مقالات", "-", "674", "city 483 / attraction 93 / post 67 / province 31", "+ ۷ صفحه"),
    ("آمار", "میانهٔ واژه", "-", "1519", "میانگین 1503", "سئو فاز ۳"),
    ("آمار", "target_wp_id حل‌شده", "-", "3835", "از 4330 لینک", "۸۸٫۶٪"),
    ("تشخیص", "یتیم واقعی (نهایی)", "-", "0", "۴۸۳ شهر",
     "۴۴۳ لینک بدنه حل‌شده · ۴۰ بدون لینک بدنه · ۳۲ کارت استان · ۸ مرکز استان · صفر یتیم"),
    ("تشخیص", "۱۲ شهر با لینک حل‌نشده", "-", "12", "۶۱ لینک",
     "تهران ۲۰ · سمنان ۶ · زنجان ۶ · ایلام ۶ · کرمان ۵ · اردبیل ۵ · بوشهر ۴ · "
     "قزوین ۳ · یزد ۲ · قم ۲ · کرمانشاه ۱ · دلیجان ۱ — مشکل ثبت داده نه محتوا"),
    ("تشخیص", "۲۸ شهر واقعاً بدون لینک", "-", "28", "-", "کار واقعی — نه ۴۲"),
    ("تشخیص", "۷ نامک شکستهٔ /city/", "-", "7",
     "abarkuh, ahvaz, ashkezar, bushehr, mehriz, semnan, yazd",
     "کلیه با پسوند غلط -city یا -county؛ همان ۵ لینک شکستهٔ فاز ۳"),
    ("تشخیص", "لینک قالبی نامرئی", "-", "3", "منبع",
     "design-2026.php:818 کارت استان · single-city.php:46 و section-identity.php:466 بلوک همسایه‌ها — "
     "در cm_links نیستند و اگر شمرده نشوند «یتیم» به‌شدت بیش‌برآورد می‌شود"),
    ("تست", "test_seo_audit.py", "tools/content-metadata/test_seo_audit.py", "-", "ALL PASS",
     "آزمون رگرسیون شمارش یتیم با احتساب لینک قالبی — ۲۰ بررسی"),

    # --- دسته‌بندی ۴۴ صفحهٔ نازک (۲۰۲۶-۱۲-۱۱) -----------------------------
    ("نازک", "A — جاذبهٔ شاخص کم‌محتوا", "attraction", "10", "۴۴۵–۵۳۷ واژه",
     "شاهچراغ ۴۴۵ · سی‌وسه‌پل ۴۶۲ · پل خواجو ۴۶۶ · نقش رستم ۴۷۱ · وانک ۴۸۶ · "
     "باغ ارم ۴۹۴ · بیشاپور ۴۹۹ · مارگون ۵۱۱ · وکیل ۵۲۶ · پاسارگاد ۵۳۷ — "
     "همه inbound ۵–۹ (لینک دارند، محتوا کم است) · میانه ۴۹۰"),
    ("نازک", "B — پیست اسکی", "attraction", "2", "۸۸۶–۹۲۵ واژه",
     "آبعلی ۸۸۶ (دماوند/تهران) · شمشک ۹۲۵ (شمیرانات/تهران) — نزدیک آستانه، "
     "اصلاح کم‌هزینه"),
    ("نازک", "C1 — مرکزی", "city", "6", "۷۴۰–۷۶۸ واژه",
     "کمیجان ۷۴۰ · آشتیان ۷۴۸ · زرندیه ۷۴۹ · دلیجان ۷۵۴ (بدون لینک بدنه) · "
     "تفرش ۷۵۵ · محلات ۷۶۸"),
    ("نازک", "C2 — چهارمحال و بختیاری", "city", "5", "۷۲۰–۷۳۹ واژه",
     "کوهرنگ ۷۲۰ · کیار ۷۲۴ · اردل ۷۲۶ · بن ۷۳۲ (بدون لینک بدنه) · فلارد ۷۳۹"),
    ("نازک", "C3 — ایلام", "city", "4", "۷۶۴–۷۷۳ واژه",
     "ایوان ۷۶۴ · آبدانان ۷۶۷ · هلیلان ۷۶۹ · ملکشاهی ۷۷۳ — همه inbound ۳–۵"),
    ("نازک", "C4 — اردبیل", "city", "3", "۷۵۱–۹۹۱ واژه",
     "کوثر (گیوی) ۷۵۱ · بیله‌سوار ۸۸۵ · نمین ۹۹۱ — نمین نزدیک آستانه"),
    ("نازک", "C5 — اصفهان", "city", "3", "۷۴۳–۷۹۴ واژه",
     "فریدونشهر ۷۴۳ · ورزنه ۷۵۱ · خوانسار ۷۹۴"),
    ("نازک", "C6 — بوشهر", "city", "2", "۷۸۵–۸۸۰ واژه", "دیر ۷۸۵ · عسلویه ۸۸۰"),
    ("نازک", "C7 — گلستان", "city", "2", "۷۱۹–۷۲۷ واژه", "کردکوی ۷۱۹ · گالیکش ۷۲۷"),
    ("نازک", "C8 — تک‌شهرستانی", "city", "7", "۷۱۵–۹۸۴ واژه",
     "مروست ۷۱۵ (یزد) · سیریک ۷۲۳ (هرمزگان) · بام و صفی‌آباد ۷۴۰ (خراسان شمالی، بدون لینک بدنه) · "
     "فردوس ۷۴۱ (خراسان جنوبی) · دنا ۸۷۵ (کهگیلویه، بدون لینک بدنه) · "
     "طالقان ۹۷۰ (البرز) · شوط ۹۸۴ (آذربایجان غربی)"),
    ("نازک", "خلاصهٔ دسته‌بندی", "44", "44", "A ۱۰ + B ۲ + C ۳۲",
     "میانهٔ C = ۷۵۱ واژه · ۱۴ استان · هر ۳۲ در counties.php · "
     "۴ بدون لینک بدنه: بن، بام و صفی‌آباد، دلیجان، دنا"),
    ("امنیت", "RLS روی همهٔ cm_*", "-", "-", "بدون هیچ policy",
     "نوشتن فقط از راه RPCهای security definer"),
    ("امنیت", "پنجرهٔ نوشتن", "-", "-", "cm_config.ingest_open='on' + ingest_budget",
     "بستن: select public.cm_close_ingest();"),
    ("کلید عمومی", "publishable", "-", "-", "sb_publishable_1pzbVrxMNXuSUgk03qRqyg_bRr73Om4",
     "فقط در هدر apikey — Bearer ⇒ 401"),
]

# ---------------------------------------------------------------------------
# LINEAR
# کلیدها: id, subject, phase, priority, status, github
# ---------------------------------------------------------------------------
LINEAR = [
    ("LAK-29", "تسک فاز ۱ — متادیتا", "۱", "-", "بسته", "-"),
    ("LAK-30", "تسک فاز ۱ — متادیتا", "۱", "-", "بسته", "-"),
    ("LAK-31", "خط تولید متادیتا (۱/۹)", "۱", "-", "بسته", "-"),
    ("LAK-32", "خط تولید متادیتا (۲/۹)", "۱", "-", "بسته", "-"),
    ("LAK-33", "خط تولید متادیتا (۳/۹)", "۱", "-", "بسته", "-"),
    ("LAK-34", "خط تولید متادیتا (۴/۹)", "۱", "-", "بسته", "-"),
    ("LAK-35", "خط تولید متادیتا (۵/۹)", "۱", "-", "بسته", "-"),
    ("LAK-36", "خط تولید متادیتا (۶/۹)", "۱", "-", "بسته", "-"),
    ("LAK-37", "خط تولید متادیتا (۷/۹)", "۱", "-", "بسته", "-"),
    ("LAK-38", "خط تولید متادیتا (۸/۹)", "۱", "-", "بسته", "-"),
    ("LAK-39", "خط تولید متادیتا (۹/۹)", "۱", "-", "بسته", "-"),
    ("LAK-40", "P1 — بازنویسی ۱۰ جاذبهٔ شاخص (زیر ۶۰۰ واژه)", "۳", "1 Urgent", "Backlog", "#429"),
    ("LAK-41", "P1 — ۳۹ شهرستان بدون لینک ورودی (ناسازگاری نامک -city)", "۳", "1 Urgent", "Backlog", "#430"),
    ("LAK-42", "P2 — ۵ لینک درونی شکسته در ۲ مقاله", "۳", "2 High", "Backlog", "#433"),
    ("(بدون همتا)", "P2 — ۸۲ اصلاح متادیتا", "۳", "2 High", "Backlog", "#432"),
]

# ---------------------------------------------------------------------------
# NOTION
# کلیدها: name, id, kind, content, status
# ---------------------------------------------------------------------------
NOTION = [
    ("فاز ۱ — متادیتا", "43331fb0", "صفحه", "خلاصهٔ یافته‌های فاز ۱ و برنامهٔ خط تولید متادیتا", "منتشرشده"),
    ("خط تولید متادیتا", "4a707cb7", "data source", "منبع دادهٔ پشت صفحهٔ فاز ۱", "منتشرشده"),
]

# ---------------------------------------------------------------------------
# نوشتن فایل‌ها
# ---------------------------------------------------------------------------
_HEADERS = {
    "tools": ["نوع", "نام", "مسیر", "نسخه", "وضعیت", "قابلیت", "دستور اجرا"],
    "drive": ["بخش", "نام", "شناسهٔ Drive", "نوع", "حجم (بایت)", "تاریخ", "لینک"],
    "sheets": ["شیت", "شناسه", "برگه", "شناسهٔ برگه", "چه اطلاعاتی دارد", "تاریخ"],
    "supabase": ["بخش", "نام", "نوع", "ردیف", "ستون‌ها/امضا", "چه می‌دهد"],
    "linear": ["شماره", "موضوع", "فاز", "اولویت", "وضعیت", "همتای GitHub"],
    "notion": ["نام", "شناسه", "نوع", "چه دارد", "وضعیت"],
}


def _link(row_kind: str, oid: str) -> str:
    if row_kind in ("پوشه", "پوشه (خالی)"):
        return f"https://drive.google.com/drive/folders/{oid}"
    if oid.startswith("1") and row_kind == "شیت":
        return f"https://docs.google.com/spreadsheets/d/{oid}/edit"
    return f"https://drive.google.com/file/d/{oid}"


def _csv_cell(v: str) -> str:
    v = str(v)
    if any(ch in v for ch in ',"\n'):
        return '"' + v.replace('"', '""') + '"'
    return v


def _write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(",".join(_csv_cell(h) for h in header) + "\n")
        for r in rows:
            fh.write(",".join(_csv_cell(c) for c in r) + "\n")


def main(outdir: str = "docs/toolbox") -> None:
    import os
    os.makedirs(outdir, exist_ok=True)

    rows = {"tools": TOOLS, "drive": [], "sheets": SHEETS,
            "supabase": SUPABASE, "linear": LINEAR, "notion": NOTION}

    for sec, name, oid, kind, size, date in DRIVE:
        rows["drive"].append((sec, name, oid, kind, size, date, _link(kind, oid)))

    for table, data in rows.items():
        _write_csv(os.path.join(outdir, f"{table}.csv"), _HEADERS[table], data)

    # نمایهٔ مسیرها
    idx = [f"# صندوق ابزار — نمایهٔ فایل‌ها\n",
           f"نسخهٔ {META['version']} · آخرین به‌روزرسانی: {META['updated']}\n",
           f"بازتولید: `python3 tools/toolbox/build_toolbox.py`\n",
           "| فایل | ردیف | چه دارد |", "|---|---|---|"]
    for table, data in rows.items():
        idx.append(f"| [`{table}.csv`]({table}.csv) | {len(data)} | {_HEADERS[table][1]} |")
    idx += ["",
            f"**شیت:** <https://docs.google.com/spreadsheets/d/{META['sheet_id']}/edit>",
            f"**سند توضیحی:** [`../TOOLBOX.md`](../TOOLBOX.md)",
            f"**داشبورد:** `{META['dashboard_id']}`", ""]
    with open(os.path.join(outdir, "README.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(idx))

    for table, data in rows.items():
        print(f"{table:10s} {len(data):4d} ردیف")


if __name__ == "__main__":
    main()
