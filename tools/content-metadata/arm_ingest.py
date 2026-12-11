#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ساخت و بستن «پنجرهٔ نوشتن» Supabase از سمت ایجنت — بدون کلید و منبع.

چرا: کلید عمومی Supabase (`sb_publishable…`) اجازهٔ نوشتن مستقیم روی جدول‌ها را
ندارد (RLS بدون policy). پنجرهٔ نوشتن = یک متغیر در `cm_config` که توابع RPC
`security definer` آن را می‌خوانند. بعد از اتمام import، پنجره باید بسته شود.

این اسکریپت با `SUPABASE_MANAGEMENT_TOKEN` (فقط از محیط) کار می‌کند و SQL را
از طریق Management API اجرا می‌کند. اگر توکن نباشد، چاپ می‌کند که کار دست است.

کاربرد:
    python3 tools/content-metadata/arm_ingest.py --status
    python3 tools/content-metadata/arm_ingest.py --arm --budget 4500
    python3 tools/content-metadata/arm_ingest.py --close
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

PROJECT_REF = "yesseutgyatmxsaswghb"
API = "https://api.supabase.com/v1/projects/{ref}/database/query"


def run_sql(token: str, query: str) -> dict:
    req = urllib.request.Request(
        API.format(ref=PROJECT_REF),
        data=json.dumps({"query": query}).encode(),
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "S.A.1-content-metadata/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            raw = resp.read().decode()
    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", "replace")[:400]
        raise SystemExit(f"Management API HTTP {err.code}: {detail}") from err
    return json.loads(raw) if raw.strip() else {}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="پنجرهٔ نوشتن را باز/بسته/نشان بده")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--arm", action="store_true", help="پنجره را باز کن")
    group.add_argument("--close", action="store_true", help="پنجره را ببند")
    group.add_argument("--status", action="store_true", help="وضعیت فعلی")
    ap.add_argument("--budget", type=int, default=0, help="حداکثر ردیف کل که در این پنجره مجاز است")
    args = ap.parse_args(argv)

    token = os.environ.get("SUPABASE_MANAGEMENT_TOKEN", "").strip()
    if not token:
        print("SUPABASE_MANAGEMENT_TOKEN نیست — اجرای دستی در SQL editor لازم است:", file=sys.stderr)
        print("  --arm  → insert/update cm_config: ingest_open='on', ingest_budget=<n>", file=sys.stderr)
        print("  --close→ select public.cm_close_ingest();", file=sys.stderr)
        return 2

    if args.arm:
        query = (
            "insert into public.cm_config(key,value) values ('ingest_open','on')"
            " on conflict (key) do update set value='on', updated_at=now();"
            f" insert into public.cm_config(key,value) values ('ingest_budget','{int(args.budget)}')"
            " on conflict (key) do update set value=excluded.value, updated_at=now();"
            " select value as state from public.cm_config where key='ingest_open';"
        )
    elif args.close:
        query = "select public.cm_close_ingest() as closed;"
    else:
        query = (
            "select key, value, updated_at from public.cm_config order by key;"
            " select id, source_file, rows_seen, rows_upserted, status, started_at, finished_at"
            " from public.cm_imports order by id desc limit 5;"
        )
    print(json.dumps(run_sql(token, query), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
