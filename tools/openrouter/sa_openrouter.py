#!/usr/bin/env python3
"""کلاینت OpenRouter برای ابزارهای سرزمین آریان — یک درخواست کامل، از کلید تا پاسخ.

کلید فقط از محیط خوانده می‌شود (``OPENROUTER_API_KEY`` یا فایل ``.env`` که در
``.gitignore`` است). هیچ‌جا چاپ نمی‌شود و هیچ‌جا نوشته نمی‌شود.

اجرا::

    python3 tools/openrouter/sa_openrouter.py check
    python3 tools/openrouter/sa_openrouter.py ask "یک جمله دربارهٔ ریوش بنویس"
    python3 tools/openrouter/sa_openrouter.py ask --model anthropic/claude-opus-5.5 "…"
    python3 tools/openrouter/sa_openrouter.py models --query claude --limit 10

استفاده از کد::

    from sa_openrouter import ask
    print(ask("سلام").text)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]

KEYS_URL = "https://openrouter.ai/keys"
CREDITS_URL = "https://openrouter.ai/credits"
MODELS_URL = "https://openrouter.ai/models"

#: اسلاگ پیش‌فرض؛ فهرست کامل: https://openrouter.ai/models
DEFAULT_MODEL = "anthropic/claude-opus-5.5"
DEFAULT_MAX_TOKENS = 512
DEFAULT_TIMEOUT_MS = 120_000
DEFAULT_MAX_RETRIES = 2
SITE_URL = "https://sarzaminaryan.ir"
APP_TITLE = "S.A.1 toolbox"

ENV_KEY = "OPENROUTER_API_KEY"
ENV_MODEL = "OPENROUTER_MODEL"
ENV_BASE_URL = "OPENROUTER_BASE_URL"
ENV_TIMEOUT_MS = "OPENROUTER_TIMEOUT_MS"
ENV_MAX_RETRIES = "OPENROUTER_MAX_RETRIES"

_MAX_ERROR_BODY = 600


# ---------------------------------------------------------------------------
# خطاها
# ---------------------------------------------------------------------------
class OpenRouterConfigError(RuntimeError):
    """پیکربندی ناقص است (مثلاً کلید ست نشده). هیچ درخواستی فرستاده نمی‌شود."""


class OpenRouterRequestError(RuntimeError):
    """درخواست فرستاده شد و شکست خورد؛ پیام برای کاربر خوانا است."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        retryable: bool = False,
        details: str | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.retryable = retryable
        self.details = details


# ---------------------------------------------------------------------------
# خواندن محیط و .env
# ---------------------------------------------------------------------------
def read_dotenv(path: Path) -> dict[str, str]:
    """فایل .env را بدون کتابخانهٔ بیرونی می‌خواند؛ مقدار خالی نادیده گرفته می‌شود."""
    values: dict[str, str] = {}
    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return values
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, _, value = line.partition("=")
        name = name.strip()
        if name.startswith("export "):
            name = name[len("export "):].strip()
        value = value.strip()
        if value[:1] in {'"', "'"}:
            quote = value[0]
            closing = value.find(quote, 1)
            value = value[1:closing] if closing != -1 else value[1:]
        else:
            # کامنت انتهایی مثل: KEY=abc  # توضیح
            value = re.split(r"\s+#", value, maxsplit=1)[0].strip()
        if name and value:
            values[name] = value
    return values


def dotenv_candidates() -> list[Path]:
    """محل‌های احتمالی .env: پوشهٔ جاری، سپس ریشهٔ مخزن."""
    seen: list[Path] = []
    for base in (Path.cwd(), REPO_ROOT):
        candidate = base / ".env"
        if candidate not in seen:
            seen.append(candidate)
    return seen


def env_value(name: str) -> str | None:
    """اول محیط واقعی، بعد .env — مقدار خالی مثل ست‌نشده رفتار می‌کند."""
    value = os.environ.get(name)
    if value and value.strip():
        return value.strip()
    for path in dotenv_candidates():
        value = read_dotenv(path).get(name)
        if value:
            return value.strip()
    return None


def mask_key(key: str) -> str:
    """کلید را برای نمایش بی‌خطر می‌کند؛ هرگز کلید کامل برنمی‌گردد."""
    if len(key) <= 8:
        return "***"
    return f"{key[:6]}…{key[-4:]}"


# ---------------------------------------------------------------------------
# پیکربندی
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Config:
    api_key: str
    model: str = DEFAULT_MODEL
    base_url: str | None = None
    timeout_ms: int = DEFAULT_TIMEOUT_MS
    max_retries: int = DEFAULT_MAX_RETRIES
    referer: str = SITE_URL
    app_title: str = APP_TITLE


def _int_env(name: str) -> int | None:
    raw = env_value(name)
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError as exc:
        raise OpenRouterConfigError(f"{name} must be an integer, got {raw!r}.") from exc


def load_config(
    *,
    api_key: str | None = None,
    model: str | None = None,
    base_url: str | None = None,
    timeout_ms: int | None = None,
    max_retries: int | None = None,
) -> Config:
    """پیکربندی را از آرگومان‌ها و متغیرهای محیط می‌سازد.

    اگر کلید نباشد، :class:`OpenRouterConfigError` با راهنمای ساخت کلید بالا می‌آید.
    """
    resolved_key = (api_key or "").strip() or env_value(ENV_KEY)
    if not resolved_key:
        raise OpenRouterConfigError(
            f"{ENV_KEY} is not set. Create a key at {KEYS_URL} and put it in the environment "
            "or in .env (the file is git-ignored; never commit the key)."
        )

    resolved_timeout = timeout_ms if timeout_ms is not None else _int_env(ENV_TIMEOUT_MS)
    if resolved_timeout is None:
        resolved_timeout = DEFAULT_TIMEOUT_MS
    resolved_retries = max_retries if max_retries is not None else _int_env(ENV_MAX_RETRIES)
    if resolved_retries is None:
        resolved_retries = DEFAULT_MAX_RETRIES
    if resolved_retries < 0:
        raise OpenRouterConfigError(f"{ENV_MAX_RETRIES}/--max-retries must be >= 0.")

    return Config(
        api_key=resolved_key,
        model=(model or "").strip() or env_value(ENV_MODEL) or DEFAULT_MODEL,
        base_url=(base_url or "").strip() or env_value(ENV_BASE_URL) or None,
        timeout_ms=resolved_timeout,
        max_retries=resolved_retries,
    )


# ---------------------------------------------------------------------------
# کلاینت
# ---------------------------------------------------------------------------
def _sdk():  # pragma: no cover - فقط وقتی نصب نشده باشد
    try:
        import openrouter  # type: ignore[import-not-found]
    except ModuleNotFoundError as exc:
        raise OpenRouterConfigError(
            "The OpenRouter SDK is not installed. Run: "
            "python3 -m pip install -r tools/openrouter/requirements.txt"
        ) from exc
    return openrouter


def build_client(config: Config) -> Any:
    """کلاینت رسمی OpenRouter را می‌سازد (``openrouter`` — همان ``@openrouter/sdk``)."""
    openrouter = _sdk()
    retries = openrouter.utils.retries
    # تلاش دوباره را خودمان در chat() می‌شماریم تا رفتار قابل‌آزمون و قابل‌حدگذاری باشد.
    kwargs: dict[str, Any] = {
        "api_key": config.api_key,
        "http_referer": config.referer,
        "x_open_router_title": config.app_title,
        "timeout_ms": config.timeout_ms,
        "retry_config": retries.RetryConfig(
            strategy="none",
            backoff=retries.BackoffStrategy(
                initial_interval=500,
                max_interval=8_000,
                exponent=1.5,
                max_elapsed_time=min(config.timeout_ms, 30_000),
            ),
            retry_connection_errors=False,
        ),
    }
    if config.base_url:
        # مسیر EU یا درگاه واسط: https://eu.openrouter.ai/api/v1
        kwargs["server_url"] = config.base_url.rstrip("/")
    return openrouter.OpenRouter(**kwargs)


# ---------------------------------------------------------------------------
# پاسخ
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Answer:
    text: str
    model: str
    requested_model: str
    latency_ms: int
    usage: dict[str, Any]
    cost_usd: float | None = None
    response_id: str | None = None
    finish_reason: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "text": self.text,
            "model": self.model,
            "requested_model": self.requested_model,
            "latency_ms": self.latency_ms,
            "usage": self.usage,
            "cost_usd": self.cost_usd,
            "response_id": self.response_id,
            "finish_reason": self.finish_reason,
        }


def _part_text(part: Any) -> str:
    if isinstance(part, str):
        return part
    if isinstance(part, dict):
        return str(part.get("text") or "")
    return str(getattr(part, "text", "") or "")


def extract_text(message: Any) -> str:
    """متن پیام دستیار را از شکل str یا فهرست بخش‌ها بیرون می‌کشد."""
    content = getattr(message, "content", None)
    if content is None and isinstance(message, dict):
        content = message.get("content")
    if isinstance(content, str):
        return content.strip()
    parts = [_part_text(part) for part in (content or [])]
    return "".join(parts).strip()


def _usage_dict(usage: Any) -> tuple[dict[str, Any], float | None]:
    if usage is None:
        return {}, None
    data = usage.model_dump() if hasattr(usage, "model_dump") else dict(usage)
    cost = data.get("cost")
    try:
        cost_value = float(cost) if cost is not None else None
    except (TypeError, ValueError):
        cost_value = None
    return data, cost_value


def _describe_http_error(status: int) -> tuple[str, bool]:
    """(پیام خوانا، آیا تلاش دوباره معنا دارد؟)"""
    if status == 400:
        message = (
            "OpenRouter rejected the request (400 Bad Request) — check the model slug, the "
            "message shape, or the account's privacy/data settings."
        )
        return message, False
    if status == 401:
        message = (
            f"OpenRouter rejected the API key (401 Unauthorized). Create a new key at {KEYS_URL} "
            f"and set {ENV_KEY} again."
        )
        return message, False
    if status == 402:
        message = (
            "The OpenRouter account has no credit left (402 Payment Required). "
            f"Top up at {CREDITS_URL}."
        )
        return message, False
    if status == 403:
        message = (
            "OpenRouter refused this request (403 Forbidden) — the key may be limited to other "
            "models/providers, or the content was blocked."
        )
        return message, False
    if status == 404:
        message = (
            "Model slug not found (404). Pick a slug from "
            f"{MODELS_URL} or run: python3 tools/openrouter/sa_openrouter.py models --query <text>"
        )
        return message, False
    if status == 408:
        return (
            "OpenRouter timed out waiting for the provider (408). Retry, or raise OPENROUTER_TIMEOUT_MS.",
            True,
        )
    if status == 413:
        return "The request is too large (413). Shorten the prompt or lower max_tokens.", False
    if status == 429:
        return "Rate limited (429 Too Many Requests). Wait a few seconds and retry.", True
    if status == 502:
        return "The upstream provider returned a bad response (502). Retry, or add a fallback model.", True
    if status == 503:
        return "No provider is available for this model right now (503). Retry, or choose another slug.", True
    if 500 <= status < 600:
        return f"OpenRouter or the upstream provider failed ({status}). Retry shortly.", True
    return f"OpenRouter returned HTTP {status}.", False


def _translate(exc: Exception) -> OpenRouterRequestError:
    """خطای SDK/شبکه را به خطای خوانا و قابل‌نمایش تبدیل می‌کند."""
    status = getattr(exc, "status_code", None)
    if isinstance(status, int):
        message, retryable = _describe_http_error(status)
        body = str(getattr(exc, "body", "") or "")[:_MAX_ERROR_BODY]
        detail = str(getattr(exc, "message", "") or "")
        parts = [message]
        if detail and detail not in message:
            parts.append(f"Provider said: {detail}")
        if body and body.strip() not in {"", "{}", "null"} and body not in detail:
            parts.append(f"Response body: {body}")
        return OpenRouterRequestError(
            "\n".join(parts), status_code=status, retryable=retryable, details=body or None
        )

    name = type(exc).__name__
    if "Timeout" in name:
        return OpenRouterRequestError(
            "The request timed out. Raise OPENROUTER_TIMEOUT_MS or retry.", retryable=True
        )
    if "Connection" in name or "Connect" in name or "Network" in name or "RemoteProtocol" in name:
        return OpenRouterRequestError(
            f"Could not reach OpenRouter ({name}). Check the network/proxy, then retry.",
            retryable=True,
        )
    return OpenRouterRequestError(f"OpenRouter request failed ({name}): {exc}")


def _sleep_before_retry(attempt: int) -> None:
    time.sleep(min(0.5 * (2 ** (attempt - 1)), 8.0))


# ---------------------------------------------------------------------------
# درخواست‌ها
# ---------------------------------------------------------------------------
def chat(
    messages: Sequence[dict[str, Any]],
    *,
    model: str | None = None,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    temperature: float | None = None,
    config: Config | None = None,
    client: Any = None,
) -> Answer:
    """یک درخواست گفتگو (chat completions) می‌فرستد و پاسخ را برمی‌گرداند."""
    cfg = config or load_config(model=model)
    requested_model = model or cfg.model
    sdk_client = client or build_client(cfg)

    payload: dict[str, Any] = {
        "model": requested_model,
        "messages": list(messages),
        "max_tokens": max_tokens,
    }
    if temperature is not None:
        payload["temperature"] = temperature

    attempts = cfg.max_retries + 1
    started = time.monotonic()
    result: Any = None
    for attempt in range(1, attempts + 1):
        try:
            result = sdk_client.chat.send(**payload)
            break
        except Exception as exc:  # همهٔ خطاها ترجمه می‌شوند
            error = _translate(exc)
            if not error.retryable or attempt == attempts:
                raise error from exc
            _sleep_before_retry(attempt)
    latency_ms = int((time.monotonic() - started) * 1000)

    choices = getattr(result, "choices", None) or []
    if not choices:
        raise OpenRouterRequestError(
            "OpenRouter returned no choices — the model produced nothing. "
            "Retry or change the slug."
        )
    choice = choices[0]
    text = extract_text(getattr(choice, "message", None))
    if not text:
        raise OpenRouterRequestError(
            "OpenRouter returned an empty message. Retry, or check the prompt and the model."
        )
    usage, cost = _usage_dict(getattr(result, "usage", None))
    return Answer(
        text=text,
        model=str(getattr(result, "model", requested_model)),
        requested_model=requested_model,
        latency_ms=latency_ms,
        usage=usage,
        cost_usd=cost,
        response_id=getattr(result, "id", None),
        finish_reason=getattr(choice, "finish_reason", None),
    )


def ask(
    prompt: str,
    *,
    model: str | None = None,
    system: str | None = None,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    temperature: float | None = None,
    config: Config | None = None,
) -> Answer:
    """یک پرسش تک‌نوبتی؛ کوتاه‌ترین مسیر «کد → OpenRouter → متن»."""
    if not prompt.strip():
        raise ValueError("prompt is empty")
    messages: list[dict[str, Any]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    return chat(
        messages,
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
        config=config,
    )


def check(*, config: Config | None = None) -> Answer:
    """آزمون کم‌هزینه: کلید، مسیر شبکه و اسلاگ مدل را با هم می‌سنجد."""
    return ask("Reply with the single word: ok", max_tokens=16, config=config or load_config())


def list_models(
    query: str | None = None,
    *,
    limit: int = 20,
    config: Config | None = None,
) -> list[dict[str, Any]]:
    """اسلاگ مدل‌ها را از ``/api/v1/models`` می‌گیرد تا اسلاگ درست انتخاب شود."""
    cfg = config or load_config()
    client = build_client(cfg)
    try:
        response = client.models.list(q=query, limit=limit)
    except Exception as exc:
        raise _translate(exc) from exc
    # پاسخ صفحه‌بندی‌شده است: GetModelsResponse(result=ModelsListResponse(data=[...])).
    container = getattr(response, "result", None) or response
    rows = []
    for item in (getattr(container, "data", None) or [])[:limit]:
        rows.append(
            {
                "id": getattr(item, "id", None),
                "name": getattr(item, "name", None),
                "context_length": getattr(item, "context_length", None),
                "pricing": getattr(item, "pricing", None),
            }
        )
    return rows


# ---------------------------------------------------------------------------
# خط فرمان
# ---------------------------------------------------------------------------
def _print_answer(answer: Answer, *, as_json: bool) -> None:
    if as_json:
        print(json.dumps(answer.as_dict(), ensure_ascii=False, indent=2, default=str))
        return
    print(answer.text)
    cost = f"${answer.cost_usd:.6f}" if answer.cost_usd is not None else "—"
    tokens = answer.usage.get("total_tokens", "—")
    print(
        f"\n— model={answer.model} tokens={tokens} cost={cost} "
        f"latency={answer.latency_ms}ms finish={answer.finish_reason or '—'}",
        file=sys.stderr,
    )


def _add_common(parser: argparse.ArgumentParser, *, prompt: bool = True) -> None:
    parser.add_argument(
        "--model",
        default=None,
        help=f"model slug (default: {DEFAULT_MODEL} or {ENV_MODEL}). Catalog: {MODELS_URL}",
    )
    if prompt:
        parser.add_argument("--system", default=None, help="optional system prompt")
        parser.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS)
        parser.add_argument("--temperature", type=float, default=None)
    parser.add_argument("--json", action="store_true", help="print the whole answer as JSON")
    parser.add_argument("--base-url", default=None, help=f"override base URL ({ENV_BASE_URL})")
    parser.add_argument("--timeout-ms", type=int, default=None)
    parser.add_argument("--max-retries", type=int, default=None)
    parser.add_argument("--show-key", action="store_true", help="print the masked key in use")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sa_openrouter",
        description="OpenRouter client for the S.A.1 toolbox (one request, clear errors).",
    )
    sub = parser.add_subparsers(dest="command")

    p_ask = sub.add_parser("ask", help="send one prompt and print the answer")
    p_ask.add_argument("prompt", help="the text to send")
    _add_common(p_ask)

    p_check = sub.add_parser("check", help="cheap end-to-end test of key + model")
    _add_common(p_check, prompt=False)

    p_models = sub.add_parser("models", help="list model slugs and prices")
    p_models.add_argument("--query", default=None, help="filter, e.g. 'claude' or 'opus'")
    p_models.add_argument("--limit", type=int, default=20)
    _add_common(p_models, prompt=False)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    command = args.command or "check"

    try:
        config = load_config(
            model=getattr(args, "model", None),
            base_url=getattr(args, "base_url", None),
            timeout_ms=getattr(args, "timeout_ms", None),
            max_retries=getattr(args, "max_retries", None),
        )
        if getattr(args, "show_key", False):
            print(f"key={mask_key(config.api_key)} model={config.model}", file=sys.stderr)

        if command == "models":
            rows = list_models(getattr(args, "query", None), limit=args.limit, config=config)
            if args.json:
                print(json.dumps(rows, ensure_ascii=False, indent=2, default=str))
            else:
                for row in rows:
                    pricing = row.get("pricing") or {}
                    price = pricing.get("prompt") if isinstance(pricing, dict) else None
                    print(f"{row['id']!s:<48} {row.get('context_length') or '—':>9}  {price or '—'}")
            return 0

        if command == "check":
            answer = check(config=config)
            _print_answer(answer, as_json=args.json)
            print(f"✅ OpenRouter OK — key {mask_key(config.api_key)}", file=sys.stderr)
            return 0

        answer = ask(
            args.prompt,
            max_tokens=args.max_tokens,
            system=args.system,
            temperature=args.temperature,
            config=config,
        )
        _print_answer(answer, as_json=args.json)
        return 0

    except OpenRouterConfigError as exc:
        print(f"❌ Configuration problem: {exc}", file=sys.stderr)
        return 3
    except OpenRouterRequestError as exc:
        hint = " (retryable)" if exc.retryable else ""
        status = f" [HTTP {exc.status_code}]" if exc.status_code else ""
        print(f"❌ OpenRouter error{status}{hint}: {exc}", file=sys.stderr)
        return 4
    except ValueError as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
