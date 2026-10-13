"""Mask Aadhaar, PAN, account/folio and long digit runs before any provider call (D-019).

Fail-closed: a residual scan runs on the output; any hit raises MaskingError.
There is deliberately no unmask(): token values are not retained after masking.
ponytail: regex rules only, no checksum (Verhoeff) or OCR-noise handling; doubt means block, not pass.
"""
import re
import unicodedata
from dataclasses import dataclass, field

from .types import MaskingError

MASKING_VERSION = "mask-1"

_INVISIBLE = dict.fromkeys(map(ord, "​‌‍⁠﻿­‎‏‪‫‬‭‮"))

ACCOUNT_LABEL = (
    r"(?:beneficiary\s+)?(?:a/c|acc(?:ou)?nt|acct|folio)"
    r"(?:\s*(?:no|number|num)\b\.?)?\s*[:#\-]?[ \t]*"
)
# optional short letter prefix, then digits with single spaces, slashes or hyphens
ACCOUNT_VALUE = r"(?P<v>[A-Za-z]{0,4}[/-]?\d[\d /-]{3,28}\d)"
LABELLED_ACCOUNT = re.compile(ACCOUNT_LABEL + ACCOUNT_VALUE, re.I)


def normalise(text: str) -> str:
    """NFKC, ASCII digits, invisible characters removed, our prompt delimiters neutralised."""
    t = unicodedata.normalize("NFKC", text).translate(_INVISIBLE)
    t = "".join(str(unicodedata.digit(c)) if c.isdecimal() and not c.isascii() else c for c in t)
    return t.replace("<<<", "‹‹‹").replace(">>>", "›››")


# (token kind, regex, minimum digit count, label-only-group)
_MASK_RULES: list[tuple[str, re.Pattern[str], int]] = [
    ("AADHAAR", re.compile(r"(?<!\d)(?<!\d[ -])\d{4}[ -]?\d{4}[ -]?\d{4}(?!\d)(?![ -]\d)"), 12),
    ("ACCT", LABELLED_ACCOUNT, 5),
    ("PAN", re.compile(r"(?<![A-Za-z0-9])[A-Z]{5}\d{4}[A-Z](?![A-Za-z0-9])", re.I), 4),
    ("NUM", re.compile(r"(?<!\d)(?:\d{3,6}[ -]){2,}\d{3,6}(?!\d)"), 12),
    ("NUM", re.compile(r"(?<!\d)\d{9,}(?!\d)"), 9),
]

# Written separately from the mask rules on purpose: a bug or ordering mistake in one is caught by the other.
_RESIDUAL: list[tuple[str, re.Pattern[str]]] = [
    ("aadhaar_like", re.compile(r"\d{4}[ -]?\d{4}[ -]?\d{4}")),
    ("pan_like", re.compile(r"[A-Z]{5}\d{4}[A-Z]", re.I)),
    ("long_digits", re.compile(r"\d{9,}")),
    ("grouped_digits", re.compile(r"(?:\d[ -]?){12,}")),
    ("labelled_account", re.compile(ACCOUNT_LABEL + r"[A-Za-z]{0,4}[/-]?\d[\d /-]{3,28}\d", re.I)),
]


@dataclass(frozen=True)
class MaskedText:
    text: str
    masking_version: str
    counts: dict[str, int] = field(default_factory=dict)  # token kind -> number of distinct tokens; no values


class Masker:
    """One instance per document so the same identifier gets the same token on every page."""

    def __init__(self) -> None:
        self._tokens: dict[tuple[str, str], str] = {}  # in memory only, never exposed or persisted

    def _token(self, kind: str, raw: str) -> str:
        key = (kind, re.sub(r"[^A-Za-z0-9]", "", raw).upper())
        if key not in self._tokens:
            n = sum(1 for k in self._tokens if k[0] == kind) + 1
            self._tokens[key] = f"[{kind}_{n}]"
        return self._tokens[key]

    def mask(self, text: str) -> MaskedText:
        t = normalise(text)
        for kind, rx, min_digits in _MASK_RULES:
            def repl(m: re.Match[str], kind=kind, min_digits=min_digits) -> str:
                whole = m.group(0)
                s, e = (m.start("v") - m.start(), m.end("v") - m.start()) if "v" in rx.groupindex else (0, len(whole))
                if sum(c.isdigit() for c in whole[s:e]) < min_digits and kind != "PAN":
                    return whole
                return whole[:s] + self._token(kind, whole[s:e]) + whole[e:]

            t = rx.sub(repl, t)
        for name, rx in _RESIDUAL:
            if rx.search(t):
                raise MaskingError(f"residual {name} pattern after masking")
        counts: dict[str, int] = {}
        for kind, _ in self._tokens:
            counts[kind] = counts.get(kind, 0) + 1
        return MaskedText(t, MASKING_VERSION, counts)


def mask(text: str) -> MaskedText:
    return Masker().mask(text)
