"""ADR-010 fitness checks: no route without a declared action; data functions require a TenantScope."""
import ast
import inspect
from pathlib import Path

import pytest
from django.urls import get_resolver

from apps.documents import repo as documents_repo
from apps.extraction import service as extraction_service
from apps.tenancy import policy

ROOT = Path(__file__).resolve().parent.parent / "apps"


def _patterns(resolver):
    for p in resolver.url_patterns:
        if hasattr(p, "url_patterns"):
            yield from _patterns(p)
        else:
            yield p


def test_every_route_declares_an_action():
    undeclared = [str(p.pattern) for p in _patterns(get_resolver()) if not hasattr(p.callback, "declared_action")]
    assert undeclared == []


def test_data_functions_take_a_scope_first():
    for mod, names in [
        (documents_repo, ["list_documents", "get_document"]),
        (extraction_service, ["run_extraction_for_document", "list_fields", "confirm_field", "confirm_many", "edit_field"]),
    ]:
        for n in names:
            first = next(iter(inspect.signature(getattr(mod, n)).parameters))
            assert first == "scope", f"{mod.__name__}.{n}"


def test_tenant_scope_cannot_be_forged():
    with pytest.raises(TypeError):
        policy.TenantScope(workspace_id=1, user_id=1, role="owner", data_class="synthetic")


def test_policy_imports_nothing_from_extraction_documents_or_audit():
    tree = ast.parse((ROOT / "tenancy" / "policy.py").read_text())
    names = [n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
    names += [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
    assert not [n for n in names if n.startswith(("apps.extraction", "apps.documents", "apps.audit", "extraction_core"))]


def test_views_do_not_query_models_directly():
    assert ".objects" not in (ROOT / "web" / "views.py").read_text()


def test_deny_by_default_for_unknown_action():
    class Other:
        pass

    scope = policy.TenantScope(workspace_id=1, user_id=1, role="owner", data_class="x", _mint=policy._MINT)
    with pytest.raises(policy.Forbidden):
        policy.require(scope, Other())
