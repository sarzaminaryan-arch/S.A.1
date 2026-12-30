#!/usr/bin/env python3
"""Build the Phase-1 decision-table draft from probe results (no site writes).

Input:  data/site-audit/phase1/phase1_probe_results.csv
Output: data/site-audit/phase1/PHASE-1-DECISION-TABLE.csv
Every row starts as owner_approval='در انتظار تأیید مالک'.
"""

from __future__ import annotations

import csv
import pathlib
from collections import Counter

SRC = pathlib.Path("data/site-audit/phase1/phase1_probe_results.csv")
DST = pathlib.Path("data/site-audit/phase1/PHASE-1-DECISION-TABLE.csv")


def classify(r: dict):
    cp = r["candidate_counterpart"]
    fin = r["final_url"]
    st = r["final_status"]
    hops = int(r["redirect_hops"] or 0)
    robots = r["robots_meta"]
    groups = r["source_groups"]
    if "gsc_404_sample" in groups and st == "200":
        return (
            "stale_gsc_404_now_200",
            "بدون تغییر؛ ۴۰۴ِ GSC قدیمی (خزش اکتبر) است و صفحه اکنون ۲۰۰ و در sitemap است — راستی‌آزمایی نهایی با re-export در دروازه فاز ۲",
            "🟢", "",
        )
    if "gsc_crawled_not_indexed" in groups and st == "200":
        return (
            "crawled_not_indexed_technical_ok",
            "بدون تغییر فنی در فاز ۱؛ نمونهٔ لینک‌سازی داخلی و Inspect در فاز ۲ (SEO-01)",
            "🟡", "",
        )
    if "verify_live_25541" in groups and st == "200":
        return (
            "verified_live_25541",
            "راستی‌آزمایی پس از نصب قالب ۲٫۵۵٫۴۱ روی زنده؛ وضعیت فعلی درست است و تغییری لازم نیست",
            "🟢", "",
        )
    if "gsc_404_full" in groups and st in ("204", "410"):
        return (
            "fixed_204_410",
            "پس از اصلاح فاز ۲ (قالب ۲٫۵۵٫۴۲) وضعیت درست است: اندپوینت حضور GET ‏204 و نمونهٔ وردپرس ۴۱۰ — تغییری لازم نیست",
            "🟢", "",
        )
    if "gsc_404_full" in groups and st == "404":
        return (
            "gsc_404_live_confirmed",
            "۴۰۴ زنده با کاوش تأیید شد؛ تصمیم فاز ۲ ردیف‌به‌ردیف مالک: ۴۱۰ اگر بی‌ارزش و بدون کلیک/بک‌لینک است، یا ۳۰۱ به همتای معنادار اگر دارد",
            "🔴", "",
        )
    if "gsc_404_full" in groups and st == "200" and hops == 0:
        return (
            "stale_gsc_404_now_200",
            "بدون تغییر؛ ۴۰۴ِ GSC قدیمی است و صفحه اکنون ۲۰۰ مستقیم است — راستی‌آزمایی نهایی با re-export در دروازه فاز ۲",
            "🟢", "",
        )
    if st == "200" and hops > 0 and cp and fin == cp:
        return (
            "already_301_to_counterpart",
            "هیچ تغییری لازم نیست؛ ریدایرکت ۳۰۱ تک‌پرش فعال است. فقط لینک‌های بدنه در فاز ۳ به مقصد نهایی به‌روز شوند",
            "🟢", fin,
        )
    if st == "200" and hops > 0:
        return (
            "already_301_to_other",
            "هیچ تغییری لازم نیست؛ ریدایرکت تک‌پرش به مقصد مرتبط فعال است (ثبت در فهرست)",
            "🟢", fin,
        )
    if st == "410":
        return (
            "gone_410",
            "وضعیت 410 فعلی حفظ شود؛ تغییر فقط با تصمیم صریح مالک",
            "🟡", "",
        )
    if st != "200":
        return (
            "probe_error",
            "بازبینی دستی در فاز ۲ (احتمال URL نامعتبر/خطای شبکه کاوش)؛ در فاز ۱ هیچ تصمیمی گرفته نمی‌شود",
            "🟡", "",
        )
    if "noindex" in robots:
        return (
            "live200_outside_sitemap_noindex",
            "زنده با noindex,follow — رفتار فعلی (احتمالاً صفحات صفحه‌بندی/آرشیو) ثبت شود؛ ماندن یا تغییر وضعیت در فاز ۳ با تأیید مالک",
            "🟡", "",
        )
    return (
        "live200_outside_sitemap_index",
        "زنده و index خارج از sitemap — تصمیم وضعیت (فهرست‌سازی یا noindex) در فاز ۳/۴ با تأیید مالک؛ در فاز ۱ بدون تغییر",
        "🟡", "",
    )


def main() -> None:
    rows = list(csv.DictReader(SRC.open(newline="", encoding="utf-8-sig")))
    out = []
    for i, r in enumerate(rows, 1):
        cls, act, pri, dest = classify(r)
        ev = (
            f"GSC3m کلیک={r['gsc_clicks_3m']} نمایش={r['gsc_impressions_3m']} | "
            f"کاوش {r['collected_at']}: final={r['final_status'] or 'ERR'} "
            f"hops={r['redirect_hops']} final_url={r['final_url']} "
            f"robots={r['robots_meta'] or '-'} | گروه‌ها={r['source_groups']} | "
            f"خطا={r['error'] or '-'}"
        )
        out.append({
            "decision_id": f"P1-{i:03d}",
            "url": r["url"],
            "decision_class": cls,
            "evidence": ev,
            "priority": pri,
            "proposed_action": act,
            "proposed_301_destination": dest,
            "confidence": "بالا (وضعیت با کاوش زنده تأییدشده؛ اقدام پیشنهادی)",
            "owner_approval": "در انتظار تأیید مالک",
        })
    with DST.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print(f"rows={len(out)} -> {DST}")
    print(Counter(r["decision_class"] for r in out))


if __name__ == "__main__":
    main()
