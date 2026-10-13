"""Tiny fixed-window counters on Django's cache (login lockout, upload rate limit).

ponytail: the default cache is per-process memory, so limits are per server process and reset on restart.
Fine for one local process; use a shared cache (Redis) or a DB table before running several workers.
"""
import hashlib

from django.core.cache import cache


def _key(kind, ident):
    return f"throttle:{kind}:{hashlib.sha256(str(ident).lower().encode()).hexdigest()[:32]}"


def count(kind, ident):
    return cache.get(_key(kind, ident), 0)


def hit(kind, ident, window_seconds):
    """Record one event. The counter expires window_seconds after the first event (decay)."""
    key = _key(kind, ident)
    if cache.add(key, 1, window_seconds):
        return 1
    try:
        return cache.incr(key)
    except ValueError:  # expired between add and incr
        cache.set(key, 1, window_seconds)
        return 1


def reset(kind, ident):
    cache.delete(_key(kind, ident))
