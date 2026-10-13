"""LLM gateway: refusal gate, provider registry, kill switch, size cap. No network code lives here.

A prompt is never an authorization boundary; this gate is code and runs before anything else.
"""
import os
from typing import Any, Protocol

from .fake_provider import FakeProvider
from .schema import build_prompt, json_schema
from .types import RefusedError

DATA_CLASSES = ("synthetic", "own_family", "third_party")
# Exact types only (no subclasses, no name matching). M1: the FakeProvider is the ONLY registered provider.
REGISTERED: dict[type, frozenset[str]] = {FakeProvider: frozenset({"synthetic", "own_family"})}
MAX_PAGES = 50
MAX_CHARS = 300_000
_kill = False


class Provider(Protocol):
    name: str
    model: str

    def extract(self, masked_pages: list[str], schema: dict, prompt: str) -> Any:
        """Return JSON text (or a dict) shaped like schema.json_schema()."""


class GatewayUnavailable(Exception):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def register_provider(provider_type: type, data_classes: set[str] | frozenset[str]) -> None:
    """Called from app config only. Real providers may serve synthetic/own_family data and nothing else (D-010, D-024)."""
    allowed = frozenset(data_classes)
    if not allowed or not allowed <= {"synthetic", "own_family"}:
        raise ValueError("a provider may be registered for synthetic and own_family only")
    REGISTERED[provider_type] = allowed


def set_kill_switch(on: bool) -> None:
    global _kill
    _kill = on


def kill_switch_on() -> bool:
    return _kill or os.environ.get("EXTRACTION_LLM_DISABLED", "").strip().lower() in ("1", "true", "yes", "on")


def check_allowed(data_class: str, provider: object) -> None:
    if data_class not in DATA_CLASSES:
        raise RefusedError("unknown data class")
    if data_class == "third_party":
        raise RefusedError("third_party data may never reach a provider (D-010)")
    if data_class not in REGISTERED.get(type(provider), frozenset()):
        raise RefusedError("provider not registered for this data class")


def call(provider: Provider, masked_pages: list[str]) -> Any:
    if kill_switch_on():
        raise GatewayUnavailable("llm_disabled")
    if len(masked_pages) > MAX_PAGES or sum(map(len, masked_pages)) > MAX_CHARS:
        raise GatewayUnavailable("document_too_large")
    return provider.extract(masked_pages, json_schema(), build_prompt(masked_pages))
