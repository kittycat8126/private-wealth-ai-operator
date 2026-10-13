"""M1-AC-08: no bulk confirm of amount/due date/bank fields; a Viewer cannot confirm. Plus review-state rules."""
import pytest

from apps.audit.models import AuditEvent
from apps.extraction.models import ExtractedField

pytestmark = pytest.mark.usefixtures("patched_pipeline")


@pytest.fixture
def doc(world):
    r = world.upload(world.owner_a, world.ws_a)
    assert r.status_code == 302
    return r.url.rstrip("/").split("/")[-1]


def f(doc, key):
    return ExtractedField.objects.get(document_id=doc, field_key=key)


def url(world, doc, tail):
    return f"/w/{world.ws_a.id}/documents/{doc}/{tail}"


def test_page_shows_states_page_and_quote_without_numeric_confidence(world, doc):
    html = world.login(world.member_a).get(url(world, doc, "")).content.decode()
    assert "Unverified" in html and "Flagged" in html and "Not read" in html
    assert "Page 1" in html and "Amount due INR 1,25,000.00" in html
    assert "confidence" not in html.lower()
    assert "Confirmed" not in html.split("<tbody>")[1]  # nothing is confirmed before a human acts


def test_viewer_cannot_confirm_or_edit(world, doc):
    fld = f(doc, "fund_name")
    c = world.login(world.viewer_a)
    assert c.post(url(world, doc, f"fields/{fld.id}/confirm/"), {"version": 1}).status_code == 403
    assert c.post(url(world, doc, f"fields/{fld.id}/edit/"), {"version": 1, "value": "x"}).status_code == 403
    assert c.post(url(world, doc, "confirm-selected/"), {"field": [str(fld.id)]}).status_code == 403
    fld.refresh_from_db()
    assert fld.review_state == "unverified" and fld.confirmed_by_id is None
    assert AuditEvent.objects.filter(workspace=world.ws_a, outcome="denied", action="deny.confirm_field").exists()


def test_member_confirms_one_field(world, doc):
    fld = f(doc, "fund_name")
    r = world.login(world.member_a).post(url(world, doc, f"fields/{fld.id}/confirm/"), {"version": 1})
    assert r.status_code == 302
    fld.refresh_from_db()
    assert (fld.review_state, fld.version, fld.confirmed_by_id) == ("confirmed", 2, world.member_a.id)
    assert fld.confirmed_at is not None


@pytest.mark.parametrize("key", ["amount_due", "due_date", "beneficiary_account_last4"])
def test_high_risk_fields_cannot_be_bulk_confirmed(world, doc, key):
    low, high = f(doc, "fund_name"), f(doc, key)
    c = world.login(world.member_a)
    r = c.post(url(world, doc, "confirm-selected/"), {"field": [f"{low.id}:1", f"{high.id}:1"]}, follow=True)
    assert "one at a time" in r.content.decode()
    for x in (low, high):
        x.refresh_from_db()
        assert x.review_state in ("unverified", "flagged") and x.version == 1  # nothing partially confirmed


def test_low_risk_unverified_can_be_bulk_confirmed_and_high_risk_still_needs_own_action(world, doc):
    low = f(doc, "fund_name")
    c = world.login(world.member_a)
    c.post(url(world, doc, "confirm-selected/"), {"field": [f"{low.id}:1"]})
    low.refresh_from_db()
    assert low.review_state == "confirmed"
    amt = f(doc, "amount_due")
    c.post(url(world, doc, f"fields/{amt.id}/confirm/"), {"version": amt.version})
    amt.refresh_from_db()
    assert amt.review_state == "confirmed"


def test_stale_version_is_rejected(world, doc):
    fld = f(doc, "fund_name")
    c = world.login(world.member_a)
    c.post(url(world, doc, f"fields/{fld.id}/edit/"), {"version": 1, "value": "Synthetic Fund II"})
    r = c.post(url(world, doc, f"fields/{fld.id}/confirm/"), {"version": 1}, follow=True)  # stale
    assert "changed since you opened" in r.content.decode()
    fld.refresh_from_db()
    assert (fld.review_state, fld.value, fld.version) == ("edited", "Synthetic Fund II", 2)


def test_edit_validation_and_not_read_rules(world, doc):
    c = world.login(world.member_a)
    amt = f(doc, "amount_due")
    c.post(url(world, doc, f"fields/{amt.id}/edit/"), {"version": 1, "value": "1,25,000.50"})
    amt.refresh_from_db()
    assert amt.review_state == "unverified" and amt.version == 1  # amounts must be integer paise
    nr = f(doc, "notice_date")
    c.post(url(world, doc, f"fields/{nr.id}/confirm/"), {"version": 1})
    nr.refresh_from_db()
    assert nr.review_state == "not_read"
    c.post(url(world, doc, f"fields/{nr.id}/edit/"), {"version": 1, "value": "2026-10-01"})
    nr.refresh_from_db()
    assert (nr.review_state, nr.value) == ("edited", "2026-10-01")


def test_output_is_escaped(world, doc):
    fld = f(doc, "fund_name")
    c = world.login(world.member_a)
    c.post(url(world, doc, f"fields/{fld.id}/edit/"), {"version": 1, "value": "<script>alert(1)</script>"})
    html = c.get(url(world, doc, "")).content.decode()
    assert "<script>alert(1)</script>" not in html and "&lt;script&gt;" in html


def test_audit_trail_is_owner_only(world, doc):
    assert world.login(world.member_a).get(f"/w/{world.ws_a.id}/audit/").status_code == 403
    r = world.login(world.owner_a).get(f"/w/{world.ws_a.id}/audit/")
    assert r.status_code == 200 and b"document.upload" in r.content
