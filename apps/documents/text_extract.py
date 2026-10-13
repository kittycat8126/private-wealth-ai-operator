"""Runs the interim text worker in a subprocess with a timeout. See text_worker.py for the ceiling."""
import json
import os
import subprocess
import sys
from pathlib import Path

from django.conf import settings

WORKER = Path(__file__).with_name("text_worker.py")
_MAX_OUTPUT_BYTES = 8 * 1024 * 1024


class TextExtractionFailed(Exception):
    pass


def extract_pages(path, timeout=None):
    env = {k: v for k, v in os.environ.items() if k in ("SYSTEMROOT", "SystemRoot")}  # no secrets, no DB creds
    try:
        proc = subprocess.run(
            [sys.executable, "-I", str(WORKER), str(path), str(settings.TEXT_WORKER_MEMORY_BYTES)],
            capture_output=True,
            timeout=timeout or settings.TEXT_WORKER_TIMEOUT_SECONDS,
            env=env,
            cwd=str(settings.BASE_DIR),
        )
    except subprocess.TimeoutExpired:
        raise TextExtractionFailed("timeout") from None
    if proc.returncode != 0 or len(proc.stdout) > _MAX_OUTPUT_BYTES:
        raise TextExtractionFailed("worker_failed")
    try:
        pages = json.loads(proc.stdout)["pages"]
        assert isinstance(pages, list) and all(isinstance(p, str) for p in pages)
    except Exception:
        raise TextExtractionFailed("bad_output") from None
    return pages
