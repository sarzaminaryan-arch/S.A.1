# `sa-content-metadata` — افزونهٔ استخراج لایهای متادیتا

**نسخهٔ فعلی: ۰٫۱٫۰ — فقطخواندنی (Read-only).**

این افزونه پیادهسازی مرحلهٔ «استخراج» از برنامهٔ زیر است:

[`docs/live-site/content-metadata-pipeline-plan.md`](../../../docs/live-site/content-metadata-pipeline-plan.md)

## هدف

هر بار **یک لایهٔ کوچک** از اطلاعات ۶۲۲ مقالهٔ زنده را بیرون بدهد تا در Google Sheets تحلیل/ویرایش شود و سپس با پل امن `sa-agent/v1` جایگزینی شود. این نسخه هیچ نوشتنی انجام نمیدهد.

## مسیرها

| مسیر | توضیح |
|---|---|
| `GET /wp-json/sa-meta/v1/status` | نسخه، منبع سئو (`theme:sa_*`)، لایهها، تعداد به تفکیک نوع محتوا |
| `GET /wp-json/sa-meta/v1/export?layer=L2&post_type=city&page=1&per_page=100` | ردیفهای همان لایه + `base_hash` + هدرهای `X-WP-Total` / `X-WP-TotalPages` |

نمونه:

```bash
curl -sS --user "USER:APP_PASSWORD" \
  "https://sarzaminaryan.ir/wp-json/sa-meta/v1/export?layer=L2&post_type=city&per_page=100&page=1" \
  -o L2-city-page1.json
```

## لایهها

| لایه | کلیدها |
|---|---|
| `L0` | شناسهها + `content_hash` |
| `L1` | `title`, `h1`, `h1_count`, `content_hash` |
| `L2` | `sa_seo_title`, `rank_math_title` (فقط گزارش) |
| `L3` | `sa_seo_description`, `rank_math_description` (فقط گزارش) |
| `L4` | `sa_og_title`, `sa_og_description`, `sa_focus_keyword` |
| `L5` | `rank_math_canonical_url`, `rank_math_robots` (فقط گزارش) |

> منبع واحد سئو در این سایت **قالب** است، نه Rank Math/Yoast. کلیدهای `rank_math_*` صرفاً برای مقایسه خوانده میشوند و در نسخههای بعدی هم **نوشته نخواهند شد**.

## امنیت

- احراز هویت: Application Password روی HTTPS (`curl --user`).
- `permission_callback`: `current_user_can( 'edit_posts' )` برای هر دو مسیر.
- `per_page` حداکثر ۱۰۰؛ `orderby=ID&order=ASC` برای صفحهبندی پایدار.
- `base_hash` = بریدهٔ SHA256 از `wp_id | post_modified_gmt | layer | مقادیر فیلدها`؛ بعدها در `/preview` و `/apply` جلوی بازنویسی نسخهٔ تازهتر را میگیرد.
- هیچ توکنی در مخزن نیست.

## نسخههای بعدی (انجامنشده)

`POST /preview` (dry-run)، `POST /apply` (با `owner_approved_live_edit` + پشتیبان تفاضلی)، `POST /revert`، `GET /verify`. همگی باید از primitiveهای موجود در `inc/agent-bridge.php` استفاده کنند: `sa_agent_create_diff_backup`, `sa_agent_update_post`, `sa_agent_restore`.

## قاعدهٔ مالک

هیچ نوشتن زندهای بدون تأیید صریح مالک، dry-run، پشتیبان و تأیید مجدد (`verify`) مجاز نیست. تا قبل از آن، این افزونه فقط میخواند.
