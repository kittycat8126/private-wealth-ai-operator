"""M1-AC-03: database-level protection, exercised as the NON-owner app role (see conftest `world`)."""
import pytest
from django.conf import settings
from django.db import IntegrityError, ProgrammingError, connection, transaction

from apps.tenancy.models import Membership

pytestmark = pytest.mark.usefixtures("patched_pipeline")

TENANT_TABLES = ["documents_document", "extraction_extractionrun", "extraction_extractedfield", "audit_auditevent"]


def _set(ws_id):
    with connection.cursor() as cur:
        cur.execute("SELECT set_config('app.workspace_id', %s, true)", [str(ws_id or "")])


def _count(table):
    with connection.cursor() as cur:
        cur.execute(f"SELECT count(*) FROM {table}")
        return cur.fetchone()[0]


def test_app_role_is_not_owner_and_cannot_bypass_rls(world):
    with connection.cursor() as cur:
        cur.execute("SELECT current_user")
        assert cur.fetchone()[0] == settings.DB_APP_USER
        cur.execute("SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname = current_user")
        assert cur.fetchone() == (False, False)


def test_no_workspace_set_means_zero_rows(world):
    assert world.upload(world.owner_a, world.ws_a).status_code == 302
    assert world.upload(world.owner_b, world.ws_b).status_code == 302
    _set(world.ws_a.id)
    assert all(_count(t) > 0 for t in TENANT_TABLES)
    _set(None)
    assert [_count(t) for t in TENANT_TABLES] == [0, 0, 0, 0]
    _set(world.ws_b.id)  # B sees only B
    with connection.cursor() as cur:
        cur.execute("SELECT count(*) FROM documents_document WHERE workspace_id = %s", [world.ws_a.id])
        assert cur.fetchone()[0] == 0


def test_insert_without_workspace_is_rejected(world):
    _set(None)
    with pytest.raises(ProgrammingError), transaction.atomic():
        with connection.cursor() as cur:
            cur.execute(
                "INSERT INTO audit_auditevent (id, workspace_id, action, resource_type, outcome, reason_code, "
                "correlation_id, created_at) VALUES (gen_random_uuid(), %s, 'x', '', 'allowed', '', '', now())",
                [world.ws_a.id],
            )


def test_cannot_write_into_another_workspace_even_with_own_context(world):
    _set(world.ws_a.id)
    with pytest.raises(ProgrammingError), transaction.atomic():
        with connection.cursor() as cur:
            cur.execute(
                "INSERT INTO audit_auditevent (id, workspace_id, action, resource_type, outcome, reason_code, "
                "correlation_id, created_at) VALUES (gen_random_uuid(), %s, 'x', '', 'allowed', '', '', now())",
                [world.ws_b.id],
            )


def test_composite_foreign_keys_reject_cross_tenant_references(world, owner_sql):
    assert world.upload(world.owner_a, world.ws_a).status_code == 302
    with owner_sql() as cur:
        cur.execute("SELECT id, workspace_id FROM documents_document")
        doc_id, _ = cur.fetchone()
        with pytest.raises(IntegrityError), transaction.atomic():
            cur.execute(
                "INSERT INTO extraction_extractionrun (id, workspace_id, document_id, provider, model, "
                "prompt_version, schema_version, masking_version, document_flags, created_at) "
                "VALUES (gen_random_uuid(), %s, %s, 'p', 'm', '1', '1', '1', '[]', now())",
                [world.ws_b.id, doc_id],  # run says workspace B, document is in workspace A
            )


def test_audit_table_is_insert_only_for_app_role(world):
    world.upload(world.owner_a, world.ws_a)
    _set(world.ws_a.id)
    for sql in ("UPDATE audit_auditevent SET action = 'tampered'", "DELETE FROM audit_auditevent", "TRUNCATE audit_auditevent"):
        with pytest.raises(ProgrammingError), transaction.atomic():
            with connection.cursor() as cur:
                cur.execute(sql)


def test_every_table_with_workspace_id_has_forced_rls_and_a_policy(db):
    with connection.cursor() as cur:
        cur.execute(
            """SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity,
                      EXISTS (SELECT 1 FROM pg_policy p WHERE p.polrelid = c.oid)
               FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
               WHERE n.nspname = 'public' AND c.relkind = 'r' AND EXISTS (
                   SELECT 1 FROM pg_attribute a WHERE a.attrelid = c.oid AND a.attname = 'workspace_id' AND NOT a.attisdropped)"""
        )
        rows = cur.fetchall()
    rows = [r for r in rows if r[0] != "tenancy_membership"]  # global table, reached only via policy.py
    assert {r[0] for r in rows} >= set(TENANT_TABLES)
    assert all(r[1] and r[2] and r[3] for r in rows), rows


def test_delegate_must_expire_and_cannot_be_owner(world, owner_sql):
    with owner_sql():
        for kwargs in ({"is_delegate": True, "role": "member"}, {"is_delegate": True, "role": "owner", "expires_at": "2099-01-01T00:00Z"}):
            with pytest.raises(IntegrityError), transaction.atomic():
                Membership.objects.create(user=world.viewer_a, workspace=world.ws_b, **kwargs)
