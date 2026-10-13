from django.db import migrations

from apps.tenancy.rls import grant_global


class Migration(migrations.Migration):
    dependencies = [("tenancy", "0001_initial")]
    # Workspace/Membership are global tables (no workspace_id); only policy.py and the demo command touch them.
    operations = [
        grant_global("tenancy_workspace"),
        grant_global("tenancy_membership"),
    ]
