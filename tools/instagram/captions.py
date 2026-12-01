# -*- coding: utf-8 -*-
"""ساخت کپشن: بدون پاسخ + کامنت اول با پاسخ + بخش «از بقیهٔ ایران».

قاعدهٔ اینستاگرام که انتخاب شد: پاسخ در کپشن نمی‌آید (وگرنه دلیلی برای ورق زدن
و کامنت گذاشتن نمی‌ماند)؛ پاسخ کامل در کامنت اول می‌آید. این هم اسلاید پنجم را
هدفِ سوایپ نگه می‌دارد و هم اولین کامنتِ پست را به گفتگو تبدیل می‌کند.
"""
import records_iran

RECORDS_HEADER = 'از بقیهٔ ایران:'


def records_block(post, count=3):
    recs = records_iran.pick(post, count)
    if not recs:
        return ''
    lines = [RECORDS_HEADER]
    for rec in recs:
        lines.append(f"• {rec['text']} — {rec['source']}")
    return '\n'.join(lines)


def caption(post):
    body = post['caption'].rstrip()
    block = records_block(post)
    if not block:
        return body
    return f'{body}\n\n{block}'


def first_comment(post):
    comment = post.get('first_comment') or ''
    return comment.strip()


def write(outdir, post):
    """چهار فایل: کپشن، کامنت اول، متن کامل + راهنما برای ادمین."""
    files = {
        'caption.txt': caption(post),
        'first-comment.txt': first_comment(post),
        'پست-کامل.txt': (
            'کپشن پست:\n' + '─' * 40 + '\n' + caption(post) + '\n\n'
            'کامنت اول (بلافاصله بعد از انتشار):\n' + '─' * 40 + '\n'
            + first_comment(post) + '\n'
        ),
    }
    for name, text in files.items():
        with open(f'{outdir}/{name}', 'w', encoding='utf-8') as handle:
            handle.write(text.rstrip() + '\n')
    return files
