"""Extraction bridge: injected runner, refusal handling, and one real end-to-end run when extraction_core is present."""
import pytest

from apps.documents.models import Document
from apps.extraction import service
from apps.extraction.models import ExtractedField, ExtractionRun

from .conftest import fake_runner


def _doc(world, patched=True):
    r = world.upload(world.owner_a, world.ws_a)
    assert r.status_code == 302
    return Document.objects.get()


def test_injected_runner_gets_pages_data_class_and_prior_confirmed(world, monkeypatch):
    monkeypatch.setattr(service, "extract_pages", lambda path, **k: ["p1", "p2"])
    seen = {}

    def runner(pages, data_class, prior_confirmed=None):
        seen.update(pages=pages, data_class=data_class, prior=prior_confirmed)
        return fake_runner(pages, data_class, prior_confirmed)

    monkeypatch.setattr(service, "_default_runner", lambda: runner)
    _doc(world)
    assert seen["pages"] == ["p1", "p2"] and seen["data_class"] == "synthetic" and seen["prior"] == {}
    run = ExtractionRun.objects.get()
    assert (run.provider, run.model, run.masking_version) == ("fake", "fake-1", "m1")
    assert ExtractedField.objects.count() == 5


@pytest.mark.parametrize("exc_name,status", [("RefusedError", "extraction_refused"), ("MaskingError", "extraction_refused")])
def test_refusal_and_masking_failure_store_nothing(world, monkeypatch, exc_name, status):
    import extraction_core.types as t

    monkeypatch.setattr(service, "extract_pages", lambda path, **k: ["p"])

    def refuse(*a, **k):
        raise getattr(t, exc_name)("no")

    monkeypatch.setattr(service, "_default_runner", lambda: refuse)
    doc = _doc(world)
    doc.refresh_from_db()
    assert doc.status == status and ExtractedField.objects.count() == 0 and ExtractionRun.objects.count() == 0


def test_real_pipeline_end_to_end_on_synthetic_pdf(world):
    pytest.importorskip("extraction_core.pipeline")
    synthetic = pytest.importorskip("extraction_core.synthetic")
    data = synthetic.make_capital_call_pdf()
    r = world.upload(world.owner_a, world.ws_a, data)
    assert r.status_code == 302
    doc = Document.objects.get()
    assert doc.status == "extracted"
    keys = set(ExtractedField.objects.values_list("field_key", flat=True))
    assert {"due_date", "amount_due"} <= keys
    assert not ExtractedField.objects.filter(review_state__in=["confirmed", "edited"]).exists()
    page = world.login(world.owner_a).get(r.url)
    assert page.status_code == 200 and b"Page 1" in page.content
