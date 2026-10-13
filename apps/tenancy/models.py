"""Global (non-RLS) tables: Workspace and Membership. ADR-003: queried only through policy.py."""
import uuid

from django.conf import settings
from django.db import models


class DataClass(models.TextChoices):
    SYNTHETIC = "synthetic"
    OWN_FAMILY = "own_family"
    THIRD_PARTY = "third_party"


class Role(models.TextChoices):
    OWNER = "owner"
    MEMBER = "member"
    VIEWER = "viewer"


class Workspace(models.Model):
    """A family workspace = the tenant. No organisation entity (conflict resolution 2026-10-13)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120)
    data_class = models.CharField(max_length=20, choices=DataClass.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Membership(models.Model):
    """One identity, many workspaces (D-018). Delegates must expire and are never Owners (AUTHZ-D02)."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships")
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="memberships")
    role = models.CharField(max_length=10, choices=Role.choices)
    is_delegate = models.BooleanField(default=False)
    expires_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "workspace"], name="uniq_membership"),
            models.CheckConstraint(
                condition=models.Q(is_delegate=False) | models.Q(expires_at__isnull=False),
                name="delegate_must_expire",
            ),
            models.CheckConstraint(
                condition=models.Q(is_delegate=False) | ~models.Q(role="owner"),
                name="delegate_not_owner",
            ),
        ]
