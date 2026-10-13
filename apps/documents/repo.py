from apps.tenancy import policy
from apps.tenancy.policy import Action

from .models import Document


def list_documents(scope):
    policy.require(scope, Action.VIEW_EXTRACTION)
    return list(Document.objects.filter(workspace_id=scope.workspace_id).order_by("-created_at"))


def get_document(scope, document_id):
    """Returns None for unknown or other-workspace ids (caller maps to the single 404)."""
    policy.require(scope, Action.VIEW_EXTRACTION)
    return Document.objects.filter(workspace_id=scope.workspace_id, id=document_id).first()
