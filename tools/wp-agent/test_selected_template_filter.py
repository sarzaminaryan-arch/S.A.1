#!/usr/bin/env python3
"""آزمون خودِ فیلتر رباتیک «تمپلیت منتخب شهرستان».

یک صفحهٔ درست (هفت بخش با نشانگر، تیترهای دقیق، کف واژه، منابع ۲ خطی با عنوانِ صفحه،
پرسش ≥ ۳، مختصات، سئو) باید PASS بگیرد؛ سپس هر قاعدهٔ مالک یکی‌یکی می‌شکند و باید
همان بررسی (ساختار/تیتر/بخش پژوهش/کف واژه/عدد ریز/جدول/منابع/متا/زبان) با «محل» برگردد.

Run: python3 tools/wp-agent/test_selected_template_filter.py   (exit 1 on any failure)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'wp-agent'))
import selected_template_filter as f  # noqa: E402

NAME = 'تست‌آباد'
SLUG = 'ahvaz'          # یک اسلاگ واقعی قالب؛ فیلتر فقط عضویت در فهرست را می‌سنجد


_N = 0
_A = ('کوهستان', 'دشت', 'رودخانه', 'بازار', 'مسجد', 'پل', 'کاروانسرا', 'باغ', 'معدن', 'کارخانه',
      'مدرسه', 'بیمارستان', 'جاده', 'راه‌آهن', 'فرودگاه', 'مهمانپذیر', 'رستوران', 'موزه', 'تپه', 'چشمه')
_B = ('قدیمی', 'سفالی', 'کوهستانی', 'خشک', 'سرسبز', 'شلوغ', 'آرام', 'تاریخی', 'معاصر', 'محلی',
      'عشایری', 'کشاورزی', 'صنعتی', 'تجاری', 'زیارتی', 'گردشگری', 'مرزی', 'ساحلی', 'جنگلی', 'کویری')
_C = ('ساکنان', 'مسافران', 'بازرگانان', 'پژوهشگران', 'معلمان', 'پزشکان', 'کشاورزان', 'صنعتگران', 'هنرمندان', 'خانواده‌ها',
      'جوانان', 'بزرگان', 'شهرداری', 'استانداری', 'راهداری', 'میراث‌داران', 'آرشیو', 'روزنامه‌ها', 'گزارش‌ها', 'آمارها')


def filler(n: int) -> str:
    """جمله‌های ناهم‌تکرار (هر جمله ترکیب یکتایی از سه واژه دارد تا نگهبان تکرار عصبی نشود)."""
    global _N
    out = []
    while len(' '.join(out)) < n * 6:
        i = _N
        _N += 1
        out.append(f'در همین بخش {_A[i % 20]} {_B[((i // 20) + i) % 20]} را از نگاه {_C[((i // 400) + i * 3) % 20]} خوانده‌ایم و نتیجه را با احتیاط می‌نویسیم.')
    return ' '.join(out)


def sec(key: str, words: int, title: str | None = None, extra: str = '') -> str:
    t = f.TITLES[key].format(n=NAME) if title is None and key in f.TITLES else (title or f'{NAME}؛ شهر آزمایشی')
    return f'<!-- sa:sec:{key} --><h2>{t}</h2><p>{filler(words)}</p>{extra}<!-- /sa:sec:{key} -->'


# اسلاگ واقعی اهواز → استان خوزستان (مبنای پیوند درونی؛ قاعدهٔ مالک ۲ آذر ۱۴۰۵)
PROV_LINK = '<p>این شهرستان در <a href="/province/khuzestan/">استان خوزستان</a> قرار دارد و راه‌های استان از آن می‌گذرد.</p>'
CAVE_LINK = '<p>غار آزمون را در <a href="https://sarzaminyan.ir/attraction/test-cave/">راهنمای غار آزمون</a> ببینید.</p>'
LINKS = {'province': {SLUG: 'khuzestan'}, 'attractions': {SLUG: ['test-cave']}}  # noqa: E501


def good_html() -> str:
    return (sec('intro', 170, title=f'{NAME}؛ شهری برای آزمون', extra=PROV_LINK) + sec('map', 220) + sec('history', 260)
            + sec('people', 220) + sec('economy', 220) + sec('stay', 280)
            + sec('modern', 300, extra=f'<h3>چالش‌ها</h3><p>{filler(120)}</p>'))


GOOD_META = {
    'lat': '35.0', 'lng': '51.0',
    'sa_sources': ('نقشهٔ راه توسعهٔ شهرستان تست‌آباد منتشر شد | خبرگزاری برنا | https://borna.news/fa/news/1 | ۱۴۰۵/۰۸/۲۴\n'
                   'گزارشی از طرح‌های آب‌رسانی به تست‌آباد | خبرگزاری مهر | https://www.mehrnews.com/news/2 | ۱۴۰۵/۰۸/۲۴'),
    'sa_faq': '[{"q":"تست‌آباد کجاست؟","a":"در مرکز استان آزمایشی."},{"q":"بهترین زمان سفر؟","a":"بهار."},'
              '{"q":"اقامت کجا؟","a":"مهمانپذیر مرکز شهرستان."}]',
    'sa_seo_title': 'شهرستان تست‌آباد | راهنمای سفر',
    'sa_seo_description': 'راهنمای کامل سفر به شهرستان تست‌آباد؛ موقعیت، تاریخ، اقتصاد، اقامت و چهرهٔ امروز.',
    'sa_focus_keyword': 'شهرستان تست‌آباد',
}


GOOD = good_html()
MODERN = re.search(r'<!-- sa:sec:modern -->.*?<!-- /sa:sec:modern -->', GOOD, re.S).group(0)


def run(html: str, meta: dict | None = None, links: dict | None = None, **kw) -> list[f.Finding]:
    page = f.Page(SLUG, NAME, html, dict(GOOD_META if meta is None else meta))
    if links is None:
        links = {'province': LINKS['province'], 'attractions': {}}  # شهرستانِ آزمون جاذبه‌ای ندارد
    return f.run(page, live_slugs={SLUG}, links=links, **kw)


def fails(findings) -> list[str]:
    return [x.check for x in findings if x.level == 'FAIL']


def expect(findings, check: str, needle: str, label: str) -> None:
    hit = [x for x in findings if x.level == 'FAIL' and x.check == check and needle in x.detail + x.where]
    assert hit, f'{label}: expected [{check}] containing «{needle}» in {fails(findings)}: ' + ' | '.join(x.line() for x in findings if x.level == 'FAIL')
    print('ok ', label)


def main() -> int:
    fs = run(GOOD)
    bad = [x for x in fs if x.level == 'FAIL']
    assert not bad, 'a correct page must PASS: ' + ' | '.join(x.line() for x in bad)
    print('ok  a correct page passes the robotic filter')

    # پیوند درونی: استان ← شهرستان ← جاذبه (دستور مالک ۲ آذر ۱۴۰۵)
    expect(run(GOOD.replace(PROV_LINK, '')), 'پیوند درونی', '/province/khuzestan/',
           'a body without a link to its province page is returned')
    expect(run(GOOD, links=LINKS), 'پیوند درونی', 'جاذبهٔ منتشرشده',
           'a county with published attractions but no attraction link is returned')
    fs = run(GOOD.replace('</p><!-- /sa:sec:stay -->', '</p>' + CAVE_LINK + '<!-- /sa:sec:stay -->'), links=LINKS)
    assert 'پیوند درونی' not in fails(fs), 'attraction link satisfies: ' + ' | '.join(x.line() for x in fs if x.check == 'پیوند درونی')
    assert not [x for x in fs if x.level == 'FAIL' and x.check == 'عدد ریز'], \
        'an internal sarzaminyan.ir link is never an external/footnote link: ' + ' | '.join(x.line() for x in fs if x.check == 'عدد ریز')
    print('ok  a province link plus an internal attraction link satisfy the internal-link rule')
    fs = run(GOOD.replace('</p><!-- /sa:sec:history -->', '</p><p><a href="https://example.com/x">منبع بیرونی</a></p><!-- /sa:sec:history -->'))
    assert 'عدد ریز' in fails(fs), 'an external link in the body is still a footnote/external FAIL'
    print('ok  an external link in the body is still returned as عدد ریز')
    assert not [x for x in run(GOOD) if x.check == 'پیوند درونی' and x.level == 'NOTE'], 'an explicit index adds no staleness NOTE'
    fs = run(GOOD.replace(PROV_LINK, ''), links=f.load_links_index(None))
    assert any(x.check == 'پیوند درونی' and x.level == 'NOTE' and 'رجیستری مخزن' in x.detail for x in fs), \
        'the registry fallback is reported as a stale index: ' + ' | '.join(x.line() for x in fs if x.check == 'پیوند درونی')
    print('ok  the old registry fallback is flagged as a stale attraction index')

    expect(run(GOOD.replace(MODERN, '')), 'بخش پژوهش', 'modern', 'a page without the research section is returned')
    expect(run(GOOD.replace('<!-- /sa:sec:modern -->', '')), 'ساختار', 'modern', 'an unbalanced marker pair is returned')
    expect(run(GOOD.replace(MODERN, MODERN + MODERN)), 'ساختار', 'modern', 'a doubled section is returned')
    expect(run(GOOD.replace(f.TITLES['people'].format(n=NAME), 'مردم و زبان')), 'تیتر', f.TITLES['people'].format(n=NAME),
           'a free-style H2 is returned with the exact expected title')
    expect(run(GOOD.replace('</p><!-- /sa:sec:intro -->', '</p><!-- /sa:sec:intro --><!-- sa:sec:climate --><h2>آب و هوا</h2><p>x</p><!-- /sa:sec:climate -->')),
           'ساختار', 'climate', 'a retired marker is returned')
    expect(run(GOOD.replace('</p><!-- /sa:sec:intro -->', ' <sup class="sa-cite"><a href="https://borna.news/fa/news/1">۱</a></sup></p><!-- /sa:sec:intro -->')),
           'عدد ریز', 'intro', 'a footnote number in the body is returned')
    expect(run(GOOD.replace('</p><!-- /sa:sec:stay -->', ' <a href="https://borna.news/fa/news/1">منبع</a></p><!-- /sa:sec:stay -->')),
           'عدد ریز', 'stay', 'an external link in the body is returned')
    expect(run(GOOD.replace('</p><!-- /sa:sec:stay -->', '</p><table><tr><td>x</td></tr></table><!-- /sa:sec:stay -->')),
           'جدول', 'stay', 'a table inside a section is returned')
    thin = re.sub(r'(sa:sec:economy -->.*?<h2>.*?</h2><p>).*?(</p>)', r'\1کوتاه.\2', GOOD, count=1, flags=re.S)
    assert thin != GOOD
    expect(run(thin), 'کف واژه', 'economy', 'a thin section is returned with its floor')
    expect(run(GOOD.replace('می‌نویسیم.', 'می‌نویسیم و باید')), 'زبان', 'باید', 'the banned word «باید» is returned')
    expect(run(GOOD, {**GOOD_META, 'sa_sources': GOOD_META['sa_sources'].split('\n')[0]}), 'منابع', '۱ منبع', 'a single source is returned')
    expect(run(GOOD, {**GOOD_META, 'sa_sources': GOOD_META['sa_sources'].replace('نقشهٔ راه توسعهٔ شهرستان تست‌آباد منتشر شد', 'borna.news')}), 'منابع', 'نام سایت', 'a source titled with the site name is returned')
    expect(run(GOOD, {**GOOD_META, 'sa_sources': GOOD_META['sa_sources'].replace('https://www.mehrnews.com/news/2', 'https://fa.wikipedia.org/wiki/x').replace('https://borna.news/fa/news/1', 'https://fa.wikipedia.org/wiki/y')}), 'منابع', 'ویکی‌پدیا', 'two wikipedia lines are returned')
    expect(run(GOOD, {**GOOD_META, 'sa_faq': '[{"q":"الف؟","a":"ب."}]'}), 'متا', 'پرسش', 'one FAQ row is returned')
    expect(run(GOOD, {**GOOD_META, 'lat': '48.1'}), 'متا', 'lat/lng', 'coordinates outside Iran are returned')
    expect(run(GOOD, {k: v for k, v in GOOD_META.items() if k != 'sa_seo_description'}), 'متا', 'sa_seo_description', 'a missing SEO description is returned')
    expect(f.run(f.Page('new-slug-xyz', NAME, GOOD, dict(GOOD_META)), live_slugs={SLUG}), 'اسلاگ', 'new-slug-xyz', 'a slug outside the county list is returned')
    expect(f.run(f.Page('bushehr-county', NAME, GOOD, dict(GOOD_META)), live_slugs={'bushehr', 'bushehr-county'}), 'اسلاگ', '-county', 'a live slug with -county suffix is rejected even if present in live export')
    expect(run(GOOD, {**GOOD_META, 'sa_seo_title': 'شهر بوشهر؛ راهنمای سفر'}), 'متا', 'شهرستان', 'a city-vs-county split title starting with «شهر » is rejected')
    # modern is free: 2,000 words is never a problem, and the NOTE says so
    big = run(re.sub(r'(sa:sec:modern -->.*?<h2>.*?</h2><p>).*?(</p>)', lambda m: m.group(1) + filler(2000) + m.group(2), GOOD, count=1, flags=re.S))
    assert not [x for x in big if x.level == 'FAIL' and x.check == 'کف واژه' and x.where == 'بخش modern'], big
    print('ok  the research section has no word ceiling')
    # cross-page duplicate detection with a corpus
    corpus = {sh: {'other-county'} for sh in f.shingles(filler(60))}
    fs2 = f.run(f.Page(SLUG, NAME, GOOD, dict(GOOD_META)), corpus=corpus, live_slugs={SLUG})
    assert any(x.check == 'تکرار' and 'other-county' in x.detail for x in fs2), fs2
    print('ok  shared 8-word phrases with another county are returned as duplicates')
    print('\nOK: selected-template filter self-test')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
