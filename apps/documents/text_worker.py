"""Interim page-text extractor. Run as: python -I text_worker.py <pdf path> <memory limit bytes>

ponytail: INTERIM ONLY. This is NOT the final network-less sandbox (ADR-006 / FILE-0xx). It is a plain
child process with a time limit (parent) and a memory cap (here), and socket creation blocked in-process
(best effort, not a security boundary). It must NOT be used for third_party data. Upgrade path: container
or microVM with no network namespace, read-only filesystem, seccomp.

Prints JSON {"pages": [text, ...]} on stdout. Never prints document text to stderr or logs.
"""
import json
import socket
import sys


def _cap_memory(limit_bytes):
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
                        ("MinWS", ctypes.c_size_t), ("MaxWS", ctypes.c_size_t), ("Active", wintypes.DWORD),
                        ("Affinity", ctypes.c_size_t), ("Prio", wintypes.DWORD), ("Sched", wintypes.DWORD)]

        class IoCounters(ctypes.Structure):
            _fields_ = [(n, ctypes.c_uint64) for n in "abcdef"]

        class Extended(ctypes.Structure):
            _fields_ = [("Basic", Basic), ("Io", IoCounters), ("ProcessMemoryLimit", ctypes.c_size_t),
                        ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcess", ctypes.c_size_t),
                        ("PeakJob", ctypes.c_size_t)]

        info = Extended()
        info.Basic.LimitFlags = 0x100  # JOB_OBJECT_LIMIT_PROCESS_MEMORY
        info.ProcessMemoryLimit = limit_bytes
        ok = k32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info))
        ok = ok and k32.AssignProcessToJobObject(job, k32.GetCurrentProcess())
        if not ok:
            raise OSError("could not apply memory limit")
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
    limit = int(sys.argv[2])
    _cap_memory(limit)
    _block_network()
    from pypdf import PdfReader

    reader = PdfReader(sys.argv[1])
    pages = [(p.extract_text() or "") for p in reader.pages]
    sys.stdout.write(json.dumps({"pages": pages}))


if __name__ == "__main__":
    main()
