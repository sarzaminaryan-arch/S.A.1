# 💎 PamisVPN

کلاینت VPN اندروید با رابط **شیشه‌ای کریستال سیاه**، مبتنی بر هسته **Xray**، که کانفیگ‌های رایگان را از **GitHub** می‌گیرد، **واقعاً تست می‌کند** و کانفیگ‌های خراب را با **علامت قرمز ✕** نشان می‌دهد.

## چطور سالم و خراب را تشخیص می‌دهد؟
| مرحله | کار | نتیجه خراب |
|---|---|---|
| ۰ — ساختار | حذف ورودی‌های ساختگی: `127.0.0.1`، IP محلی، UUID الکی، کلید Reality ناقص، cipher ناشناخته | 🔴 INVALID |
| ۱ — شبکه | resolve دامنه (IP محلی = DNS مسموم) + باز بودن پورت TCP | 🔴 DEAD |
| ۲ — تست واقعی | یک نمونه Xray بالا می‌آید و از داخل پروکسی یک درخواست HTTPS به `generate_204` می‌زند. فقط اگر جواب بیاید سبز می‌شود | 🔴 «پورت باز ولی ترافیک عبور نمی‌دهد» |

سبز = تست واقعی موفق و سریع · 🟡 زرد = کار می‌کند ولی کند (>۲ ثانیه) · 🔴 قرمز = خراب.
برای شروع سرد، context کتابخانهٔ gomobile مقداردهی می‌شود و تست تأخیر در صورت در دسترس نبودن `gstatic.com`، با `google.com/generate_204` هم امتحان می‌شود؛ نتیجهٔ سبز فقط بعد از پاسخ واقعی Xray ثبت می‌گردد.
هنگام اتصال هم دوباره تأیید می‌شود؛ اگر کانفیگ وصل نشد، **خودکار بعدی** امتحان می‌شود و قرمز می‌گردد.

## بهترین نوع برای ایران (رایگان)
۱. **VLESS + Reality (tcp, `xtls-rprx-vision`)** — فعلاً مقاوم‌ترین؛ اپ بیشترین امتیاز را به آن می‌دهد.
۲. **VLESS/Trojan + WS یا gRPC + TLS پشت CDN (Cloudflare)** — همراه با **Fragment** (روشن در تنظیمات اپ).
۳. Shadowsocks/VMess ساده — کم‌ترین اولویت (راحت شناسایی می‌شوند).

> عملکرد بسته به اپراتور (همراه اول، ایرانسل، مخابرات…) فرق می‌کند؛ برای همین تست واقعی روی گوشی خودتان انجام می‌شود، نه روی سرور.

## منابع GitHub
در `app/src/main/assets/sources.json` (قابل ویرایش، هر منبع چند mirror دارد؛ اگر `raw.githubusercontent.com` بسته بود، jsDelivr امتحان می‌شود):
- barry-far/V2ray-Config · MatinGhanbari/v2ray-configs · MhdiTaheri/V2rayCollector
- 10ium/V2Hub3 · mahdibland/V2RayAggregator
- هنگام بیلد یک نسخه آفلاین (`seed_configs.txt`) داخل APK گذاشته می‌شود تا اگر GitHub باز نشد، اپ خالی نماند.
- قوانین مسیریابی ایران: [Chocolate4U/Iran-v2ray-rules](https://github.com/Chocolate4U/Iran-v2ray-rules) (سایت‌های `.ir` مستقیم باز می‌شوند)

## ساخت APK بدون نصب Android Studio (فقط با GitHub)
1. یک مخزن **خصوصی یا عمومی** جدید بسازید و محتوای این پوشه را در ریشه آپلود کنید.
2. تب **Actions** → «Build PamisVPN APK» → **Run workflow**.
3. بعد از ~۸ دقیقه، APK در **Artifacts** و بخش **Releases** است.
4. یا فایل `AGENT_TASK.md` را به **Copilot coding agent** بدهید (Issue بسازید و به Copilot اساین کنید).

### امضای اختصاصی (اختیاری)
به‌صورت پیش‌فرض با کلید debug امضا می‌شود (برای نصب مستقیم کافی است). برای انتشار جدی یک keystore بسازید و در `app/build.gradle.kts` به `signingConfigs` وصل کنید؛ رمزها را فقط در **Settings → Secrets** نگه دارید.

## 🔐 «VPN اختصاصی خودم» (امن‌ترین حالت)
کانفیگ‌های عمومی را افراد ناشناس اداره می‌کنند و **می‌توانند ترافیک شما را ببینند**. برای حریم خصوصی واقعی:
1. یک VPS خارج از ایران بگیرید و پنل [3x-ui](https://github.com/MHSanaei/3x-ui) نصب کنید.
2. یک inbound از نوع **VLESS + Reality** بسازید و لینک `vless://…` را کپی کنید.
3. در اپ دکمه **«➕ افزودن از کلیپ‌بورد»** را بزنید؛ کانفیگ شما با اولویت اول و برچسب شخصی ذخیره و تست می‌شود.
4. آدرس ساب‌اسکریپشن (`https://…`) هم قابل افزودن است.

## گزارش و عیب‌یابی (فقط محلی)
دکمهٔ **«🐞 گزارش برنامه»** یک پنل گزارش باز می‌کند. داخل پنل می‌توان گزارش را **کپی**، در `Downloads/pamisvpn-log.txt` **دانلود**، **اشتراک‌گذاری** یا **پاک** کرد. هیچ گزارش یا لاگ به سرور ارسال نمی‌شود.

گزارش از اولین اجرا شامل نسخهٔ اپ و commit کوتاه، مدل دستگاه، اندروید، ABI، نتیجهٔ `initCoreEnv` و وضعیت geo فایل‌ها، HTTP/بایت‌های دریافت، شمارندهٔ parse و ردشده، شروع/پایان اسکن و مدت آن، مرحله و نوع پروتکل/transport/security برای شکست‌ها، تست کنترلی `freedom`، رویدادهای VPN و کرش‌ها است. خطاهای تکراری یک بار با شمارنده نگه داشته می‌شوند. UUID، رمز، کلید، لینک اشتراک، آدرس/IP/دامنه/SNI و مقادیر حساس حتی در exceptionها حذف می‌شوند. فایل private و خروجی هر دو حداکثر ۱ مگابایت‌اند و ورودی‌های قدیمی حذف می‌شوند.

تست‌های ردکشن در workflow معمولی APK اجرا می‌شوند. تست emulator، clipboard و MediaStore با workflow جداگانهٔ **PamisVPN diagnostics emulator tests** (Run workflow) انجام می‌شود؛ نتیجهٔ instrumentation در artifact جداگانه قرار می‌گیرد. تا وقتی گزارش واقعی گوشی بررسی نشده، این بخش به‌معنای اثبات حل‌شدن اتصال نیست.

## ساختار پروژه
```
app/src/main/java/com/pamisvpn/app/
 ├─ MainActivity.kt · PamisApp.kt
 ├─ model/Profile.kt          مدل کانفیگ + وضعیت سلامت
 ├─ parser/LinkParser.kt      vless/vmess/trojan/ss
 ├─ parser/Validator.kt       مرحله ۰
 ├─ health/HealthChecker.kt   مراحل ۱ و ۲
 ├─ core/CoreManager.kt       اتصال به libv2ray.aar (Xray)
 ├─ core/XrayConfigBuilder.kt JSON هسته (TUN, routing, fragment)
 ├─ data/SourceRepository.kt  دریافت از GitHub + mirror + آفلاین
 ├─ data/Store.kt             تنظیمات و کش
 ├─ vpn/PamisVpnService.kt    VpnService + اتصال هوشمند
 └─ ui/                       Compose (شیشه کریستال سیاه)
```

## نیازمندی‌ها
JDK 17 · Gradle 8.10 · compileSdk 35 · minSdk 24 (اندروید ۷+) · ABI: arm64-v8a, armeabi-v7a, x86_64 (برای emulator تست).

## لایسنس و هشدار
هسته Xray و `libv2ray` تحت **GPL-3.0** هستند؛ مخزن را متن‌باز (GPL-3.0) نگه دارید. استفاده از VPN و کانفیگ‌های عمومی بر عهده کاربر است.
