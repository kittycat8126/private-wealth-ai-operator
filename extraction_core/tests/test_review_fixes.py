"""Regression tests for R2 findings F-01..F-06 (docs/engineering/agent-reviews/m1-ai-pipeline-review.md).

Identifier-like values are built at runtime from digit groups; they are not real.
"""
import time

import pytest

from extraction_core import FakeProvider, MaskingError, run_extraction
from extraction_core import masking, pipeline
from extraction_core.masking import Masker
from extraction_core.schema import SPECS
from extraction_core.tests.helpers import by_key, pdf_pages, prior_for
from extraction_core.validators import check_field, parse_amounts

G = ("2345", "6789", "0123")  # SYNTHETIC aadhaar-shaped groups
DIGITS = "".join(G)
PAN = "ABCDE" + "1234" + "F"  # SYNTHETIC


def digits_in(s: str) -> str:
    return "".join(c for c in s if c.isdigit())


def assert_masked(text: str, secret_digits: str = DIGITS):
    out = Masker().mask(text).text
    assert secret_digits not in digits_in(out), out
    return out


# ---------- F-01 ----------
@pytest.mark.parametrize("sep", [".", "\n", "\t", "/", "–", "  ", " | ", " \n ", "−", "‐", " - ", ",", "_", "\n\n"])
def test_aadhaar_with_any_separator_is_masked(sep):
    assert_masked("UID " + sep.join(G) + " end")


def test_aadhaar_table_cells_and_brackets():
    assert_masked("| " + " | ".join(G) + " |")
    assert_masked("(" + ") (".join(G) + ")")


def test_aadhaar_split_across_pages_is_masked_and_pages_stay_aligned():
    pages = ["Fund Name: Alpha Fund\nUID " + " ".join(G[:2]), " ".join(G[2:]) + "\nDue Date: 15 October 2026"]
    out = Masker().mask_pages(pages)
    assert len(out) == 2 and DIGITS not in digits_in("".join(out))
    assert "Due Date: 15 October 2026" in out[1]


def test_aadhaar_split_across_pages_never_reaches_provider():
    prov = FakeProvider()
    pages = ["Fund Name: Alpha Fund\nUID " + " ".join(G[:2]), " ".join(G[2:]) + "\nDue Date: 15 October 2026"]
    run_extraction(pages, "synthetic", provider=prov)
    sent = "".join(p for req in prov.requests for p in (*req[0], req[2]))
    assert prov.requests and DIGITS not in digits_in(sent)


def test_end_to_end_dotted_aadhaar_in_a_value_line_is_not_stored_or_sent():
    prov = FakeProvider()
    res = run_extraction(["Fund Name: Alpha Fund " + ".".join(G) + "\nAmount Due: INR 1,000.00"], "synthetic", provider=prov)
    sent = "".join(p for req in prov.requests for p in (*req[0], req[2]))
    assert DIGITS not in digits_in(sent)
    assert DIGITS not in digits_in(repr(res))


def test_legit_numbers_survive():
    t = "Due 15-10-2026 10:30 INR 12,50,000.00 and 1,25,00,00,000.00 on 2026-10-15 page 3 of 12"
    assert Masker().mask(t).text == t


def test_residual_scan_is_independent_and_stricter(monkeypatch):
    """A masker that misses an odd shape must be caught by the residual scan, not pass through."""
    monkeypatch.setattr(masking, "_MASK_RULES", [masking._MASK_RULES[0]])  # label rule only
    for text in ["UID " + "\n".join(G), "UID " + " | ".join(G), "PAN " + PAN, "x " + "9" * 12]:
        with pytest.raises(MaskingError):
            Masker().mask(text)


def test_pipeline_blocks_when_masking_fails_on_a_later_page(monkeypatch):
    monkeypatch.setattr(masking, "_MASK_RULES", [])
    prov = FakeProvider()
    res = run_extraction(["Fund Name: A Fund", "UID " + ".".join(G)], "synthetic", provider=prov)
    assert prov.requests == [] and "masking_failed" in res.document_flags


# ---------- F-02 ----------
@pytest.mark.parametrize("t", [
    "ABCDE 1234 F", "ABCDE-1234-F", "ABCDE\n1234F", "ABCDE.1234.F", "ABCDE1234F", "abcde1234f",  # SYNTHETIC
    "АBCDE1234F",  # Cyrillic A
    "ABCDΕ1234F",  # Greek E
    "ABCDE12O4F",  # letter O for zero
])
def test_pan_variants_are_masked(t):
    out = Masker().mask("PAN " + t + " end").text
    assert "[PAN_1]" in out


def test_dotted_and_odd_labelled_accounts_are_masked():
    for value in ("5010.0123.4567.89", "5010 0123 4567 89", "5010-0123-4567-89", "50100123456789"):  # SYNTHETIC
        assert_masked("A/c No " + value, "50100123456789")
    assert_masked("Account\tNo.:\t5010.0123.4567.89", "50100123456789")


def test_ordinary_text_is_not_mistaken_for_pan():
    t = "Series 2026 A and Notice 2026 and ALPHA fund"
    assert Masker().mask(t).text == t


# ---------- F-03 ----------
ADVERSARIAL = [
    "account" + " " * 100_000, "Account No" + " " * 50_000 + "x", "1" * 100_000, ("1 " * 40_000),
    "account " * 12_000, "A/c No. " * 12_000, "Beneficiary " + "Account No " * 8_000, "ABCDE" * 20_000,
    "\n" * 100_000, "1-" * 40_000, "INR " + "9" * 50_000, "Rs " * 30_000, "(" * 90_000,
]


@pytest.mark.parametrize("text", ADVERSARIAL, ids=range(len(ADVERSARIAL)))
def test_masking_and_pipeline_are_fast_on_adversarial_input(text):
    t0 = time.perf_counter()
    try:
        Masker().mask_pages([text[:290_000]])
    except MaskingError:
        pass
    run_extraction([text[:290_000]], "synthetic")
    assert time.perf_counter() - t0 < 5.0


def test_size_cap_runs_before_masking(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("masking must not run on oversized input")

    monkeypatch.setattr(pipeline, "Masker", boom)
    res = run_extraction(["x" * 300_001], "synthetic")
    assert "document_too_large" in res.document_flags
    res = run_extraction(["x"] * 51, "synthetic")
    assert "document_too_large" in res.document_flags


# ---------- F-04 ----------
def _bank(res):
    f = by_key(res)
    return {k: f[k] for k in ("payee_name", "ifsc", "beneficiary_account_last4")}


def test_unreadable_new_account_is_flagged_not_silent():
    pages = ["\n".join(ln for ln in pdf_pages()[0].splitlines() if "Account" not in ln)]
    res = run_extraction(pages, "synthetic", prior_for())
    acct = by_key(res)["beneficiary_account_last4"]
    assert acct.status == "not_read" and "bank_detail_unreadable_vs_prior" in acct.flags
    assert all("bank_details_changed" in f.flags for f in _bank(res).values())


def test_missing_ifsc_with_prior_is_flagged():
    pages = ["\n".join(ln for ln in pdf_pages()[0].splitlines() if "IFSC" not in ln)]
    res = run_extraction(pages, "synthetic", prior_for())
    assert "bank_detail_unreadable_vs_prior" in by_key(res)["ifsc"].flags


def test_lowercase_ifsc_is_read_and_compared():
    pages = [pdf_pages(ifsc="SYNT0000456")[0].replace("SYNT0000456", "synt0000456")]
    f = by_key(run_extraction(pages, "synthetic", prior_for()))
    assert f["ifsc"].value == "SYNT0000456" and "bank_details_changed" in f["ifsc"].flags


def test_trailing_digit_group_cannot_steer_last4():
    prior = prior_for()  # last4 3456
    page = pdf_pages()[0].replace("99990000123456", "8" * 12 + " 3456")
    f = by_key(run_extraction([page], "synthetic", prior))["beneficiary_account_last4"]
    assert f.value is None and "account_format_ambiguous" in f.flags
    page = pdf_pages()[0].replace("99990000123456", "50100123456789 15/10/2026")
    f = by_key(run_extraction([page], "synthetic", prior))["beneficiary_account_last4"]
    assert f.value is None


def test_partial_prior_flags_the_missing_comparison():
    res = run_extraction(pdf_pages(variant="changed_bank"), "synthetic", {"payee_name": "Aurora Synthetic Ventures Fund I Collection A/c"})
    b = _bank(res)
    assert "bank_details_changed" in b["payee_name"].flags  # payee did change
    assert all("no_prior_bank_details" in b[k].flags for k in ("ifsc", "beneficiary_account_last4"))
    res = run_extraction(pdf_pages(), "synthetic", {"payee_name": prior_for()["payee_name"]})
    assert "no_prior_bank_details" in _bank(res)["ifsc"].flags and _bank(res)["ifsc"].status == "flagged"


@pytest.mark.parametrize("new", ["Alpha & Fund Trust", "Alpha. Fund-Trust", "Alpha Fund Trust."])
def test_payee_punctuation_difference_is_a_change(new):
    prior = prior_for(payee_name="Alpha Fund Trust")
    page = pdf_pages()[0].replace(prior_for()["payee_name"], new)
    f = by_key(run_extraction([page], "synthetic", prior))
    assert "bank_details_changed" in f["payee_name"].flags


def test_payee_case_and_spacing_still_equal():
    prior = prior_for(payee_name="alpha  FUND trust")
    page = pdf_pages()[0].replace(prior_for()["payee_name"], "Alpha Fund Trust")
    assert "bank_details_changed" not in by_key(run_extraction([page], "synthetic", prior))["payee_name"].flags


def test_truncated_payee_from_model_is_flagged():
    e = {"value": "Alpha", "page": 1, "quote": "Beneficiary Name: Alpha Fund Trust"}
    assert "value_partial_of_quote" in check_field(SPECS["payee_name"], e, ["Beneficiary Name: Alpha Fund Trust"]).flags


# ---------- F-06 ----------
@pytest.mark.parametrize("text", ["Total Investors 5,00,000", "hrs 100", "(Rs 5,00,000)", "Rs 1 lakh crore", "Rs 5,000 Dr",
                                  "Hours 100", "Cars 25"])
def test_currency_like_words_and_doubtful_amounts_are_not_amounts(text):
    assert parse_amounts(text) == set()


def test_real_amounts_still_parse():
    assert parse_amounts("Rs. 5,00,000/-") == {(50_000_000, "INR")}
    assert parse_amounts("Amount: Rs 3 Cr") == {(3_000_000_000, "INR")}


def test_amount_cited_from_a_non_amount_line_is_flagged():
    e = {"value": "50000000", "currency": "INR", "page": 1, "quote": "Total Investors 5,00,000"}
    assert "value_not_in_quote" in check_field(SPECS["amount_due"], e, ["Total Investors 5,00,000"]).flags


# ---------- F-08 (kill switch spellings) ----------
@pytest.mark.parametrize("v", ["1", "true", "TRUE", "yes", "on"])
def test_kill_switch_env_spellings(monkeypatch, v):
    from extraction_core import gateway
    monkeypatch.setenv("EXTRACTION_LLM_DISABLED", v)
    assert gateway.kill_switch_on()
