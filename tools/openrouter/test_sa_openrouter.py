#!/usr/bin/env python3
"""تست آفلاین کلاینت OpenRouter — سرور قلابی محلی، بدون کلید واقعی و بدون شبکهٔ بیرونی.

اجرا::

    python3 tools/openrouter/test_sa_openrouter.py
    python3 -m pytest -q tools/openrouter/test_sa_openrouter.py

هرگز هیچ درخواستی به openrouter.ai نمی‌رود: آدرس پایه به 127.0.0.1:port تنظیم می‌شود.
"""
from __future__ import annotations

import json
import os
import sys
import threading
from contextlib import redirect_stderr, redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import StringIO
from pathlib import Path
from typing import Self

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import sa_openrouter as app

API_KEY = "sk-or-v1-test-key-1234567890abcdef"

#: یک ردیف کامل از /api/v1/models (شکل واقعی SDK) برای تست فهرست مدل‌ها
FAKE_MODEL = {
    "id": "anthropic/claude-opus-5.5",
    "canonical_slug": "anthropic/claude-opus-5.5-20260921",
    "name": "Anthropic: Claude Opus 5.5",
    "created": 1790094732,
    "context_length": 1000000,
    "architecture": {
        "modality": "text+image+file->text",
        "input_modalities": ["text", "image"],
        "output_modalities": ["text"],
        "tokenizer": "Claude",
        "instruct_type": None,
    },
    "pricing": {"prompt": "0.000004", "completion": "0.00002"},
    "top_provider": {
        "context_length": 1000000,
        "max_completion_tokens": 128000,
        "is_moderated": False,
    },
    "per_request_limits": None,
    "supported_parameters": ["max_tokens", "temperature"],
    "default_parameters": {},
    "supported_voices": None,
    "links": {"details": "/api/v1/models/anthropic/claude-opus-5.5/endpoints"},
    "endpoints": ["/api/v1/chat/completions"],
}
ENV_NAMES = (
    app.ENV_KEY,
    app.ENV_MODEL,
    app.ENV_BASE_URL,
    app.ENV_TIMEOUT_MS,
    app.ENV_MAX_RETRIES,
)


# ---------------------------------------------------------------------------
# سرور قلابی
# ---------------------------------------------------------------------------
class FakeState:
    def __init__(self) -> None:
        self.requests: list[dict[str, object]] = []
        self.chat_calls = 0
        self.fail_once_then_ok = False


def _json(handler: BaseHTTPRequestHandler, status: int, payload: dict) -> None:
    body = json.dumps(payload).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def make_handler(state: FakeState):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args) -> None:  # ساکت
            pass

        def do_GET(self) -> None:
            state.requests.append({"method": "GET", "path": self.path, "headers": dict(self.headers)})
            if self.path.split("?")[0].endswith("/models"):
                _json(self, 200, {"data": [FAKE_MODEL], "links": {"next": None}, "total_count": 1})
                return
            _json(self, 404, {"error": {"message": "no such path", "code": 404}})

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length) if length else b"{}"
            try:
                payload = json.loads(raw or b"{}")
            except json.JSONDecodeError:
                payload = {}
            state.requests.append(
                {"method": "POST", "path": self.path, "headers": dict(self.headers), "body": payload}
            )
            if not self.path.split("?")[0].endswith("/chat/completions"):
                _json(self, 404, {"error": {"message": "no such path", "code": 404}})
                return

            state.chat_calls += 1
            model = str(payload.get("model") or "")

            if model == "fail/unauthorized":
                _json(self, 401, {"error": {"message": "Invalid API key provided", "code": 401}})
                return
            if model == "fail/rate-limited":
                _json(self, 429, {"error": {"message": "Rate limit exceeded", "code": 429}})
                return
            if model == "fail/no-credit":
                _json(self, 402, {"error": {"message": "Insufficient credits", "code": 402}})
                return
            if model == "fail/missing-slug":
                _json(self, 404, {"error": {"message": "No such model", "code": 404}})
                return
            if model == "fail/server-error":
                _json(self, 503, {"error": {"message": "No provider available", "code": 503}})
                return
            if model == "fail/flaky" and state.fail_once_then_ok:
                state.fail_once_then_ok = False
                _json(self, 503, {"error": {"message": "Temporary provider failure", "code": 503}})
                return
            if model == "fail/empty":
                _json(
                    self,
                    200,
                    {
                        "id": "gen-empty",
                        "object": "chat.completion",
                        "system_fingerprint": "fp_test",
                        "created": 1,
                        "model": model,
                        "choices": [
                            {"index": 0, "message": {"role": "assistant", "content": ""},
                             "finish_reason": "stop"}
                        ],
                        "usage": {"prompt_tokens": 1, "completion_tokens": 0, "total_tokens": 1},
                    },
                )
                return
            if model == "fail/parts":
                _json(
                    self,
                    200,
                    {
                        "id": "gen-parts",
                        "object": "chat.completion",
                        "system_fingerprint": "fp_test",
                        "created": 1,
                        "model": model,
                        "choices": [
                            {
                                "index": 0,
                                "message": {
                                    "role": "assistant",
                                    "content": [
                                        {"type": "text", "text": "سلام "},
                                        {"type": "text", "text": "دنیا"},
                                    ],
                                },
                                "finish_reason": "stop",
                            }
                        ],
                        "usage": {"prompt_tokens": 2, "completion_tokens": 2, "total_tokens": 4},
                    },
                )
                return

            _json(
                self,
                200,
                {
                    "id": "gen-ok-1",
                    "object": "chat.completion",
                        "system_fingerprint": "fp_test",
                    "created": 1,
                    "model": model or "stub/model",
                    "choices": [
                        {
                            "index": 0,
                            "message": {"role": "assistant", "content": "پاسخ آزمایشی"},
                            "finish_reason": "stop",
                        }
                    ],
                    "usage": {
                        "prompt_tokens": 7,
                        "completion_tokens": 3,
                        "total_tokens": 10,
                        "cost": 0.00042,
                    },
                },
            )

    return Handler


class FakeServer:
    def __init__(self) -> None:
        self.state = FakeState()
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.state))
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    @property
    def base_url(self) -> str:
        host, port = self.httpd.server_address[:2]
        return f"http://{host}:{port}"

    def __enter__(self) -> Self:
        self.thread.start()
        return self

    def __exit__(self, *exc_info) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=5)


def clean_env() -> None:
    for name in ENV_NAMES:
        os.environ.pop(name, None)


def config_for(server: FakeServer, **overrides) -> app.Config:
    base = {
        "api_key": API_KEY,
        "model": app.DEFAULT_MODEL,
        "base_url": server.base_url,
        "timeout_ms": 10_000,
        "max_retries": 0,
    }
    base.update(overrides)
    return app.Config(**base)


# ---------------------------------------------------------------------------
# تست‌ها
# ---------------------------------------------------------------------------
def test_missing_key_is_a_config_error() -> None:
    clean_env()
    for name in ENV_NAMES:
        os.environ.pop(name, None)
    saved = os.getcwd()
    os.chdir(HERE)  # هیچ .env این‌جا نیست
    try:
        try:
            app.load_config()
        except app.OpenRouterConfigError as exc:
            message = str(exc)
            assert app.ENV_KEY in message, message
            assert "https://openrouter.ai/keys" in message, message
        else:  # pragma: no cover
            raise AssertionError("missing key must raise OpenRouterConfigError")
    finally:
        os.chdir(saved)


def test_key_from_dotenv_file(tmp_path: Path) -> None:
    clean_env()
    (tmp_path / ".env").write_text(
        "# comment\n"
        f'{app.ENV_KEY}="{API_KEY}"  # کلید آزمایشی\n'
        f"{app.ENV_MODEL}=anthropic/claude-haiku-9\n"
        f"{app.ENV_MAX_RETRIES}=0\n",
        encoding="utf-8",
    )
    saved = os.getcwd()
    os.chdir(tmp_path)
    try:
        cfg = app.load_config()
        assert cfg.api_key == API_KEY
        assert cfg.model == "anthropic/claude-haiku-9"
        assert cfg.max_retries == 0
    finally:
        os.chdir(saved)
        clean_env()


def test_env_var_wins_over_dotenv(tmp_path: Path) -> None:
    clean_env()
    (tmp_path / ".env").write_text(f"{app.ENV_KEY}=from-dotenv\n", encoding="utf-8")
    saved = os.getcwd()
    os.chdir(tmp_path)
    os.environ[app.ENV_KEY] = "from-environment"
    try:
        assert app.load_config().api_key == "from-environment"
    finally:
        os.chdir(saved)
        clean_env()


def test_ask_end_to_end_success() -> None:
    clean_env()
    with FakeServer() as server:
        answer = app.ask("سلام", config=config_for(server))
        assert answer.text == "پاسخ آزمایشی"
        assert answer.model == app.DEFAULT_MODEL
        assert answer.requested_model == app.DEFAULT_MODEL
        assert answer.usage["total_tokens"] == 10
        assert answer.cost_usd == 0.00042
        assert answer.response_id == "gen-ok-1"
        assert answer.finish_reason == "stop"
        assert answer.latency_ms >= 0

        sent = server.state.requests[-1]
        assert str(sent["path"]).endswith("/chat/completions"), sent["path"]
        headers = {k.lower(): v for k, v in dict(sent["headers"]).items()}
        assert headers["authorization"] == f"Bearer {API_KEY}"
        assert sent["body"]["messages"][-1]["content"] == "سلام"  # type: ignore[index]
        assert sent["body"]["max_tokens"] == app.DEFAULT_MAX_TOKENS  # type: ignore[index]


def test_model_slug_override_and_model_env() -> None:
    clean_env()
    with FakeServer() as server:
        answer = app.ask("x", model="anthropic/claude-opus-5.5", config=config_for(server))
        assert answer.requested_model == "anthropic/claude-opus-5.5"
        sent = server.state.requests[-1]
        assert sent["body"]["model"] == "anthropic/claude-opus-5.5"  # type: ignore[index]

    os.environ[app.ENV_MODEL] = "google/gemini-test"
    try:
        with FakeServer() as server:
            cfg = app.load_config(api_key=API_KEY, base_url=server.base_url, max_retries=0)
            answer = app.ask("x", config=cfg)
            assert answer.requested_model == "google/gemini-test"
    finally:
        clean_env()


def test_401_is_not_retryable_and_explains_the_key() -> None:
    clean_env()
    with FakeServer() as server:
        try:
            app.ask("x", model="fail/unauthorized", config=config_for(server, max_retries=2))
        except app.OpenRouterRequestError as exc:
            assert exc.status_code == 401
            assert exc.retryable is False
            assert "API key" in str(exc)
            assert "https://openrouter.ai/keys" in str(exc)
        else:  # pragma: no cover
            raise AssertionError("401 must raise OpenRouterRequestError")
        assert server.state.chat_calls == 1, "a 401 must not be retried"


def test_429_is_retryable_and_bounded() -> None:
    clean_env()
    with FakeServer() as server:
        try:
            app.ask("x", model="fail/rate-limited", config=config_for(server, max_retries=1))
        except app.OpenRouterRequestError as exc:
            assert exc.status_code == 429
            assert exc.retryable is True
            assert "Rate limited" in str(exc)
        else:  # pragma: no cover
            raise AssertionError("429 must raise OpenRouterRequestError")
        assert server.state.chat_calls == 2, "max_retries=1 means one retry"


def test_402_points_at_credits_page() -> None:
    clean_env()
    with FakeServer() as server:
        try:
            app.ask("x", model="fail/no-credit", config=config_for(server))
        except app.OpenRouterRequestError as exc:
            assert exc.status_code == 402
            assert "https://openrouter.ai/credits" in str(exc)
        else:  # pragma: no cover
            raise AssertionError("402 must raise OpenRouterRequestError")


def test_404_points_at_models_catalog() -> None:
    clean_env()
    with FakeServer() as server:
        try:
            app.ask("x", model="fail/missing-slug", config=config_for(server))
        except app.OpenRouterRequestError as exc:
            assert exc.status_code == 404
            assert "https://openrouter.ai/models" in str(exc)
            assert "models --query" in str(exc)
        else:  # pragma: no cover
            raise AssertionError("404 must raise OpenRouterRequestError")


def test_503_retried_then_succeeds() -> None:
    clean_env()
    with FakeServer() as server:
        server.state.fail_once_then_ok = True
        answer = app.ask("x", model="fail/flaky", config=config_for(server, max_retries=1))
        assert answer.text == "پاسخ آزمایشی"
        assert server.state.chat_calls == 2


def test_503_exhausted_raises_retryable() -> None:
    clean_env()
    with FakeServer() as server:
        try:
            app.ask("x", model="fail/server-error", config=config_for(server, max_retries=1))
        except app.OpenRouterRequestError as exc:
            assert exc.status_code == 503
            assert exc.retryable is True
        else:  # pragma: no cover
            raise AssertionError("503 must raise OpenRouterRequestError")


def test_empty_message_raises_instead_of_blank_output() -> None:
    clean_env()
    with FakeServer() as server:
        try:
            app.ask("x", model="fail/empty", config=config_for(server))
        except app.OpenRouterRequestError as exc:
            assert "empty message" in str(exc)
        else:  # pragma: no cover
            raise AssertionError("empty content must raise OpenRouterRequestError")


def test_extract_text_handles_structured_parts() -> None:
    assert app.extract_text({"content": "plain"}) == "plain"
    assert app.extract_text({"content": [{"type": "text", "text": "a"}, {"type": "text", "text": "b"}]}) == "ab"
    assert app.extract_text({"content": None}) == ""


def test_answer_parts_round_trip() -> None:
    clean_env()
    with FakeServer() as server:
        answer = app.ask("x", model="fail/parts", config=config_for(server))
        assert answer.text == "سلام دنیا"


def test_mask_key_never_leaks_the_key() -> None:
    masked = app.mask_key(API_KEY)
    assert API_KEY not in masked
    assert masked.endswith(API_KEY[-4:])
    assert app.mask_key("short") == "***"


def test_list_models_reads_the_catalog() -> None:
    clean_env()
    with FakeServer() as server:
        rows = app.list_models("opus", limit=5, config=config_for(server))
        assert rows and rows[0]["id"] == "anthropic/claude-opus-5.5"
        assert rows[0]["context_length"] == 1000000
        assert str(server.state.requests[-1]["path"]).startswith("/models") or str(
            server.state.requests[-1]["path"]
        ).startswith("/api/v1/models")


def test_cli_ask_prints_json_and_exits_zero() -> None:
    clean_env()
    os.environ[app.ENV_KEY] = API_KEY
    with FakeServer() as server:
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = app.main(
                ["ask", "سلام", "--base-url", server.base_url, "--json", "--max-retries", "0"]
                + ["--model", app.DEFAULT_MODEL]
            )
        assert code == 0, err.getvalue()
        payload = json.loads(out.getvalue())
        assert payload["text"] == "پاسخ آزمایشی"
        assert payload["usage"]["total_tokens"] == 10
    clean_env()


def test_cli_check_command() -> None:
    clean_env()
    os.environ[app.ENV_KEY] = API_KEY
    with FakeServer() as server:
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = app.main(["check", "--base-url", server.base_url, "--max-retries", "0"])
        assert code == 0, err.getvalue()
        assert "OpenRouter OK" in err.getvalue()
        assert API_KEY not in out.getvalue() + err.getvalue()
    clean_env()


def test_cli_without_key_exits_three() -> None:
    clean_env()
    saved = os.getcwd()
    os.chdir(HERE)
    try:
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = app.main(["check"])
        assert code == 3, err.getvalue()
        assert "OPENROUTER_API_KEY" in err.getvalue()
    finally:
        os.chdir(saved)


def test_cli_request_error_exits_four() -> None:
    clean_env()
    os.environ[app.ENV_KEY] = API_KEY
    with FakeServer() as server:
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = app.main(
                [
                    "ask",
                    "x",
                    "--model",
                    "fail/unauthorized",
                    "--base-url",
                    server.base_url,
                    "--max-retries",
                    "0",
                ]
            )
        assert code == 4, err.getvalue()
        assert "401" in err.getvalue()
    clean_env()


def test_key_is_never_written_to_stdout_or_files(tmp_path: Path) -> None:
    """کلید نه در خروجی چاپ می‌شود، نه در هیچ فایل کاری نوشته می‌شود."""
    clean_env()
    os.environ[app.ENV_KEY] = API_KEY
    saved = os.getcwd()
    os.chdir(tmp_path)
    try:
        with FakeServer() as server:
            out, err = StringIO(), StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                app.main(["check", "--base-url", server.base_url, "--max-retries", "0", "--show-key"])
            combined = out.getvalue() + err.getvalue()
            assert API_KEY not in combined
            assert "sk-or-" in combined  # فقط شکل ماسک‌شده (۶ کاراکتر اول + ۴ کاراکتر آخر)
        for path in tmp_path.rglob("*"):
            if path.is_file():
                assert API_KEY not in path.read_text(encoding="utf-8", errors="ignore")
    finally:
        os.chdir(saved)
        clean_env()


def main() -> int:
    tests = [(name, obj) for name, obj in sorted(globals().items()) if name.startswith("test_")]
    failures: list[str] = []
    for name, test in tests:
        try:
            if test.__code__.co_argcount:
                import tempfile

                with tempfile.TemporaryDirectory() as tmp:
                    test(Path(tmp))
            else:
                test()
        except Exception as exc:  # noqa: BLE001
            failures.append(f"{name}: {type(exc).__name__}: {exc}")
            print(f"❌ {name}: {type(exc).__name__}: {exc}")
        else:
            print(f"✅ {name}")
    print(f"\n{len(tests) - len(failures)}/{len(tests)} passed (offline, fake server)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
