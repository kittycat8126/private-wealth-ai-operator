"""M1-AC-09: every state-changing action writes its audit event in the same transaction."""
import pytest
from django.db import transaction

from apps.audit.models import AuditEvent
from apps.extraction import service
from apps.extraction.models import ExtractedField
from apps.tenancy import policy
from apps.tenancy.policy import Action

pytestmark = pytest.mark.usefixtures("patched_pipeline")


@pytest.fixture
def field(world):
    r = world.upload(world.owner_a, world.ws_a)
    doc = r.url.rstrip("/").split("/")[-1]
    return ExtractedField.objects.get(document_id=doc, field_key="fund_name")


def _events(world, action):
    return AuditEvent.objects.filter(workspace=world.ws_a, action=action)


def test_upload_extract_confirm_edit_each_write_one_event(world, field):
    c = world.login(world.owner_a)
    base = f"/w/{world.ws_a.id}/documents/{field.document_id}/fields/{field.id}"
    c.post(f"{base}/confirm/", {"version": 1})
    c.post(f"{base}/edit/", {"version": 2, "value": "Synthetic Fund III"})
    for action in ("document.upload", "extraction.run", "field.confirm", "field.edit"):
        ev = _events(world, action).get()
        assert ev.actor_id == world.owner_a.id and ev.outcome == "allowed" and ev.correlation_id


def test_audit_events_hold_no_document_content(world, field):
    dump = " ".join(str(vars(e)) for e in AuditEvent.objects.filter(workspace=world.ws_a))
    for secret in ("Synthetic Fund I", "12500000", "4321", "Amount due", "notice.pdf"):
        assert secret not in dump


def test_audit_failure_fails_the_action(world, field, monkeypatch):
    scope = policy.authorize(world.member_a, world.ws_a.id, Action.CONFIRM_FIELD)

    def boom(*a, **k):
        raise RuntimeError("audit store down")

    monkeypatch.setattr(service.audit, "record", boom)
    with pytest.raises(RuntimeError):
        service.confirm_field(scope, field.id, 1)
    field.refresh_from_db()
    assert field.review_state == "unverified" and field.version == 1  # the action was rolled back


def test_action_and_audit_roll_back_together(world, field):
    scope = policy.authorize(world.member_a, world.ws_a.id, Action.CONFIRM_FIELD)
    before = _events(world, "field.confirm").count()
    with pytest.raises(ZeroDivisionError), transaction.atomic():
        service.confirm_field(scope, field.id, 1)
        assert _events(world, "field.confirm").count() == before + 1  # written in the same transaction
        1 / 0
    field.refresh_from_db()
    assert field.review_state == "unverified"
    assert _events(world, "field.confirm").count() == before


def test_service_rechecks_role_even_with_a_valid_scope(world, field):
    scope = policy.open_scope(world.viewer_a, world.ws_a.id)
    with pytest.raises(policy.Forbidden):
        service.confirm_field(scope, field.id, 1)


def test_rejected_upload_is_audited(world):
    from .conftest import pdf_upload

    c = world.login(world.owner_a)
    c.post(f"/w/{world.ws_a.id}/upload/", {"file": pdf_upload(b"not a pdf at all")})
    ev = _events(world, "document.upload").get()
    assert ev.outcome == "denied" and ev.reason_code == "not_pdf"


def test_cross_tenant_probe_is_audited_even_though_request_rolls_back(world, owner_sql):
    from apps.audit.models import AuditEvent

    r = world.login(world.owner_b).get(f"/w/{world.ws_a.id}/")
    assert r.status_code == 404
    with owner_sql():
        ev = AuditEvent.objects.get(action="auth.deny_not_found", actor_id=world.owner_b.pk)
    assert ev.workspace_id is None and ev.reason_code == str(world.ws_a.id) and ev.outcome == "denied"
