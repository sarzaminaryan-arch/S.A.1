# PamisVPN — اسکن واقعیِ داده‌های Drive

این ابزار فقط برای ثبت سلامت واقعی است؛ CI سبز، اتصال VPN روی گوشی یا سالم بودن کانفیگ‌ها را ثابت نمی‌کند. هیچ‌کدام از فایل‌های اپ اندروید تغییر نمی‌کند و هیچ کانفیگ خام، رمز، UUID، هاست یا نام پروفایل در گزارش خروجی قرار نمی‌گیرد.

## شواهد و محدوده

- پوشه Drive: `1rRzvPeIu5RC_8farNJyXBESN6z8DnIq1`.
- گزارش گوشی: `1AmR6ZVLtxJE3KCadiisA16yEtDdogzJs`؛ نسخه تکراری با MD5 یکسان: `102wptoepja5G9KqCcBW_12iSp9k6zfw8`. SHA-256: `ba3fc5abea7f448306e38ac3bb64aa59af8d6e1c4eed05e28f80297fe0bb7c8f`.
- گزارش گوشی از commit `5cd453439b12`، Xiaomi `2207117BPG`، Android 13، در `2026-12-26T15:40:02.549Z` است: `total=6588`, `good=0`, `bad=896`, `unknown=5692`, `valid=5977`, `invalid=611`, `TCP reachable=205/400`, `deep=90/90 failed`, `deep skipped=115`.
- آرشیو Drive `1nsaCShBIBqQWB7iBigMka58E1wH4iCUl` فقط سورس و `sources.json` دارد؛ فایل کانفیگ خام یا لینک اشتراک شخصی در آن نیست. گزارش گوشی هم هیچ `vless://`/`vmess://`/`trojan://`/`ss://` خامی ندارد. `sources.json` آرشیو با نسخه مخزن یکسان است (SHA-256 `3e843b87485e50ef4bd1ad4369e45c4586c2d79859f5ec7220dacb3967ba400d`).
- هفت منبع عمومی در زمان شروع اسکن گوشی (`2026-12-26T15:39:41Z`) با GitHub API به commit و blob دقیق آن زمان پین می‌شوند. بازسازی فعلی `6585` کانفیگ یکتا، `5974` معتبر و `611` نامعتبر می‌دهد: سه ورودی معتبرِ گزارش گوشی در داده‌های عمومی بازسازی‌شده نیستند و به‌صورت قطعی معلوم نیست که اشتراک شخصی، تغییر لحظه‌ای یا دادهٔ حذفشده بوده‌اند. بنابراین این بازسازی «همان مجموعه منابع» است، نه ادعای بایت‌به‌بایت بودن `6588` ورودی گوشی.

## روش

- `Profile.kt`, `LinkParser.kt`, `Validator.kt`, `XrayConfigBuilder.kt`, `HealthChecker.kt` عیناً از اپ کامپایل می‌شوند (Kotlin `2.0.21`). برای Base64، کد AOSP Android 7 پین شده است؛ منطق decode آن با Android 13 یکسان است. `org.json` نسخه `20240303` همان نسخه تست اپ است.
- `CoreManager.kt` این ابزار فقط یک پل دسکتاپ است: هسته رسمی Xray `v26.12.22` با SHA-256 `70d9c5eaee8950b117c1a00ee118ae1e65d3bfd4217c7447a4b37b0cb9d7d34e`، یک inbound SOCKS محلی و درخواست HTTPS به همان دو endpoint اپ. هر URL حداکثر ۱۲ ثانیه و دو تلاش دارد؛ فقط HTTP 200/204 موفق است. `freedom` کنترل مستقیم است.
- محدودیت‌های اپ حفظ می‌شوند: حداکثر ۴۰۰ کاندیدا، حداکثر ۹۰ تست عمیق، توقف پس از ۲۵ سالم، حداکثر ۲ کانفیگ از هر هاست، و `fragment=true` پیش‌فرض. این اجرا Linux runner است؛ تونل Android/VpnService و اتصال روی گوشی را تست نمی‌کند.
- فایل‌های خام اشتراک فقط در `$RUNNER_TEMP` هستند و در artifact یا Drive آپلود نمی‌شوند. خروجی فقط شمارش تجمیعی و متادیتای عمومی منابع است.

## اجرا

از ریشه مخزن، با JDK 17 و Node/npm:

```bash
WORK="$PWD/.tmp/pamis-live"
python3 parmisvpn/pamisvpn-android/tools/live-scan/build_harness.py --work "$WORK"
python3 -m unittest discover -s parmisvpn/pamisvpn-android/tools/live-scan -p 'test_*.py'
java -cp "$WORK/classes:$WORK/kotlin/lib/*" com.pamisvpn.live.LiveScanKt selftest
python3 parmisvpn/pamisvpn-android/tools/live-scan/fetch_sources.py --out "$WORK/sources"
java -cp "$WORK/classes:$WORK/kotlin/lib/*" com.pamisvpn.live.LiveScanKt parse "$WORK/sources" "$WORK/parse.json"
# پس از قرار دادن باینری رسمی Xray در مسیر XRAY:
java -cp "$WORK/classes:$WORK/kotlin/lib/*" com.pamisvpn.live.LiveScanKt scan "$WORK/sources" "$WORK/result.json" "$XRAY"
```

گردش‌کار `PamisVPN live health scan` با push روی `arena/**` و تغییر همین ابزار اجرا می‌شود؛ برای اجرای دستی پس از وجود workflow روی شاخه پیش‌فرض نیز `workflow_dispatch` دارد. هیچ مرج یا PR برای اجرای آن لازم نیست.
