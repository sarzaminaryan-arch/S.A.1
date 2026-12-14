#!/usr/bin/env python3
"""آماده‌سازی کلید سرویس‌اکانت Google Search Console برای اجرای CI — بدون چاپ راز.

گردش‌کار `.github/workflows/gsc-sync.yml` کلید JSON سرویس‌اکانت را از
`secrets.GSC_SERVICE_ACCOUNT_JSON` می‌گیرد. این ابزار همان مقدار را از متغیر
محیطی `GSC_SERVICE_ACCOUNT_JSON` می‌خواند، اعتبارسنجی می‌کند و در مسیری
**بیرون از مخزن** (مثلاً `$RUNNER_TEMP/gsc-sa.json`) با مجوز 0600 می‌نویسد.
هرگز محتوای کلید را چاپ نمی‌کند؛ خروجی فقط خطوط `key=value` برای
`$GITHUB_OUTPUT` است:

    ready=true|false
    path=/path/to/gsc-sa.json     (فقط وقتی ready=true)

مقدار راز می‌تواند خودِ JSON یا نسخهٔ base64 آن باشد (برای راحتی چسباندن در
فرم Secrets گیت‌هاب).

اجرای محلی (اختیاری):

    export GSC_SERVICE_ACCOUNT_JSON="$(cat /path/to/gsc-readonly.json)"
    python3 tools/ops/gsc_credentials.py --write /tmp/gsc-sa.json
"""
from __future__ import annotations

import argparse
import base64
import binascii
import json
import os
import sys
from pathlib import Path

ENV_NAME = "GSC_SERVICE_ACCOUNT_JSON"
REQUIRED_FIELDS = ("type", "client_email", "private_key", "token_uri")


class CredentialError(ValueError):
    """راز حضورد دارد اما شکل کلید سرویس‌اکانت معتبر نیست."""


def normalize_service_account(raw: str) -> dict:
    """متن راز (JSON یا base64) را به دیکشنری کلید سرویس‌اکانت تبدیل می‌کند."""
    text = (raw or "").strip()
    if not text:
        raise CredentialError("مقدار راز خالی است")
    if not text.startswith("{"):
        try:
            text = base64.b64decode(text, validate=False).decode("utf-8")
        except (binascii.Error, UnicodeDecodeError) as exc:  # noqa: PERF203
            raise CredentialError("راز نه JSON است و نه base64 معتبر") from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise CredentialError("راز JSON معتبر نیست") from exc
    if not isinstance(data, dict):
        raise CredentialError("ساختار کلید سرویس‌اکانت باید یک شیء JSON باشد")
    if data.get("type") != "service_account":
        raise CredentialError("type کلید باید service_account باشد")
    for field in REQUIRED_FIELDS:
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise CredentialError(f"فیلد «{field}» در کلید سرویس‌اکانت نیست")
    return data


def write_service_account(raw: str, target: Path) -> Path:
    """کلید را با مجوز 0600 در مسیر هدف (بیرون از مخزن) می‌نویسد."""
    data = normalize_service_account(raw)
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(target), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, json.dumps(data, ensure_ascii=False).encode("utf-8"))
    finally:
        os.close(fd)
    try:
        target.chmod(0o600)
    except OSError:  # صرفاً سخت‌گیرانه‌تر کردن مجوز؛ بی‌اثر روی برخی فایل‌سیستم‌ها
        pass
    return target


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Prepare the GSC service-account key for CI without printing it")
    ap.add_argument("--write", type=Path, required=True, help="مسیر خروجی کلید (باید بیرون از مخزن باشد)")
    ap.add_argument("--env", default=ENV_NAME, help="نام متغیر محیطی حاوی راز")
    args = ap.parse_args(argv)

    repo_root = Path(__file__).resolve().parents[2]
    target = args.write.resolve()
    if target == repo_root or repo_root in target.parents:
        print("gsc_credentials: refusing to write the key inside the repository", file=sys.stderr)
        return 2

    raw = os.environ.get(args.env, "")
    if not raw.strip():
        # نبودِ راز خطای اجراست، نه شکست: گردش‌کار با notice رد می‌شود.
        print("ready=false")
        print("reason=secret-not-set")
        return 0

    try:
        write_service_account(raw, target)
    except CredentialError as exc:
        print(f"gsc_credentials: {exc}", file=sys.stderr)
        return 1

    print("ready=true")
    print(f"path={target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
