"""Anthropic first-party Messages API provider (D-024). Stdlib only; kept OUTSIDE extraction_core on purpose.

Sends only the masked prompt. Errors never carry request bodies, document text or the API key.
Not verified against the live endpoint (no key was available when written).
"""
import json
import logging
import os
import threading
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from urllib.parse import urlparse

from extraction_core.schema import SYSTEM_PROMPT

log = logging.getLogger("wealthops.llm")

API_URL = "https://api.anthropic.com/v1/messages"
ALLOWED_HOST = "api.anthropic.com"
API_VERSION = "2023-06-01"
DEFAULT_MODEL = "claude-haiku-5-5"  # pinned id; floating aliases are forbidden (A10)
MAX_TOKENS = 2048
TIMEOUT_S = 60
MAX_RESPONSE_BYTES = 1_000_000
MAX_ATTEMPTS = 3
RETRY_AFTER_CAP_S = 20.0
BREAKER_THRESHOLD = 3
BREAKER_OPEN_S = 60.0

# transport(url, headers, body, timeout) -> (status, response headers, body bytes). Tests inject fakes.
Transport = Callable[[str, dict, bytes, float], tuple[int, dict, bytes]]


class ProviderError(Exception):
    """Message is a short code only (e.g. 'http_503'); never content."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None  # the 3xx then surfaces as an HTTPError and is treated as a failure


def _urllib_transport(url: str, headers: dict, body: bytes, timeout: float) -> tuple[int, dict, bytes]:
    opener = urllib.request.build_opener(_NoRedirect)
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with opener.open(req, timeout=timeout) as r:
            data = r.read(MAX_RESPONSE_BYTES + 1)
            return r.status, dict(r.headers), data
    except urllib.error.HTTPError as e:
        try:
            return e.code, dict(e.headers), e.read(MAX_RESPONSE_BYTES + 1)
        finally:
            e.close()
    except urllib.error.URLError as e:
        if isinstance(e.reason, TimeoutError):
            raise TimeoutError("provider timeout") from None
        raise ProviderError("network_error") from None


def check_url(url: str) -> None:
    u = urlparse(url)
    if u.scheme != "https" or u.hostname != ALLOWED_HOST or u.username or u.password or u.port not in (None, 443) or url != url.strip():
        raise ValueError("provider URL must be https://api.anthropic.com")


class AnthropicProvider:
    name = "anthropic"

    def __init__(self, api_key: str | None = None, model: str | None = None, url: str = API_URL,
                 transport: Transport = _urllib_transport, sleep: Callable[[float], None] = time.sleep,
                 clock: Callable[[], float] = time.monotonic) -> None:
        check_url(url)
        self._key = api_key if api_key is not None else os.environ.get("ANTHROPIC_API_KEY", "")
        if not self._key:
            raise ValueError("ANTHROPIC_API_KEY is not set")
        self.model = model or os.environ.get("ANTHROPIC_MODEL") or DEFAULT_MODEL
        self._url, self._transport, self._sleep, self._clock = url, transport, sleep, clock
        self._failures = 0
        self._open_until = 0.0
        self._local = threading.local()  # network attempts of the current thread's last extract() (F-05)
        self._send_temperature = True  # ponytail: unconfirmed for newer models; dropped after one 400, see _call_with_retries

    def __repr__(self) -> str:
        return f"AnthropicProvider(model={self.model!r})"

    @property
    def last_attempts(self) -> int:
        return getattr(self._local, "attempts", 0)

    def reset_attempts(self) -> None:
        self._local.attempts = 0

    def extract(self, masked_pages: list[str], schema: dict, prompt: str) -> str:
        if self._failures >= BREAKER_THRESHOLD and self._clock() < self._open_until:
            raise ProviderError("circuit_open")
        try:
            text = self._call_with_retries(prompt)
        except Exception:
            self._failures += 1
            if self._failures >= BREAKER_THRESHOLD:
                self._open_until = self._clock() + BREAKER_OPEN_S
            raise
        self._failures = 0
        return text

    def _body(self, prompt: str) -> bytes:
        user = prompt.removeprefix(SYSTEM_PROMPT).strip()
        body = {
            "model": self.model, "max_tokens": MAX_TOKENS,  # one doc per call, no tools
            "system": SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": user}],
        }
        if self._send_temperature:
            body["temperature"] = 0
        return json.dumps(body).encode()

    def _call_with_retries(self, prompt: str) -> str:
        check_url(self._url)
        body = self._body(prompt)
        headers = {"x-api-key": self._key, "anthropic-version": API_VERSION, "content-type": "application/json"}
        for attempt in range(1, MAX_ATTEMPTS + 1):
            self._local.attempts = self.last_attempts + 1
            status, resp_headers, data = self._transport(self._url, headers, body, TIMEOUT_S)
            if status == 429 or status >= 500:
                if attempt == MAX_ATTEMPTS:
                    raise ProviderError(f"http_{status}")
                self._sleep(self._delay(attempt, resp_headers))
                continue
            if status == 400 and self._send_temperature:
                # The temperature parameter is unconfirmed for newer models: retry once without it, and keep omitting it.
                self._send_temperature = False
                body = self._body(prompt)
                continue
            if status != 200:
                raise ProviderError(f"http_{status}")  # includes 400 at the spend limit: not retried
            return self._text(data)
        raise ProviderError("retries_exhausted")  # unreachable; keeps the type checker honest

    @staticmethod
    def _delay(attempt: int, headers: dict) -> float:
        lowered = {k.lower(): v for k, v in headers.items()}
        try:
            return min(max(float(lowered["retry-after"]), 0.0), RETRY_AFTER_CAP_S)
        except (KeyError, ValueError):
            return float(2 ** (attempt - 1))  # 1s, 2s

    @staticmethod
    def _text(data: bytes) -> str:
        if len(data) > MAX_RESPONSE_BYTES:
            raise ProviderError("response_too_large")
        try:
            blocks = json.loads(data)["content"]
            return "".join(b["text"] for b in blocks if b.get("type") == "text")
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
            raise ProviderError("bad_response_envelope") from None
