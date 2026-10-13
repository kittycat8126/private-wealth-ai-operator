"""M1-AC-02: no cross-workspace read, list, confirm or upload; ID guessing looks like a missing ID."""
import re
import uuid
from datetime import timedelta

import pytest
from django.utils import timezone

from apps.extraction.models import ExtractedField
from apps.tenancy.models import Membership

from .conftest import pdf_upload


def body(r):
    # Strip per-request noise: the CSRF token and the viewer's own username in the header (not a leak).
    c = re.sub(rb'csrfmiddlewaretoken" value="[^"]+"', b'', r.content)
    return re.sub(rb'Signed in as <strong>[^<]*</strong>', b'', c)

pytestmark = pytest.mark.usefixtures("patched_pipeline")


def _doc_and_field(world, user, ws):
    r = world.upload(user, ws)
    assert r.status_code == 302, r.content
    doc_id = r.url.rstrip("/").split("/")[-1]
    field = ExtractedField.objects.filter(workspace_id=ws.id, document_id=doc_id, field_key="fund_name").get()
    return doc_id, field


def test_other_tenant_cannot_read_list_confirm_or_upload(world):
    doc_id, field = _doc_and_field(world, world.owner_a, world.ws_a)
    c = world.login(world.owner_b)
    for url in (f"/w/{world.ws_a.id}/", f"/w/{world.ws_a.id}/documents/{doc_id}/", f"/w/{world.ws_a.id}/audit/"):
        assert c.get(url).status_code == 404
    base = f"/w/{world.ws_a.id}/documents/{doc_id}"
    assert c.post(f"{base}/fields/{field.id}/confirm/", {"version": 1}).status_code == 404
    assert c.post(f"{base}/fields/{field.id}/edit/", {"version": 1, "value": "x"}).status_code == 404
    assert c.post(f"/w/{world.ws_a.id}/upload/", {"file": pdf_upload()}).status_code == 404
    field.refresh_from_db()
    assert field.review_state == "unverified" and field.version == 1


def test_workspace_list_shows_only_own(world):
    r = world.login(world.owner_b).get("/")
    assert b"Family B" in r.content and b"Family A" not in r.content


def test_user_in_two_workspaces_cannot_cross(world):
    doc_a, _ = _doc_and_field(world, world.both, world.ws_a)  # `both` is a Member of A
    doc_b, _ = _doc_and_field(world, world.owner_b, world.ws_b)
    c = world.login(world.both)
    assert b"Family A" in c.get("/").content and b"Family B" in c.get("/").content
    # Pinned to A: B's document id inside A's URL is a plain 404, and A's page never lists B's documents.
    assert c.get(f"/w/{world.ws_a.id}/documents/{doc_b}/").status_code == 404
    assert doc_b not in c.get(f"/w/{world.ws_a.id}/").content.decode()
    # Pinned to B (as Viewer): A's document id is not reachable, and the Viewer role has no document access at all.
    assert c.get(f"/w/{world.ws_b.id}/documents/{doc_a}/").status_code in (403, 404)
    assert c.post(f"/w/{world.ws_b.id}/upload/", {"file": pdf_upload()}).status_code == 403  # Viewer in B


def test_id_guessing_gives_identical_404(world):
    doc_a, _ = _doc_and_field(world, world.owner_a, world.ws_a)
    c = world.login(world.owner_b)
    own_doc_b, _ = _doc_and_field(world, world.owner_b, world.ws_b)
    c = world.login(world.owner_b)
    missing = [
        f"/w/{uuid.uuid4()}/",  # unknown workspace
        f"/w/{world.ws_a.id}/",  # real workspace, no grant
        f"/w/{world.ws_a.id}/documents/{doc_a}/",  # real doc, no grant
        f"/w/{world.ws_b.id}/documents/{uuid.uuid4()}/",  # own workspace, unknown doc
        f"/w/{world.ws_b.id}/documents/{doc_a}/",  # own workspace, other tenant's doc
    ]
    responses = [c.get(u) for u in missing]
    assert {r.status_code for r in responses} == {404}
    assert len({body(r) for r in responses}) == 1
    assert own_doc_b


@pytest.mark.parametrize("grant", ["expired", "revoked"])
def test_expired_or_revoked_grant_is_the_same_404(world, owner_sql, grant):
    with owner_sql():
        m = Membership.objects.get(user=world.member_a, workspace=world.ws_a)
        if grant == "expired":
            m.expires_at = timezone.now() - timedelta(minutes=1)
        else:
            m.revoked_at = timezone.now()
        m.save()
    c = world.login(world.member_a)
    expected = world.login(world.owner_b).get(f"/w/{world.ws_a.id}/")
    got = world.login(world.member_a).get(f"/w/{world.ws_a.id}/")
    assert got.status_code == 404 and body(got) == body(expected)
    assert b"Family A" not in c.get("/").content


def test_anonymous_is_sent_to_login(client, db):
    r = client.get(f"/w/{uuid.uuid4()}/")
    assert r.status_code == 302 and r.url.startswith("/login/")


def test_csrf_is_enforced(world):
    from django.test import Client

    strict = Client(enforce_csrf_checks=True)
    strict.force_login(world.owner_a)
    assert strict.post(f"/w/{world.ws_a.id}/upload/", {"file": pdf_upload()}).status_code == 403
