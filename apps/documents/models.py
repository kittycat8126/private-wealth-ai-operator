import uuid

from django.conf import settings
from django.db import models


class Document(models.Model):
    """Parsed page text is NOT stored (A08): it lives in memory during the extraction run only."""

    class Status(models.TextChoices):
        ACCEPTED = "accepted"
        EXTRACTED = "extracted"
        EXTRACTION_REFUSED = "extraction_refused"
        EXTRACTION_FAILED = "extraction_failed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey("tenancy.Workspace", on_delete=models.PROTECT, related_name="+")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    original_name = models.CharField(max_length=120)  # display only, sanitised; never used in a path
    storage_name = models.CharField(max_length=64)  # random; file lives at DOCUMENT_STORE/accepted/<ws>/<name>
    sha256 = models.CharField(max_length=64)
    size_bytes = models.PositiveIntegerField()
    page_count = models.PositiveSmallIntegerField()
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.ACCEPTED)
    status_reason = models.CharField(max_length=60, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["workspace", "id"], name="document_ws_id")]
        indexes = [models.Index(fields=["workspace", "-created_at"], name="document_ws_time")]
