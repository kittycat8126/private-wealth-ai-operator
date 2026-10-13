"""run_extraction: refusal gate, mask, provider call, validators, deterministic extractors, result."""
from . import bank_detail, gateway
from .fake_provider import FakeProvider
from .masking import MASKING_VERSION, Masker, normalise
from .schema import FIELDS, HIGH_RISK_KEYS, MODEL_KEYS, PROMPT_VERSION, SCHEMA_VERSION, SPECS
from .types import ExtractionResult, FieldResult, MaskingError, RunMeta
from .validators import (SchemaError, check_field, date_sanity, history_flags, parse_model_output,
                         scan_document, with_flags)


def _not_read(key: str) -> FieldResult:
    return FieldResult(key, None, None, None, None, "not_read", ("not_found",))


def run_extraction(pages: list[str], data_class: str, prior_confirmed: dict[str, str] | None = None,
                   provider=None) -> ExtractionResult:
    provider = FakeProvider() if provider is None else provider
    gateway.check_allowed(data_class, provider)  # raises RefusedError before anything else happens
    meta = RunMeta(str(getattr(provider, "name", "unknown")), str(getattr(provider, "model", "unknown")),
                   PROMPT_VERSION, SCHEMA_VERSION, MASKING_VERSION)

    def fail(*flags: str) -> ExtractionResult:
        return ExtractionResult(tuple(_not_read(f.key) for f in FIELDS), meta, tuple(dict.fromkeys(flags)))

    if len(pages) > gateway.MAX_PAGES or sum(map(len, pages)) > gateway.MAX_CHARS:
        return fail("document_too_large")  # before any regex runs on the text (F-03)
    doc_flags = list(scan_document(pages))
    if not any(p.strip() for p in pages):
        return fail(*doc_flags, "no_text_layer")
    try:
        masked = Masker().mask_pages(pages)
    except MaskingError:
        return fail(*doc_flags, "masking_failed")  # no provider call; manual review (DATA-047)
    try:
        raw = gateway.call(provider, masked)
    except gateway.GatewayUnavailable as e:
        return fail(*doc_flags, e.reason)
    except TimeoutError:
        return fail(*doc_flags, "provider_timeout")
    except Exception:  # never leak a raw provider exception (its message could echo document text)
        return fail(*doc_flags, "provider_error")

    try:
        entries = parse_model_output(raw)
    except SchemaError:
        entries = None
        doc_flags.append("schema_invalid")
    fields: dict[str, FieldResult] = {}
    for key in MODEL_KEYS:
        fields[key] = _not_read(key) if entries is None else check_field(SPECS[key], entries.get(key), masked)
    norm_raw = [normalise(p) for p in pages]
    fields["beneficiary_account_last4"] = bank_detail.extract_account_last4(norm_raw, masked)
    fields["ifsc"] = bank_detail.extract_ifsc(masked)

    for f in date_sanity(fields["notice_date"].value, fields["due_date"].value):
        fields["due_date"] = with_flags(fields["due_date"], (f,))
    fields = bank_detail.apply_bank_checks(fields, prior_confirmed)
    for key, f in list(fields.items()):
        fields[key] = with_flags(f, history_flags(key, f.value, prior_confirmed))
    if "possible_prompt_injection" in doc_flags:  # injected text may be the quoted evidence, so make a human look
        for key in HIGH_RISK_KEYS:
            fields[key] = with_flags(fields[key], ("document_injection_suspected",))
    return ExtractionResult(tuple(fields[f.key] for f in FIELDS), meta, tuple(dict.fromkeys(doc_flags)))
