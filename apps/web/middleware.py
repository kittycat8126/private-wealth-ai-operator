import uuid

from django.shortcuts import render

from apps.audit import service as audit
from apps.tenancy.policy import NotFound


class RequestContextMiddleware:
    """Correlation id, security headers, and the single 404 for every 'you may not know' case."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.correlation_id = uuid.uuid4().hex
        response = self.get_response(request)
        response["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'; form-action 'self'"
        response["Referrer-Policy"] = "same-origin"
        if request.user.is_authenticated:
            response["Cache-Control"] = "no-store"
        return response

    def process_exception(self, request, exception):
        if isinstance(exception, NotFound):
            # The view's transaction has already rolled back, so this row commits on its own (autocommit).
            kw = getattr(request.resolver_match, "kwargs", {})
            if request.user.is_authenticated and "workspace_id" in kw:
                audit.record_auth("auth.deny_not_found", outcome="denied", user_id=request.user.pk,
                                  correlation_id=request.correlation_id, reason_code=str(kw["workspace_id"])[:60])
            return render(request, "web/404.html", status=404)
        return None
