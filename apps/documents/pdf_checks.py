"""Content-based PDF validation (not extension, not MIME). Fail closed: anything odd is a rejection.

Messages are user-safe (FILE-061); the code is what we log/audit.
"""
import re
from dataclasses import dataclass

from django.conf import settings
from pypdf import PdfReader

MESSAGES = {
    "not_pdf": "File could not be processed: not a supported PDF.",
    "too_large": "File is too large.",
    "too_many_pages": "File has too many pages.",
    "password_required": "This PDF is password protected. Password-protected PDFs are not supported yet.",
    "active_content": "File could not be read safely.",
    "unreadable": "File could not be read safely.",
}

_RAW_ACTIVE = re.compile(
    rb"/(JS|JavaScript|Launch|EmbeddedFile|EmbeddedFiles|RichMedia|XFA|OpenAction|AA)(?![A-Za-z0-9])"
)
_ACTIVE_KEYS = {"/JS", "/JavaScript", "/Launch", "/EmbeddedFile", "/EmbeddedFiles", "/RichMedia", "/XFA", "/AA", "/OpenAction"}
_ACTIVE_ACTIONS = {"/JavaScript", "/Launch", "/SubmitForm", "/ImportData", "/GoToE", "/GoToR", "/Rendition"}
_MAX_OBJECTS = 200_000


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


def _has_active_content(reader):
    seen, stack, count = set(), [reader.trailer["/Root"]], 0
    while stack:
        obj = stack.pop()
        ref = getattr(obj, "idnum", None)
        if ref is not None:
            if ref in seen:
                continue
            seen.add(ref)
        count += 1
        if count > _MAX_OBJECTS:
            raise Rejected("unreadable")
        obj = obj.get_object() if hasattr(obj, "get_object") else obj
        if isinstance(obj, dict):
            if _ACTIVE_KEYS.intersection(obj.keys()):
                return True
            if str(obj.get("/S", "")) in _ACTIVE_ACTIONS:
                return True
            stack.extend(obj.values())
        elif isinstance(obj, list):
            stack.extend(obj)
    return False


def check_pdf(path):
    """Validate a file already written to quarantine. Raises Rejected."""
    size = path.stat().st_size
    if size > settings.MAX_UPLOAD_BYTES:
        raise Rejected("too_large")
    raw = path.read_bytes()
    if not raw.startswith(b"%PDF-"):
        raise Rejected("not_pdf")
    if _RAW_ACTIVE.search(raw):
        raise Rejected("active_content")
    try:
        reader = PdfReader(path)
        if reader.is_encrypted:
            raise Rejected("password_required")
        pages = len(reader.pages)
        if pages < 1:
            raise Rejected("unreadable")
        if pages > settings.MAX_PDF_PAGES:
            raise Rejected("too_many_pages")
        if _has_active_content(reader):
            raise Rejected("active_content")
    except Rejected:
        raise
    except Exception:  # pypdf raises many types on malformed input
        raise Rejected("not_pdf") from None
    return PdfInfo(page_count=pages)
