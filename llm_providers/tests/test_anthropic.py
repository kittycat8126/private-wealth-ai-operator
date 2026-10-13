"""AnthropicProvider with an injected fake transport. No real network anywhere; all identifiers are SYNTHETIC."""
import json
import logging
import re
import urllib.request
import uuid

import pytest

from extraction_core import gateway
from extraction_core.fake_provider import FakeProvider
from extraction_core.pipeline import run_extraction
from extraction_core.synthetic import CANARY_VALUES
from extraction_core.tests.helpers import by_key, pdf_pages
from extraction_core.types import RefusedError
from llm_providers import anthropic_api as api
from llm_providers.anthropic_api import AnthropicProvider, ProviderError

KEY = "sentinel-" + uuid.uuid4().hex  # built at runtime, unique per run
_PAGE = re.compile(r"<<<DOCUMENT_DATA page=\d+>>>\n(.*?)\nDOCUMENT_DATA>>>", re.S)


def envelope(text: str) -> bytes:
    return json.dumps({"content": [{"type": "text", "text": text}], "usage": {"input_tokens": 1}}).encode()


class Server:
    """Fake transport: records requests, answers from a script of (status, headers, body) or via FakeProvider."""

    def __init__(self, script=None):
        self.script, self.calls = list(script or []), []

    def __call__(self, url, headers, body, timeout):
        self.calls.append((url, headers, body, timeout))
        if self.script:
            item = self.script.pop(0)
            if isinstance(item, Exception):
                raise item
            return item
        pages = _PAGE.findall(json.loads(body)["messages"][0]["content"])
        return 200, {}, envelope(FakeProvider().extract(pages, {}, ""))


@pytest.fixture
def registered():
    gateway.register_provider(AnthropicProvider, {"synthetic", "own_family"})
    yield
    gateway.REGISTERED.pop(AnthropicProvider, None)


def make(server, **kw):
    return AnthropicProvider(api_key=KEY, transport=server, sleep=lambda s: None, **kw)


def test_request_has_only_masked_text_and_right_headers(registered):
    server = Server()
    res = run_extraction(pdf_pages(variant="canary"), "synthetic", provider=make(server))
    assert by_key(res)["amount_due"].status != "not_read"
    url, headers, body, timeout = server.calls[0]
    text = body.decode()
    assert url == "https://api.anthropic.com/v1/messages" and timeout == api.TIMEOUT_S
    assert headers["anthropic-version"] == "2023-06-01" and headers["x-api-key"] == KEY
    for canary in CANARY_VALUES:
        assert canary not in text and canary.replace(" ", "") not in text.replace(" ", "")
    sent = json.loads(body)
    assert "untrusted" in sent["system"] and sent["temperature"] == 0 and "tools" not in sent
    assert sent["model"] == "claude-haiku-5-5" and sent["max_tokens"] == api.MAX_TOKENS


def test_model_comes_from_env_and_is_recorded(registered, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_MODEL", "claude-test-pin")
    res = run_extraction(pdf_pages(), "synthetic", provider=make(Server()))
    assert res.meta.provider == "anthropic" and res.meta.model == "claude-test-pin"


def test_key_never_in_repr_logs_or_errors(registered, caplog):
    caplog.set_level(logging.DEBUG)
    p = make(Server([(500, {}, b"x")] * 3))
    with pytest.raises(ProviderError) as e:
        p.extract(["page"], {}, "prompt")
    assert KEY not in repr(p) and KEY not in str(e.value) and KEY not in repr(e.value)
    res = run_extraction(pdf_pages(), "synthetic", provider=make(Server([(500, {}, b"x")] * 3)))
    assert "provider_error" in res.document_flags
    assert KEY not in caplog.text and KEY not in repr(res)


def test_missing_key_raises_value_error_without_network(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(ValueError):
        AnthropicProvider(transport=Server())


def test_429_then_success_retries_and_honours_retry_after(registered):
    sleeps = []
    ok = (200, {}, envelope(FakeProvider().extract(pdf_pages(), {}, "")))
    server = Server([(429, {"Retry-After": "3"}, b""), (503, {}, b""), ok])
    p = AnthropicProvider(api_key=KEY, transport=server, sleep=sleeps.append)
    res = run_extraction(pdf_pages(), "synthetic", provider=p)
    assert len(server.calls) == 3 and sleeps == [3.0, 2.0]
    assert by_key(res)["amount_due"].status != "not_read"


def test_retry_after_is_capped():
    sleeps = []
    server = Server([(429, {"retry-after": "9999"}, b""), (200, {}, envelope("{}"))])
    AnthropicProvider(api_key=KEY, transport=server, sleep=sleeps.append).extract([], {}, "p")
    assert sleeps == [api.RETRY_AFTER_CAP_S]


def test_5xx_exhaustion_maps_to_not_read(registered):
    server = Server([(503, {}, b"")] * 3)
    res = run_extraction(pdf_pages(), "synthetic", provider=make(server))
    assert len(server.calls) == api.MAX_ATTEMPTS and "provider_error" in res.document_flags
    assert all(f.status == "not_read" for f in res.fields)


def test_400_gets_one_temperature_free_retry_then_fails(registered):
    # A 400 (e.g. spend limit) is retried once without temperature, then reported; never retried in a loop.
    server = Server([(400, {}, b"spend limit"), (400, {}, b"spend limit")])
    res = run_extraction(pdf_pages(), "synthetic", provider=make(server))
    assert len(server.calls) == 2 and "provider_error" in res.document_flags


def test_timeout_maps_to_not_read(registered):
    res = run_extraction(pdf_pages(), "synthetic", provider=make(Server([TimeoutError("t")])))
    assert "provider_timeout" in res.document_flags and all(f.status == "not_read" for f in res.fields)


def test_non_json_response_maps_to_schema_invalid(registered):
    server = Server([(200, {}, envelope("Sure! here is some prose, not JSON"))])
    res = run_extraction(pdf_pages(), "synthetic", provider=make(server))
    assert "schema_invalid" in res.document_flags
    assert all(by_key(res)[k].status == "not_read" for k in ("fund_name", "due_date", "amount_due"))


def test_bad_envelope_maps_to_provider_error(registered):
    res = run_extraction(pdf_pages(), "synthetic", provider=make(Server([(200, {}, b"<html>")])))
    assert "provider_error" in res.document_flags


def test_oversized_response_rejected(registered):
    big = envelope("x" * (api.MAX_RESPONSE_BYTES + 10))[: api.MAX_RESPONSE_BYTES + 1]
    res = run_extraction(pdf_pages(), "synthetic", provider=make(Server([(200, {}, big)])))
    assert "provider_error" in res.document_flags


@pytest.mark.parametrize("url", ["https://evil.example.com/v1/messages", "http://api.anthropic.com/v1/messages",
                                 "https://api.anthropic.com.evil.test/v1/messages",
                                 "https://user:pw@api.anthropic.com/v1/messages", "https://127.0.0.1/v1/messages"])
def test_non_allowlisted_url_rejected(url):
    server = Server()
    with pytest.raises(ValueError):
        AnthropicProvider(api_key=KEY, url=url, transport=server)
    assert server.calls == []


def test_redirects_are_not_followed():
    handler = api._NoRedirect()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages")
    assert handler.redirect_request(req, None, 302, "Found", {}, "https://evil.example.com/") is None


def test_default_transport_reads_at_most_cap_plus_one(monkeypatch):
    class Resp:
        status, headers = 200, {}

        def read(self, n):
            return b"x" * n

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    class Opener:
        def open(self, req, timeout):
            assert req.full_url.startswith("https://api.anthropic.com/") and timeout == 5
            return Resp()

    monkeypatch.setattr(urllib.request, "build_opener", lambda *h: Opener())
    status, _, data = api._urllib_transport(api.API_URL, {}, b"{}", 5)
    assert status == 200 and len(data) == api.MAX_RESPONSE_BYTES + 1


def test_circuit_breaker_opens_and_closes():
    now = [0.0]
    server = Server([(500, {}, b"")] * 9 + [(200, {}, envelope("{}"))])
    p = AnthropicProvider(api_key=KEY, transport=server, sleep=lambda s: None, clock=lambda: now[0])
    for _ in range(api.BREAKER_THRESHOLD):
        with pytest.raises(ProviderError):
            p.extract([], {}, "p")
    n = len(server.calls)
    with pytest.raises(ProviderError, match="circuit_open"):
        p.extract([], {}, "p")
    assert len(server.calls) == n  # no network while open
    now[0] += api.BREAKER_OPEN_S + 1
    assert p.extract([], {}, "p") == "{}"  # half-open trial succeeds and closes it
    assert p._failures == 0


def test_kill_switch_blocks_before_network(registered, monkeypatch):
    server = Server()
    gateway.set_kill_switch(True)
    try:
        res = run_extraction(pdf_pages(), "synthetic", provider=make(server))
    finally:
        gateway.set_kill_switch(False)
    assert "llm_disabled" in res.document_flags and server.calls == []
    monkeypatch.setenv("EXTRACTION_LLM_DISABLED", "1")
    res = run_extraction(pdf_pages(), "synthetic", provider=make(server))
    assert "llm_disabled" in res.document_flags and server.calls == []


def test_third_party_refused_even_if_registry_tampered(registered, monkeypatch):
    server = Server()
    assert run_extraction(pdf_pages(), "synthetic", provider=make(server))
    monkeypatch.setitem(gateway.REGISTERED, AnthropicProvider, frozenset({"synthetic", "own_family", "third_party"}))
    with pytest.raises(RefusedError):
        run_extraction(pdf_pages(), "third_party", provider=make(server))
    assert len(server.calls) == 1  # only the earlier synthetic call


def test_unregistered_anthropic_provider_refused():
    gateway.REGISTERED.pop(AnthropicProvider, None)
    with pytest.raises(RefusedError):
        run_extraction(pdf_pages(), "synthetic", provider=make(Server()))


@pytest.mark.parametrize("classes", [{"third_party"}, {"synthetic", "third_party"}, {"bogus"}, set()])
def test_register_provider_rejects_bad_classes(classes):
    with pytest.raises(ValueError):
        gateway.register_provider(AnthropicProvider, classes)
    assert AnthropicProvider not in gateway.REGISTERED


def test_subclass_of_registered_real_provider_refused(registered):
    class Sub(AnthropicProvider):
        pass

    with pytest.raises(RefusedError):
        run_extraction(pdf_pages(), "synthetic", provider=Sub(api_key=KEY, transport=Server()))


def test_log_canary_scan_full_extraction(registered, caplog):
    """TEST-151 style: no document text, quote or canary value in any log record."""
    caplog.set_level(logging.DEBUG)
    res = run_extraction(pdf_pages(variant="canary"), "synthetic", provider=make(Server()))
    quotes = [f.quote for f in res.fields if f.quote]
    assert quotes
    for rec in caplog.records:
        msg = rec.getMessage() + repr(rec.args) + str(rec.__dict__.get("exc_info"))
        for secret in (*CANARY_VALUES, *quotes, KEY):
            assert secret not in msg
        assert "Capital" not in msg and "Fund Name" not in msg


def test_400_with_temperature_retries_once_without_it_and_remembers(registered):
    server = Server(script=[(400, {}, b"{}")])
    provider = make(server)
    res = run_extraction(pdf_pages(variant="standard"), "synthetic", provider=provider)
    assert by_key(res)["amount_due"].status != "not_read"
    first, second = (json.loads(c[2]) for c in server.calls[:2])
    assert "temperature" in first and "temperature" not in second
    run_extraction(pdf_pages(variant="standard"), "synthetic", provider=provider)
    assert "temperature" not in json.loads(server.calls[-1][2])


def test_persistent_400_still_fails_after_one_temperature_retry(registered):
    server = Server(script=[(400, {}, b"{}"), (400, {}, b"{}")])
    res = run_extraction(pdf_pages(variant="standard"), "synthetic", provider=make(server))
    assert all(f.status == "not_read" for f in res.fields if f.key in ("amount_due", "due_date"))
    assert len(server.calls) == 2

