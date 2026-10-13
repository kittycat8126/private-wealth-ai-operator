import pytest

from extraction_core import FakeProvider, MaskingError, RefusedError, make_capital_call_pdf, mask, run_extraction
from extraction_core import gateway, masking
from extraction_core.synthetic import CANARY_VALUES
from extraction_core.tests.helpers import by_key, pages_of, pdf_pages


def _digits(s: str) -> str:
    return "".join(c for c in s if c.isdigit())


# ---- M1-AC-05 ----
@pytest.mark.parametrize("canary", CANARY_VALUES)
def test_canary_not_in_masked_text(canary):
    out = mask(f"Folio No: {canary} y" if "/" in canary else f"x {canary} y").text
    assert canary not in out and (len(_digits(canary)) < 9 or _digits(canary) not in _digits(out))


def test_canaries_never_reach_provider():
    prov = FakeProvider()
    pages = pdf_pages(variant="canary")
    assert any(c in pages[0] for c in CANARY_VALUES)  # the raw page really contains them
    run_extraction(pages, "synthetic", provider=prov)
    sent = "\n".join(p for pages_, schema, prompt in prov.requests for p in (*pages_, prompt))
    assert prov.requests
    for c in CANARY_VALUES:
        assert c not in sent
        assert len(_digits(c)) < 9 or _digits(c) not in _digits(sent)
    from extraction_core.synthetic import DEFAULTS
    assert DEFAULTS["account_number"] not in sent


def test_tokens_are_stable_per_document():
    m = masking.Masker()
    a, b = m.mask("PAN ABCDE1234F"), m.mask("again ABCDE1234F")  # SYNTHETIC
    assert a.text.split()[-1] == b.text.split()[-1] == "[PAN_1]"


def test_zero_width_and_unicode_digits_do_not_evade_masking():
    sneaky = "2345​ 6789 0123"  # SYNTHETIC
    assert "[AADHAAR_1]" in mask(sneaky).text
    assert "[NUM_1]" in mask("१२३४५६७८९१").text


def test_amounts_and_dates_survive_masking():
    t = mask("Amount Due: INR 12,50,000.00 on 15-10-2026 page 3").text
    assert "12,50,000.00" in t and "15-10-2026" in t


def test_masking_failure_blocks_the_call(monkeypatch):
    monkeypatch.setattr(masking, "_MASK_RULES", [])
    with pytest.raises(MaskingError):
        mask("PAN ABCDE1234F")  # SYNTHETIC
    prov = FakeProvider()
    res = run_extraction(pdf_pages(variant="canary"), "synthetic", provider=prov)
    assert prov.requests == []
    assert "masking_failed" in res.document_flags
    assert {f.status for f in res.fields} == {"not_read"}


def test_last4_comes_from_raw_text_not_the_model():
    res = run_extraction(pdf_pages(), "synthetic")
    f = by_key(res)["beneficiary_account_last4"]
    assert f.value == "3456" and f.quote == "Beneficiary Account No.: [ACCT_1]"
    assert "99990000" not in repr(res)


# ---- M1-AC-04 ----
@pytest.mark.parametrize("prov", [None, FakeProvider(), FakeProvider("malformed_json")])
def test_third_party_always_refused(prov):
    with pytest.raises(RefusedError):
        run_extraction(pdf_pages(), "third_party", provider=prov)


def test_third_party_refused_even_if_registry_is_tampered_with_fake(monkeypatch):
    monkeypatch.setitem(gateway.REGISTERED, FakeProvider, frozenset({"synthetic", "own_family", "third_party"}))
    with pytest.raises(RefusedError):
        run_extraction(pdf_pages(), "third_party")


def test_unregistered_and_subclassed_providers_refused():
    class Other:
        name, model = "fake", "fake-regex-1"  # same name must not matter

        def extract(self, *a):
            raise AssertionError("must not be called")

    class Sub(FakeProvider):
        pass

    for p in (Other(), Sub()):
        for dc in ("synthetic", "own_family"):
            with pytest.raises(RefusedError):
                run_extraction(pdf_pages(), dc, provider=p)


def test_unknown_data_class_refused():
    with pytest.raises(RefusedError):
        run_extraction(pdf_pages(), "other")


@pytest.mark.parametrize("dc", ["synthetic", "own_family"])
def test_fake_provider_reaches_for_allowed_classes(dc):
    prov = FakeProvider()
    run_extraction(pdf_pages(), dc, provider=prov)
    assert len(prov.requests) == 1


def test_only_fake_provider_registered():
    assert list(gateway.REGISTERED) == [FakeProvider]


def test_kill_switch_and_size_cap(monkeypatch):
    prov = FakeProvider()
    gateway.set_kill_switch(True)
    try:
        res = run_extraction(pdf_pages(), "synthetic", provider=prov)
    finally:
        gateway.set_kill_switch(False)
    assert "llm_disabled" in res.document_flags and prov.requests == []
    monkeypatch.setattr(gateway, "MAX_PAGES", 1)
    res = run_extraction(pdf_pages(variant="multipage"), "synthetic", provider=prov)
    assert "document_too_large" in res.document_flags and prov.requests == []
    monkeypatch.setenv("EXTRACTION_LLM_DISABLED", "1")
    assert "llm_disabled" in run_extraction(pdf_pages(), "synthetic", provider=prov).document_flags


def test_no_network_imports():
    import pathlib
    src = "".join(p.read_text(encoding="utf-8") for p in pathlib.Path(masking.__file__).parent.glob("*.py"))
    for word in ("import requests", "import socket", "urllib", "http.client", "httpx", "import django"):
        assert word not in src


def test_synthetic_pdf_is_labelled():
    assert all("SYNTHETIC" in p for p in pages_of(make_capital_call_pdf(variant="multipage")))
