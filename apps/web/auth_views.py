"""Login with lockout. Counters are per username (lowercased) and per IP, and decay after the window.

The lockout answer is the same for existing and unknown usernames (no enumeration): the counter is keyed by the
typed name, whether or not an account exists, and the message never says which part was wrong.
"""
from django.contrib.auth.views import LoginView
from django.shortcuts import render

from apps.audit import service as audit
from apps.tenancy import throttle

MAX_FAILS_PER_USER = 5
MAX_FAILS_PER_IP = 20
WINDOW_SECONDS = 15 * 60


def _locked(username, ip):
    return throttle.count("login_user", username) >= MAX_FAILS_PER_USER or throttle.count("login_ip", ip) >= MAX_FAILS_PER_IP


class ThrottledLoginView(LoginView):
    template_name = "web/login.html"

    def post(self, request, *args, **kwargs):
        username = (request.POST.get("username") or "")[:150]
        ip = request.META.get("REMOTE_ADDR", "")
        if _locked(username, ip):
            audit.record_auth("auth.login_failed", outcome="denied", correlation_id=request.correlation_id, reason_code="locked")
            return render(request, "web/login.html", {"form": self.get_form(), "locked": True}, status=429)
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        throttle.reset("login_user", form.get_user().get_username())
        return super().form_valid(form)

    def form_invalid(self, form):
        username = (self.request.POST.get("username") or "")[:150]
        throttle.hit("login_user", username, WINDOW_SECONDS)
        throttle.hit("login_ip", self.request.META.get("REMOTE_ADDR", ""), WINDOW_SECONDS)
        return super().form_invalid(form)
