"""One real-provider extraction on a PDF. Prints keys, statuses, flags, pages; values ONLY for synthetic workspaces."""
import os
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.documents.text_extract import TextExtractionFailed, extract_pages
from apps.extraction import service
from apps.tenancy import policy
from apps.tenancy.models import Workspace
from extraction_core.types import MaskingError, RefusedError


class Command(BaseCommand):
    help = "Run the real pipeline once on a PDF through the Anthropic provider (D-024)."

    def add_arguments(self, parser):
        parser.add_argument("--workspace", required=True)
        parser.add_argument("--pdf", required=True)

    @transaction.atomic
    def handle(self, *args, workspace, pdf, **options):
        if settings.EXTRACTION_PROVIDER != "anthropic":
            raise CommandError("set EXTRACTION_PROVIDER=anthropic first")
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise CommandError("ANTHROPIC_API_KEY is not set")
        path = Path(pdf)
        if not path.is_file():
            raise CommandError("pdf not found")
        policy._set_database_context(workspace)  # ponytail: private helper; a smoke tool has no user session
        ws = Workspace.objects.filter(id=workspace).first()
        if ws is None:
            raise CommandError("workspace not found")
        if ws.data_class == "third_party":
            raise CommandError("third_party data is refused (D-010)")
        scope = type("SmokeScope", (), {"data_class": ws.data_class})()
        try:
            blocked, consent = service._real_provider_gate(scope)
        except service.ConsentMissing:
            raise CommandError("own_family workspace needs a non-empty data/consent_register.txt") from None
        if blocked:
            raise CommandError(blocked)
        try:
            result = service._default_runner()(extract_pages(path), ws.data_class, {})
        except (TextExtractionFailed, RefusedError, MaskingError) as e:
            raise CommandError(f"run failed: {type(e).__name__}") from None
        m = result.meta
        # ponytail: no ExtractionRun row (it needs a Document), so smoke calls do not count toward the daily cap.
        show = ws.data_class == "synthetic"
        self.stdout.write(f"provider={m.provider} model={m.model} prompt={m.prompt_version} schema={m.schema_version} "
                          f"masking={m.masking_version} consent_register_present={consent}")
        self.stdout.write(f"document_flags={list(result.document_flags)}")
        for f in result.fields:
            line = f"{f.key}: status={f.status} page={f.page} flags={list(f.flags)}"
            if show:
                line += f" value={f.value!r} quote={f.quote!r}"
            self.stdout.write(line)
        if all(f.status == "not_read" for f in result.fields):
            raise CommandError("every field not_read: the run did not succeed")
