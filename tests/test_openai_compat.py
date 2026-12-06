"""OpenAI-compatible adapter (Gemini) tests against a local stub HTTP server. No key or network needed."""

from __future__ import annotations

import base64
import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from analog_eval.models import (  # noqa: E402
    CredentialsError,
    ModelError,
    OpenAICompatModel,
    RetryableError,
    SetupError,
    build_model,
)

KEY_ENV = "ANALOGG_TEST_KEY"


class _Stub:
    status = 200
    body: dict = {}
    headers: dict = {}
    requests: list[dict] = []


class _Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", 0))
        _Stub.requests.append({"path": self.path, "auth": self.headers.get("Authorization"),
                               "json": json.loads(self.rfile.read(length))})
        data = json.dumps(_Stub.body).encode("utf-8")
        self.send_response(_Stub.status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        for k, v in _Stub.headers.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args) -> None:
        pass


def _ok(text: str, finish: str = "stop") -> dict:
    return {"choices": [{"index": 0, "message": {"role": "assistant", "content": text}, "finish_reason": finish}]}


class OpenAICompatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}/v1beta/openai/"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.png = Path(cls.tmp.name) / "dial.png"
        cls.png.write_bytes(b"\x89PNG fake")
        cls.jpg = Path(cls.tmp.name) / "photo.jpg"
        cls.jpg.write_bytes(b"\xff\xd8 fake jpeg")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    def setUp(self) -> None:
        _Stub.status, _Stub.body, _Stub.headers, _Stub.requests = 200, {}, {}, []
        self.sleeps: list[float] = []
        self.env = mock.patch.dict(os.environ, {KEY_ENV: "test-key-123"})
        self.env.start()
        self.model = OpenAICompatModel("gemini-x", self.base, KEY_ENV, "gemini", timeout_s=10,
                                       sleep=self.sleeps.append)

    def tearDown(self) -> None:
        self.env.stop()

    def test_request_format_and_reply(self) -> None:
        _Stub.body = _ok("42")
        reply = self.model.read_image(self.png, "read the dial")
        self.assertEqual(reply.text, "42")
        self.assertIsNone(reply.stop_reason)
        self.assertEqual(self.model.name, "gemini/gemini-x")
        req = _Stub.requests[0]
        self.assertEqual(req["path"], "/v1beta/openai/chat/completions")
        self.assertEqual(req["auth"], "Bearer test-key-123")
        body = req["json"]
        self.assertEqual(body["model"], "gemini-x")
        self.assertEqual(body["temperature"], 0)
        parts = body["messages"][0]["content"]
        self.assertEqual(parts[0], {"type": "text", "text": "read the dial"})
        url = parts[1]["image_url"]["url"]
        self.assertTrue(url.startswith("data:image/png;base64,"))
        self.assertEqual(base64.b64decode(url.split(",", 1)[1]), self.png.read_bytes())

    def test_jpeg_photo_sent_as_jpeg(self) -> None:
        _Stub.body = _ok("3")
        self.model.read_image(self.jpg, "p")
        url = _Stub.requests[0]["json"]["messages"][0]["content"][1]["image_url"]["url"]
        self.assertTrue(url.startswith("data:image/jpeg;base64,"))

    def test_truncated_reply_reports_stop_reason(self) -> None:
        _Stub.body = _ok("4", finish="length")
        self.assertEqual(self.model.read_image(self.png, "p").stop_reason, "length")

    def test_missing_key_is_credentials_error(self) -> None:
        with mock.patch.dict(os.environ, {KEY_ENV: ""}):
            with self.assertRaises(CredentialsError):
                OpenAICompatModel("m", self.base, KEY_ENV, "gemini")

    def test_rejected_key_stops_run(self) -> None:
        _Stub.status, _Stub.body = 401, {"error": {"message": "API key not valid"}}
        with self.assertRaises(CredentialsError):
            self.model.read_image(self.png, "p")

    def test_rate_limit_waits_then_retries(self) -> None:
        _Stub.status, _Stub.body, _Stub.headers = 429, {"error": {"message": "per minute"}}, {"Retry-After": "7"}
        with self.assertRaises(RetryableError):
            self.model.read_image(self.png, "p")
        self.assertIn(7.0, self.sleeps)

    def test_daily_quota_stops_run(self) -> None:
        _Stub.status, _Stub.body = 429, {"error": {"message": "Quota exceeded for GenerateRequestsPerDayPerProjectPerModel"}}
        with self.assertRaises(SetupError):
            self.model.read_image(self.png, "p")

    def test_server_error_retryable_bad_request_permanent(self) -> None:
        _Stub.status, _Stub.body = 503, {"error": {"message": "overloaded"}}
        with self.assertRaises(RetryableError):
            self.model.read_image(self.png, "p")
        _Stub.status, _Stub.body = 400, {"error": {"message": "bad image"}}
        with self.assertRaises(ModelError) as ctx:
            self.model.read_image(self.png, "p")
        self.assertNotIsInstance(ctx.exception, RetryableError)

    def test_calls_are_spaced_for_rate_limits(self) -> None:
        t = [100.0]
        model = OpenAICompatModel("m", self.base, KEY_ENV, "gemini", min_interval_s=6.5,
                                  clock=lambda: t[0], sleep=self.sleeps.append)
        _Stub.body = _ok("1")
        model.read_image(self.png, "p")
        t[0] = 102.0  # 2 s later
        model.read_image(self.png, "p")
        self.assertEqual(self.sleeps, [4.5])

    def test_build_model_uses_gemini_section(self) -> None:
        cfg = {"adapter": "gemini", "gemini": {"model": "gemini-y", "api_key_env": KEY_ENV}}
        self.assertEqual(build_model(cfg).name, "gemini/gemini-y")


if __name__ == "__main__":
    unittest.main()
