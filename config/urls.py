from django.urls import include, path

handler404 = "apps.web.views.not_found"
handler403 = "apps.web.views.forbidden"

urlpatterns = [path("", include("apps.web.urls"))]
