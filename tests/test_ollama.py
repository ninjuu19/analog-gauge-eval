"""Ollama adapter tests against a local stub HTTP server (no real Ollama needed)."""

from __future__ import annotations

import base64
import json
import socket
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from analog_eval.models import (  # noqa: E402
    ModelError,
    OllamaModel,
    RetryableError,
    SetupError,
    build_model,
    normalize_host,
)


class _Stub:
    """What the stub server replies with, and what it received."""

    status = 200
    body: dict = {}
    requests: list[dict] = []


class _Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802 (http.server naming)
        length = int(self.headers.get("Content-Length", 0))
        _Stub.requests.append({"path": self.path, "json": json.loads(self.rfile.read(length))})
        data = json.dumps(_Stub.body).encode("utf-8")
        self.send_response(_Stub.status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args) -> None:  # keep test output quiet
        pass


class OllamaStubTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        cls.host = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.image = Path(cls.tmp.name) / "dial.png"
        cls.image.write_bytes(b"\x89PNG fake image bytes")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    def setUp(self) -> None:
        _Stub.status = 200
        _Stub.body = {}
        _Stub.requests = []
        self.model = OllamaModel("qwen2.5vl:7b", host=self.host, timeout_s=10)

    def test_request_format_and_reply(self) -> None:
        _Stub.body = {"message": {"role": "assistant", "content": "42"}, "done_reason": "stop"}
        reply = self.model.read_image(self.image, "read the dial")
        self.assertEqual(reply.text, "42")
        self.assertIsNone(reply.stop_reason)
        self.assertEqual(reply.raw, _Stub.body)

        req = _Stub.requests[0]
        self.assertEqual(req["path"], "/api/chat")
        body = req["json"]
        self.assertEqual(body["model"], "qwen2.5vl:7b")
        self.assertFalse(body["stream"])
        self.assertEqual(body["options"]["temperature"], 0)
        msg = body["messages"][0]
        self.assertEqual(msg["role"], "user")
        self.assertEqual(msg["content"], "read the dial")
        self.assertEqual(base64.b64decode(msg["images"][0]), self.image.read_bytes())

    def test_truncated_reply_reports_stop_reason(self) -> None:
        _Stub.body = {"message": {"content": "4"}, "done_reason": "length"}
        self.assertEqual(self.model.read_image(self.image, "p").stop_reason, "length")

    def test_missing_model_is_setup_error(self) -> None:
        _Stub.status, _Stub.body = 404, {"error": "model 'qwen2.5vl:7b' not found"}
        with self.assertRaises(SetupError) as ctx:
            self.model.read_image(self.image, "p")
        self.assertIn("ollama pull", str(ctx.exception))

    def test_out_of_memory_is_setup_error(self) -> None:
        _Stub.status, _Stub.body = 500, {"error": "model requires more system memory"}
        with self.assertRaises(SetupError):
            self.model.read_image(self.image, "p")

    def test_server_error_is_retryable(self) -> None:
        _Stub.status, _Stub.body = 500, {"error": "boom"}
        with self.assertRaises(RetryableError):
            self.model.read_image(self.image, "p")

    def test_bad_request_is_permanent(self) -> None:
        _Stub.status, _Stub.body = 400, {"error": "invalid image"}
        with self.assertRaises(ModelError) as ctx:
            self.model.read_image(self.image, "p")
        self.assertNotIsInstance(ctx.exception, RetryableError)


class OllamaConnectionTests(unittest.TestCase):
    def test_connection_refused_is_setup_error(self) -> None:
        # Bind then close a socket to get a port that nothing listens on.
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / "x.png"
            image.write_bytes(b"x")
            model = OllamaModel("m", host=f"127.0.0.1:{port}", timeout_s=5)
            with self.assertRaises(SetupError) as ctx:
                model.read_image(image, "p")
        self.assertIn("not running", str(ctx.exception))

    def test_normalize_host(self) -> None:
        self.assertEqual(normalize_host("127.0.0.1:11434"), "http://127.0.0.1:11434")
        self.assertEqual(normalize_host("http://localhost:11434/"), "http://localhost:11434")
        self.assertEqual(normalize_host(" https://gpu.box:443 "), "https://gpu.box:443")

    def test_build_model_uses_ollama_section(self) -> None:
        cfg = {"adapter": "ollama", "ollama": {"model": "llava:7b", "host": "localhost:1"}}
        model = build_model(cfg)
        self.assertEqual(model.name, "ollama/llava:7b")


if __name__ == "__main__":
    unittest.main()
