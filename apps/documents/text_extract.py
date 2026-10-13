"""Runs the interim PDF worker in a child process. See text_worker.py for exactly what that does and does not protect."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from django.conf import settings

WORKER = Path(__file__).with_name("text_worker.py")
_MAX_OUTPUT_BYTES = 8 * 1024 * 1024


class TextExtractionFailed(Exception):
    pass


def run_worker(mode, path, timeout=None):
    """Returns the worker's JSON object. Scrubbed environment, empty temp cwd, PDF on stdin, no inherited handles."""
    env = {k: v for k, v in os.environ.items() if k.upper() == "SYSTEMROOT"}  # nothing else: no DB or API secrets
    try:
        data = Path(path).read_bytes()
        with tempfile.TemporaryDirectory(prefix="pdfworker-") as empty_cwd:
            proc = subprocess.run(
                [sys.executable, "-I", str(WORKER), mode, str(settings.TEXT_WORKER_MEMORY_BYTES), str(settings.MAX_PDF_PAGES)],
                input=data,
                capture_output=True,
                timeout=timeout or settings.TEXT_WORKER_TIMEOUT_SECONDS,
                env=env,
                cwd=empty_cwd,
                close_fds=True,
            )
    except subprocess.TimeoutExpired:
        raise TextExtractionFailed("timeout") from None
    except OSError:
        raise TextExtractionFailed("worker_failed") from None
    if proc.returncode != 0 or len(proc.stdout) > _MAX_OUTPUT_BYTES:
        raise TextExtractionFailed("worker_failed")
    try:
        out = json.loads(proc.stdout)
        assert isinstance(out, dict)
    except Exception:
        raise TextExtractionFailed("bad_output") from None
    return out


def extract_pages(path, timeout=None):
    out = run_worker("extract", path, timeout)
    pages = out.get("pages")
    if not isinstance(pages, list) or not all(isinstance(p, str) for p in pages):
        raise TextExtractionFailed("bad_output")
    return pages
