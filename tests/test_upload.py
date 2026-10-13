"""M1-AC-10: only real, in-limit, passive, unencrypted PDFs are accepted. Judged by content."""
import hashlib
import subprocess
import sys
from pathlib import Path

import pytest
from django.conf import settings

from apps.documents.models import Document
from apps.documents.text_extract import TextExtractionFailed, extract_pages

from .conftest import make_pdf, pdf_upload, to_bytes, writer_from

pytestmark = pytest.mark.usefixtures("patched_pipeline")


def post(world, data, name="x.pdf", content_type="application/pdf", user=None):
    c = world.login(user or world.owner_a)
    return c.post(f"/w/{world.ws_a.id}/upload/", {"file": pdf_upload(data, name, content_type)}, follow=True)


def stored_files(world):
    root = settings.DOCUMENT_STORE
    return [p for p in root.rglob("*") if p.is_file()] if root.exists() else []


def assert_rejected(world, data, fragment, **kw):
    r = post(world, data, **kw)
    assert fragment in r.content.decode()
    assert Document.objects.count() == 0
    assert stored_files(world) == []  # nothing left in quarantine or accepted
    return r


def test_valid_pdf_accepted_by_content_not_name_or_mime(world):
    data = make_pdf(2)
    r = post(world, data, name="statement.txt", content_type="text/plain")
    doc = Document.objects.get()
    assert r.status_code == 200 and doc.page_count == 2
    assert doc.sha256 == hashlib.sha256(data).hexdigest() and doc.size_bytes == len(data)
    files = stored_files(world)
    assert len(files) == 1 and files[0].read_bytes() == data
    assert "accepted" in files[0].parts and files[0].name == doc.storage_name and "statement" not in files[0].name


def test_non_pdf_with_pdf_name_and_mime_rejected(world):
    assert_rejected(world, b"MZ\x90\x00 this is an executable", "not a supported PDF", name="a.pdf")


def test_truncated_pdf_rejected(world):
    assert_rejected(world, make_pdf()[:120], "not a supported PDF")


def test_oversize_rejected(world, settings):
    settings.MAX_UPLOAD_BYTES = 1000
    assert_rejected(world, make_pdf(), "too large")


def test_too_many_pages_rejected(world, settings):
    settings.MAX_PDF_PAGES = 2
    assert_rejected(world, make_pdf(3), "too many pages")


def test_javascript_rejected(world):
    w = writer_from(make_pdf())
    w.add_js("app.alert('x')")
    assert_rejected(world, to_bytes(w), "could not be read safely")


def test_embedded_file_rejected(world):
    w = writer_from(make_pdf())
    w.add_attachment("payload.bin", b"synthetic payload")
    assert_rejected(world, to_bytes(w), "could not be read safely")


def test_launch_action_hidden_by_name_escape_rejected(world):
    # /Launch written with a hex-escaped name so only the structural walk can see it
    data = to_bytes(writer_from(make_pdf())).replace(b"/Type /Catalog", b"/Type /Catalog /AA << /O << /S /La#75nch /F (calc.exe) >> >>", 1)
    if b"/AA" not in data:
        pytest.skip("catalog layout differs in this pypdf version")
    assert_rejected(world, data, "")


def test_encrypted_rejected_with_clear_message(world):
    w = writer_from(make_pdf())
    w.encrypt("synthetic-test-pw")  # SYNTHETIC password
    assert_rejected(world, to_bytes(w), "password")


def test_path_traversal_in_filename_stays_inside_store(world, tmp_path):
    post(world, make_pdf(), name="../../../evil.pdf")
    post(world, make_pdf(), name="..\\..\\evil2.pdf")
    root = settings.DOCUMENT_STORE.resolve()
    assert len(stored_files(world)) == 2
    assert all(root in p.resolve().parents for p in stored_files(world))
    assert not (tmp_path.parent / "evil.pdf").exists()
    assert sorted(Document.objects.values_list("original_name", flat=True)) == ["evil.pdf", "evil2.pdf"]


def test_viewer_cannot_upload(world):
    r = post(world, make_pdf(), user=world.viewer_a)
    assert r.status_code == 403 and Document.objects.count() == 0


def test_text_worker_extracts_pages_in_subprocess(tmp_path):
    p = tmp_path / "a.pdf"
    p.write_bytes(make_pdf(2, text="Synthetic worker check"))
    pages = extract_pages(p)
    assert len(pages) == 2 and "Synthetic worker check" in pages[0]


def test_text_worker_timeout(tmp_path):
    p = tmp_path / "a.pdf"
    p.write_bytes(make_pdf())
    with pytest.raises(TextExtractionFailed):
        extract_pages(p, timeout=0.01)


def test_text_worker_memory_cap_kills_it(tmp_path):
    p = tmp_path / "a.pdf"
    p.write_bytes(make_pdf())
    proc = subprocess.run(
        [sys.executable, "-I", str(Path(settings.BASE_DIR) / "apps/documents/text_worker.py"), str(p), str(15 * 1024 * 1024)],
        capture_output=True, cwd=str(settings.BASE_DIR), env={"SYSTEMROOT": "C:\\Windows"},
    )
    assert proc.returncode != 0
