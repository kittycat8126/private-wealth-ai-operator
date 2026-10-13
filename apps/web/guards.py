"""Every workspace route declares its action here (ADR-010 R1); no decorator, no route (tests enforce)."""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.audit import service as audit
from apps.tenancy import policy


def workspace_view(action):
    def decorate(view):
        @wraps(view)
        def wrapper(request, workspace_id, *args, **kwargs):
            try:
                scope = policy.authorize(request.user, workspace_id, action, request.correlation_id)
            except policy.Forbidden as denied:
                audit.record(denied.scope, f"deny.{action.value}", outcome="denied", reason_code="role")
                return render(request, "web/403.html", status=403)
            return view(request, scope, *args, **kwargs)

        guarded = login_required(wrapper)
        guarded.declared_action = action
        return guarded

    return decorate


def own_workspaces_view(view):
    """Routes that need a login but no workspace (list of the caller's own workspaces)."""
    guarded = login_required(view)
    guarded.declared_action = "list_own_workspaces"
    return guarded


def public_view(view):
    view.declared_action = "public"
    return view
