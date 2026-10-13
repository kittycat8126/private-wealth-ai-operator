"""Shared fixtures. All data is SYNTHETIC. Tests connect as the owner role; `world` then switches the
session to the app role (SET ROLE) so row-level security really applies to everything the tests exercise.
"""
import io
import uuid

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connection
from pypdf import PdfWriter
from reportlab.pdfgen import canvas

from apps.tenancy.models import DataClass, Membership, Role, Workspace
from extraction_core.types import ExtractionResult, FieldResult, RunMeta


def make_pdf(pages=1, text="Synthetic capital call notice"):
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    for i in range(pages):
        c.drawString(72, 750, f"{text} page {i + 1}")
        c.showPage()
    c.save()
    return buf.getvalue()


def pdf_upload(data=None, name="notice.pdf", content_type="application/pdf"):
    return SimpleUploadedFile(name, data if data is not None else make_pdf(), content_type=content_type)


def writer_from(data):
    w = PdfWriter()
    w.append(io.BytesIO(data))
    return w


def to_bytes(writer):
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


FAKE_META = RunMeta("fake", "fake-1", "p1", "s1", "m1")


def fake_runner(pages, data_class, prior_confirmed=None):
    return ExtractionResult(
        fields=(
            FieldResult("fund_name", "Synthetic Fund I", None, 1, "Synthetic capital call notice", "unverified"),
            FieldResult("amount_due", "12500000", "INR", 1, "Amount due INR 1,25,000.00", "unverified"),
            FieldResult("due_date", "2026-11-15", None, 1, "Due on 15 November 2026", "flagged", ("date_not_in_quote",)),
            FieldResult("beneficiary_account_last4", "4321", None, 1, "A/c ending 4321", "unverified"),
            FieldResult("notice_date", None, None, None, None, "not_read"),
        ),
        meta=FAKE_META,
    )


@pytest.fixture
def patched_pipeline(monkeypatch):
    from apps.extraction import service

    monkeypatch.setattr(service, "extract_pages", lambda path, **k: ["synthetic page text"])
    monkeypatch.setattr(service, "_default_runner", lambda: fake_runner)


def _user(name):
    return get_user_model().objects.create_user(username=name, password="pw-" + uuid.uuid4().hex)


class World:
    """Two tenants plus a user who belongs to both."""

    def __init__(self, client):
        self.client = client
        self.ws_a = Workspace.objects.create(name="Family A", data_class=DataClass.SYNTHETIC)
        self.ws_b = Workspace.objects.create(name="Family B", data_class=DataClass.SYNTHETIC)
        self.owner_a, self.member_a, self.viewer_a = _user("owner_a"), _user("member_a"), _user("viewer_a")
        self.owner_b = _user("owner_b")
        self.both = _user("both")  # Member of A, Viewer of B
        for u, ws, role in [
            (self.owner_a, self.ws_a, Role.OWNER), (self.member_a, self.ws_a, Role.MEMBER),
            (self.viewer_a, self.ws_a, Role.VIEWER), (self.owner_b, self.ws_b, Role.OWNER),
            (self.both, self.ws_a, Role.MEMBER), (self.both, self.ws_b, Role.VIEWER),
        ]:
            Membership.objects.create(user=u, workspace=ws, role=role)

    def login(self, user):
        self.client.force_login(user)
        return self.client

    def upload(self, user, ws, data=None, name="notice.pdf"):
        return self.login(user).post(f"/w/{ws.id}/upload/", {"file": pdf_upload(data, name)})


@pytest.fixture
def world(db, client, settings, tmp_path):
    settings.DOCUMENT_STORE = tmp_path / "docs"
    w = World(client)
    with connection.cursor() as cur:  # from here on the session runs as the non-owner app role
        cur.execute(f"SET ROLE {settings.DB_APP_USER}")
    yield w
    with connection.cursor() as cur:
        cur.execute("RESET ROLE")


@pytest.fixture
def owner_sql(db):
    """Run a block as the owner (bypasses RLS) inside a test that otherwise runs as the app role."""
    from contextlib import contextmanager

    @contextmanager
    def cm():
        with connection.cursor() as cur:
            cur.execute("RESET ROLE")
            try:
                yield cur
            finally:
                cur.execute(f"SET ROLE {settings.DB_APP_USER}")

    return cm


@pytest.fixture(autouse=True)
def _clear_throttle_cache():
    from django.core.cache import cache

    cache.clear()
