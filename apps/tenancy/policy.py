"""The ONLY place a TenantScope is minted (ADR-010). Deny by default.

Request flow: view -> authorize(user, workspace_id, action) -> TenantScope. authorize() verifies the
membership (not revoked, not expired), then sets the PostgreSQL per-transaction setting
app.workspace_id so row-level security matches the scope. It must run inside a transaction
(ATOMIC_REQUESTS gives that for web requests).

Background code must do the same: open `transaction.atomic()`, call authorize() for the user the work is
done on behalf of (re-authorising at run time), and pass the scope to every data function.

This module imports nothing from documents, extraction, or audit (ADR-010 R4).
"""
import enum
import logging
import uuid
from dataclasses import dataclass, field

from django.db import connection
from django.db.models import Q
from django.utils import timezone

from .models import Membership, Role

log = logging.getLogger("wealthops.policy")


class Action(enum.Enum):
    VIEW_WORKSPACE = "view_workspace"
    UPLOAD_DOCUMENT = "upload_document"  # ACT-08 (also covers the extraction run it triggers)
    VIEW_EXTRACTION = "view_extraction"  # ACT-13
    CONFIRM_FIELD = "confirm_field"  # ACT-15
    EDIT_FIELD = "edit_field"  # ACT-14
    VIEW_AUDIT = "view_audit"  # ACT-25


_ALL = frozenset(Role.values)
_WRITERS = frozenset({Role.OWNER.value, Role.MEMBER.value})
# A15 action table, M1 subset. Viewer sees only the workspace shell: no unconfirmed values (ACT-13).
MATRIX = {
    Action.VIEW_WORKSPACE: _ALL,
    Action.UPLOAD_DOCUMENT: _WRITERS,
    Action.VIEW_EXTRACTION: _WRITERS,
    Action.CONFIRM_FIELD: _WRITERS,
    Action.EDIT_FIELD: _WRITERS,
    Action.VIEW_AUDIT: frozenset({Role.OWNER.value}),
}

_MINT = object()


class NotFound(Exception):
    """Unknown id, other tenant, no grant, expired grant: all indistinguishable (ERR-004)."""


class Forbidden(Exception):
    """Valid member, role lacks the action (ERR-005)."""

    def __init__(self, scope, action):
        super().__init__(getattr(action, "value", "unknown"))
        self.scope = scope
        self.action = action


@dataclass(frozen=True)
class TenantScope:
    workspace_id: uuid.UUID
    user_id: int
    role: str
    data_class: str
    correlation_id: str = ""
    _mint: object = field(default=None, repr=False, compare=False)

    def __post_init__(self):
        if self._mint is not _MINT:
            raise TypeError("TenantScope can only be created by tenancy.policy.authorize()")


def _set_database_context(workspace_id):
    if not connection.in_atomic_block:
        raise RuntimeError("tenant context needs a transaction (SET LOCAL semantics)")
    with connection.cursor() as cur:
        cur.execute("SELECT set_config('app.workspace_id', %s, true)", [str(workspace_id)])


def _active(qs):
    return qs.filter(revoked_at__isnull=True).filter(
        Q(expires_at__isnull=True) | Q(expires_at__gt=timezone.now())
    )


def open_scope(user, workspace_id, correlation_id=""):
    if not getattr(user, "is_authenticated", False):
        raise NotFound()
    membership = _active(
        Membership.objects.select_related("workspace").filter(user_id=user.pk, workspace_id=workspace_id)
    ).first()
    if membership is None:
        log.info("deny not_found user=%s workspace=%s", user.pk, workspace_id)  # ids only, never content
        raise NotFound()
    _set_database_context(membership.workspace_id)
    return TenantScope(
        workspace_id=membership.workspace_id,
        user_id=user.pk,
        role=membership.role,
        data_class=membership.workspace.data_class,
        correlation_id=correlation_id,
        _mint=_MINT,
    )


def require(scope, action):
    """Service-layer check; every application service calls this first."""
    if scope.role not in MATRIX.get(action, frozenset()):
        raise Forbidden(scope, action)


def authorize(user, workspace_id, action, correlation_id=""):
    scope = open_scope(user, workspace_id, correlation_id)
    require(scope, action)
    return scope


def workspaces_for(user):
    """The caller's own workspaces only (never a cross-workspace view of data)."""
    memberships = _active(Membership.objects.select_related("workspace").filter(user_id=user.pk)).order_by(
        "workspace__name"
    )
    return [(m.workspace, m.role) for m in memberships]
