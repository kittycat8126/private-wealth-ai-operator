import uuid

from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_POST

from apps.audit import service as audit
from apps.documents import repo as documents
from apps.documents.pdf_checks import Rejected
from apps.documents.upload import accept_upload, discard_document_file
from apps.extraction import service as extraction
from apps.extraction.risk import is_high_risk
from apps.tenancy import policy
from apps.tenancy.policy import Action

from .guards import own_workspaces_view, workspace_view

_REVIEW_MESSAGES = {
    "high_risk_not_bulk": "Amount, due date and bank details must be confirmed one at a time.",
    "only_unverified_bulk": "Only unverified fields can be confirmed together.",
    "not_read_needs_edit": "This field was not read. Enter the value to continue.",
    "bad_value": "Enter a value of up to 500 characters.",
    "bad_currency": "Currency must be a 3-letter code.",
    "amount_must_be_integer_paise": "Amounts are whole paise, digits 0-9 only.",
    "amount_out_of_range": "That amount is outside the allowed range.",
    "bad_last4": "Enter exactly 4 digits (0-9).",
    "bad_ifsc": "Enter an 11-character IFSC code, for example four letters, a zero, then six letters or digits.",
    "bad_date": "Enter a valid date as YYYY-MM-DD.",
}


def not_found(request, exception=None):
    return render(request, "web/404.html", status=404)


def forbidden(request, exception=None):
    return render(request, "web/403.html", status=403)


@own_workspaces_view
@require_GET
def workspace_list(request):
    return render(request, "web/workspace_list.html", {"items": policy.workspaces_for(request.user)})


@workspace_view(Action.VIEW_WORKSPACE)
@require_GET
def workspace_home(request, scope):
    can_see_docs = scope.role in policy.MATRIX[Action.VIEW_EXTRACTION]
    ctx = {
        "scope": scope,
        "workspace_id": scope.workspace_id,
        "documents": documents.list_documents(scope) if can_see_docs else [],
        "can_upload": scope.role in policy.MATRIX[Action.UPLOAD_DOCUMENT],
        "can_audit": scope.role in policy.MATRIX[Action.VIEW_AUDIT],
        "can_see_docs": can_see_docs,
    }
    return render(request, "web/workspace_home.html", ctx)


@workspace_view(Action.UPLOAD_DOCUMENT)
@require_POST
def upload(request, scope):
    uploaded = request.FILES.get("file")
    if uploaded is None:
        messages.error(request, "Choose a PDF file.")
        return redirect("workspace_home", workspace_id=scope.workspace_id)
    try:
        doc = accept_upload(scope, uploaded)
    except Rejected as r:
        messages.error(request, r.message)  # returned normally so the audit row of the rejection commits
        return redirect("workspace_home", workspace_id=scope.workspace_id)
    try:
        extraction.run_extraction_for_document(scope, doc)
    except BaseException:
        discard_document_file(scope, doc)  # request rolls back; do not leave an orphan file
        raise
    return redirect("document_detail", workspace_id=scope.workspace_id, document_id=doc.id)


@workspace_view(Action.VIEW_EXTRACTION)
@require_GET
def document_detail(request, scope, document_id):
    doc = documents.get_document(scope, document_id)
    if doc is None:
        raise policy.NotFound()
    audit.record(scope, "document.view", resource_type="document", resource_id=doc.id)
    rows = [{"f": f, "high_risk": is_high_risk(f.field_key)} for f in extraction.list_fields(scope, doc.id)]
    ctx = {"scope": scope, "workspace_id": scope.workspace_id, "doc": doc, "rows": rows}
    return render(request, "web/document_detail.html", ctx)


def _run_review(request, scope, document_id, fn, *args):
    try:
        fn(scope, *args)
    except extraction.FieldNotFound:
        raise policy.NotFound() from None
    except extraction.VersionConflict:
        messages.error(request, "This value changed since you opened the page. Review the current value and try again.")
    except extraction.InvalidReview as e:
        messages.error(request, _REVIEW_MESSAGES.get(e.code, "That change was not accepted."))
    return redirect("document_detail", workspace_id=scope.workspace_id, document_id=document_id)


def _version(request):
    try:
        return int(request.POST.get("version", ""))
    except ValueError:
        return -1


@workspace_view(Action.CONFIRM_FIELD)
@require_POST
def confirm_one(request, scope, document_id, field_id):
    return _run_review(request, scope, document_id, extraction.confirm_field, field_id, _version(request), document_id)


@workspace_view(Action.EDIT_FIELD)
@require_POST
def edit_one(request, scope, document_id, field_id):
    return _run_review(
        request, scope, document_id, extraction.edit_field, field_id, _version(request),
        request.POST.get("value", ""), request.POST.get("currency", ""), document_id,
    )


@workspace_view(Action.CONFIRM_FIELD)
@require_POST
def confirm_selected(request, scope, document_id):
    try:
        # each checkbox carries "<field id>:<version the user saw>"
        pairs = [x.split(":", 1) for x in request.POST.getlist("field")]
        ids = {uuid.UUID(i): int(v) for i, v in pairs}
    except ValueError:
        raise policy.NotFound() from None
    if not ids:
        messages.error(request, "Select at least one field.")
        return redirect("document_detail", workspace_id=scope.workspace_id, document_id=document_id)
    return _run_review(request, scope, document_id, extraction.confirm_many, ids, document_id)


@workspace_view(Action.VIEW_AUDIT)
@require_GET
def audit_trail(request, scope):
    audit.record(scope, "audit.view")
    ctx = {"scope": scope, "workspace_id": scope.workspace_id, "events": audit.list_events(scope)}
    return render(request, "web/audit.html", ctx)
