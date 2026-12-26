# 🤖 دستور کار برای ایجنت (GitHub Copilot coding agent / هر ایجنت دیگر)

> این فایل را به ایجنت بدهید: «`AGENT_TASK.md` را بخوان و انجام بده.»

## هدف
این مخزن، سورس کامل اپ اندروید **PamisVPN** است (Kotlin + Jetpack Compose + هسته Xray).
کار شما: **پروژه را بیلد کنید تا یک APK قابل نصب بسازد** و اگر خطای کامپایل بود، رفعش کنید.
طراحی (شیشه‌ای کریستال سیاه) و منطق برنامه را **تغییر ندهید**؛ فقط خطاها را رفع کنید.

## ساختار مهم
| فایل | وظیفه |
|---|---|
| `.github/workflows/build-apk.yml` | بیلد در GitHub Actions؛ AAR هسته و geo-ها را دانلود می‌کند |
| `app/src/main/assets/sources.json` | لیست منابع GitHub (با mirror) |
| `parser/LinkParser.kt` | پارس vless / vmess / trojan / ss |
| `parser/Validator.kt` | مرحله ۰: تشخیص کانفیگ ساختگی (127.0.0.1، UUID الکی، …) |
| `health/HealthChecker.kt` | مرحله ۱: TCP + مرحله ۲: تست واقعی با Xray |
| `core/CoreManager.kt` | **تنها فایلی که به `libv2ray.aar` وابسته است** |
| `core/XrayConfigBuilder.kt` | ساخت JSON هسته (TUN، routing ایران، fragment) |
| `vpn/PamisVpnService.kt` | VpnService + صف اتصال هوشمند |
| `ui/*` | رابط Compose |

## مراحل
1. ورک‌فلو **Build PamisVPN APK** را اجرا کنید (Actions → Run workflow) یا روی شاخه اصلی push کنید.
2. اگر در مرحله Gradle خطا بود، لاگ را بخوانید و رفع کنید. محتمل‌ترین نقطه خطا `CoreManager.kt` است
   چون API فایل `libv2ray.aar` ممکن است با نسخه جدید فرق کرده باشد. برای دیدن API واقعی:
   ```bash
   unzip -p app/libs/libv2ray.aar classes.jar > /tmp/c.jar
   javap -cp /tmp/c.jar libv2ray.Libv2ray libv2ray.CoreController libv2ray.CoreCallbackHandler
   ```
   امضاهای مورد استفاده ما:
   - `Libv2ray.initCoreEnv(String path, String key)`
   - `Libv2ray.newCoreController(CoreCallbackHandler)` → `CoreController`
   - `CoreController.startLoop(String configJson, int tunFd)` / `stopLoop()` / `measureDelay(String url)`
   - `Libv2ray.measureOutboundDelay(String configJson, String url)` → `long` (ms)
   - `Libv2ray.checkVersionX()`
   - `CoreCallbackHandler { long startup(); long shutdown(); long onEmitStatus(long, String) }`
   مرجع: https://github.com/2dust/AndroidLibXrayLite (فایل‌های `libv2ray_main.go`, `libv2ray_utils.go`)
   و پیاده‌سازی مرجع اپ: https://github.com/2dust/v2rayNG
3. اگر Gradle گفت نسخه SDK/Build-Tools نصب نیست، در workflow مرحله
   `sdkmanager "platforms;android-35" "build-tools;35.0.0"` اضافه کنید.
4. اگر ورودی `tun` در Xray روی دستگاه کار نکرد (لاگ `read Android Tun Fd`)، گزینه جایگزین:
   ورودی `socks` روی `127.0.0.1:10808` + کتابخانه `hev-socks5-tunnel` (همان کاری که v2rayNG
   در `TProxyService.kt` می‌کند). فقط `PamisVpnService.tryStart` و `XrayConfigBuilder.forVpn` تغییر می‌کنند.
5. خروجی APK در Artifact با نام `pamisvpn-apk` و در Releases قرار می‌گیرد.

## معیار پذیرش ✅
- [ ] ورک‌فلو سبز است و فایل `app-release.apk` ساخته می‌شود.
- [ ] اپ روی اندروید ۷ تا ۱۵ باز می‌شود (minSdk 24).
- [ ] «اسکن و تست» لیست را از GitHub می‌گیرد؛ کانفیگ‌های خراب **قرمز (✕)** و سالم **سبز** می‌شوند.
- [ ] کانفیگ‌های `127.0.0.1` / UUID ساختگی بدون هیچ ترافیکی با دلیل قرمز می‌شوند.
- [ ] دکمه اتصال تونل می‌سازد و سایت‌ها از طریق پروکسی باز می‌شوند؛ اگر کانفیگ اول وصل نشد، خودکار بعدی امتحان می‌شود.
- [ ] README به‌روز بماند (اگر چیزی عوض کردید).

## قوانین
- منطق تشخیص سالم/خراب (سه مرحله در `HealthChecker`) را ضعیف نکنید؛ تست واقعی با Xray الزامی است.
- هیچ کلید، رمز یا keystore‌ای داخل مخزن کامیت نکنید.
- لایسنس: هسته Xray/libv2ray تحت GPL-3.0 است؛ مخزن باید متن‌باز بماند (فایل `LICENSE` را اضافه کنید: GPL-3.0).
