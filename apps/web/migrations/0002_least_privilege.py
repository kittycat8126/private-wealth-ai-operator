from django.conf import settings
from django.db import migrations

ROLE = settings.DB_APP_USER

SQL = f"""
REVOKE ALL ON tenancy_workspace, tenancy_membership, auth_user, auth_group, auth_user_groups,
    auth_user_user_permissions, auth_group_permissions, auth_permission, django_content_type FROM {ROLE};
-- Authorization data is read-only for the running app (F4); provisioning runs as the owner role.
GRANT SELECT ON tenancy_workspace, tenancy_membership, auth_group, auth_user_groups, auth_user_user_permissions,
    auth_group_permissions, auth_permission, django_content_type TO {ROLE};
-- Identities: read, and touch last_login only. Never is_superuser/is_staff/password/is_active.
GRANT SELECT ON auth_user TO {ROLE};
GRANT UPDATE (last_login) ON auth_user TO {ROLE};
"""


class Migration(migrations.Migration):
    dependencies = [("web", "0001_django_table_grants")]
    operations = [migrations.RunSQL(sql=SQL, reverse_sql=migrations.RunSQL.noop)]
