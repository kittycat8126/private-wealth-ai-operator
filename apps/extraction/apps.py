from django.apps import AppConfig


class ExtractionConfig(AppConfig):
    name = "apps.extraction"
    label = "extraction"

    def ready(self):
        from django.conf import settings

        if settings.EXTRACTION_PROVIDER == "anthropic":
            from extraction_core.gateway import register_provider
            from llm_providers.anthropic_api import AnthropicProvider

            register_provider(AnthropicProvider, {"synthetic", "own_family"})
