"""Model adapters: send one image plus a prompt to a vision model and return its reply.

To try another model, add a VisionModel subclass and register it in `build_model`.
"""

from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class ModelError(Exception):
    """Permanent failure for one image (bad request, invalid image). Not retried."""


class RetryableError(ModelError):
    """Transient failure (rate limit, server error, network). Retried with backoff."""


class SetupError(Exception):
    """The model can't be used at all (no credentials, server not running, model not
    installed). Stops the whole run instead of recording the same failure per image."""


class CredentialsError(SetupError):
    """No usable credentials."""


@dataclass
class ModelReply:
    text: str
    raw: Any  # full provider response, logged verbatim
    stop_reason: str | None = None  # anything but None/"end_turn" is recorded as an error


class VisionModel(ABC):
    name: str

    @abstractmethod
    def read_image(self, image_path: Path, prompt: str) -> ModelReply:
        """Send one image and prompt. Raise RetryableError or ModelError on failure."""


class MockModel(VisionModel):
    """Always answers the same number. Only for checking the pipeline offline."""

    def __init__(self, answer: float = 50.0) -> None:
        self.name = "mock"
        self._answer = answer

    def read_image(self, image_path: Path, prompt: str) -> ModelReply:
        text = f"{self._answer:g}"
        return ModelReply(text=text, raw={"mock": True, "text": text})


class AnthropicModel(VisionModel):
    """Calls Claude through the official `anthropic` SDK.

    Credentials: the key in `api_key_env` if that variable is set; otherwise whatever
    the SDK resolves by itself (ANTHROPIC_API_KEY, ANTHROPIC_AUTH_TOKEN, or an
    `ant auth login` profile). Keys are never stored in config or code.

    Server-side refusal fallbacks are deliberately NOT enabled: in an evaluation, a
    reply silently served by a different model would be scored as this model's answer.
    A refusal is recorded as an error for that image instead.
    """

    def __init__(
        self,
        model: str,
        api_key_env: str = "ANTHROPIC_API_KEY",
        max_tokens: int = 16000,
        effort: str = "high",
        timeout_s: float = 120.0,
    ) -> None:
        try:
            import anthropic
        except ImportError as exc:
            raise SetupError(
                "The anthropic package is not installed: pip install -r requirements.txt"
            ) from exc
        self._anthropic = anthropic
        self.name = model
        self._model = model
        # Thinking is always on for Claude Opus 5.5 and counts against max_tokens,
        # so this must leave room for reasoning, not just the one-number answer.
        self._max_tokens = max_tokens
        self._effort = effort
        self._api_key_env = api_key_env
        kwargs: dict[str, Any] = {"timeout": timeout_s, "max_retries": 0}  # we retry ourselves
        api_key = os.environ.get(api_key_env) if api_key_env else None
        if api_key:
            kwargs["api_key"] = api_key
        self._client = anthropic.Anthropic(**kwargs)

    def read_image(self, image_path: Path, prompt: str) -> ModelReply:
        a = self._anthropic
        image_b64 = base64.standard_b64encode(image_path.read_bytes()).decode("utf-8")
        try:
            response = self._client.messages.create(
                model=self._model,
                max_tokens=self._max_tokens,
                output_config={"effort": self._effort},
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/png",
                                    "data": image_b64,
                                },
                            },
                            {"type": "text", "text": prompt},
                        ],
                    }
                ],
            )
        except TypeError as exc:
            # Raised by the SDK before sending when it finds no credentials at all.
            raise CredentialsError(
                f"No Anthropic credentials found. Set {self._api_key_env} "
                f"or run `ant auth login`. ({exc})"
            ) from exc
        except a.AuthenticationError as exc:
            raise CredentialsError(f"Authentication failed: {exc.message}") from exc
        except (a.RateLimitError, a.InternalServerError, a.APITimeoutError, a.APIConnectionError) as exc:
            raise RetryableError(f"{type(exc).__name__}: {exc}") from exc
        except a.APIStatusError as exc:
            if exc.status_code in (408, 409) or exc.status_code >= 500:
                raise RetryableError(f"{type(exc).__name__} ({exc.status_code}): {exc.message}") from exc
            raise ModelError(f"{type(exc).__name__} ({exc.status_code}): {exc.message}") from exc

        text = "".join(block.text for block in response.content if block.type == "text")
        return ModelReply(text=text, raw=response.to_dict(), stop_reason=response.stop_reason)


def normalize_host(host: str) -> str:
    """Accept Ollama-style hosts such as '127.0.0.1:11434' as well as full URLs."""
    host = host.strip().rstrip("/")
    return host if "://" in host else f"http://{host}"


class OllamaModel(VisionModel):
    """Calls a vision model served by Ollama (https://ollama.com), locally and free.

    Uses Ollama's REST API, POST /api/chat, with the image as base64 in the message's
    `images` list. Thinking models return their reasoning in a separate `thinking`
    field, so `message.content` holds only the answer that gets scored.
    No key is needed. The host comes from config, or the OLLAMA_HOST environment
    variable (e.g. http://host.docker.internal:11434 from inside Docker).
    """

    def __init__(
        self,
        model: str,
        host: str = "http://localhost:11434",
        temperature: float = 0.0,
        timeout_s: float = 300.0,
    ) -> None:
        self.name = f"ollama/{model}"
        self._model = model
        self._host = normalize_host(host)
        self._url = f"{self._host}/api/chat"
        self._temperature = temperature
        self._timeout_s = timeout_s
        # Talk to Ollama directly, never through a system HTTP proxy.
        self._opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def read_image(self, image_path: Path, prompt: str) -> ModelReply:
        image_b64 = base64.standard_b64encode(image_path.read_bytes()).decode("utf-8")
        body = {
            "model": self._model,
            "messages": [{"role": "user", "content": prompt, "images": [image_b64]}],
            "stream": False,
            "options": {"temperature": self._temperature},
        }
        req = urllib.request.Request(
            self._url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with self._opener.open(req, timeout=self._timeout_s) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:  # must come before URLError (its parent)
            detail = _ollama_error_detail(exc)
            if exc.code == 404:
                raise SetupError(
                    f"Ollama model {self._model!r} is not installed. "
                    f"Run: ollama pull {self._model}  ({detail})"
                ) from exc
            if "memory" in detail.lower():
                raise SetupError(f"Ollama could not load {self._model!r}: {detail}") from exc
            if exc.code in (408, 429) or exc.code >= 500:
                raise RetryableError(f"Ollama HTTP {exc.code}: {detail}") from exc
            raise ModelError(f"Ollama HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, ConnectionRefusedError):
                raise SetupError(
                    f"Ollama is not running at {self._host}. "
                    "Start the Ollama app, or run `ollama serve`."
                ) from exc
            raise RetryableError(f"network error talking to Ollama: {exc.reason}") from exc
        except TimeoutError as exc:
            raise RetryableError(f"Ollama timed out after {self._timeout_s:g}s") from exc

        message = payload.get("message") or {}
        done_reason = payload.get("done_reason")
        return ModelReply(
            text=message.get("content", ""),
            raw=payload,
            # "stop" is a normal finish; "length" means the reply was cut off.
            stop_reason=None if done_reason in (None, "stop") else done_reason,
        )


def _ollama_error_detail(exc: urllib.error.HTTPError) -> str:
    raw = exc.read().decode("utf-8", errors="replace")[:500]
    try:
        return str(json.loads(raw).get("error", raw))
    except (ValueError, AttributeError):
        return raw


def build_model(eval_cfg: dict[str, Any]) -> VisionModel:
    """Build the adapter named in eval_cfg["adapter"] from its own config section."""
    adapter = eval_cfg["adapter"]
    sub = eval_cfg.get(adapter, {})
    if adapter == "mock":
        return MockModel()
    if adapter == "anthropic":
        return AnthropicModel(
            model=sub["model"],
            api_key_env=sub.get("api_key_env", "ANTHROPIC_API_KEY"),
            max_tokens=int(sub.get("max_tokens", 16000)),
            effort=sub.get("effort", "high"),
            timeout_s=float(sub.get("timeout_s", 120)),
        )
    if adapter == "ollama":
        return OllamaModel(
            model=sub["model"],
            host=os.environ.get("OLLAMA_HOST") or sub.get("host", "http://localhost:11434"),
            temperature=float(sub.get("temperature", 0)),
            timeout_s=float(sub.get("timeout_s", 300)),
        )
    raise ValueError(f"Unknown adapter {adapter!r}; use 'mock', 'anthropic' or 'ollama'")
