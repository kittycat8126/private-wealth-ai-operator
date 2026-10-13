"""Public result types. Money = integer paise as decimal string + currency code; dates ISO; page 1-based."""
from dataclasses import dataclass


class RefusedError(Exception):
    """The refusal gate said no (data class or unregistered provider). Never swallowed by the pipeline."""


class MaskingError(Exception):
    """Masking failed its residual scan. Nothing may be sent to any provider."""


@dataclass(frozen=True)
class FieldResult:
    key: str
    value: str | None
    currency: str | None
    page: int | None
    quote: str | None  # verbatim from the MASKED page text, so it never contains a raw identifier
    status: str  # "unverified" | "flagged" | "not_read"
    flags: tuple[str, ...] = ()


@dataclass(frozen=True)
class RunMeta:
    provider: str
    model: str
    prompt_version: str
    schema_version: str
    masking_version: str


@dataclass(frozen=True)
class ExtractionResult:
    fields: tuple[FieldResult, ...]
    meta: RunMeta
    document_flags: tuple[str, ...] = ()
