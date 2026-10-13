"""Extraction bridge and the human review actions. Every function takes a TenantScope and re-checks the policy."""
import os
import re

from django.conf import settings
from django.db import connection, transaction
from django.utils import timezone

from apps.audit import service as audit
from apps.documents.models import Document
from apps.documents.text_extract import TextExtractionFailed, extract_pages
from apps.documents.upload import accepted_path
from apps.tenancy import policy
from apps.tenancy.policy import Action
from extraction_core.masking import MASKING_VERSION
from extraction_core.schema import FIELDS, PROMPT_VERSION, SCHEMA_VERSION
from extraction_core.types import ExtractionResult, FieldResult, RunMeta

from .models import ExtractedField, ExtractionRun, ReviewState
from .risk import is_high_risk
from .validation import InvalidReview, validate_edit

_REFUSAL_NAMES = {"RefusedError": "refused", "MaskingError": "masking_failed"}
_provider = None  # one shared instance so the circuit breaker keeps its state between documents


class ConsentMissing(Exception):
    """own_family workspace, real provider, no data/consent_register.txt."""


class VersionConflict(Exception):
    pass


class FieldNotFound(Exception):
    pass


def _default_runner():
    from extraction_core.pipeline import run_extraction

    if settings.EXTRACTION_PROVIDER != "anthropic":
        return run_extraction
    global _provider
    if _provider is None:
        from llm_providers.anthropic_api import AnthropicProvider

        _provider = AnthropicProvider()  # reads ANTHROPIC_API_KEY / ANTHROPIC_MODEL from the environment
    provider = _provider
    return lambda pages, data_class, prior=None: run_extraction(pages, data_class, prior, provider=provider)


def _blocked(flag):
    """All fields not_read, no provider call. provider='none' so it does not count toward the daily cap."""
    meta = RunMeta("none", "none", PROMPT_VERSION, SCHEMA_VERSION, MASKING_VERSION)
    fields = tuple(FieldResult(f.key, None, None, None, None, "not_read", ("not_found",)) for f in FIELDS)
    return ExtractionResult(fields, meta, (flag,))


CALLS_FLAG = "llm_calls:"  # written on a run that made network calls; the daily cap counts calls, not runs


def _calls_today():
    # ponytail: under RLS this counts the current workspace only; the Console spend limit is the global backstop.
    start = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    total = 0
    for flags in ExtractionRun.objects.filter(provider="anthropic", created_at__gte=start).values_list("document_flags", flat=True):
        total += sum(int(f[len(CALLS_FLAG):]) for f in flags if f.startswith(CALLS_FLAG) and f[len(CALLS_FLAG):].isdigit())
    return total


def _lock_workspace_calls(scope):
    """Serialise check-then-call per workspace. The lock is held until the surrounding transaction commits (the run
    row is inserted in the same transaction), so a concurrent upload waits and then sees this call counted."""
    with connection.cursor() as cur:
        cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", [str(scope.workspace_id)])


def _real_provider_gate(scope):
    """Returns (blocked_flag, consent_present). Raises ConsentMissing for own_family without a register."""
    consent = settings.CONSENT_REGISTER.is_file() and settings.CONSENT_REGISTER.stat().st_size > 0
    if scope.data_class == "own_family" and not consent:
        raise ConsentMissing()
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return "provider_key_missing", consent
    _lock_workspace_calls(scope)
    if _calls_today() >= settings.LLM_MAX_CALLS_PER_DAY:
        return "daily_cap_reached", consent
    return None, consent


def _prior_confirmed(scope, document):
    rows = (
        ExtractedField.objects.filter(
            workspace_id=scope.workspace_id, review_state__in=[ReviewState.CONFIRMED, ReviewState.EDITED]
        )
        .exclude(document_id=document.id)
        .order_by("confirmed_at")
    )
    return {r.field_key: r.value for r in rows}  # latest confirmation wins


@transaction.atomic  # the advisory lock needs a transaction; ATOMIC_REQUESTS makes it span the whole request
def run_extraction_for_document(scope, document, runner=None, pages=None):
    """Extract fields for an accepted document. Page text exists only in this function's memory."""
    policy.require(scope, Action.UPLOAD_DOCUMENT)
    if document.workspace_id != scope.workspace_id:
        raise policy.NotFound()
    if scope.data_class == "third_party":  # interim parser must never touch third-party data (F2)
        return _fail(scope, document, Document.Status.EXTRACTION_REFUSED, "sandbox_not_available")
    real = runner is None and settings.EXTRACTION_PROVIDER == "anthropic"
    consent = False
    blocked = None
    if real:
        try:
            blocked, consent = _real_provider_gate(scope)
        except ConsentMissing:
            return _fail(scope, document, Document.Status.EXTRACTION_REFUSED, "consent_register_missing")
    runner = runner or (None if blocked else _default_runner())
    if _provider is not None:
        _provider.reset_attempts()
    try:
        if pages is None:
            pages = extract_pages(accepted_path(scope.workspace_id, document.storage_name))
        if blocked:
            result = _blocked(blocked)
        else:
            result = runner(pages, scope.data_class, _prior_confirmed(scope, document))
    except TextExtractionFailed as e:
        return _fail(scope, document, Document.Status.EXTRACTION_FAILED, str(e))
    except Exception as e:
        code = _REFUSAL_NAMES.get(type(e).__name__)
        if code is None:
            raise
        return _fail(scope, document, Document.Status.EXTRACTION_REFUSED, code)
    finally:
        pages = None  # drop page text

    flags = list(result.document_flags)
    if real and not blocked and _provider is not None and _provider.last_attempts:
        flags.append(f"{CALLS_FLAG}{_provider.last_attempts}")  # every network attempt counts, retries included
    meta = result.meta
    run = ExtractionRun.objects.create(
        workspace_id=scope.workspace_id,
        document_id=document.id,
        provider=meta.provider,
        model=meta.model,
        prompt_version=meta.prompt_version,
        schema_version=meta.schema_version,
        masking_version=meta.masking_version,
        document_flags=flags,
    )
    ExtractedField.objects.bulk_create(
        ExtractedField(
            workspace_id=scope.workspace_id,
            run_id=run.id,
            document_id=document.id,
            field_key=f.key,
            value=f.value or "",
            currency=f.currency or "",
            page=f.page,
            quote=f.quote or "",
            review_state=f.status,
            flag_codes=list(f.flags),
        )
        for f in result.fields
    )
    Document.objects.filter(workspace_id=scope.workspace_id, id=document.id).update(
        status=Document.Status.EXTRACTED, status_reason=""
    )
    audit.record(scope, "extraction.run", resource_type="extraction_run", resource_id=run.id,
                 reason_code="consent_register_present" if real and consent else "")
    return run


def _fail(scope, document, status, code):
    Document.objects.filter(workspace_id=scope.workspace_id, id=document.id).update(status=status, status_reason=code)
    audit.record(scope, "extraction.run", outcome="denied" if "refused" in status else "error",
                 resource_type="document", resource_id=document.id, reason_code=code)
    return None


def list_fields(scope, document_id):
    policy.require(scope, Action.VIEW_EXTRACTION)
    return list(
        ExtractedField.objects.filter(workspace_id=scope.workspace_id, document_id=document_id).order_by("created_at", "field_key")
    )


def _get(scope, field_id, document_id=None):
    qs = ExtractedField.objects.filter(workspace_id=scope.workspace_id, id=field_id)
    if document_id is not None:  # the field must belong to the document the user was looking at (F9)
        qs = qs.filter(document_id=document_id)
    f = qs.first()
    if f is None:
        raise FieldNotFound()
    return f


def _commit_review(scope, field, expected_version, state, audit_action, **changes):
    updated = ExtractedField.objects.filter(
        workspace_id=scope.workspace_id, id=field.id, version=expected_version
    ).update(
        review_state=state,
        confirmed_by_id=scope.user_id,
        confirmed_at=timezone.now(),
        version=expected_version + 1,
        **changes,
    )
    if not updated:
        raise VersionConflict()
    audit.record(scope, audit_action, resource_type="extracted_field", resource_id=field.id)


@transaction.atomic
def confirm_field(scope, field_id, expected_version, document_id=None):
    policy.require(scope, Action.CONFIRM_FIELD)
    field = _get(scope, field_id, document_id)
    if field.review_state == ReviewState.NOT_READ:
        raise InvalidReview("not_read_needs_edit")
    _commit_review(scope, field, expected_version, ReviewState.CONFIRMED, "field.confirm")


@transaction.atomic
def confirm_many(scope, field_versions, document_id=None):
    """Bulk confirm of {field_id: version the user saw}. High-risk, flagged and not-read fields are refused (M1-AC-08)."""
    policy.require(scope, Action.CONFIRM_FIELD)
    qs = ExtractedField.objects.filter(workspace_id=scope.workspace_id, id__in=list(field_versions))
    if document_id is not None:
        qs = qs.filter(document_id=document_id)
    fields = list(qs)
    if len(fields) != len(field_versions):
        raise FieldNotFound()
    for f in fields:
        if is_high_risk(f.field_key):
            raise InvalidReview("high_risk_not_bulk")
        if f.review_state != ReviewState.UNVERIFIED:
            raise InvalidReview("only_unverified_bulk")
    for f in fields:
        _commit_review(scope, f, field_versions[f.id], ReviewState.CONFIRMED, "field.confirm")


@transaction.atomic
def edit_field(scope, field_id, expected_version, value, currency="", document_id=None):
    policy.require(scope, Action.EDIT_FIELD)
    field = _get(scope, field_id, document_id)
    value, currency = validate_edit(field.field_key, value, currency)
    _commit_review(scope, field, expected_version, ReviewState.EDITED, "field.edit", value=value, currency=currency)
