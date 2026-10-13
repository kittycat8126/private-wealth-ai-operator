from django.db import migrations

from apps.tenancy.rls import protect_table


class Migration(migrations.Migration):
    dependencies = [("documents", "0001_initial"), ("tenancy", "0002_grants")]
    operations = [protect_table("documents_document")]
