# بانک سؤال «حدس شهر ایران»

ابزار سبک و آفلاین برای ساختن و نگه‌داشتن سؤال‌های حدس شهر با **قاعدهٔ منبع‌داری**:
هر کارتی که ادعای «ترین» یا رکورد دارد، باید تعریف محدوده، سال داده و دست‌کم یک
منبع خوانده‌شده داشته باشد؛ وگرنه گارد آن را رد می‌کند.

| فایل | کار |
|---|---|
| `iran_city_quiz_bank.json` | دادهٔ ماشینی کارت‌ها (منبع واحد) |
| `validate_bank.py` | گارد ساختار، منبع، سال، تعریف، املا و هم‌خوانی سند |
| `test_question_bank.py` | تست خود گارد (بانک واقعی پاس، هر قاعده واقعاً بگیرد) |
| `docs/content/iran-city-guess-question-bank.md` | سند راهنما + جدول‌های خودکار کارت‌ها |

```sh
python3 tools/question-bank/validate_bank.py               # گزارش کامل
python3 tools/question-bank/validate_bank.py --quiet       # فقط خطاها
python3 tools/question-bank/validate_bank.py --json        # خلاصهٔ ماشینی
python3 tools/question-bank/validate_bank.py --check-doc   # سند با JSON هم‌خوان است؟
python3 tools/question-bank/validate_bank.py --emit-doc    # جدول‌های سند را بازتولید کن
python3 tools/question-bank/test_question_bank.py
```

گارد در `.github/workflows/build-gates.yml` (job «Persian lint + county template + photo rules»)
اجرا می‌شود؛ قرمز شدن آن یعنی کارتی بی‌سند یا ناهم‌خوان با سند وارد مخزن شده است.

## افزودن کارت

1. قالب مورد نظر را از سند `docs/content/iran-city-quiz-templates` (گروه‌های ۱ تا ۶۲) انتخاب کن — شمارهٔ قالب در فیلد `template_no`.
2. **پیش از نوشتن پرسش** منبع را بخوان و عدد/سال را از آن بردار.
3. کارت را با کلیدهای `CARD_REQUIRED` اضافه کن؛ وضعیت را صادقانه بگذار:
   - `verified` = منبع verified + سال + تعریف + پاسخ کامل
   - `conflicted` = منابع اختلاف دارند؛ اختلاف باید در متن پاسخ/نکته بیاید
   - `template_only` = قالب آماده، دادهٔ راستی‌آزمایی‌شده ندارد (منتشر نشود)
4. `--emit-doc` را اجرا کن تا جدول سند هم به‌روز شود، بعد تست‌ها.

## قاعده‌های سخت

- پاسخ خالی («—») فقط برای `template_only` مجاز است.
- عدد بی‌سال، ادعای «اولین/تنها/بزرگ‌ترین» بی‌تعریف، و منبعی که فقط عنوانش دیده شده پذیرفته نمی‌شود.
- متن کارت از فیلتر املا و نگارش پروژه (`tools/wp-agent/replace_src/fa_lint.py`) می‌گذرد:
  ارقام فارسی، بی‌واژهٔ لاتین، بی‌واژهٔ ممنوع تحریریه.
- عکس، صدا و تصویر ماهواره‌ای فقط با مجوز و مکان تأییدشده؛ سیاست: `docs/image-rights-policy.md`.
