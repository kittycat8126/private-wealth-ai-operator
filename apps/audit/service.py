from .models import AuditEvent


def record(scope, action, outcome="allowed", resource_type="", resource_id=None, reason_code=""):
    """Write in the caller's transaction. If this raises, the surrounding action fails and rolls back."""
    return AuditEvent.objects.create(
        workspace_id=scope.workspace_id,
        actor_id=scope.user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        outcome=outcome,
        reason_code=reason_code,
        correlation_id=scope.correlation_id,
    )


def list_events(scope, limit=100):
    return list(AuditEvent.objects.filter(workspace_id=scope.workspace_id).order_by("-created_at")[:limit])
