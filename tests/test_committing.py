"""Non-wrapped (really committing) tests: the per-request tenant setting must not leak between requests.

The normal `world` fixture runs everything in one outer transaction, where a transaction-local setting would
never reset. These tests use transactional_db so every request commits like in production (R1, R2 residual risk)."""
import pytest
from django.db import connection

from apps.documents.models import Document

from .conftest import World
from .test_upload import stored_files

pytestmark = pytest.mark.usefixtures("patched_pipeline")


@pytest.fixture
def committed(transactional_db, client, settings, tmp_path):
    settings.DOCUMENT_STORE = tmp_path / "docs"
    w = World(client)
    with connection.cursor() as cur:
        cur.execute(f"SET ROLE {settings.DB_APP_USER}")
    yield w
    with connection.cursor() as cur:
        cur.execute("RESET ROLE")


def _setting_and_visible_rows():
    with connection.cursor() as cur:
        cur.execute("SELECT current_setting('app.workspace_id', true)")
        setting = cur.fetchone()[0]
        cur.execute("SELECT (SELECT count(*) FROM documents_document), (SELECT count(*) FROM audit_auditevent)")
        return setting, cur.fetchone()


def test_tenant_setting_does_not_survive_a_request(committed, monkeypatch, settings):
    assert not connection.in_atomic_block  # really autocommit between requests
    r = committed.upload(committed.owner_a, committed.ws_a)
    assert r.status_code == 302
    setting, rows = _setting_and_visible_rows()
    assert setting in ("", None) and rows == (0, 0)  # no context: nothing visible, though a document exists

    committed.login(committed.owner_a).get(f"/w/{committed.ws_a.id}/")  # normal page
    assert _setting_and_visible_rows()[0] in ("", None)

    assert committed.login(committed.owner_b).get(f"/w/{committed.ws_a.id}/").status_code == 404  # denied
    assert _setting_and_visible_rows()[0] in ("", None)

    from apps.extraction import service

    def boom(*a, **k):
        raise RuntimeError("fault")

    monkeypatch.setattr(service, "_default_runner", lambda: boom)
    committed.client.raise_request_exception = False
    assert committed.upload(committed.owner_a, committed.ws_a).status_code == 500  # view raised mid-request
    setting, rows = _setting_and_visible_rows()
    assert setting in ("", None) and rows == (0, 0)

    with connection.cursor() as cur:  # the data really is there and committed (owner view)
        cur.execute("RESET ROLE")
        assert Document.objects.count() == 1  # the failed upload rolled back; the first one committed
        cur.execute(f"SET ROLE {settings.DB_APP_USER}")
    assert len(stored_files(committed)) == 1  # and the failed request left no orphan file
