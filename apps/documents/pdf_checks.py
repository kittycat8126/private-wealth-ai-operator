"""Content-based PDF validation (not extension, not MIME). Fail closed: anything odd is a rejection.

The structural parse runs in the interim worker process (text_worker.py), never in the web process (F5).
Messages are user-safe (FILE-061); the code is what we log/audit.
"""
from dataclasses import dataclass

from django.conf import settings

from .text_extract import TextExtractionFailed, run_worker

MESSAGES = {
    "not_pdf": "File could not be processed: not a supported PDF.",
    "too_large": "File is too large.",
    "too_many_pages": "File has too many pages.",
    "password_required": "This PDF is password protected. Password-protected PDFs are not supported yet.",
    "active_content": "File could not be read safely.",
    "unreadable": "File could not be read safely.",
    "third_party_not_supported": "Documents belonging to other people cannot be processed in this version.",
    "rate_limited": "Too many uploads in a short time. Try again later.",
}


class Rejected(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code

    @property
    def message(self):
        return MESSAGES[self.code]


@dataclass(frozen=True)
class PdfInfo:
    page_count: int


def check_pdf(path):
    """Validate a file already written to quarantine. Raises Rejected."""
    if path.stat().st_size > settings.MAX_UPLOAD_BYTES:
        raise Rejected("too_large")
    with open(path, "rb") as f:
        if f.read(5) != b"%PDF-":
            raise Rejected("not_pdf")
    try:
        out = run_worker("validate", path)
    except TextExtractionFailed:
        raise Rejected("unreadable") from None  # timeout, crash or memory cap: fail closed
    if "reject" in out:
        raise Rejected(out["reject"] if out["reject"] in MESSAGES else "unreadable")
    pages = out.get("page_count")
    if not isinstance(pages, int) or pages < 1:
        raise Rejected("unreadable")
    return PdfInfo(page_count=pages)
