from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.dispatch import receiver

from . import service


def _cid(request):
    return getattr(request, "correlation_id", "")


@receiver(user_logged_in)
def _logged_in(sender, request, user, **kw):
    service.record_auth("auth.login", user_id=user.pk, correlation_id=_cid(request))


@receiver(user_login_failed)
def _login_failed(sender, credentials, request=None, **kw):
    # credentials (username, password) are deliberately not read
    service.record_auth("auth.login_failed", outcome="denied", correlation_id=_cid(request), reason_code="bad_credentials")


@receiver(user_logged_out)
def _logged_out(sender, request, user, **kw):
    service.record_auth("auth.logout", user_id=getattr(user, "pk", None), correlation_id=_cid(request))
