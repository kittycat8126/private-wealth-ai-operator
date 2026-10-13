import uuid

from django.db import models


class AuditEvent(models.Model):
    """Insert-only (GRANT INSERT, SELECT only; see migration). Never holds document content, passwords or values."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # NULL only for authentication events (no workspace is pinned at login); the app role cannot read those rows back.
    workspace = models.ForeignKey("tenancy.Workspace", on_delete=models.PROTECT, related_name="+", null=True)
    actor_id = models.BigIntegerField(null=True)  # no FK on purpose: audit outlives the user row
    action = models.CharField(max_length=60)
    resource_type = models.CharField(max_length=40, blank=True)
    resource_id = models.UUIDField(null=True)
    outcome = models.CharField(max_length=10)  # allowed | denied | error
    reason_code = models.CharField(max_length=60, blank=True)
    correlation_id = models.CharField(max_length=64, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["workspace", "id"], name="audit_ws_id")]
        indexes = [models.Index(fields=["workspace", "-created_at"], name="audit_ws_time")]
