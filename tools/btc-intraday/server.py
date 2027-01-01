#!/usr/bin/env python3
"""سرور محلی نمودار و تحلیل درون‌روزی BTCUSDT.

اجرا:
    python3 tools/btc-intraday/server.py --port 8787
سپس در مرورگر: http://localhost:8787

نکته‌های اجرایی:
  * روی 0.0.0.0 گوش می‌دهد تا در پیش‌نمایش سندباکس هم باز شود.
  * هیچ درخواستی به اینترنت نمی‌زند؛ فقط فایل‌های محلی `data/market/btc/1m`
    و دارایی‌های `tools/btc-intraday/web` را می‌خواند.
  * تمام آدرس‌ها نسبی‌اند (fetch روی همان مبدأ) تا پشت پروکسی پیش‌نمایش کار کند.
"""

from __future__ import annotations

import argparse
import functools
import json
import sys
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))

import analysis as A  # noqa: E402
import btclib as B  # noqa: E402

WEB = Path(__file__).resolve().parent / "web"
MAX_BARS = 20_000
_CACHE: dict[tuple, dict] = {}
_LOCK = threading.Lock()

MIME = {
    ".html": "text/html; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
}


def _cache_get(key: tuple) -> dict | None:
    with _LOCK:
        return _CACHE.get(key)


def _cache_put(key: tuple, value: dict) -> None:
    with _LOCK:
        if len(_CACHE) > 40:
            _CACHE.clear()
        _CACHE[key] = value


def _resolve(params: dict[str, list[str]]) -> tuple[str, int, int]:
    tf = (params.get("tf", ["15m"])[0] or "15m").strip()
    if tf not in B.TF_MINUTES:
        raise ValueError(f"تایم‌فریم نامعتبر: {tf}")
    cov = B.coverage()
    data_end = (cov["last_ms"] or 0) + B.MS_MIN
    start = params.get("start", [None])[0]
    end = params.get("end", [None])[0]
    last = params.get("last", [None])[0]
    if last:
        unit = last[-1]
        n = int(last[:-1] or "1")
        minutes = n * (1440 if unit == "d" else 60 if unit == "h" else 1)
        step = B.TF_MINUTES[tf]
        minutes = max(minutes, step * 40)
        end_ms = data_end
        start_ms = end_ms - minutes * B.MS_MIN
    else:
        start_ms = B.parse_time(start) if start else data_end - 3 * B.MS_DAY
        end_ms = B.parse_time(end) if end else data_end
    start_ms = max(start_ms, cov["first_ms"] or 0)
    end_ms = min(end_ms, data_end)
    if end_ms <= start_ms:
        raise ValueError("بازهٔ زمانی خالی است.")
    return tf, start_ms, end_ms


def build_slice(params: dict[str, list[str]]) -> dict:
    tf, start_ms, end_ms = _resolve(params)
    key = (tf, start_ms, end_ms)
    cached = _cache_get(key)
    if cached:
        return cached
    t0 = time.time()
    candles = B.candles_between(tf, start_ms, end_ms)
    if len(candles) == 0:
        raise ValueError("در این بازه کندلی نیست؛ بازه یا تایم‌فریم را عوض کنید.")
    truncated = False
    if len(candles) > MAX_BARS:
        candles = candles.slice(len(candles) - MAX_BARS, len(candles))
        truncated = True
    note = None
    cov = B.coverage()
    gap_hours = (time.time() * 1000 - (cov["last_ms"] or 0)) / 3_600_000
    if gap_hours > 12:
        note = (
            f"آخرین کندل موجود {A.clock(cov['last_ms'])} است؛ "
            f"حدود {gap_hours/24:.1f} روز از داده عقب‌تر (محدودیت آینهٔ گیت‌هابی، نه خطای محاسبه)."
        )
    analysis = A.analyze(candles, note=note)
    payload = {
        "meta": {
            "tf": tf,
            "bars": len(candles),
            "truncated": truncated,
            "max_bars": MAX_BARS,
            "requested_start": B.iso_utc(start_ms),
            "requested_end": B.iso_utc(end_ms),
            "computed_in_seconds": round(time.time() - t0, 2),
            "data_cutoff": B.iso_utc(cov["last_ms"]),
            "coverage": {"first": B.iso_utc(cov["first_ms"]), "last": B.iso_utc(cov["last_ms"])},
            "server_time": B.iso_utc(int(time.time() * 1000)),
        },
        "candles": {
            "t": [t // 1000 for t in candles.t],
            "o": candles.o,
            "h": candles.h,
            "l": candles.l,
            "c": candles.c,
            "v": candles.v,
            "buy": candles.tbv,
        },
        "series": {},
        "analysis": analysis,
    }
    analysis.pop("candles", None)  # کندل‌ها یک‌بار در payload آمده‌اند
    if not analysis.get("error"):
        s = analysis.pop("series", {})
        payload["series"] = {
            "ema20": s.get("ema20"),
            "ema50": s.get("ema50"),
            "ema200": s.get("ema200"),
            "vwap": s.get("vwap"),
            "bb_up": s.get("bb_up"),
            "bb_lo": s.get("bb_lo"),
            "rsi": s.get("rsi"),
            "macd": s.get("macd"),
            "macd_signal": s.get("macd_signal"),
            "macd_hist": s.get("macd_hist"),
        }
    _cache_put(key, payload)
    return payload


class Handler(BaseHTTPRequestHandler):
    server_version = "BTCAnalyzer/1.0"

    def log_message(self, fmt: str, *args) -> None:  # quieter logs
        sys.stderr.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))

    # ------------------------------------------------------------------ helpers
    def _send(self, code: int, body: bytes, ctype: str, cache: str = "no-store") -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, obj, code: int = 200) -> None:
        self._send(code, B.dumps(obj).encode("utf-8"), MIME[".json"])

    def _static(self, rel: str) -> None:
        path = (WEB / rel).resolve()
        if not str(path).startswith(str(WEB.resolve())) or not path.is_file():
            self._send(HTTPStatus.NOT_FOUND, b"not found", "text/plain; charset=utf-8")
            return
        ctype = MIME.get(path.suffix.lower(), "application/octet-stream")
        cache = "public, max-age=86400" if "vendor" in path.parts else "no-store"
        self._send(HTTPStatus.OK, path.read_bytes(), ctype, cache)

    # -------------------------------------------------------------------- routes
    def do_GET(self) -> None:  # noqa: N802
        url = urlparse(self.path)
        params = parse_qs(url.query)
        try:
            if url.path == "/api/meta":
                cov = B.coverage()
                self._json(
                    {
                        "symbol": "BTCUSDT",
                        "source": "آینهٔ گیت‌هابی Binance (۱-دقیقه)",
                        "timeframes": list(B.TF_MINUTES),
                        "coverage": {"first": B.iso_utc(cov["first_ms"]), "last": B.iso_utc(cov["last_ms"])},
                        "bars_stored": cov["bars"],
                        "max_bars": MAX_BARS,
                        "server_time": B.iso_utc(int(time.time() * 1000)),
                    }
                )
                return
            if url.path == "/api/slice":
                self._json(build_slice(params))
                return
            if url.path == "/api/report":
                payload = build_slice(params)
                md = A.to_markdown(payload["analysis"])
                self._send(200, md.encode("utf-8"), "text/markdown; charset=utf-8")
                return
            if url.path == "/api/health":
                self._json({"ok": True})
                return
            if url.path in ("/", "/index.html"):
                self._static("index.html")
                return
            self._static(url.path.lstrip("/"))
        except ValueError as exc:
            self._json({"error": str(exc)}, 400)
        except FileNotFoundError as exc:
            self._json({"error": str(exc)}, 503)
        except Exception as exc:  # noqa: BLE001
            sys.stderr.write(f"خطای سرور: {exc!r}\n")
            self._json({"error": f"خطای داخلی: {exc}"}, 500)

    do_HEAD = do_GET  # noqa: N815


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="سرور نمودار و تحلیل درون‌روزی BTCUSDT")
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--host", default="0.0.0.0")
    args = ap.parse_args(argv)
    cov = B.coverage()
    if not cov["bars"]:
        print("دادهٔ محلی نیست. اجرا کنید: python3 tools/btc-intraday/fetch_btc_1m.py --from 2026-01 --to 2026-12", file=sys.stderr)
        return 1
    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    print(
        f"سرور روی http://{args.host}:{args.port} بالا آمد · "
        f"دادهٔ محلی: {cov['bars']:,} کندل ۱-دقیقه تا {B.iso_utc(cov['last_ms'])}",
        flush=True,
    )
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("خاموش شد.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
