#!/usr/bin/env python3
"""
Instagram Graph API client — official API only, stdlib only (no third-party deps).

Design rules baked into this file:
  * The access token is NEVER printed, logged, written to a file, or included in an
    error message. Use `redact()` on anything that might carry a URL.
  * Retries with exponential backoff + jitter on 429 / rate-limit error codes.
  * Every failure is normalised into `GraphError` with `code`, `subcode`,
    `type`, `http_status`, `message` so callers can explain the cause instead of
    guessing at data.
  * Two hosts are supported, selected by IG_API_MODE:
        facebook  -> https://graph.facebook.com/<version>   (needs a linked FB Page)
        instagram -> https://graph.instagram.com/<version>  (Instagram Login, no Page)

Usage:
    from ig_api import GraphClient, client_from_env
    client = client_from_env()
    me = client.get("/me", {"fields": "user_id,username"})
"""

from __future__ import annotations

import json
import os
import random
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, Iterable, Iterator, Optional

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_VERSION = "v21.0"  # matches the version already used by inc/social-publish.php
API_VERSIONS = ("v21.0", "v22.0", "v23.0", "v24.0", "v25.0")

HOSTS = {
    "facebook": "https://graph.facebook.com",
    "instagram": "https://graph.instagram.com",
}

# Error codes that mean "slow down" (Meta rate limiting / temporary blocks).
RETRYABLE_CODES = {1, 2, 4, 17, 32, 613, 638, 639, 499, 3450}

# Permission families per host. Used by check_access.py to report what is missing.
REQUIRED_PERMISSIONS = {
    "facebook": [
        "instagram_basic",
        "instagram_manage_insights",
        "instagram_content_publish",
        "instagram_manage_comments",
        "pages_show_list",
        "pages_read_engagement",
    ],
    "instagram": [
        "instagram_business_basic",
        "instagram_business_manage_insights",
        "instagram_business_content_publish",
        "instagram_business_manage_comments",
    ],
}

# Fields/metrics that differ between the two login paths.
TOKEN_RE = re.compile(r"(?<=access_token=)[^&\s\"']+")


class GraphError(RuntimeError):
    """A normalised Graph API failure. Never contains the access token."""

    def __init__(
        self,
        message: str,
        code: Optional[int] = None,
        subcode: Optional[int] = None,
        error_type: Optional[str] = None,
        http_status: Optional[int] = None,
        fbtrace_id: Optional[str] = None,
        hint: Optional[str] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.subcode = subcode
        self.error_type = error_type
        self.http_status = http_status
        self.fbtrace_id = fbtrace_id
        self.hint = hint

    def __str__(self) -> str:  # pragma: no cover - cosmetic
        parts = [self.message]
        if self.code is not None:
            parts.append(f"(code {self.code})")
        if self.subcode is not None:
            parts.append(f"(subcode {self.subcode})")
        if self.http_status is not None:
            parts.append(f"(HTTP {self.http_status})")
        if self.hint:
            parts.append(f"-> {self.hint}")
        return " ".join(parts)


# ---------------------------------------------------------------------------
# Token hygiene
# ---------------------------------------------------------------------------


def redact(text: str, secrets: Iterable[str] = ()) -> str:
    """Remove any access_token value from a string. Always call before printing."""
    out = TOKEN_RE.sub("access_token=<REDACTED>", str(text))
    for secret in secrets:
        if secret and len(secret) >= 8:
            out = out.replace(secret, "<REDACTED>")
    return out


def load_token(token_file: Optional[str] = None) -> str:
    """Read the token from IG_ACCESS_TOKEN or --token-file. Never prints it."""
    if token_file:
        with open(token_file, "r", encoding="utf-8") as fh:
            token = fh.read().strip()
    else:
        token = (os.environ.get("IG_ACCESS_TOKEN") or "").strip()
    if not token:
        raise SystemExit(
            "MISSING_TOKEN: set the environment variable IG_ACCESS_TOKEN "
            "(or pass --token-file /path/to/token.txt). The token is never logged."
        )
    return token


def resolve_host(mode: Optional[str] = None) -> str:
    mode = (mode or os.environ.get("IG_API_MODE") or "facebook").strip().lower()
    if mode not in HOSTS:
        raise SystemExit(f"INVALID_MODE: IG_API_MODE must be one of {sorted(HOSTS)}")
    return HOSTS[mode]


def resolve_version(version: Optional[str] = None) -> str:
    version = (version or os.environ.get("IG_API_VERSION") or DEFAULT_VERSION).strip()
    if version not in API_VERSIONS:
        raise SystemExit(
            f"UNSUPPORTED_VERSION: {version}. Known versions: {', '.join(API_VERSIONS)}"
        )
    return version


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------


class GraphClient:
    def __init__(
        self,
        token: str,
        mode: str = "facebook",
        version: str = DEFAULT_VERSION,
        timeout: int = 30,
        max_retries: int = 4,
        sleep: float = 1.0,
    ) -> None:
        self.token = token
        self.mode = (mode or "facebook").lower()
        self.version = version
        self.base = f"{resolve_host(self.mode)}/{version}"
        self.timeout = timeout
        self.max_retries = max_retries
        self.sleep = sleep
        self.call_count = 0

    # -- internals ---------------------------------------------------------

    def _url(self, path: str, params: Dict[str, Any]) -> str:
        clean = {k: v for k, v in params.items() if v is not None}
        clean["access_token"] = self.token
        return f"{self.base}{path}?{urllib.parse.urlencode(clean)}"

    def _request(self, method: str, url: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        body = None
        headers = {"Accept": "application/json", "User-Agent": "sarzaminaryan-ig-ops/1.0"}
        if data is not None:
            body = urllib.parse.urlencode(data).encode("utf-8")
            headers["Content-Type"] = "application/x-www-form-urlencoded"

        last_err: Optional[GraphError] = None
        for attempt in range(self.max_retries + 1):
            self.call_count += 1
            req = urllib.request.Request(url, data=body, headers=headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    raw = resp.read().decode("utf-8", "replace")
                    return json.loads(raw) if raw.strip() else {}
            except urllib.error.HTTPError as exc:  # 4xx / 5xx
                raw = ""
                try:
                    raw = exc.read().decode("utf-8", "replace")
                except Exception:  # pragma: no cover
                    pass
                payload: Dict[str, Any] = {}
                try:
                    payload = json.loads(raw) if raw.strip() else {}
                except json.JSONDecodeError:
                    payload = {"error": {"message": raw[:400]}}
                err_meta = payload.get("error", {}) if isinstance(payload.get("error"), dict) else {}
                geo = GraphError(
                    message=redact(str(err_meta.get("message") or f"HTTP {exc.code}"), [self.token]),
                    code=err_meta.get("code"),
                    subcode=err_meta.get("error_subcode"),
                    error_type=err_meta.get("type"),
                    http_status=exc.code,
                    fbtrace_id=err_meta.get("fbtrace_id"),
                    hint=_hint_for(err_meta, exc.code),
                )
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                if exc.code in (429, 500, 502, 503, 504) and attempt < self.max_retries:
                    last_err = geo
                    time.sleep(_backoff(attempt, retry_after, self.sleep))
                    continue
                raise geo from None
            except urllib.error.URLError as exc:  # DNS / TLS / connection
                geo = GraphError(
                    message=f"network error: {redact(str(exc.reason), [self.token])}",
                    http_status=None,
                    hint=(
                        "No route from this machine to graph.facebook.com / graph.instagram.com. "
                        "Run this script from an environment with open egress (GitHub Actions runner, "
                        "your own laptop) — the Arena sandbox only allows github.com, npmjs and pypi."
                    ),
                )
                if attempt < self.max_retries:
                    last_err = geo
                    time.sleep(_backoff(attempt, None, self.sleep))
                    continue
                raise geo from None
            except json.JSONDecodeError as exc:
                raise GraphError(
                    message=f"non-JSON response: {redact(str(exc), [self.token])}",
                    hint="The endpoint returned HTML — usually a proxy/captive portal or a wrong host.",
                ) from None

        raise last_err or GraphError("unknown failure")

    # -- public API --------------------------------------------------------

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        return self._request("GET", self._url(path, params or {}))

    def post(self, path: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        payload = dict(data or {})
        payload.setdefault("access_token", self.token)
        return self._request("POST", f"{self.base}{path}", payload)

    def paginate(
        self, path: str, params: Optional[Dict[str, Any]] = None, max_items: Optional[int] = None
    ) -> Iterator[Dict[str, Any]]:
        """Follow `paging.next` / `paging.cursors.after` until exhausted."""
        params = dict(params or {})
        params.setdefault("limit", 50)
        seen = 0
        cursor: Optional[str] = None
        while True:
            page_params = dict(params)
            if cursor:
                page_params["after"] = cursor
            data = self.get(path, page_params)
            for item in data.get("data", []) or []:
                yield item
                seen += 1
                if max_items and seen >= max_items:
                    return
            paging = data.get("paging") or {}
            nxt = paging.get("next") or ""
            cursors = (paging.get("cursors") or {}).get("after")
            if not nxt or not cursors:
                return
            parsed = urllib.parse.urlparse(nxt)
            qs = urllib.parse.parse_qs(parsed.query)
            values = qs.get("values")
            if not values:
                return
            cursor = values[0]


def _backoff(attempt: int, retry_after: Optional[str], base: float) -> float:
    if retry_after:
        try:
            return min(float(retry_after), 120.0)
        except ValueError:
            pass
    return min(base * (2**attempt) + random.uniform(0, 1.5), 120.0)


def _hint_for(err_meta: Dict[str, Any], http_status: Optional[int]) -> Optional[str]:
    code = err_meta.get("code")
    sub = err_meta.get("error_subcode")
    msg = str(err_meta.get("message") or "").lower()

    if code == 190 or sub in (460, 463, 464, 467):
        return (
            "Token invalid/expired. Long-lived tokens last 60 days — regenerate and refresh "
            "(see docs/ig-ops/SETUP-STEP-BY-STEP.md step 'Refresh')."
        )
    if code == 10 or code == 100:
        return (
            "Invalid parameter/metric. Common causes: a metric not supported for that media type "
            "(Stories have no likes/comments/saved), or 'impressions' which is deprecated for media "
            "created after 2024-07-02 — use 'views'."
        )
    if code == 200 or code == 12:
        return "Missing permission or the user/page does not own this object. Re-run check_access.py."
    if code == 4 or code == 17 or code == 32 or code == 613:
        return "Rate limit hit. The client already backs off; reduce batch size or wait."
    if code == 9007:
        return "Too many calls. Wait and retry with a smaller window."
    if code == 368:
        return "Temporary block by Meta (suspected automation). Stop publishing for a while."
    if http_status == 404:
        return "Object not found — wrong IG user id / media id, or the media belongs to another account."
    if "requires" in msg and "permission" in msg:
        return "Permission missing on the token. Re-authorise with the full scope list."
    return None


def client_from_env(
    token: Optional[str] = None,
    mode: Optional[str] = None,
    version: Optional[str] = None,
    token_file: Optional[str] = None,
) -> GraphClient:
    return GraphClient(
        token=token or load_token(token_file),
        mode=mode or os.environ.get("IG_API_MODE") or "facebook",
        version=resolve_version(version),
    )


def ig_user_id(client_mode: Optional[str] = None) -> str:
    uid = (os.environ.get("IG_USER_ID") or "").strip()
    if not uid:
        raise SystemExit(
            "MISSING_IG_USER_ID: set IG_USER_ID (numeric Instagram professional account id, "
            "not the @username). check_access.py prints it."
        )
    return uid


if __name__ == "__main__":  # pragma: no cover
    c = client_from_env()
    print(f"host={c.base} mode={c.mode} token=<REDACTED len={len(c.token)}>")
