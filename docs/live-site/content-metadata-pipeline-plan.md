# برنامهٔ لایهای استخراج ← تحلیل/ویرایش ← جایگزاری اطلاعات سایت سرزمین آریان

> **تاریخ:** ۲۰۲۶-۱۲-۱۱ · **شاخه:** `arena/0624e46b-s-a-1` · **وضعیت:** تحقیق کامل + معماری نهایی + اسکلت فقطخواندنی + نمونهٔ ۲۵ ردیفی
> **هدف مالک:** «اطلاعات مهم و بهتدریج کل مقالات سایت، کاملاً دستهبندی و تقسیمشده، هر مقاله اطلاعات جداگانه؛ افزونهای که هر بار بخشی از اطلاعات سایت را استخراج کند و در محیط مناسب بگذارد تا بتوان ۶۰۰ تیتر/متا را راحت آنالیز و ویرایش کرد، سپس اصلاحات را روی سایت زنده جایگزین کرد. لایهلایه، کارهای کوچک و وظیفهٔ تکی برای تعداد بالا: اول استخراج، بعد ویرایش، بعد جایگزاری.»
> **قاعدهٔ طلایی این برنامه:** هر لایه فقط **یک گروه فیلد** را لمس میکند؛ هیچ نوشتن زندهای بدون `dry-run`، پشتیبان، `base_hash` و تأیید صریح مالک انجام نمیشود.

---

## ۰. خلاصهٔ تصمیم (یک نگاه)

| پرسش | پاسخ نهایی |
|---|---|
| چند مقاله داریم؟ | **۶۲۲** رکورد زنده در آخرین اسنپشات ممیزی (نه ۶۰۰): ۴۸۵ شهرستان + ۶۷ نوشته/راهنما + ۳۹ جاذبه + ۳۱ استان. |
| آیا از صفر شروع میکنیم؟ | **خیر.** افزونهٔ فقطخواندنی `sa-live-article-audit` v1.2.1 و رجیستری `docs/live-site/registry/live-articles.json` از قبل وجود دارند؛ پل امن `sa-agent/v1` در قالب هم پشتیبان تفاضلی، `owner_approved_live_edit` و بازگردانی دارد. |
| منبع واحد حقیقت سئو چیست؟ | **قالب**: `sa_seo_title` / `sa_seo_description` / `sa_og_*` / `sa_focus_keyword`؛ نه Rank Math و نه Yoast. فقط ۶ رکورد قدیمی `rank_math_*` دارند و بیتأثیراند (`docs/live-site/ROADMAP.md` فاز ۳). |
| محیط کار کجا باشد؟ | **Google Sheets** بهعنوان میز کار اصلی (جدول ۶۲۲ ردیفی، فیلتر، فرمول، قالبگذاری شرطی، ستونهای قدیم/جدید/وضعیت). **Notion** فقط برای ثبت یافتهها، **Linear** فقط برای وظیفههای لایه/بچ، **Supabase** آینهٔ ماشینی اختیاری، **GitHub** اسنپشات و تحویل بین نشستها. |
| افزونه چه باشد؟ | `sa-content-metadata` v0.1.0: فعلاً فقط `GET /status` و `GET /export?layer=…` (بدون هیچ نوشتن). نشستهای بعد `POST /preview`، `POST /apply`، `POST /revert`، `GET /verify` را روی همان پل امن اضافه میکنند. |
| اولین لایه | `L0` شناسنامه (۶۲۲ ردیف) → `L2` سئو تیتر → `L3` متا توضیحات → `L4` Open Graph → `L5` کانونیکال/robots → `L6` ساختار محتوا → `L7` بدنه. |
| اندازهٔ بچ | خواندن از وردپرس حداکثر ۱۰۰ ردیف (`per_page` سقف رسمی)، نوشتن در Sheets حداکثر ۱۲۰ ردیف در هر بازه، اعمال روی سایت حداکثر **۵۰ ردیف** در هر بچ. |

---

## ۱. آنچه در مخزن و سایت پیدا کردم (تحقیق داخلی)

| یافته | مقدار / مسیر | پیامد |
|---|---|---|
| اسنپشات زنده | `docs/live-site/registry/live-articles.json` — ۳٫۱ MB، `generated_at=2026-11-11`، ۶۲۲ رکورد `publish` | قدیمی است؛ قبل از هر تصمیم باید دوباره از سایت استخراج شود، ولی برای طراحی schema و PoC کافی است. |
| افزونهٔ ممیزی | `wp-content/plugins/sa-live-article-audit/` v1.2.1 — «کاملاً فقطخواندنی… هیچ مسیر REST عمومی ندارد»، خروجی JSON/CSV با BOM فارسی | موتور استخراج از قبل ساخته شده؛ نباید دوباره اختراع شود. |
| پل امن نوشتن | `wp-content/themes/sarzaminaryan-child/inc/agent-bridge.php` — فضای نام `/wp-json/sa-agent/v1`، پشتیبان تفاضلی `sa_agent_create_diff_backup`، قفل `owner_approved_live_edit`، `expected_modified_gmt`، `rollback_on_fail`، `sa_agent_restore` | مسیر جایگزاری از قبل امن است؛ افزونهٔ تازه باید از همان primitiveها استفاده کند، نه `update_post_meta` آزاد. |
| منبع سئو | `docs/live-site/ROADMAP.md` فاز ۳: «منبع واحد = قالب»؛ ۶۲۲ رکورد `sa_seo_title` و `sa_seo_description` دارند؛ عنوان مؤثر تکراری صفر | نوشتن به `rank_math_*` اشتباه است. allowlist فقط `sa_*` + بعدها `post_title`. |
| تحلیل اولیه روی اسنپشات ۲۰۲۶-۱۱-۱۱ | ۴۲ سئو تیتر >۶۰ نویسه · ۱۴ توضیح >۱۶۰ نویسه · ۶۷ نوشته فاقد `sa_og_title/description` · ۵۸۹ فاقد تصویر شاخص · میانگین ۱۳۰۳ واژه | اینها **عدد قطعی امروز نیستند**؛ صرفاً نشان میدهند ستونهای `issue_code` و `title_chars` لازماند. |
| قوانین مخزن | `AGENTS.md`: «هیچ نوشتن زندهای بدون تأیید مالک»، محدودیت تغییر `wp-content/plugins/**` جز `sa-*` یکبارمصرف، ثبت پیشرفت در `SESSION-STATE.md` + `.memory/wiki/{hot,roadmap,log}.md` | برنامه باید نشستپذیر و ممیزیپذیر باشد؛ افزونهٔ تازه `sa-*` است و مجاز. |

> ⚠️ `tools/wp-agent/data/county-waves.json` اسنپشات ۲۰۲۶-۱۲-۰۶ تولید محتواست، نه منبع متادیتا. شمارندهٔ ۳۴۶/۴۸۳ مربوط به رودمپ بازنویسی شهرستانهاست و نباید با ۶۲۲ رکورد کل سایت قاطی شود.

---

## ۲. تحقیق بیرونی: روش درست در وردپرس و گوگل

### ۲٫۱ گوگل: معیار کیفیت تیتر و توضیح

- گوگل میگوید هر صفحه باید `<title>` داشته باشد، تیترها **توصیفی و کوتاه** باشند، از تکرار/متن قالبی (boilerplate) و keyword stuffing پرهیز شود، نام برند فقط کوتاه و یکجا بیاید، زبان/خط تیتر همان زبان محتوای اصلی باشد، و عنوان اصلی صفحه در `<h1>` برجسته باشد [1](https://developers.google.com/search/docs/advanced/appearance/good-titles-snippets).
- تیتر لینک در نتایج جستوجو کاملاً خودکار است و از `<title>`، عنوان بصری، `h1`، `og:title`، متن برجسته و انکرتکستها ساخته میشود؛ اعمال تغییرات تا چند روز تا چند هفته طول میکشد تا خزش مجدد شود [1](https://developers.google.com/search/docs/advanced/appearance/good-titles-snippets).
- اسنیپت عمدتاً از محتوای صفحه ساخته میشود، ولی گوگل گاهی `<meta name="description">` را اگر دقیقتر باشد بهکار میگیرد؛ حد سختِ نویسهای وجود ندارد و برش بر اساس عرض دستگاه است [2](https://developers.google.com/search/docs/appearance/snippet). توضیحات باید **یکتا و صفحهمحور** باشند، اطلاعات مرتبط را جمع کنند، و برای سایتهای پایگاهدادهمحور «تولید برنامهای توضیحات» مناسب و حتی توصیهشده است، بهشرط انسانخوانا و متنوع بودن [2](https://developers.google.com/search/docs/appearance/snippet) [4](https://developers.google.com/search/blog/2007/09/improve-snippets-with-meta-description).
- متا توضیحات رتبه را مستقیم تغییر نمیدهند، ولی اسنیپت بهتر → کلیک و ترافیک بهتر [4](https://developers.google.com/search/blog/2007/09/improve-snippets-with-meta-description)؛ توضیحات تکراری/کمکیفیت نادیده گرفته میشوند [9](https://developers.google.com/search/blog/2017/06/better-snippets-for-your-users).
- نتیجه برای ما: ستونهای `title_chars`، `desc_chars`، `duplicate_group`، `boilerplate` و `language_ok` اجباریاند؛ هدف «۶۰/۱۶۰ نویسه» یک **راهنمای برش** است، نه قانون رسمی گوگل.

### ۲٫۲ وردپرس: خواندن، نوشتن و دامها

- REST API وردپرس `per_page` را حداکثر **۱۰۰** میپذیرد و تعداد کل/صفحات را در هدرهای `X-WP-Total` و `X-WP-TotalPages` میدهد؛ برای ۶۲۲ رکورد یعنی ۷ درخواست صفحهدار [1](https://developer.wordpress.org/rest-api/using-the-rest-api/pagination/). `_fields` هم payload را کم میکند [3](https://nexterwp.com/blog/wordpress-rest-api/).
- برای اسکریپت بیرونی، **Application Password** روی HTTPS با Basic Auth روش رسمی و قابل ابطال است؛ کوکی + nonce فقط داخل همان دامنه/مرورگر کار میکند [1](https://developer.wordpress.org/rest-api/using-the-rest-api/authentication/).
- متاهای محافظتشده (مثل `_yoast_*` یا کلیدهای سفارشی) بدون `register_post_meta(..., show_in_rest=true, auth_callback=...)` در REST نوشته نمیشوند؛ بدتر اینکه وردپرس ممکن است `200 OK` بدهد ولی مقدار را بیصدا دور بریزد [1](https://kahunam.com/articles/wordpress/how-to-update-yoast-seo-titles-and-meta-descriptions-via-the-wordpress-rest-api/) [8](https://developer.yoast.com/customization/apis/post-meta-rest-api/) [1](https://developer.wordpress.org/reference/functions/register_post_meta/). **بنابراین بعد از هر نوشتن، خواندن مجدد (`verify`) تنها اثبات است** [3](https://nexterwp.com/blog/wordpress-rest-api/).
- هر `register_rest_route` باید `permission_callback` داشته باشد و از `current_user_can('edit_post', $id)` استفاده کند، نه `__return_true` [1](https://developer.wordpress.org/rest-api/extending-the-rest-api/adding-custom-endpoints/).
- نگاشت رایج کلیدها: Rank Math `rank_math_title` / `rank_math_description` / `rank_math_focus_keyword` / `rank_math_canonical_url`؛ Yoast `_yoast_wpseo_title` / `_yoast_wpseo_metadesc` [4](https://en-ca.wordpress.org/plugins/bulk-seo-meta-editor-for-ai-agents/) [9](https://techearl.com/wordpress-bulk-edit-seo-meta-google-sheet). **اما سایت ما هیچ افزونهٔ سئویی فعال ندارد**؛ این نگاشت فقط برای شناخت الگوی industry است.

### ۲٫۳ الگوهای موفق قبلی (GitHub / industry)

| پروژه / منبع | الگویی که میگیریم |
|---|---|
| [trimarkdigital/yoast-bulk-meta](https://github.com/trimarkdigital/yoast-bulk-meta) [2](https://github.com/trimarkdigital/yoast-bulk-meta) | پیشفرض **dry-run**، فایل پشتیبان `meta-backup-<timestamp>.csv` قبل از نوشتن، «change-only» و idempotent، پاکسازی کش بعد از اعمال، هشدار طول تیتر/توضیح. |
| [WPPlugins/bulk-seo-meta-editor-for-ai-agents](https://github.com/WPPlugins/bulk-seo-meta-editor-for-ai-agents) [1](https://github.com/WPPlugins/bulk-seo-meta-editor-for-ai-agents) | پل REST اختصاصی با **allowlist** کلیدها، بررسی capability بهازای هر پست، `/export` CSV، `/import`، `/bulk` حداکثر ۱۰۰ آیتم، `dry_run`، `base_hash` برای جلوگیری از بازنویسی تغییریافته، پشتیبان و `revert`. |
| [CrawlCove/wordpress-seo-connector](https://github.com/CrawlCove/wordpress-seo-connector) [9](https://github.com/CrawlCove/wordpress-seo-connector) | بچهای حداکثر ۵۰ تغییر، change log با `previous_value`، بازگردانی یککلیک، dry-run، Application Password. |
| [ItinerisLtd/wp-cli-post-meta-import](https://github.com/ItinerisLtd/wp-cli-post-meta-import) [5](https://github.com/ItinerisLtd/wp-cli-post-meta-import) | `wp post meta import` با `--dry-run` پیشفرض و شمارش `updated/skipped/unchanged/failed`. |
| [aamirtechs/wp-seo-doctor](https://github.com/aamirtechs/wp-seo-doctor) [8](https://github.com/aamirtechs/wp-seo-doctor) | ممیزی آفلاین CSV: تیتر/توضیح مفقود، تکراری، خیلی کوتاه/بلند، H1 تکراری، محتوای کمحجم — دقیقاً همان ستون `issue_code` ما. |
| [Rank Math: Editing Meta at Scale](https://rankmath.com/kb/editing-seo-meta-at-scale/) [7](https://rankmath.com/kb/editing-seo-meta-at-scale/) | جریان استاندارد صنعت: Export CSV → ویرایش در **Google Sheets** → Import با گزینهٔ «Do not overwrite existing data» + پشتیبان دیتابیس قبل از import. روش خوبی است، ولی چون سایت ما `sa_*` را منبع میداند، مسیر Rank Math مستقیم قابل استفاده نیست. |
| [techearl: Bulk-Edit SEO Meta from a Google Sheet](https://techearl.com/wordpress-bulk-edit-seo-meta-google-sheet) [4](https://techearl.com/wordpress-bulk-edit-seo-meta-google-sheet) | الگوی «Sheet بهعنوان منبع کار» + WP-CLI: خانهٔ خالی = «دست نزن»، مقایسهٔ قدیم/جدید، فقط ردیفهای متفاوت نوشته شوند، `--live` جدا از dry-run، purge کش و `curl | grep '<title>'` برای تأیید. |

**جمع بندی تحقیق:** تقریباً همهٔ پیادهسازیهای موفق، چهار چیز مشترک دارند: (۱) export لایهای، (۲) جدول بیرونی قابل ویرایش، (۳) dry-run + پشتیبان + change-only + نسخه/هش، (۴) verify + purge cache + revert. ما همان را بومیسازی میکنیم.

---

## ۳. انتخاب ابزار با توجه به دسترسیهای واقعی این نشست

| ابزار | وضعیت اتصال | توانایی实测 | سهم در معماری |
|---|---|---|---|
| **Google Sheets** ✅ | متصل؛ `create_spreadsheet`, `batch_update_values`, `get_values`, `query_table`, `add_conditional_format_rule`, `set_data_validation`, `add_protected_range`, `find_replace` | ۶۲۲ ردیف × ~۱۲ ستون ≈ ۷٬۵۰۰ سلول، خیلی کمتر از سقف ۲۰ میلیون سلول. سهمیه رسمی: ۳۰۰ خواندن/نوشتن در دقیقه بهازای پروژه و ۶۰ بهازای کاربر؛ هر درخواست batch یکی حساب میشود، payload پیشنهادی ≤۲ MB، و خطاها با exponential backoff [1](https://developers.google.com/workspace/sheets/api/limits). تلهٔ شناختهشدهٔ مخزن: خواندن >۱۵۰ ردیف وسط JSON را میبُرد → بازههای ۱۲۰تایی. | **میز کار اصلی / ویرایش انسان و ایجنت**. |
| **Notion** | متصل؛ دیتابیس `SEO Findings Register — Sarzamin Aryan` و سند متدولوژی از قبل وجود دارند | محدودیت رسمی: ۱۸۰ req/min ≈ ۳ rps در پلن معمولی، `page_size` حداکثر ۱۰۰، حداکثر ۱۰۰۰ بلاک/۵۰۰ KB درخواست، متن ۲۰۰۰ نویسه [1](https://developers.notion.com/reference/request-limits). توضیح خود دیتابیس میگوید «raw exports ذخیره نکنید». | فقط **ثبت یافتههای تأییدشده** (مثلاً «۶۷ راهنما OG ندارند»)، نه ۶۲۲ ردیف خام. |
| **Linear** | متصل؛ تیم `LAK`، پروژهٔ `Sarzamin Aryan — SEO Audit & Content Roadmap` | مناسب وظیفه/بچ/وضعیت، نه سلولهای متنی ۶۲۲تایی؛ ۶۲۲ ایشو آلودگی tracker است. | **یک والد + یک ایشو برای هر لایه + یک ایشو برای هر بچ اعمال**؛ همان «تگ لینر». |
| **Supabase** | متصل؛ پروژه `yesseutgyatmxsaswghb` سالم (Postgres 17) | `execute_query` SQL کامل دارد؛ ولی ویرایش دستهجمعی متن فارسی از طریق SQL راحت نیست. | **آینهٔ ماشینی اختیاری**: جدول `content_layers` + `change_log` + `run_ledger` برای پرسوجو و قفل بین نشستها. فعلاً مرحلهٔ ۲. |
| **GitHub / مخزن** | `gh` + GraphQL در دسترس | نسخهپذیری، diff، PR، انتقال بین نشستها. `.gitignore` از قبل `*.zip`, `/backup/`, `google_drive/`, فایلهای تولیدی بزرگ را کنار میگذارد. | **اسنپشات کوچک CSV/JSONL + کد افزونه + `program-state.json`**؛ اسنپشات خام ۳ MBای تکراری نباید هر نشست کامیت شود. |

**چرا Sheets برنده شد:** هم انسان و هم ایجنت میتوانند همان ۶۰۰+ ردیف را با فیلتر، فرمول، قالبگذاری شرطی، محافظت از ستون شناسه و اعتبارسنجی وضعیت ویرایش کنند؛ کانکتورش در این نشست کاملترین `batch` را دارد؛ و سهمیهاش با ۶ بچ ۱۰۰تایی به راحتی رعایت میشود [1](https://developers.google.com/workspace/sheets/api/limits).

---

## ۴. معماری سه لایه (Three Planes)

```
[ سایت زنده WordPress ]
  ├─ sa-live-article-audit  → استخراج فقطخواندنی (موجود)
  ├─ inc/seo.php            → منبع واحد sa_seo_* (موجود)
  └─ sa-content-metadata    → REST لایهای (جدید؛ v0.1 فقط خواندنی)
        │  GET /status, /export?layer=L2&page=1&per_page=100
        ▼
[ میز کار بیرونی ]
  ├─ Google Sheets  «SA | Content Metadata Workbench»   ← ویرایش/آنالیز
  ├─ Git CSV/JSONL  tools/content-metadata/snapshots/   ← ممیزی و diff
  └─ Supabase       content_layers / change_log          ← آینه (اختیاری)
        │  dry-run → preview → approve
        ▼
[ کنترل و بازگردانی ]
  ├─ sa-agent/v1  diff-backup + base_hash + owner_approved_live_edit + revert
  ├─ Linear       والد/لایه/بچ + برچسب «متادیتا»
  ├─ Notion       یافتههای تأییدشده
  └─ SESSION-STATE.md + .memory/wiki/*  تحویل نشست بعد
```

**جریان ثابت هر لایه (هیچ استثنایی مجاز نیست):**

`Extract → Validate → Flag → Edit in Sheet → Approve → Preview(dry-run) → Backup → Apply(≤50) → Verify(read-back + HTML) → Snapshot → State update → لایه بعد`

---

## ۵. لایهها (وظیفهٔ تکی برای تعداد بالا)

| لایه | فیلدها | خروجی تحلیل | وضعیت |
|---|---|---|---|
| `L0` | `wp_id, post_type, slug, permalink, title, status, date_modified, content_hash, base_hash` | تعداد، تکرار `wp_id`، تغییرات بعد از اسنپشات | ⏳ قدم بعد |
| `L1` | `post_title`, `h1`, `h1_count`, `headings_json` | تیتر بصری vs `<h1>`، نبود H1، چند H1 | ⏳ |
| `L2` | `sa_seo_title`, `rank_math_title`(فقط گزارش), `title_chars` | `LONG_TITLE`, `BOILERPLATE`, `DUPLICATE`, `LANG_MISMATCH` | 🧪 PoC ۲۵ ردیفی ساخته شد |
| `L3` | `sa_seo_description`, `rank_math_description`, `desc_chars` | `MISSING`, `LONG_DESC`, `SHORT_DESC`, `DUPLICATE`, `KEYWORD_STUFF` | ⏳ |
| `L4` | `sa_og_title`, `sa_og_description`, `sa_focus_keyword` | `MISSING_OG` (۶۷ مورد در اسنپشات قدیم)، اختلاف با سئو تیتر | ⏳ |
| `L5` | canonical, robots, `index/follow` از HTML زنده | `NOINDEX`, `CANONICAL_MISMATCH`, `NO_CANONICAL` | ⏳ |
| `L6` | `word_count`, `faq_count`, `internal_links`, `external_link_count`, `featured`, `content_image_files` | `THIN`, `NO_FEATURED`, `NO_FAQ`, `LOW_LINKS` | ⏳ |
| `L7` | `post_content` (کامل) + `voice/anti-dup gate` | فقط بعد از تمیزشدن L0–L6؛ بدنه در Sheet نمیآید، در Git/Drive نگهداری میشود | 🔒 بعد از پایه |

> ترتیب پیشنهادی مالک («اول سئو تایتل، بعد متا توضیحات، فقط روی متا کار کنیم») دقیقاً همان `L2 → L3 → L4` است. `L7` تا اصلاح پایه شروع نمیشود.

---

## ۶. Schema دقیق Sheet (هر تب = یک لایه)

ستونهای ثابت `A…L`:

| ستون | نام | توضیح | قفل |
|---|---|---|---|
| A | `row_id` | `L2-001` … پایدار، هرگز تغییر نمیکند | ✅ |
| B | `wp_id` | شناسهٔ وردپرس؛ کلید جایگزینی | ✅ |
| C | `post_type` | `city` / `province` / `attraction` / `post` / `guide` | ✅ |
| D | `slug` | فقط خواندنی | ✅ |
| E | `permalink` | URL زنده برای probe | ✅ |
| F | `base_hash` | هش `wp_id + date_modified + old_value`؛ ضد بازنویسی تازهتر | ✅ |
| G | `old_value` | مقدار فعلی سایت در لحظهٔ استخراج | ✅ |
| H | `metric` | `title_chars` / `desc_chars` / … | ✅ |
| I | `issue_code` | `OK`, `MISSING`, `LONG_TITLE`, `DUPLICATE`, … | ✅ |
| J | `new_value` | **فقط این ستون ویرایش میشود** | ❌ |
| K | `status` | `extracted → needs_edit → edited → approved → applied → verified → skipped` | ❌ (dropdown) |
| L | `approved_by` | `owner` / `agent` / تاریخ | ❌ |

ستونهای اضافی بعد از اعمال: `M=batch_id`, `N=backup_id`, `O=applied_at`, `P=verified_at`, `Q=note`.

- محافظت: `A:I` و `M:Q` قفل؛ `J:K:L` آزاد.
- اعتبارسنجی `K` با لیست بسته؛ قالبگذاری شرطی `I != OK` → قرمز، `K = verified` → سبز.
- خانهٔ خالی در `new_value` یعنی **دست نزن**، نه «پاک کن»؛ پاککردن عمدی فقط با `status=cleared` و تأیید جداگانه [4](https://techearl.com/wordpress-bulk-edit-seo-meta-google-sheet).
- خواندن از Sheets حتماً بازههای `A1:L120`, `A121:L240` … (تلهٔ برش میانی `SESSION-STATE.md`).

---

## ۷. مشخصات افزونهٔ `sa-content-metadata`

### ۷٫۱ نسخهٔ ۰٫۱٫۰ (همین نشست — فقط خواندنی)

`wp-content/plugins/sa-content-metadata/sa-content-metadata.php`:

| مسیر |method | خروجی |
|---|---|---|
| `/wp-json/sa-meta/v1/status` | GET | نسخه، منبع فعال سئو (`theme:sa_*`)، لایهها، تعداد به تفکیک `post_type`، `generated_at` |
| `/wp-json/sa-meta/v1/export?layer=L2&post_type=city&page=1&per_page=100` | GET | ردیفهای لایه + `base_hash` + هدرهای `X-WP-Total`, `X-WP-TotalPages`, `X-SA-Layer` |

- احراز هویت: Application Password / HTTPS [1](https://developer.wordpress.org/rest-api/using-the-rest-api/authentication/)؛ `permission_callback = current_user_can('edit_posts')` [1](https://developer.wordpress.org/rest-api/extending-the-rest-api/adding-custom-endpoints/).
- صفحهبندی `per_page ≤ 100` [1](https://developer.wordpress.org/rest-api/using-the-rest-api/pagination/)؛ `orderby=ID&order=ASC` برای پایداری.
- هیچ `update_post_meta`، هیچ جدول، هیچ نوشتن، هیچ مسیر عمومی بینام و نشان.

### ۷٫۲ نسخهٔ ۰٫۲٫۰ به بعد (نشستهای بعدی)

| مسیر | رفتار |
|---|---|
| `POST /preview` | dry-run خالص: ولیدیشن `wp_id`, `base_hash`, allowlist، طول، یکتایی، عبارات ممنوعه؛ خروجی `old/new/diff` + `would_change`؛ **هیچ نوشتنی** [1](https://github.com/WPPlugins/bulk-seo-meta-editor-for-ai-agents) [2](https://github.com/trimarkdigital/yoast-bulk-meta). |
| `POST /apply` | فقط با `owner_approved_live_edit:true` + `dry_run_token` + `batch_id`؛ حداکثر ۵۰ ردیف؛ پشتیبان تفاضلی از `sa_agent_create_diff_backup`؛ change-only؛ خروجی `backup_id`, `applied`, `skipped`, `failed` [9](https://github.com/CrawlCove/wordpress-seo-connector). |
| `POST /revert` | بازگردانی از `backup_id` با همان پل موجود. |
| `GET /verify?ids=…` | خواندن مجدد متا + نمونه `<title>`/`<meta description>` از HTML زنده بعد از `cache-purge` [4](https://techearl.com/wordpress-bulk-edit-seo-meta-google-sheet). |

**Allowlist نوشتن:** `sa_seo_title`, `sa_seo_description`, `sa_og_title`, `sa_og_description`, `sa_focus_keyword`؛ در فاز جداگانه `post_title` بدون تغییر `post_name`.  
**Denylist:** `rank_math_*`, `_yoast_*`, `_edit_lock`, هر کلید `_` دار، `post_content` در فاز متادیتا. دلیل: منبع واحد قالب است و نوشتن به کلیدهای افزونههای غیرفعال بیهوده یا خطرناک است [1](https://kahunam.com/articles/wordpress/how-to-update-yoast-seo-titles-and-meta-descriptions-via-the-wordpress-rest-api/).

---

## ۸. پروتکل ایمنی (غیرقابل مذاکره)

1. **تأیید مالک** قبل از اولین `apply` هر لایه (`AGENTS.md`).
2. **پشتیبان دیتابیس کامل** از میزبان + پشتیبان تفاضلی هر ردیف (`backup_id`) [7](https://rankmath.com/kb/editing-seo-meta-at-scale/) [2](https://github.com/trimarkdigital/yoast-bulk-meta).
3. **dry-run → diff قابل مشاهده** در Sheet و در `tools/content-metadata/runs/<batch>.json`.
4. **`base_hash` / `expected_modified_gmt`**: اگر صفحهای بین استخراج و اعمال تغییر کرده باشد → `skipped: conflict`، نه بازنویسی [1](https://github.com/WPPlugins/bulk-seo-meta-editor-for-ai-agents).
5. **change-only و idempotent**: `old == new` → skip؛ اجرای دوبارهٔ همان بچ هیچ تغییری ایجاد نمیکند [4](https://techearl.com/wordpress-bulk-edit-seo-meta-google-sheet).
6. **بچ ≤ ۵۰** + مکث/صف + ثبت نتیجهٔ تککتک ردیفها [9](https://github.com/CrawlCove/wordpress-seo-connector).
7. **Verify**: خواندن مجدد از REST + probe HTML زنده؛ `200 OK` بهتنهایی اثبات ذخیره نیست [3](https://nexterwp.com/blog/wordpress-rest-api/).
8. **cache-purge** بعد از اعمال، چون کش صفحه/CDN ممکن است تیتر قدیمی نشان دهد [4](https://techearl.com/wordpress-bulk-edit-seo-meta-google-sheet).
9. **Revert** همیشه در دسترس؛ لاگ تغییرات در Git + Supabase.
10. **هیچ توکنی** در چت، مخزن یا Sheet نوشته نمیشود؛ فقط در secrets محیط/سکریتهای GitHub Actions.

---

## ۹. نقشهٔ راه گامبهگام برای نشستهای آینده

| فاز | کار یک نشست | خروجی قابل تحویل | معیار پایان |
|---|---|---|---|
| **۰** ✅ | تحقیق، معماری، اسکلت فقطخواندنی، PoC Sheet، برچسب/ایشوهای Linear | همین سند + `program-state.json` + شیت PoC | این نشست |
| **۱** | استقرار `sa-content-metadata` v0.1 و گرفتن `GET /status` + `GET /export?layer=L0` از سایت زنده | `snapshots/L0-2026-12-XX.csv` تازه، ۶۲۲ ردیف | تعداد = `X-WP-Total`، صفر `wp_id` تکراری |
| **۲** | پر کردن تب `L0` و `L2` در Sheet با ۶ بچ ۱۰۰تایی؛ قالبگذاری شرطی + قفل + dropdown | شیت کامل ۶۲۲ ردیفی | هر ردیف `base_hash` و `issue_code` دارد |
| **۳** | آنالیز `L2`: ۴۲ تیتر بلند/تکراری/قالبی اسنپشات قدیم را با دادهٔ تازه بسنج؛ فقط ردیفهای `needs_edit` را اصلاح کن | ستون `new_value` پر + `status=approved` | تأیید مالک روی همان تب |
| **۴** | `POST /preview` برای بچ اول ۵۰تایی؛ بررسی diff | `runs/L2-batch-01-preview.json` | `would_change == تعداد تأییدشده`، صفر conflict |
| **۵** | `POST /apply` همان بچ → `verify` → purge → probe | `runs/L2-batch-01-result.json` + `backup_id` | read-back برابر `new_value`، `<title>` زنده برابر |
| **۶** | تکرار بچهای ۲… تا اتمام `L2`؛ سپس همان چرخه برای `L3`, `L4`, `L5`, `L6` | لاگ کامل + بهروزرسانی Notion/Linear | «باقیماندهٔ لایه = ۰» |
| **۷** | بعد از تمیزی کامل پایه: شروع `L7` (عمق/گسترش بدنه) با همان گیتهای `check_template`, `selected_template_filter`, `voice_strip` | رودمپ جدید تعمیق محتوا | همان استاندارد موجهای `w27–w34` |

**قالب تحویل بین نشستها** (حتماً در `SESSION-STATE.md`, `.memory/wiki/hot.md`, `.memory/wiki/roadmap.md`, `.memory/wiki/log.md` و `program-state.json` بنویس):

```
active_layer: L2
phase: 4-preview
sheet_id: <...>
snapshot: 2026-12-XX / 622 records
last_batch: L2-batch-01
processed: 50 / 622
pending: 572
next_action: POST /preview for L2-batch-02 after owner approval
blocked_by: none | owner_approval | conflict | cache
rollback: backup_id=<...>
```

---

## ۱۰. نتیجهای که مالک میخواست

- ✅ اطلاعات سایت **بیرون از سایت** داریم: Sheet + CSV نسخهپذیر در Git + آینهٔ اختیاری Supabase.
- ✅ **لایهلایه و وظیفهٔ تکی**: هر لایه یک گروه فیلد، هر بچ ≤۵۰ ردیف، هر ردیف قدیم/جدید/هش/وضعیت جداگانه.
- ✅ **آنالیز راحت ۶۰۰+ ردیف**: فیلتر، `issue_code`، طول، تکراری، قالبگذاری شرطی، ستون محافظتشده.
- ✅ **جایگزاری امن**: همان پل `sa-agent/v1` با پشتیبان، dry-run، `base_hash`، تأیید مالک، verify و revert.
- ✅ **ادامه و تعمیق مقالات** فقط بعد از بستهشدن `L0–L6` شروع میشود؛ «اول پایه با دقت اصلاح شود».

---

---

## ۱۱. منابع

**گوگل:** [1](https://developers.google.com/search/docs/advanced/appearance/good-titles-snippets) · [2](https://developers.google.com/search/docs/appearance/snippet) · [3](https://developers.google.com/search/docs/fundamentals/seo-starter-guide) · [4](https://developers.google.com/search/blog/2007/09/improve-snippets-with-meta-description) · [9](https://developers.google.com/search/blog/2017/06/better-snippets-for-your-users) · [1](https://developers.google.com/workspace/sheets/api/limits)

**وردپرس رسمی:** [1](https://developer.wordpress.org/rest-api/using-the-rest-api/pagination/) · [1](https://developer.wordpress.org/rest-api/using-the-rest-api/authentication/) · [1](https://developer.wordpress.org/reference/functions/register_post_meta/) · [1](https://developer.wordpress.org/rest-api/extending-the-rest-api/adding-custom-endpoints/) · [8](https://developer.yoast.com/customization/apis/post-meta-rest-api/)

**GitHub / industry:** [2](https://github.com/trimarkdigital/yoast-bulk-meta) · [1](https://github.com/WPPlugins/bulk-seo-meta-editor-for-ai-agents) · [9](https://github.com/CrawlCove/wordpress-seo-connector) · [5](https://github.com/ItinerisLtd/wp-cli-post-meta-import) · [8](https://github.com/aamirtechs/wp-seo-doctor) · [7](https://rankmath.com/kb/editing-seo-meta-at-scale/) · [4](https://techearl.com/wordpress-bulk-edit-seo-meta-google-sheet) · [4](https://en-ca.wordpress.org/plugins/bulk-seo-meta-editor-for-ai-agents/) · [1](https://kahunam.com/articles/wordpress/how-to-update-yoast-seo-titles-and-meta-descriptions-via-the-wordpress-rest-api/) · [3](https://nexterwp.com/blog/wordpress-rest-api/) · [1](https://developers.notion.com/reference/request-limits)

## ۱۲. اجرای واقعی (افزودهٔ ۲۰۲۶-۱۲-۱۱): چطور همین امشب استخراج را شروع کنیم

سندباکس Arena به `sarzaminaryan.ir` دسترسی ندارد (TLS/شبکه بسته است؛ خروجی `curl` = `SSL_ERROR_SYSCALL`).
پس «استخراج» باید جایی اجرا شود که به سایت وصل است؛ همان جایی که `tools/wp-agent` اجرا می‌شود.

### ۱۲٫۱ سه مسیر توزیع افزونه (به ترتیب سادگی برای مالک)

| مسیر | کار مالک | پیش‌نیاز | وضعیت |
|---|---|---|---|
| **A. ZIP از Release** | دانلود `sa-content-metadata-0.1.0.zip` از [Release](https://github.com/sarzaminaryan-arch/S.A.1/releases/tag/content-metadata-v0.1.0) → پیشخوان → افزونه‌ها → افزودن → بارگذاری → فعال‌سازی | دسترسی مدیر وردپرس | ✅ آماده |
| **B. گردش‌کار استخراج (بدون نصب)** | Actions → **Content metadata extract** → Run workflow | همان سه Secret موجود `wp-agent` | ⏳ نیاز به تأیید مالک برای اجرا |
| **C. شیم قالب (بدون نصب افزونه)** | فقط `release-child-theme` بعدی | انتشار قالب | ❌ انجام نشده؛ پیشنهاد برای نشست بعد |

مسیر B برای شروع کافی است: `extract.py` امروز آزمون آفلاین را پاس کرده و در Build gates هم لحاظ شده.
اگر مالک مسیر A را ترجیح می‌دهد، فقط نصب می‌کند؛ گردش‌کار B هم به همان افزونه نیاز دارد، پس نصب A پیش‌نیاز B است.
(اگر افزونه فعال نباشد، `GET /sa-meta/v1/status` با ۴۰۴ برمی‌گردد و گردش‌کار قبل از هر استخراج همان را نشان می‌دهد.)

### ۱۲٫۲ سنجش «سرد بودن شروع» بدون رمز: افزونهٔ wp-agent

می‌توان همین حالا، بدون هیچ نصب افزونه‌ای، با گردش‌کار `wp-agent` یک **پیش‌کاوش فقط‌خواندنی** ساخت:
`{"cmd":"list","type":"city","per_page":100,"page":1}` تا `page=5` — دقیقاً ۴۸۵ ردیف شهرستان.
این خروجی جایگزین `L0` نیست (متن بدنه ندارد، `sa_*` هم ندارد) ولی **تازگی داده** و **تعداد واقعی امروز** را ثابت می‌کند.

### ۱۲٫۳ چرا `/preview` و `/apply`ی افزونهٔ مستقل لازم نیست

پل موجود قالب (`inc/agent-bridge.php`, `/wp-json/sa-agent/v1`) از قبل همهٔ ضمانت‌های لازم را دارد:

| تضمین | جای پیاده‌سازی |
|---|---|
| پشتیبان تفاضلی هر ردیف + `backup_id` | `sa_agent_create_diff_backup` |
| ردِ نوشتن روی نسخهٔ تازه‌تر | `expected_modified_gmt` → `sa_agent_stale` (409) |
| قفل تأیید مالک برای متن نوشتهٔ منتشرشده | `owner_approved_live_edit` |
| allowlist متا | `sa_agent_meta_key_writable` — کلیدهای `_`دار رد؛ `sa_*` آزاد |
| بازگردانی | `/restore/<backup_id>` |
| پاک‌سازی کش و رابطه‌ها | داخل `sa_agent_update_post` |

پس نقشهٔ عملی این است: `L2/L3/L4` فقط از طریق `cmd=update` با `meta_file` (بدون `content_file`) و `--owner-approved-live-edit`؛
`dry_run` واقعی = همان مسیر با `owner_approved_live_edit` نبودن (برای متا، سمت سایت تغییر ایجاد نمی‌کند چون `sa_agent_live_content` فقط برای `fields` است — پس **قبل از اولین بچ باید یک ردیف آزمایشی با تغییر متا و بدون متن، تأیید شود**).

### ۱۲٫۴ نسخه‌بندی تازه (این نشست)

- `sa-content-metadata` v0.1.0 در سندباکس PHP ندارد؛ در Release workflow (`content-metadata-v0.1.0`، Run موفق) روی رانر با `php -l` سنجیده شد و ZIP منتشر شد.
- `extract.py` و `test_extract.py` روی Python 3.11/3.12 سبز؛ در Build gates commit `1492a95` هر دو مرحلهٔ «Byte-compile every tool» و «Content metadata extractor» **success** شدند.
- اسنپ‌شات‌ها (`snapshots/`, `runs/`, `raw/`) در `.gitignore`اند و از artifact گردش‌کار (۳۰ روز) بازیابی می‌شوند.

---

## ۱۳. فاز ۲ — اسنپ‌شات پایگاه داده در Supabase (اجرا شد، ۲۰۲۶-۱۲-۱۱)

هدف فاز ۲ سنجش «وضع موجود» است، نه نوشتن روی سایت. مالک پایگاه دادهٔ وردپرس را به CSV
(`IR_posts.csv`، ۱۳٬۳۰۱٬۷۲۱ بایت، md5 `2ded469a57243061205d612dec88a7b4`) روی Drive گذاشت و
همین حالا در پروژهٔ `yesseutgyatmxsaswghb` بالا آمده است.

### ۱۳٫۱ معماری واردکردن داده — «پنجرهٔ موقت + RPC»

کلیدهای عمومی Supabase (و همچنین anon JWT) هرگز اجازهٔ نوشتن مستقیم روی جدول را ندارند:

| لایه | تضمین |
|---|---|
| `alter table … enable row level security` روی همهٔ جدول‌های `cm_*` بدون هیچ policy | خواندن/نوشتن مستقیم با کلید عمومی ناممکن است |
| نوشتن فقط از راه توابع `security definer` | منطق در `search_path = public` قفل است |
| هر RPC فقط وقتی کار می‌کند که `cm_config.ingest_open = 'on'` | دفترچهٔ خطای ۴۲۵۰۱ «ingest window closed» |
| سقف مصرف: `sum(cm_imports.rows_seen) ≤ cm_config.ingest_budget` | جلوگیری از بازنویسی ناخواسته انبوه |
| `cm_close_ingest()` فقط برای `service_role` | بستن پنجره در پایان هر نشست |
| کلید `sb_publishable_…` در هدر `apikey` (نه `Authorization`) | کلیدهای تازهٔ Supabase فقط همین را می‌پذیرند |

بازکردن پنجره یک تصمیم آگاهانهٔ مالک است: یا `execute_query` روی
`update public.cm_config set value='on' where key='ingest_open'` (به‌همراه `ingest_budget`)،
یا `arm_ingest.py --arm --budget N` اگر `SUPABASE_MANAGEMENT_TOKEN` در محیط باشد.
بستن: `select public.cm_close_ingest();`

### ۱۳٫۲ اسکریپت‌ها (همه روی رانر اجرا می‌شوند، نه از سندباکس)

| فایل | کار |
|---|---|
| `tools/content-metadata/import_csv.py` | دانلود از Drive با بررسی md5 ← پاک‌سازی HTML ← متن/هش/تعداد واژه ← `rpc/cm_ingest_csv` دسته‌ای (پیش‌فرض ۴۰) |
| `tools/content-metadata/analyze_links.py` | استخراج `<a href>` ← تفکیک داخلی/خارجی ← HEAD/GET با ۸ worker ← `rpc/cm_ingest_links` |
| `tools/content-metadata/dup_check.py` | شی‌نگل ۴ واژه‌ای ← جفت کاندید از نمایهٔ معکوس ← جاکارد دقیق ← `rpc/cm_ingest_dups` |
| `tools/content-metadata/arm_ingest.py` | باز/بست وضعیت/بودجهٔ پنجره از راه Management API |
| `tools/content-metadata/sql/{schema,functions}.sql` | آینهٔ idempotent DDL، تا بازسازی پروژه یک دستور باشد |

نقطهٔ گردش‌کار `.github/workflows/content-metadata-ingest.yml` است و **با push روی
`tools/content-metadata/trigger/ingest.json`** اجرا می‌شود، نه `workflow_dispatch`:
در GitHub فقط گردش‌کارهای موجود روی شاخهٔ پیش‌فرض dispatchپذیرند و این شاخه تا مرج‌شدن PR
#428 چنین نیست. خود CSV هرگز وارد گیت نمی‌شود (۱۳ مگابایت، فقط در `/tmp` رانر).
گزارش‌های تولیدی (`runs/ingest-last.log` و `runs/*.json`) عمداً commit می‌شوند تا
نتیجه حتی وقتی دسترسی به لاگ Actions از سندباکس ممکن نیست، خواندنی باشد.

### ۱۳٫۳ نتیجهٔ عملی (اسنپ‌شات ۲۰۲۶-۱۲-۱۱)

| شاخص | مقدار |
|---|---|
| مقاله‌ها | ۶۸۱ (city ۴۸۳، attraction ۹۳، guide ۶۷، province ۳۱، page ۷) |
| مجموع واژه | ۱٬۰۱۴٬۹۲۸ — میانگین ۱٬۴۹۰ واژه؛ شهرستان ۱٬۴۹۸ |
| بدون تصویر شاخص | ۶۱ |
| لینک‌ها | ۴٬۳۳۰ (مقصد یکتا ۹۲۵؛ داخلی ۶۶۴) |
| مقصد ۴۰۴ | ۳۶ — از این میان فقط **۵** لینک داخلی و مربوط به خطای نامک است |
| مقصد ۴۰۳/۵۲۲/خطای شبکه | ۳۳ + ۲۸ + ۱۳ = ۷۴ — محدودیت ربات/جغرافیایی میزبان، نه مرگ لینک |
| محتوای تکراری (جاکارد ≥ ۰٫۷۰) | **۰** — بالاترین شباهت ۰٫۴۶ بین شهرستان‌های هم‌استان با قالب مشترک |

دو نکتهٔ مهم که باید در تصمیم‌گیری بعدی لحاظ شوند:

1. **لینک شکسته در این سایت مسئلهٔ محتوایی نیست.** هر ۵ مورد یک الگو دارند:
   نامک با `-city` یا املای `hamadan` ساخته شده، ولی مقاله با نامک کوتاه (`yazd`, `hamedan`) منتشر شده است.
   اصلاح از مسیر `sa-agent` یک ویرایش بدنهٔ متن است (`post_content`) — عملیاتی که پل عمداً رد می‌کند؛
   پس در نقشهٔ فاز ۳ باید یا `wp-cli` روی رانر سایت باشد یا مالک دستی اصلاح کند.
2. **«تکرار محتوا» با آستانهٔ ۷۰٪ صفر است، ولی قالب مشترک زیاد است.** ۱۰ جفت با هم‌پوشانی ۶۱–۶۴٪
   همگی شهرستان‌های یک استان‌اند؛ یعنی عملاً «الگوی نوشتاری یکسان» دارند نه نسخهٔ کپی‌شده.
   آستانهٔ معقول‌تر برای بازبینی انسانی ۰٫۵۵ است و خروجی `dup_check.py`
   این فهرست را مستقل از آستانه در `closest_by_containment` هم می‌دهد.

### ۱۳٫۴ سئو: اسنپ‌شات را باور نکنید

در CSV، `yoast_title` و `yoast_desc` هر ۶۸۱ ردیف خالی‌اند و `rank_title`/`rank_desc` فقط ۶ ردیف پر دارند.
این با واقعیت زندهٔ سایت (۶۲۲/۶۲۲ `sa_seo_title`) نمی‌خواند، چون مقادیر واقعی روی سایت در
متای تم (`sa_*`) ذخیره شده‌اند، نه در جدول‌های Yoast/RankMath.
پس جداول `cm_post_meta` فقط «آرشیو گذشتگان»اند و **هرگز** مبنای تصمیم سئو نیستند.
تصمیم فاز ۱ هم بر همین پایه بود: نوشتن هدف همیشه `sa_*` است، نه `rank_math_*`/`_yoast_*`.

### ۱۳٫۵ داشبورد

Google Sheets: «داشبورد محتوای سرزمین آریان — Supabase»
شناسه `1Rq2yTaGz_-Pa5_4aI-yE-e1Tsg3vNkPlygOJkBoeRxg`
با برگه‌های `OVERVIEW`, `BROKEN_LINKS`, `DUPLICATES`, `POST_TYPES`, `SEO`, `README`.
داشبورد از دیتابیس همان لحظهٔ ورود ساخته شده است؛ برای تازه‌سازی، پنجره را باز کنید،
داده را دوباره بریزید و همان مقادیر را در برگه‌ها بنویسید.

### ۱۳٫۶ دسترسی‌ها

- `IR_posts.csv` موقتاً «هر کسی با لینک» خواندنی شد تا رانر بتواند دانلود کند و **پس از پایان واردکردن،
  دوباره خصوصی شد** (`make_private` در همان نشست).
- در گیت هیچ کلید خصوصی‌ای نیست. کلید `sb_publishable_…` عمداً ثابت در گردش‌کار است:
  این کلید عمومی است، اجازهٔ تماس مستقیم با جدول‌ها را ندارد، و فقط از راه RPCهای پشت پنجرهٔ
  موقت اثر دارد. اگر سیاست پروژه سخت‌تر شد، به `vars` مخزن منتقل شود.
