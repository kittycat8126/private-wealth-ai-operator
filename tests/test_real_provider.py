"""Service-level behaviour with EXTRACTION_PROVIDER=anthropic. Transport is faked; no network. All data SYNTHETIC."""
import logging
import uuid

import pytest

from apps.audit.models import AuditEvent
from apps.documents.models import Document
from apps.extraction import service
from apps.tenancy import policy
from apps.tenancy.policy import Action
from apps.extraction.models import ExtractedField, ExtractionRun
from extraction_core import gateway
from extraction_core.synthetic import CANARY_VALUES, make_capital_call_pdf
from llm_providers.anthropic_api import AnthropicProvider
from llm_providers.tests.test_anthropic import Server

KEY = "sentinel-" + uuid.uuid4().hex


@pytest.fixture
def live(settings, monkeypatch, tmp_path):
    """Real-provider mode with a fake transport. Returns the Server so tests can see network calls."""
    server = Server()
    settings.EXTRACTION_PROVIDER = "anthropic"
    settings.CONSENT_REGISTER = tmp_path / "consent_register.txt"
    monkeypatch.setenv("ANTHROPIC_API_KEY", KEY)
    monkeypatch.setattr(service, "_provider", AnthropicProvider(api_key=KEY, transport=server, sleep=lambda s: None))
    monkeypatch.setitem(gateway.REGISTERED, AnthropicProvider, frozenset({"synthetic", "own_family"}))
    return server


def _set_class(world, owner_sql, data_class):
    with owner_sql() as cur:
        cur.execute("UPDATE tenancy_workspace SET data_class=%s WHERE id=%s", [data_class, str(world.ws_a.id)])


def _upload(world, data=None):
    r = world.upload(world.owner_a, world.ws_a, data or make_capital_call_pdf())
    assert r.status_code == 302
    return Document.objects.get()


def test_default_fake_path_unchanged(world, settings):
    assert settings.EXTRACTION_PROVIDER == "fake"
    assert _upload(world).status == "extracted"
    assert ExtractionRun.objects.get().provider == "fake"


def test_synthetic_run_uses_real_provider_class_and_records_provenance_only(world, live):
    doc = _upload(world, make_capital_call_pdf(variant="canary"))
    assert doc.status == "extracted" and len(live.calls) == 1
    run = ExtractionRun.objects.get()
    assert (run.provider, run.model) == ("anthropic", "claude-haiku-5-5")
    body = live.calls[0][2].decode()
    assert not any(c in body for c in CANARY_VALUES)
    assert ExtractedField.objects.filter(review_state="unverified").exists()
    assert "consent" not in AuditEvent.objects.get(action="extraction.run").reason_code


def test_missing_key_degrades_to_not_read_without_crash(world, live, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    doc = _upload(world)
    assert doc.status == "extracted" and live.calls == []
    run = ExtractionRun.objects.get()
    assert run.document_flags == ["provider_key_missing"] and run.provider == "none"
    assert set(ExtractedField.objects.values_list("review_state", flat=True)) == {"not_read"}


def test_daily_cap_refuses_before_network(world, live, settings):
    settings.LLM_MAX_CALLS_PER_DAY = 2
    _upload(world)
    _upload_second = world.upload(world.owner_a, world.ws_a, make_capital_call_pdf(variant="compact"))
    assert len(live.calls) == 2
    third = world.upload(world.owner_a, world.ws_a, make_capital_call_pdf(variant="multipage"))
    assert third.status_code == 302 and len(live.calls) == 2
    assert ExtractionRun.objects.order_by("-created_at").first().document_flags == ["daily_cap_reached"]


def test_kill_switch_blocks_before_network_in_service(world, live, monkeypatch):
    monkeypatch.setenv("EXTRACTION_LLM_DISABLED", "1")
    _upload(world)
    assert live.calls == [] and ExtractionRun.objects.get().document_flags == ["llm_disabled"]


def test_own_family_needs_consent_register(world, live, owner_sql, settings):
    _set_class(world, owner_sql, "own_family")
    doc = _upload(world)
    assert doc.status == "extraction_refused" and doc.status_reason == "consent_register_missing"
    assert live.calls == [] and not ExtractionRun.objects.exists()
    settings.CONSENT_REGISTER.write_text("")  # empty file is not consent
    assert _upload_again(world).status_reason == "consent_register_missing"
    settings.CONSENT_REGISTER.write_text("SYNTHETIC family consent record\n")
    _upload_again(world)
    assert len(live.calls) == 1
    event = AuditEvent.objects.filter(action="extraction.run", outcome="allowed").get()
    assert event.reason_code == "consent_register_present"


def _upload_again(world):
    world.upload(world.owner_a, world.ws_a, make_capital_call_pdf(variant="compact"))
    return Document.objects.order_by("-created_at").first()


def test_synthetic_workspace_needs_no_consent_file(world, live, settings):
    assert not settings.CONSENT_REGISTER.exists()
    assert _upload(world).status == "extracted" and len(live.calls) == 1


def test_third_party_refused_with_real_provider_registered(world, live, owner_sql):
    # Edited for F2: third_party uploads are now refused before any parsing, so the service-level refusal is
    # checked on a document that pre-exists (uploaded while the workspace was still synthetic).
    doc = _upload(world)
    calls = len(live.calls)
    _set_class(world, owner_sql, "third_party")
    scope = policy.authorize(world.owner_a, world.ws_a.id, Action.UPLOAD_DOCUMENT)
    assert service.run_extraction_for_document(scope, doc) is None
    doc.refresh_from_db()
    assert doc.status == "extraction_refused" and doc.status_reason == "sandbox_not_available" and len(live.calls) == calls


def test_log_canary_scan_through_service(world, live, caplog):
    caplog.set_level(logging.DEBUG)
    _upload(world, make_capital_call_pdf(variant="canary"))
    quotes = list(ExtractedField.objects.exclude(quote="").values_list("quote", flat=True))
    assert quotes and len(live.calls) == 1
    for rec in caplog.records:
        msg = rec.getMessage() + repr(rec.args)
        assert KEY not in msg and not any(c in msg for c in (*CANARY_VALUES, *quotes))
    assert KEY not in "".join(map(str, AuditEvent.objects.values_list("reason_code", "action", "resource_type")))
    assert KEY not in str(list(ExtractionRun.objects.values()))


def test_app_config_registers_nothing_by_default():
    assert AnthropicProvider not in gateway.REGISTERED
