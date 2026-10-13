"""F-05: the daily cap counts network calls (retries included) and takes a per-workspace advisory lock. SYNTHETIC data."""
from django.db import connection

from apps.extraction import service
from apps.extraction.models import ExtractionRun
from extraction_core.synthetic import make_capital_call_pdf
from tests.test_real_provider import _upload, live  # noqa: F401  (fixture)


def test_retries_count_as_calls_not_runs(world, live, settings):
    settings.LLM_MAX_CALLS_PER_DAY = 3
    live.script = [(500, {}, b"x"), (500, {}, b"x")]  # two failures, then the scripted fake answers
    _upload(world)
    assert len(live.calls) == 3
    run = ExtractionRun.objects.get()
    assert "llm_calls:3" in run.document_flags and service._calls_today() == 3
    # one run, three calls: the cap of 3 calls is already spent
    world.upload(world.owner_a, world.ws_a, make_capital_call_pdf(variant="compact"))
    assert len(live.calls) == 3
    assert ExtractionRun.objects.order_by("-created_at").first().document_flags == ["daily_cap_reached"]


def test_gate_takes_a_transaction_lock_before_counting(world, live, monkeypatch):
    seen = []
    real = service._calls_today
    monkeypatch.setattr(service, "_lock_workspace_calls", lambda scope: seen.append("lock"))
    monkeypatch.setattr(service, "_calls_today", lambda: seen.append("count") or real())
    _upload(world)
    assert seen[:2] == ["lock", "count"]


def test_advisory_lock_sql_runs(world):
    with connection.cursor() as cur:
        cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", ["x"])
