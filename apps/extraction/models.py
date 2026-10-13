import uuid

from django.conf import settings
from django.db import models


class ExtractionRun(models.Model):
    """Provenance only: versions, no prompts, no completions, no page text."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey("tenancy.Workspace", on_delete=models.PROTECT, related_name="+")
    # db_constraint=False: the real constraint is the composite (workspace_id, document_id) FK in the migration.
    document = models.ForeignKey("documents.Document", on_delete=models.PROTECT, related_name="runs", db_constraint=False)
    provider = models.CharField(max_length=60)
    model = models.CharField(max_length=60)
    prompt_version = models.CharField(max_length=40)
    schema_version = models.CharField(max_length=40)
    masking_version = models.CharField(max_length=40)
    document_flags = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["workspace", "id"], name="run_ws_id")]


class ReviewState(models.TextChoices):
    UNVERIFIED = "unverified"
    FLAGGED = "flagged"
    NOT_READ = "not_read"
    CONFIRMED = "confirmed"
    EDITED = "edited"


class ExtractedField(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey("tenancy.Workspace", on_delete=models.PROTECT, related_name="+")
    run = models.ForeignKey(ExtractionRun, on_delete=models.PROTECT, related_name="fields", db_constraint=False)
    document = models.ForeignKey("documents.Document", on_delete=models.PROTECT, related_name="fields", db_constraint=False)
    field_key = models.CharField(max_length=60)
    value = models.CharField(max_length=500, blank=True)  # money: integer paise as a string, currency separate
    currency = models.CharField(max_length=3, blank=True)
    page = models.PositiveSmallIntegerField(null=True)
    quote = models.CharField(max_length=1000, blank=True)  # from MASKED page text only
    review_state = models.CharField(max_length=10, choices=ReviewState.choices)
    flag_codes = models.JSONField(default=list)
    confirmed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT, related_name="+")
    confirmed_at = models.DateTimeField(null=True)
    version = models.PositiveIntegerField(default=1)  # optimistic concurrency
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["workspace", "id"], name="field_ws_id"),
            models.CheckConstraint(
                condition=models.Q(review_state__in=ReviewState.values), name="field_state_valid"
            ),
        ]
        indexes = [models.Index(fields=["workspace", "document"], name="field_ws_doc")]
