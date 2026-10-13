"""SQL helpers used by migrations to protect a tenant table (ADR-003).

Every tenant table: workspace_id column, composite unique (workspace_id, id) so children can
reference it, RLS enabled AND forced, and a policy keyed to the transaction-local setting
app.workspace_id. With no setting the comparison is NULL, so zero rows are visible or writable.
"""
from django.conf import settings
from django.db import migrations

SETTING_EXPR = "NULLIF(current_setting('app.workspace_id', true), '')::uuid"


def protect_table(table, privileges="SELECT, INSERT, UPDATE"):
    role = settings.DB_APP_USER
    return migrations.RunSQL(
        sql=f"""
        ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;
        ALTER TABLE {table} FORCE ROW LEVEL SECURITY;
        CREATE POLICY tenant_isolation ON {table}
            USING (workspace_id = {SETTING_EXPR})
            WITH CHECK (workspace_id = {SETTING_EXPR});
        REVOKE ALL ON {table} FROM {role};
        GRANT {privileges} ON {table} TO {role};
        """,
        reverse_sql=f"DROP POLICY IF EXISTS tenant_isolation ON {table};",
    )


def composite_fk(table, name, columns, ref_table):
    """FK (workspace_id, <col>) -> ref_table (workspace_id, id): cross-tenant references are impossible."""
    cols = ", ".join(["workspace_id", *columns])
    return migrations.RunSQL(
        sql=f"ALTER TABLE {table} ADD CONSTRAINT {name} FOREIGN KEY ({cols}) "
        f"REFERENCES {ref_table} (workspace_id, id) DEFERRABLE INITIALLY IMMEDIATE;",
        reverse_sql=f"ALTER TABLE {table} DROP CONSTRAINT {name};",
    )


def grant_global(table, privileges="SELECT, INSERT, UPDATE, DELETE"):
    role = settings.DB_APP_USER
    return migrations.RunSQL(
        sql=f"REVOKE ALL ON {table} FROM {role}; GRANT {privileges} ON {table} TO {role};",
        reverse_sql=migrations.RunSQL.noop,
    )
