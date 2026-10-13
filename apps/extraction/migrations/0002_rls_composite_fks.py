from django.db import migrations

from apps.tenancy.rls import composite_fk, protect_table


class Migration(migrations.Migration):
    dependencies = [("extraction", "0001_initial"), ("documents", "0002_rls")]
    operations = [
        composite_fk("extraction_extractionrun", "run_document_same_ws", ["document_id"], "documents_document"),
        composite_fk("extraction_extractedfield", "field_run_same_ws", ["run_id"], "extraction_extractionrun"),
        composite_fk("extraction_extractedfield", "field_document_same_ws", ["document_id"], "documents_document"),
        protect_table("extraction_extractionrun", privileges="SELECT, INSERT"),
        protect_table("extraction_extractedfield"),
    ]
