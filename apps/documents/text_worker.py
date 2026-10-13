"""Interim PDF worker: structural validation and page-text extraction, in a child process.

Run as: python -I text_worker.py <validate|extract> <memory limit bytes> <max pages>   (PDF bytes on stdin)
Prints one JSON object on stdout:
  validate -> {"ok": true, "page_count": n}  or  {"reject": "<code>"}
  extract  -> {"pages": [text, ...]}
Never prints document text to stderr or logs.

ponytail: INTERIM, NOT A SANDBOX. What it does: separate process (so a pypdf crash or runaway parse does not take
the web process down and the web process never parses hostile bytes), scrubbed environment and an empty working
directory (set by the parent), PDF passed on stdin (no path), memory cap, one-process job limit and kill-on-close
(Windows Job Object) or RLIMIT_AS (POSIX), wall-clock timeout (parent). What it does NOT do: the socket patch
below is a best-effort tripwire, NOT a security boundary (a native module can open sockets directly); the process
can still read any file its OS user can read and runs as the same OS user as the web app. If pypdf has a code
execution bug, assume the attacker owns this OS user. Therefore: local synthetic/own_family use only, never
third_party data (the app refuses it). Upgrade path (ADR-006): container or microVM, no network namespace,
read-only filesystem, separate low-privilege user, seccomp.
"""
import io
import json
import re
import socket
import sys

# Names that make a PDF "active" or carry payloads. Compared after decoding #xx escapes.
FORBIDDEN_KEYS = {
    "/JS", "/JavaScript", "/Launch", "/EmbeddedFile", "/EmbeddedFiles", "/EF", "/RichMedia", "/OpenAction",
    "/AA", "/XFA", "/FileAttachment",
}
FORBIDDEN_NAME_VALUES = {"/EmbeddedFile", "/FileAttachment", "/RichMedia", "/JavaScript", "/Launch", "/XFA"}
FORBIDDEN_ACTIONS = {"/JavaScript", "/Launch", "/SubmitForm", "/ImportData", "/GoToE", "/GoToR", "/Rendition",
                     "/Movie", "/Sound", "/SetOCGState", "/Trans", "/GoTo3DView"}
MAX_OBJECTS = 200_000
MAX_OBJSTM_BYTES = 64 * 1024 * 1024

_ESCAPE = re.compile(rb"#([0-9A-Fa-f]{2})")
_TOKENS = re.compile(
    rb"/(JS|JavaScript|Launch|EmbeddedFile|EmbeddedFiles|EF|RichMedia|OpenAction|AA|XFA|FileAttachment)(?![A-Za-z0-9])"
)


class Reject(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def _raw_tokens_found(data):
    return bool(_TOKENS.search(_ESCAPE.sub(lambda m: bytes([int(m.group(1), 16)]), data)))


def _check_object(obj, stack):
    if hasattr(obj, "get_object"):
        obj = obj.get_object()
    if isinstance(obj, dict):
        if FORBIDDEN_KEYS.intersection(str(k) for k in obj.keys()):
            raise Reject("active_content")
        for key in ("/Type", "/Subtype"):
            if str(obj.get(key, "")) in FORBIDDEN_NAME_VALUES:
                raise Reject("active_content")
        action = str(obj.get("/S", ""))
        if action in FORBIDDEN_ACTIONS:
            raise Reject("active_content")
        if action == "/URI":
            uri = obj.get("/URI")
            scheme = str(uri.get_object() if hasattr(uri, "get_object") else uri).strip().lower()
            if not (scheme.startswith("http://") or scheme.startswith("https://")):
                raise Reject("active_content")
        if str(obj.get("/Type", "")) == "/ObjStm" and hasattr(obj, "get_data"):
            data = obj.get_data()
            if len(data) > MAX_OBJSTM_BYTES or _raw_tokens_found(data):
                raise Reject("active_content")
        stack.extend(obj.values())
    elif isinstance(obj, list):
        stack.extend(obj)


def _all_object_ids(reader):
    ids = {(gen, num) for gen, entries in reader.xref.items() for num in entries}
    ids |= {(0, num) for num in reader.xref_objStm}
    return ids


def validate(data, max_pages):
    from pypdf import PdfReader
    from pypdf.generic import IndirectObject

    if not data.startswith(b"%PDF-"):
        raise Reject("not_pdf")
    # Superseded revisions and orphaned objects cannot be enumerated reliably: fail closed.
    if data.count(b"startxref") > 1 and b"/Linearized" not in data[:2048]:
        raise Reject("active_content")
    if _raw_tokens_found(data):
        raise Reject("active_content")
    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            raise Reject("password_required")
        pages = len(reader.pages)
        if pages < 1:
            raise Reject("unreadable")
        if pages > max_pages:
            raise Reject("too_many_pages")
        ids = _all_object_ids(reader)
        if len(ids) > MAX_OBJECTS:
            raise Reject("unreadable")
        stack = [reader.trailer]
        for gen, num in ids:
            stack.append(IndirectObject(num, gen, reader))
        seen, count = set(), 0
        while stack:
            obj = stack.pop()
            ref = (getattr(obj, "generation", None), getattr(obj, "idnum", None))
            if ref[1] is not None:
                if ref in seen:
                    continue
                seen.add(ref)
            count += 1
            if count > MAX_OBJECTS * 4:
                raise Reject("unreadable")
            _check_object(obj, stack)
    except Reject:
        raise
    except Exception:  # pypdf raises many types on malformed input; anything we cannot enumerate is rejected
        raise Reject("not_pdf") from None
    return pages


def extract(data):
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    return [(p.extract_text() or "") for p in reader.pages]


def _cap_process(limit_bytes):
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes

        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.CreateJobObjectW.restype = wintypes.HANDLE
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
        k32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
        job = k32.CreateJobObjectW(None, None)

        class Basic(ctypes.Structure):
            _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("LimitFlags", wintypes.DWORD),
                        ("MinWS", ctypes.c_size_t), ("MaxWS", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                        ("Affinity", ctypes.c_size_t), ("Prio", wintypes.DWORD), ("Sched", wintypes.DWORD)]

        class IoCounters(ctypes.Structure):
            _fields_ = [(n, ctypes.c_uint64) for n in "abcdef"]

        class Extended(ctypes.Structure):
            _fields_ = [("Basic", Basic), ("Io", IoCounters), ("ProcessMemoryLimit", ctypes.c_size_t),
                        ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcess", ctypes.c_size_t),
                        ("PeakJob", ctypes.c_size_t)]

        info = Extended()
        # PROCESS_MEMORY | ACTIVE_PROCESS (no children) | KILL_ON_JOB_CLOSE
        info.Basic.LimitFlags = 0x100 | 0x8 | 0x2000
        info.Basic.ActiveProcessLimit = 1
        info.ProcessMemoryLimit = limit_bytes
        ok = k32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info))
        ok = ok and k32.AssignProcessToJobObject(job, k32.GetCurrentProcess())
        if not ok:
            raise OSError("could not apply process limits")
    else:
        import resource

        resource.setrlimit(resource.RLIMIT_AS, (limit_bytes, limit_bytes))


def _block_network():
    def refuse(*a, **k):
        raise OSError("network disabled in text worker")

    socket.socket = refuse
    socket.create_connection = refuse
    socket.getaddrinfo = refuse


def main():
    mode, limit, max_pages = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    _cap_process(limit)
    _block_network()
    data = sys.stdin.buffer.read()
    try:
        if mode == "validate":
            out = {"ok": True, "page_count": validate(data, max_pages)}
        elif mode == "extract":
            out = {"pages": extract(data)}
        else:
            raise SystemExit(2)
    except Reject as r:
        out = {"reject": r.code}
    sys.stdout.write(json.dumps(out))


if __name__ == "__main__":
    main()
