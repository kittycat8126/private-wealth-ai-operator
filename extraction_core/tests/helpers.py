import io

from pypdf import PdfReader

from extraction_core import make_capital_call_pdf
from extraction_core.bank_detail import fingerprint


def pages_of(pdf: bytes) -> list[str]:
    return [p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages]


def pdf_pages(**kw) -> list[str]:
    return pages_of(make_capital_call_pdf(**kw))


def by_key(result):
    return {f.key: f for f in result.fields}


def prior_for(**kw):
    """Prior confirmed bank details taken from a generated notice's defaults (plaintext)."""
    from extraction_core.synthetic import DEFAULTS
    return {"payee_name": DEFAULTS["payee"], "ifsc": DEFAULTS["ifsc"],
            "beneficiary_account_last4": DEFAULTS["account_number"][-4:], **kw}
