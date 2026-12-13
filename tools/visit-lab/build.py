"""Build a GP article ZIP plus a private offline proof."""
import json, html, base64, zipfile, subprocess, os, csv
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
out=root/'deliverables'; out.mkdir(exist_ok=True)
assets=root/'tools/gp-release/files/assets'
tracker=root/'docs/live-site/attraction-tracker'
def fa(s): return str(s).translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))
def check(d):
    slug=d['slug']
    with (tracker/'queue.csv').open(encoding='utf-8-sig') as f:
        active=[r for r in csv.reader(f) if 'نمونهٔ اول' in r[5]]
    assert len(active)==1 and active[0][1]==slug and (root/active[0][-1]).is_file()
    assert slug not in (tracker/'live.csv').read_text()
    scores=d['report']['scores']; sources=d['report']['sources']
    assert set(scores)==set('appeal view family comfort effort risk camp history'.split())
    assert all(s[1].startswith('https://') for s in sources)
    def valid(rr):return rr and all(1<=i<=len(sources) for i in rr)
    assert valid(d['lead_refs']) and all(1<=n<=5 and valid(ids) and msg for n,msg,ids,*_ in scores.values())
    useful=total=len(d['lead'].split())
    for kind,h,paragraphs,*flags in d['sections']:
        for p,r in paragraphs:
            assert valid(r) and p.strip()
            total+=len(p.split())
            if not flags: useful+=len(p.split())
    assert useful/total>.70
    print(f'{useful}/{total} practical words ({useful/total:.1%})')
d=json.loads((here/'jolfa.json').read_text()); check(d)
parts=[]
for i,(label,title,pars,*_) in enumerate(d['sections']):
    parts.append(f'<h2>{title}</h2>')
    for text,ids in pars:parts.append('<p>'+html.escape(text)+'</p>')
    if i==0: parts.append(f'<p><a class="visit-map" href="{html.escape(d["map"])}" target="_blank" rel="noopener">📍 برای مسیریابی، موقعیت آبشار رو در گوگل‌مپ باز کنید</a></p>')
d['body']='\n\n'.join(parts)
report=d['report']
cover=Path(os.environ.get('SA_COVER',root/'google_drive/1797127818531.jpg')).read_bytes()
assert cover.startswith(b'\xff\xd8') and len(cover)<=2097152
article=dict(schema='sa-trip-draft/1',post_type='attraction',slug=d['slug'],title=d['title'],excerpt=d['lead'],
    seo=dict(title='آبشار آسیاب خرابه جلفا؛ مسیر پیاده، پله‌ها و امکانات',description='از جلفا تا پارکینگ و از پارکینگ تا آبشار چقدر راهه؟ راهنمای سفر با کودک، برگشت از پله‌ها، هزینهٔ خودرو، خطر یخ و شب‌مانی.'),
    meta=dict(sa_address='آذربایجان شرقی، حدود ۳۰ کیلومتری شرق جلفا، فرعی آسیاب خرابه',sa_visit_duration='حدود ۱ تا ۳ ساعت در محل',sa_access_level='سواری تا پارکینگ؛ ادامه با پای پیاده',sa_trail_note='حدود ۱۰ تا ۱۵ دقیقه سرازیری؛ برگشت سربالاست.',sa_ticket_price='برای پارک خودرو احتمال دریافت هزینه هست.',sa_opening_hours='برای بازدید روشنایی روز رو انتخاب کنید.',sa_google_map_url=d['map']))
with zipfile.ZipFile(out/'SA-Jolfa-Photo.zip','w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('article.json',json.dumps(article,ensure_ascii=False))
    z.writestr('content.html',d['body']+'\n\n<!--sa-trip-summary-->')
    z.writestr('cover.jpg',cover)
    z.writestr('filter-report.json',json.dumps(report,ensure_ascii=False))
panel=subprocess.check_output([os.environ.get('PHP_BIN','php'), 'tools/visit-lab/preview.php'],cwd=root).decode()
assert panel.count('type="radio"')==40 and 'Warning:' not in panel and '�' not in panel
fonts=root/'wp-content/themes/sarzaminaryan/assets/fonts/fa'
css=''
for weight,style in [(400,'Regular'),(700,'Bold')]:
    raw=base64.b64encode((fonts/f'Vazirmatn-{style}.woff2').read_bytes()).decode()
    css+='@font-face{font-family:v;font-weight:'+str(weight)+';src:url(data:font/woff2;base64,'+raw+') format("woff2")}\n'
css+=''.join((assets/'css'/s).read_text() for s in ['visit.css','trip.css'])
css+='''*{box-sizing:border-box}body{margin:0;background:#f4f4ec;font-family:v,sans-serif}header{background:#123f3a;color:white}header div{max-width:880px;margin:auto;padding:18px 4%;display:flex;justify-content:space-between;align-items:center}header b{color:#ffe2a6;font-size:1.14rem}header a{color:white;font-size:.88rem;text-underline-offset:5px}article>svg:first-of-type{display:block;border-radius:17px;width:100%;margin:18px 0 0}.sa-visit h1{font-size:clamp(1.6rem,4vw,2.15rem)}.sa-visit .visit-lead{font-size:1.07rem}sup{white-space:nowrap;font-size:.7em}a{color:#16556a}.sa-visit .sa-2026-prose a.visit-map{display:inline}.sa-visit .sa-2026-prose h2{display:flex;gap:10px;align-items:baseline;font-size:1.28rem;counter-increment:q}.sa-2026-prose h2:before{content:'';width:10px;height:10px;flex:none;transform:rotate(45deg);background:#dca054;border-radius:3px}button,input,textarea{font-family:inherit}.sa-visit nav{line-height:2}.sa-visit .sa-2026-prose a.visit-map{box-decoration-break:clone;-webkit-box-decoration-break:clone;padding:4px 6px}footer{text-align:center;color:#48695f;font-size:.9rem;padding-bottom:1rem}@media(max-width:540px){.sa-visit{padding:16px;width:96%}.sa-visit .sa-2026-prose h2{font-size:1.15rem}article>svg:first-of-type{height:108px;object-fit:cover}.trip-tile{padding:15px}.sa-visit .visit-lead,.sa-visit{font-size:1rem}}'''
page=f'''<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{d['title']} | سرزمین آریان</title><style>{css}</style></head><body>
<header><div><b>سرزمین آریان</b><a href="#pulse">نبض سفر و رأی شما ↓</a></div></header>
<main class="sa-visit"><article><nav>دیدنی‌های ایران　/　آذربایجان شرقی　/　جلفا</nav>
<h1>{d['title']}</h1><p class="visit-lead">{d['lead']}</p>
<img class="visit-cover" src="data:image/jpeg;base64,{base64.b64encode(cover).decode()}" alt="آبشار آسیاب خرابه جلفا">
<div class="sa-2026-prose">{d['body']}</div>{panel}</article></main><footer>سرزمین آریان　·　ایران را پیش از سفر بشناسید</footer><script>{(assets/'js/trip.js').read_text()}</script></body></html>'''
import re
page=re.sub(r'<fieldset>.*?</fieldset>|<div class="trip-note">.*?</noscript></div>|<script>.*?</script>', '', page, flags=re.S).replace('نبض سفر و رأی شما','نبض سفر')
assert 'آزمایشی' not in page and '#ts-' not in page and 'چطور نمره' not in page
(out/'Jolfa-Review.html').write_text(page)
