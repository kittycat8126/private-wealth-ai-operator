import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("audit", "0002_rls_insert_only")]
    operations = [
        migrations.AlterField(
            model_name="auditevent",
            name="workspace",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="tenancy.workspace"),
        ),
        # Authentication events have no workspace. The app role may INSERT them (action must be auth.*) but,
        # because the SELECT policy needs a matching workspace, can never read them back.
        migrations.RunSQL(
            sql="CREATE POLICY auth_events_insert ON audit_auditevent FOR INSERT "
            "WITH CHECK (workspace_id IS NULL AND action LIKE 'auth.%');",
            reverse_sql="DROP POLICY IF EXISTS auth_events_insert ON audit_auditevent;",
        ),
    ]
