"""Regression tests for the R1 security review (F1-F13). Each fails on the pre-fix code. All data SYNTHETIC."""
import subprocess
import sys
import time
import zlib
from pathlib import Path

import pytest
from django.conf import settings as dj_settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import ProgrammingError, connection, transaction

from apps.audit.models import AuditEvent
from apps.documents import upload as upload_mod
from apps.documents.models import Document
from apps.extraction import service
from apps.extraction.models import ExtractedField
from apps.extraction.validation import InvalidReview, validate_edit
from apps.tenancy import policy
from apps.tenancy.policy import Action

from .conftest import make_pdf, pdf_upload, to_bytes, writer_from
from .test_upload import assert_rejected, post, stored_files

pytestmark = pytest.mark.usefixtures("patched_pipeline")

WORKER = Path(dj_settings.BASE_DIR) / "apps" / "documents" / "text_worker.py"


# ---------------------------------------------------------------- F1: structural, fail-closed PDF filter
def objstm_pdf(inner, compress=True):
    """Hand-built PDF whose extra object (5) lives, Flate-compressed, inside an object stream, unreferenced."""
    body, offs = b"%PDF-1.5\n", {}

    def add(num, data):
        nonlocal body
        offs[num] = len(body)
        body += b"%d 0 obj\n" % num + data + b"\nendobj\n"

    add(1, b"<< /Type /Catalog /Pages 2 0 R >>")
    add(2, b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    add(3, b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] >>")
    header = b"5 0 "
    content = header + inner
    comp = zlib.compress(content) if compress else content
    flt = b" /Filter /FlateDecode" if compress else b""
    add(4, b"<< /Type /ObjStm /N 1 /First %d%s /Length %d >>\nstream\n" % (len(header), flt, len(comp)) + comp + b"\nendstream")
    xref_off = len(body)

    def ent(t, a, b):
        return bytes([t]) + a.to_bytes(4, "big") + b.to_bytes(2, "big")

    rows = [ent(0, 0, 65535), ent(1, offs[1], 0), ent(1, offs[2], 0), ent(1, offs[3], 0), ent(1, offs[4], 0), ent(2, 4, 0), ent(1, xref_off, 0)]
    xr = zlib.compress(b"".join(rows))
    body += b"6 0 obj\n<< /Type /XRef /Size 7 /W [1 4 2] /Root 1 0 R /Filter /FlateDecode /Length %d >>\nstream\n" % len(xr) + xr + b"\nendstream\nendobj\n"
    return body + b"startxref\n%d\n%%%%EOF\n" % xref_off


def test_helper_pdf_with_object_stream_is_accepted_when_benign(world):
    post(world, objstm_pdf(b"<< /S /URI /URI (https://example.test/) >>"))
    assert Document.objects.count() == 1


@pytest.mark.parametrize(
    "inner",
    [
        b"<< /Type /Embedded#46ile /Length 0 >>",  # hex-escaped /Type value, inside an object stream
        b"<< /F (x.bin) /EF << /F 6 0 R >> >>",  # /EF with no /Type at all
        b"<< /Subtype /FileAttachment /Name /Paperclip >>",
        b"<< /S /URI /URI (javascript:alert(1)) >>",  # non-http(s) URI action
        b"<< /S /URI /URI (file:///c:/windows/system32/calc.exe) >>",
        b"<< /S /La#75nch /F (calc.exe) >>",
    ],
)
def test_object_stream_payloads_are_rejected(world, inner):
    assert_rejected(world, objstm_pdf(inner), "could not be read safely")


def test_hex_escaped_attachment_names_in_plain_objects_rejected(world):
    w = writer_from(make_pdf())
    w.add_attachment("payload.bin", b"synthetic payload")
    data = to_bytes(w).replace(b"/EmbeddedFile", b"/Embedded#46ile").replace(b"/EF", b"/E#46")
    assert_rejected(world, data, "could not be read safely")


def test_multiple_revisions_are_rejected_fail_closed(world):
    assert_rejected(world, make_pdf() + b"\nstartxref\n0\n%%EOF\n", "could not be read safely")


# ---------------------------------------------------------------- F2: third_party never reaches the parser
def test_third_party_upload_refused_before_any_parsing(world, owner_sql, monkeypatch):
    with owner_sql() as cur:
        cur.execute("UPDATE tenancy_workspace SET data_class='third_party' WHERE id=%s", [str(world.ws_a.id)])

    def boom(*a, **k):
        raise AssertionError("worker must not run for third_party")

    monkeypatch.setattr("apps.documents.text_extract.subprocess.run", boom)
    r = post(world, make_pdf())
    assert "cannot be processed" in r.content.decode()
    assert Document.objects.count() == 0 and stored_files(world) == []
    ev = AuditEvent.objects.get(action="document.upload")
    assert ev.outcome == "denied" and ev.reason_code == "third_party_not_supported"


def test_extraction_service_refuses_third_party_without_parsing(world, owner_sql, monkeypatch):
    assert world.upload(world.owner_a, world.ws_a).status_code == 302
    doc = Document.objects.get()
    with owner_sql() as cur:
        cur.execute("UPDATE tenancy_workspace SET data_class='third_party' WHERE id=%s", [str(world.ws_a.id)])
    monkeypatch.setattr(service, "extract_pages", lambda *a, **k: pytest.fail("parser reached"))
    scope = policy.authorize(world.owner_a, world.ws_a.id, Action.UPLOAD_DOCUMENT)
    assert service.run_extraction_for_document(scope, doc, runner=lambda *a: pytest.fail("runner reached")) is None
    doc.refresh_from_db()
    assert (doc.status, doc.status_reason) == ("extraction_refused", "sandbox_not_available")


# ---------------------------------------------------------------- F3 / F5: worker hardening, parse off the web process
def test_worker_gets_scrubbed_env_empty_cwd_and_pdf_on_stdin(tmp_path, monkeypatch):
    from apps.documents import text_extract

    seen = {}
    real_run = subprocess.run

    def spy(cmd, **kw):
        seen.update(kw, cmd=cmd, cwd_listing=list(Path(kw["cwd"]).iterdir()))
        return real_run(cmd, **kw)

    monkeypatch.setenv("DB_APP_PASSWORD", "sentinel-secret")
    monkeypatch.setattr(text_extract.subprocess, "run", spy)
    p = tmp_path / "a.pdf"
    p.write_bytes(make_pdf())
    assert text_extract.extract_pages(p)
    assert {k.upper() for k in seen["env"]} <= {"SYSTEMROOT"}
    assert Path(seen["cwd"]) != Path(dj_settings.BASE_DIR) and seen["cwd_listing"] == []
    assert seen["input"].startswith(b"%PDF-") and str(p) not in seen["cmd"] and seen["close_fds"] is True


def test_upload_validation_runs_in_the_worker_not_the_web_process(world, monkeypatch):
    import pypdf

    def boom(*a, **k):
        raise AssertionError("web process must not parse PDFs")

    monkeypatch.setattr(pypdf, "PdfReader", boom)  # the worker is a separate process and is unaffected
    post(world, make_pdf())
    assert Document.objects.count() == 1


def test_worker_memory_cap_kills_it():
    proc = subprocess.run(
        [sys.executable, "-I", str(WORKER), "validate", str(15 * 1024 * 1024), "50"],
        input=make_pdf(), capture_output=True, env={"SYSTEMROOT": "C:\\Windows"},
    )
    assert proc.returncode != 0


@pytest.mark.skipif(sys.platform != "win32", reason="job-object process limit is Windows-only")
def test_worker_cannot_spawn_child_processes():
    code = (
        "import importlib.util,subprocess,sys;"
        f"s=importlib.util.spec_from_file_location('w',r'{WORKER}');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);"
        "m._cap_process(512*1024*1024);"
        "\ntry:\n subprocess.run(['cmd','/c','echo hi'],capture_output=True);print('SPAWNED')\nexcept Exception:\n print('BLOCKED')"
    )
    out = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env={"SYSTEMROOT": "C:\\Windows"})
    assert "BLOCKED" in out.stdout and "SPAWNED" not in out.stdout


# ---------------------------------------------------------------- F4: least privilege for the app role
def _denied(sql, params=()):
    with pytest.raises(ProgrammingError), transaction.atomic():
        with connection.cursor() as cur:
            cur.execute(sql, params)


def test_app_role_cannot_write_authorization_data(world):
    _denied("UPDATE tenancy_membership SET role = 'owner'")
    _denied("DELETE FROM tenancy_membership")
    _denied(
        "INSERT INTO tenancy_membership (user_id, workspace_id, role, is_delegate, created_at) VALUES (%s, %s, 'owner', false, now())",
        [world.viewer_a.id, str(world.ws_b.id)],
    )
    _denied("UPDATE tenancy_workspace SET data_class = 'synthetic'")
    _denied("DELETE FROM tenancy_workspace")
    _denied("INSERT INTO tenancy_workspace (id, name, data_class, created_at) VALUES (gen_random_uuid(), 'x', 'synthetic', now())")


def test_app_role_cannot_escalate_or_create_identities(world):
    for sql in (
        "UPDATE auth_user SET is_superuser = true",
        "UPDATE auth_user SET is_staff = true",
        "UPDATE auth_user SET password = 'x'",
        "UPDATE auth_user SET is_active = true",
        "DELETE FROM auth_user",
    ):
        _denied(sql)
    _denied("INSERT INTO auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined) "
            "VALUES ('x', true, 'evil', '', '', '', true, true, now())")
    with connection.cursor() as cur:  # what login needs still works
        cur.execute("UPDATE auth_user SET last_login = now() WHERE id = %s", [world.owner_a.id])
        cur.execute("SELECT count(*) FROM tenancy_membership")
        assert cur.fetchone()[0] > 0


def test_demo_command_needs_owner_mode(world, settings, owner_sql):
    settings.DB_MODE = "app"
    with pytest.raises(CommandError):
        call_command("create_demo_workspace")
    settings.DB_MODE = "owner"
    with owner_sql():
        call_command("create_demo_workspace", stdout=open("nul" if sys.platform == "win32" else "/dev/null", "w"))
        assert get_user_model().objects.filter(username__startswith="demo-owner-").exists()


# ---------------------------------------------------------------- F7: password rules, throttling, auth audit
def _mk_user(owner_sql, name="login_user", password="correct horse battery 7"):
    with owner_sql():
        return get_user_model().objects.create_user(username=name, password=password)


def _auth_events(owner_sql, action):
    with owner_sql() as cur:
        cur.execute("SELECT outcome, actor_id, reason_code FROM audit_auditevent WHERE action = %s", [action])
        return cur.fetchall()


def test_password_validators_enforced():
    from django.contrib.auth.password_validation import validate_password
    from django.core.exceptions import ValidationError

    user = get_user_model()(username="alice_synthetic", email="alice@example.test")
    for bad in ("password", "short1", "123456789012", "password1234", "alice_synthetic99"):
        with pytest.raises(ValidationError):
            validate_password(bad, user)
    validate_password("plum-lantern-quiet-47x", user)


def test_login_lockout_after_repeated_failures_even_with_correct_password(world, owner_sql, client):
    _mk_user(owner_sql)
    for _ in range(5):
        assert client.post("/login/", {"username": "login_user", "password": "wrong"}).status_code == 200
    r = client.post("/login/", {"username": "login_user", "password": "correct horse battery 7"})
    assert r.status_code == 429 and "_auth_user_id" not in client.session


def test_lockout_message_is_identical_for_unknown_and_known_users(world, owner_sql, client):
    _mk_user(owner_sql)
    bodies = []
    for name in ("login_user", "no_such_user"):
        for _ in range(5):
            client.post("/login/", {"username": name, "password": "wrong"})
        r = client.post("/login/", {"username": name, "password": "wrong"})
        bodies.append(r)
    import re

    strip = lambda r: re.sub(rb'csrfmiddlewaretoken" value="[^"]+"', b"", r.content)  # noqa: E731
    assert {r.status_code for r in bodies} == {429} and strip(bodies[0]) == strip(bodies[1])


def test_ip_lockout_across_many_usernames(world, client):
    for i in range(20):
        client.post("/login/", {"username": f"guess{i}", "password": "wrong"})
    assert client.post("/login/", {"username": "fresh_name", "password": "wrong"}).status_code == 429


def test_lockout_decays(world, owner_sql, client, monkeypatch):
    from apps.web import auth_views

    monkeypatch.setattr(auth_views, "WINDOW_SECONDS", 1)
    _mk_user(owner_sql)
    for _ in range(5):
        client.post("/login/", {"username": "login_user", "password": "wrong"})
    assert client.post("/login/", {"username": "login_user", "password": "wrong"}).status_code == 429
    time.sleep(1.2)
    assert client.post("/login/", {"username": "login_user", "password": "correct horse battery 7"}).status_code == 302


def test_auth_events_audited_without_credentials(world, owner_sql, client):
    user = _mk_user(owner_sql)
    client.post("/login/", {"username": "login_user", "password": "wrong-synthetic-pw"})
    client.post("/login/", {"username": "login_user", "password": "correct horse battery 7"})
    client.post("/logout/")
    assert _auth_events(owner_sql, "auth.login_failed") == [("denied", None, "bad_credentials")]
    assert _auth_events(owner_sql, "auth.login") == [("allowed", user.id, "")]
    assert _auth_events(owner_sql, "auth.logout") == [("allowed", user.id, "")]
    with owner_sql() as cur:
        cur.execute("SELECT string_agg(audit_auditevent::text, ' ') FROM audit_auditevent WHERE action LIKE 'auth.%'")
        dump = cur.fetchone()[0]
    assert "wrong-synthetic-pw" not in dump and "correct horse" not in dump and "login_user" not in dump


def test_app_role_can_write_but_not_read_auth_events(world):
    with connection.cursor() as cur:
        cur.execute("SELECT count(*) FROM audit_auditevent WHERE action LIKE 'auth.%'")
        assert cur.fetchone()[0] == 0
    _denied("INSERT INTO audit_auditevent (id, workspace_id, action, resource_type, outcome, reason_code, correlation_id, created_at) "
            "VALUES (gen_random_uuid(), NULL, 'document.upload', '', 'allowed', '', '', now())")  # NULL workspace only for auth.*


# ---------------------------------------------------------------- F8: per-field edit validation
ARABIC_INDIC_1234 = "".join(chr(0x0661 + int(d) - 1) for d in "1234")  # built at runtime


@pytest.mark.parametrize(
    "key,value,code",
    [
        ("amount_due", ARABIC_INDIC_1234, "amount_must_be_integer_paise"),
        ("amount_due", "12.50", "amount_must_be_integer_paise"),
        ("amount_due", "0", "amount_out_of_range"),
        ("amount_due", "9" * 15, "amount_out_of_range"),
        ("beneficiary_account_last4", "1" * 22, "bad_last4"),
        ("beneficiary_account_last4", "".join(chr(0x0966 + int(d)) for d in "4321"), "bad_last4"),  # Devanagari digits
        ("beneficiary_account_last4", "12a4", "bad_last4"),
        ("ifsc", "SYNT1000123", "bad_ifsc"),
        ("ifsc", "synt0", "bad_ifsc"),
        ("due_date", "not a date", "bad_date"),
        ("due_date", "2026-13-45", "bad_date"),
        ("due_date", "<script>alert(1)</script>", "bad_date"),
        ("due_date", "".join(chr(0x0660 + int(d)) if d.isdigit() else d for d in "2026-10-15"), "bad_date"),
        ("due_date", "1999-01-01", "bad_date"),
        ("fund_name", "name\u202eevil", "bad_value"),
        ("fund_name", "x" * 501, "bad_value"),
    ],
)
def test_invalid_edits_are_rejected(key, value, code):
    with pytest.raises(InvalidReview) as e:
        validate_edit(key, value)
    assert e.value.code == code


def test_valid_edits_are_accepted_and_normalised():
    assert validate_edit("amount_due", " 12500000 ", "inr") == ("12500000", "INR")
    assert validate_edit("beneficiary_account_last4", "4321")[0] == "4321"
    assert validate_edit("ifsc", "synt0000123")[0] == "SYNT0000123"  # SYNTHETIC
    assert validate_edit("due_date", "2026-11-15")[0] == "2026-11-15"
    assert validate_edit("fund_name", "Synthetic Fund II")[0] == "Synthetic Fund II"


def test_edit_through_the_view_rejects_unicode_digits_and_keeps_d023(world):
    r = world.upload(world.owner_a, world.ws_a)
    doc = r.url.rstrip("/").split("/")[-1]
    amt = ExtractedField.objects.get(document_id=doc, field_key="amount_due")
    c = world.login(world.member_a)
    base = f"/w/{world.ws_a.id}/documents/{doc}/fields/{amt.id}/edit/"
    c.post(base, {"version": 1, "value": ARABIC_INDIC_1234})
    amt.refresh_from_db()
    assert amt.review_state == "unverified" and amt.version == 1
    c.post(base, {"version": 1, "value": "9900"})
    amt.refresh_from_db()
    assert (amt.review_state, amt.value, amt.confirmed_by_id) == ("edited", "9900", world.member_a.id)  # D-023


# ---------------------------------------------------------------- F9: field bound to its document, bulk uses seen version
def _two_docs(world):
    ids = []
    for _ in range(2):
        r = world.upload(world.owner_a, world.ws_a)
        ids.append(r.url.rstrip("/").split("/")[-1])
    return ids


def test_field_must_belong_to_the_document_in_the_url(world):
    d1, d2 = _two_docs(world)
    f2 = ExtractedField.objects.get(document_id=d2, field_key="fund_name")
    c = world.login(world.owner_a)
    base = f"/w/{world.ws_a.id}/documents"
    assert c.post(f"{base}/{d1}/fields/{f2.id}/confirm/", {"version": 1}).status_code == 404
    assert c.post(f"{base}/{d1}/fields/{f2.id}/edit/", {"version": 1, "value": "x"}).status_code == 404
    import uuid

    assert c.post(f"{base}/{uuid.uuid4()}/fields/{f2.id}/confirm/", {"version": 1}).status_code == 404
    assert c.post(f"{base}/{d1}/confirm-selected/", {"field": [f"{f2.id}:1"]}).status_code == 404
    f2.refresh_from_db()
    assert f2.review_state == "unverified" and f2.version == 1


def test_bulk_confirm_uses_the_version_the_user_saw(world):
    d1, _ = _two_docs(world)
    f = ExtractedField.objects.get(document_id=d1, field_key="fund_name")
    c = world.login(world.owner_a)
    c.post(f"/w/{world.ws_a.id}/documents/{d1}/fields/{f.id}/edit/", {"version": 1, "value": "Synthetic Fund IX"})
    # the page the user saw showed version 1; the field has moved on, so a stale bulk row must not confirm it
    ExtractedField.objects.filter(id=f.id).update(review_state="unverified")  # still bulk-eligible, but version is now 2
    r = c.post(f"/w/{world.ws_a.id}/documents/{d1}/confirm-selected/", {"field": [f"{f.id}:1"]}, follow=True)
    assert "changed since you opened" in r.content.decode()
    f.refresh_from_db()
    assert f.review_state == "unverified" and f.version == 2


# ---------------------------------------------------------------- F10: reads and logins leave audit rows
def test_document_and_audit_views_are_audited(world):
    r = world.upload(world.owner_a, world.ws_a)
    c = world.login(world.owner_a)
    c.get(r.url)
    c.get(f"/w/{world.ws_a.id}/audit/")
    actions = set(AuditEvent.objects.filter(workspace=world.ws_a).values_list("action", flat=True))
    assert {"document.view", "audit.view"} <= actions


# ---------------------------------------------------------------- F11: no orphan file after a failed request
def test_runner_failure_leaves_no_orphan_file(world, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("provider fault")

    monkeypatch.setattr(service, "_default_runner", lambda: boom)
    with pytest.raises(RuntimeError):
        world.upload(world.owner_a, world.ws_a)
    assert stored_files(world) == []


def test_audit_failure_after_acceptance_leaves_no_orphan_file(world, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("audit down")

    monkeypatch.setattr(upload_mod.audit, "record", boom)
    with pytest.raises(RuntimeError):
        world.upload(world.owner_a, world.ws_a)
    assert stored_files(world) == []


# ---------------------------------------------------------------- F13 and display-name hardening
def test_upload_rate_limit(world, monkeypatch):
    monkeypatch.setattr(upload_mod, "UPLOADS_PER_WINDOW", 2)
    for _ in range(2):
        post(world, make_pdf())
    r = post(world, make_pdf())
    assert "Too many uploads" in r.content.decode() and Document.objects.count() == 2


def test_bidi_override_stripped_from_display_name(world):
    post(world, make_pdf(), name="invoice\u202egpj.exe.pdf")
    assert "\u202e" not in Document.objects.get().original_name


# ---------------------------------------------------------------- F6: production profile behind an env flag
def _settings_probe(extra_env):
    env = {k: v for k, v in __import__("os").environ.items()}
    env.pop("DJANGO_PRODUCTION", None)
    env.pop("DJANGO_SETTINGS_MODULE", None)
    env.update(extra_env)
    code = (
        "import os;os.environ['DJANGO_SETTINGS_MODULE']='config.settings';import config.settings as s,json;"
        "print(json.dumps([s.DEBUG,s.SESSION_COOKIE_SECURE if hasattr(s,'SESSION_COOKIE_SECURE') else False,"
        "getattr(s,'CSRF_COOKIE_SECURE',False),getattr(s,'SECURE_SSL_REDIRECT',False),getattr(s,'SECURE_HSTS_SECONDS',0),s.ALLOWED_HOSTS]))"
    )
    return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=str(dj_settings.BASE_DIR))


def test_production_flag_turns_hardening_on_and_off_by_default():
    import json

    off = json.loads(_settings_probe({}).stdout)
    assert off[1:5] == [False, False, False, 0]
    on = json.loads(_settings_probe({"DJANGO_PRODUCTION": "1", "DJANGO_DEBUG": "1", "DJANGO_ALLOWED_HOSTS": "app.example.test"}).stdout)
    assert on == [False, True, True, True, 31536000, ["app.example.test"]]


def test_production_flag_refuses_localhost_hosts():
    p = _settings_probe({"DJANGO_PRODUCTION": "1", "DJANGO_ALLOWED_HOSTS": "localhost"})
    assert p.returncode != 0 and "ALLOWED_HOSTS" in p.stderr
