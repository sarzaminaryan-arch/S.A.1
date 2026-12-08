# تحقیق: ساخت ریل و ویدیوی کوتاه اینستاگرام از عکس‌ها با هوش مصنوعی

> تاریخ تحقیق: دسامبر ۲۰۲۶ · هدف: از هر ۵ تا ۶ عکس یک ریل ۹:۱۶ بسازیم.

## ۱. خلاصهٔ نتیجه

- **در این محیط اجرای مدل‌های ویدیوی هوش مصنوعی ممکن نبود.** دلایل:
  - بدون GPU (۲ هسته CPU، ۳ گیگ RAM).
  - وزن مدل‌ها روی Hugging Face است و آن دامنه از این محیط در دسترس نیست. فقط `github.com`، `pypi.org`، `registry.npmjs.org` و دامنه‌های فایل GitHub در دسترس‌اند.
  - APIهای تجاری (Kling، Runway، Luma، Google Veo) کلید API لازم دارند و میزبان‌هایشان در فهرست مجاز نیست.
- **چه ساختم:** ابزار `make_reel.py` با FFmpeg و Pillow. این ابزار ریل ۹:۱۶ می‌سازد و سه سبک حرکت دارد: `zoom`، `pan` و `parallax`. زیرنویس فارسی، عنوان، کراس‌فید و نوار پیشرفت هم دارد. نمونه‌ها در `outputs/ai_video/` هستند و در Git نیستند.
- **پیشنهاد عملی:** برای حرکت واقعی از خود عکس (نه فقط زوم)، یکی از مدل‌های زیر را روی GPU ابری یا از طریق API اجرا کنید. ترکیب پیشنهادی: تولید کلیپ‌های ۵ ثانیه‌ای با مدل هوش مصنوعی، سپس مونتاژ و زیرنویس با همین ابزار یا Remotion.

## ۲. مدل‌های متن‌باز روی GitHub (اجرای محلی یا روی GPU ابری)

| مدل | لایسنس | حداقل VRAM رسمی | صدا | طول کلیپ | منبع |
|---|---|---|---|---|---|
| **Wan 2.2 TI2V-5B** | Apache-2.0 (بدون محدودیت درآمد) | ۲۴ گیگ با offload؛ نسخهٔ کوانتیزه شاید روی ۱۲ گیگ | خیر | حدود ۵ ثانیه، ۷۲۰p | [1](https://awesomeosai.com/self-hosted/video-generation) [5](https://insiderllm.com/guides/local-ai-video-generation/) |
| **Wan 2.2 A14B** | Apache-2.0 | ۸۰ گیگ (نسخهٔ کوانتیزه شاید روی ۱۲–۱۶ گیگ) | خیر | حدود ۵ ثانیه | [5](https://insiderllm.com/guides/local-ai-video-generation/) |
| **LTX-2.5** | Community License؛ رایگان زیر ۱۰ میلیون دلار درآمد؛ در اتحادیه اروپا، بریتانیا و کرهٔ جنوبی لایسنس اعمال نمی‌شود | ۹ گیگ (fp8)؛ سازنده «حداقل ۳۲ گیگ» می‌گوید | **بله** | تا ۲۰ ثانیه | [1](https://awesomeosai.com/self-hosted/video-generation) [5](https://insiderllm.com/guides/local-ai-video-generation/) |
| **HunyuanVideo 1.5** (I2V با ۴۸۰p مرحلهٔ کوتاه) | Tencent Hunyuan Community License؛ اتحادیه اروپا، بریتانیا و کرهٔ جنوبی مستثنا | ۱۴ گیگ با offload | خیر | ~۵ ثانیه | [4](https://github.com/Tencent-Hunyuan/HunyuanVideo-1.5) |
| **FramePack F1** | نامشخص؛ بر پایهٔ HunyuanVideo است و منابع لایسنس روشنی نمی‌دهند | ۶ گیگ | خیر | تا ۶۰ ثانیه | [1](https://awesomeosai.com/self-hosted/video-generation) [2](https://videodubber.ai/blogs/best-opensource-ai-video-generator-2026/) |

نکات:
- **FramePack** کم‌مصرف‌ترین گزینه برای کلیپ‌های بلند است. فقط image-to-video است و روی کارت‌های ۶ گیگ اجرا می‌شود.
- **LTX-2.5** تنها مدلی است که صدا هم تولید می‌کند. حجم کامل وزن‌ها حدود ۶۶ گیگ است ([2](https://videodubber.ai/blogs/best-opensource-ai-video-generator-2026/)).
- **Wan 2.5 به بعد فقط API است** و نسخهٔ متن‌باز آن منتشر نشده است ([1](https://awesomeosai.com/self-hosted/video-generation)).
- در هر مدل زمان تولید روی RTX 4090 فرق دارد. HunyuanVideo 1.5 نسخهٔ مرحله‌کوتاه را زیر ۷۵ ثانیه برای یک کلیپ گزارش کرده است ([4](https://github.com/Tencent-Hunyuan/HunyuanVideo-1.5)). Wan 2.2 TI2V-5B برای یک کلیپ ۵ ثانیه‌ای ۷۲۰p حدود ۹ دقیقه گزارش شده است ([5](https://insiderllm.com/guides/local-ai-video-generation/)).

## ۳. APIهای تجاری (بدون نیاز به GPU، با پرداخت به ازای ثانیه)

| سرویس/مدل | قیمت تقریبی (هر ثانیه) | صدا | یادداشت | منبع |
|---|---|---|---|---|
| Runway Gen-4 Turbo | ۰٫۰۵ دلار (۵ اعتبار) | خیر | کیفیت پایین‌تر از Gen-4.5 | [3](https://higgsfield.ai/blog/ai-video-api-pricing-vs-subscriptions) |
| Runway Gen-4.5 | ۰٫۱۲ دلار | خیر | | [2](https://higgsfield.ai/blog/best-ai-video-generation-apis) |
| Kling 3.0 (مستقیم) | ۰٫۰۸۴ دلار (۷۲۰p بدون صدا)؛ ۰٫۱۲۶ دلار با صدا | بله (پولی) | بسته‌های پیش‌پرداخت از ۷۰۰ دلار | [4](https://morphed.app/blog/ai-video-generation-cost) |
| Veo 3.1 Fast | ۰٫۱۰ دلار (۷۲۰p با صدا) | **بله** | | [3](https://higgsfield.ai/blog/ai-video-api-pricing-vs-subscriptions) |
| Veo 3.1 (استاندارد) | ۰٫۴۰ دلار | بله | | [3](https://higgsfield.ai/blog/ai-video-api-pricing-vs-subscriptions) |
| Luma Ray 3.2 | ۰٫۰۶ دلار (۷۲۰p، کلیپ ۵ ثانیه‌ای ۰٫۳۰ دلار) | خیر | پرداخت به ازای کلیپ | [1](https://editorialge.com/ai-image-and-video-generation-api/) |

گزارش‌ها می‌گویند Veo 3.1 در Gemini API خاموش شده و Google Cloud (Vertex AI) همچنان آن را می‌فروشد ([4](https://morphed.app/blog/ai-video-generation-cost)). پیش از برنامه‌ریزی، قیمت و وضعیت هر سرویس را در صفحهٔ رسمی‌اش چک کنید؛ قیمت‌ها در این حوزه زود تغییر می‌کنند.

### هزینهٔ تقریبی یک ریل ۶ عکسه (۶ کلیپ × ۵ ثانیه = ۳۰ ثانیه ویدیوی خام)

| گزینه | هزینه تقریبی |
|---|---|
| Runway Gen-4 Turbo | ۱٫۵۰ دلار |
| Veo 3.1 Fast (با صدا) | ۳٫۰۰ دلار |
| Kling 3.0 (بدون صدا) | ۲٫۵۲ دلار |
| Kling 3.0 (با صدا) | ۳٫۷۸ دلار |
| Veo 3.1 استاندارد (با صدا) | ۱۲٫۰۰ دلار |

این اعداد فقط تولید ویدیوی خام‌اند؛ مونتاژ و موسیقی به آن اضافه نمی‌شود.

## ۴. ابزارهای برنامه‌نویسی ویدیو (بدون مدل هوش مصنوعی، رایگان، CPU)

- **FFmpeg و MoviePy/Pillow** (همین ابزار): حرکت دوربین، کراس‌فید، زیرنویس و خروجی ۹:۱۶. این بخش در این تحقیق ساخته و تست شد.
- **Remotion** (React + npm): ویدیو با کد و انیمیشن قطعی. نمونه‌های GitHub برای ریل اینستاگرام با صدای روایت و زیرنویس موجود است ([1](https://github.com/Bhagwat018/remotion-reel-creater)، [2](https://github.com/zSofisticated/remotion-video-editor-automation-generator)). Remotion برای رندر ریل ۱۰۸۰×۱۹۲۰ با ۳۰ فریم در ثانیه تنظیم شده است ([1](https://github.com/Bhagwat018/remotion-reel-creater)). لایسنس آن برای استفادهٔ تجاری را پیش از استفاده بررسی کنید.

## ۵. صدا و موسیقی

- **صدای روایت:** ابزار `generate_speech` در همین محیط صدا می‌سازد. برای فارسی باید یک صدا انتخاب کنیم (add_voice).
- **موسیقی:** این محیط موسیقی تولیدی یا کتابخانهٔ آزاد ندارد. پیشنهاد: در اپ اینستاگرام از کتابخانهٔ موسیقی خود اینستاگرام استفاده کنید تا حق نشر رعایت شود.

## ۶. پیشنهاد مسیر تولید

1. **آزمایش سریع (امروز):** ابزار `make_reel.py` با سه سبک حرکت. برای هر ۶ عکس ۱۵ ثانیه ویدیو.
2. **حرکت واقعی از عکس:** کلیپ‌های ۵ ثانیه‌ای با FramePack یا Wan 2.2 روی GPU ابری، یا با یک API (مثلاً Kling 3.0 یا Veo 3.1 Fast). پیش از خرید، یک کلیپ آزمایشی با همان عکس‌ها بگیرید و کیفیت را خودتان بسنجید.
3. **مونتاژ و برند:** مونتاژ کلیپ‌ها، زیرنویس فارسی، لوگو و موسیقی اینستاگرام، با ابزار همین ریپو یا Remotion.

## ۷. اجرای ابزار

```bash
python3 -m venv .venv-reel && . .venv-reel/bin/activate
pip install imageio-ffmpeg pillow numpy arabic-reshaper python-bidi
python tools/instagram/ai_video/make_reel.py \
  tools/instagram/ai_video/examples/six-historic-sites.json \
  outputs/ai_video/reel_zoom.mp4 --style zoom
```

سه سبک: `zoom`، `pan`، `parallax`. روی ۲ هسته CPU حدود ۱۰۷ ثانیه برای ۱۵ ثانیه ویدیو طول کشید.

فونت: Vazirmatn (OFL) از npm (`@fontsource/vazirmatn`) در `assets/fonts/`.

## ۸. محدودیت‌های این تحقیق

- هیچ‌کدام از مدل‌های هوش مصنوعی در این محیط اجرا یا تست نشدند. ارقام کیفیت و سرعت از منابع نقل شده‌اند، نه از آزمون من.
- قیمت‌ها و لایسنس‌ها در حال تغییرند؛ منبع هر عدد کنار آن آمده است.
