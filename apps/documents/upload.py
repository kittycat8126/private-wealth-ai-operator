"""Upload: stream to quarantine, validate by content (in the worker), then accept (move) or reject (delete)."""
import hashlib
import os
import re
import secrets
import unicodedata

from django.conf import settings

from apps.audit import service as audit
from apps.tenancy import policy, throttle
from apps.tenancy.policy import Action

from .models import Document
from .pdf_checks import Rejected, check_pdf

UPLOADS_PER_WINDOW = 30
UPLOAD_WINDOW_SECONDS = 600


def safe_display_name(name):
    """Basename only; control and format characters (incl. bidi overrides) stripped; length capped. Never a path."""
    base = re.split(r"[\\/]", name or "")[-1]
    base = "".join(c for c in base if unicodedata.category(c) not in ("Cc", "Cf", "Cs", "Co", "Cn")).strip()
    return (base or "document.pdf")[:120]


def accepted_path(workspace_id, storage_name):
    return settings.DOCUMENT_STORE / "accepted" / str(workspace_id) / storage_name


def discard_document_file(scope, document):
    """Used when the request fails after the file was accepted, so no orphan file stays behind."""
    accepted_path(scope.workspace_id, document.storage_name).unlink(missing_ok=True)


def _write_quarantine(scope, uploaded):
    qdir = settings.DOCUMENT_STORE / "quarantine" / str(scope.workspace_id)
    qdir.mkdir(parents=True, exist_ok=True)
    path = qdir / (secrets.token_hex(16) + ".bin")
    digest, total = hashlib.sha256(), 0
    try:
        with open(path, "wb") as out:
            for chunk in uploaded.chunks():
                total += len(chunk)
                if total > settings.MAX_UPLOAD_BYTES:  # abort while streaming
                    raise Rejected("too_large")
                digest.update(chunk)
                out.write(chunk)
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return path, digest.hexdigest(), total


def _deny(scope, code):
    audit.record(scope, "document.upload", outcome="denied", resource_type="document", reason_code=code)
    raise Rejected(code)


def accept_upload(scope, uploaded):
    """Returns the Document. Raises Rejected (after auditing the rejection) for bad files.

    ponytail: Django has already spooled the request body before this runs; a hard streaming cut-off
    needs a reverse proxy limit (client_max_body_size) in deployment.
    """
    policy.require(scope, Action.UPLOAD_DOCUMENT)
    # The interim parser must never see third-party data (text_worker.py): refuse before reading a byte.
    if scope.data_class == "third_party":
        _deny(scope, "third_party_not_supported")
    if throttle.hit("upload", scope.user_id, UPLOAD_WINDOW_SECONDS) > UPLOADS_PER_WINDOW:
        _deny(scope, "rate_limited")
    path = None
    try:
        path, sha, size = _write_quarantine(scope, uploaded)
        info = check_pdf(path)
    except Rejected as r:
        if path:
            path.unlink(missing_ok=True)
        _deny(scope, r.code)
    storage_name = secrets.token_hex(16) + ".pdf"
    dest = accepted_path(scope.workspace_id, storage_name)
    dest.parent.mkdir(parents=True, exist_ok=True)
    os.replace(path, dest)
    try:
        doc = Document.objects.create(
            workspace_id=scope.workspace_id,
            uploaded_by_id=scope.user_id,
            original_name=safe_display_name(getattr(uploaded, "name", "")),
            storage_name=storage_name,
            sha256=sha,
            size_bytes=size,
            page_count=info.page_count,
        )
        audit.record(scope, "document.upload", resource_type="document", resource_id=doc.id)
    except BaseException:
        dest.unlink(missing_ok=True)  # the request's transaction rolls back, so the file must go too
        raise
    return doc
