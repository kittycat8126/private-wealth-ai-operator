from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .guards import public_view

_DOC = "w/<uuid:workspace_id>/documents/<uuid:document_id>/"

urlpatterns = [
    path("login/", public_view(auth_views.LoginView.as_view(template_name="web/login.html")), name="login"),
    path("logout/", public_view(auth_views.LogoutView.as_view()), name="logout"),
    path("", views.workspace_list, name="workspace_list"),
    path("w/<uuid:workspace_id>/", views.workspace_home, name="workspace_home"),
    path("w/<uuid:workspace_id>/upload/", views.upload, name="upload"),
    path("w/<uuid:workspace_id>/audit/", views.audit_trail, name="audit_trail"),
    path(_DOC, views.document_detail, name="document_detail"),
    path(_DOC + "confirm-selected/", views.confirm_selected, name="confirm_selected"),
    path(_DOC + "fields/<uuid:field_id>/confirm/", views.confirm_one, name="confirm_one"),
    path(_DOC + "fields/<uuid:field_id>/edit/", views.edit_one, name="edit_one"),
]
