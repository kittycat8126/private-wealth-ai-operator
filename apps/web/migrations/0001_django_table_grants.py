from django.db import migrations

from apps.tenancy.rls import grant_global


class Migration(migrations.Migration):
    """Least-privilege grants on Django's own tables for the app role (the test DB has no default privileges)."""

    dependencies = [
        ("auth", "0012_alter_user_first_name_max_length"),
        ("contenttypes", "0002_remove_content_type_name"),
        ("sessions", "0001_initial"),
        ("tenancy", "0002_grants"),
    ]
    operations = [
        grant_global("auth_user"),
        grant_global("auth_group"),
        grant_global("auth_permission", "SELECT"),
        grant_global("auth_user_groups"),
        grant_global("auth_user_user_permissions"),
        grant_global("auth_group_permissions"),
        grant_global("django_content_type", "SELECT"),
        grant_global("django_session"),
    ]
