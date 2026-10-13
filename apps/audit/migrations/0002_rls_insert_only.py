from django.db import migrations

from apps.tenancy.rls import protect_table


class Migration(migrations.Migration):
    dependencies = [("audit", "0001_initial"), ("tenancy", "0002_grants")]
    # Insert-only for the app role: no UPDATE, DELETE or TRUNCATE privilege (SEC-INV-009, ADR-003 R4).
    operations = [protect_table("audit_auditevent", privileges="SELECT, INSERT")]
