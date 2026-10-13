"""Mask Aadhaar, PAN, account/folio and long digit runs before any provider call (D-019).

Method: normalise first (NFKC, invisible characters removed, dash variants and Cyrillic/Greek lookalike letters
folded), join all pages (so digit groups split across a page break are still one number), then mask:
  1. labelled account/folio values,  2. PAN (also with separators),
  3. any chain of digit groups joined by short non-alphanumeric separators, by TOTAL digit count.
Dates and comma-grouped amounts are left alone. A residual scan, written separately and deliberately stricter,
runs on the result; any hit raises MaskingError (fail-closed). There is no unmask(): token values are not kept.
ponytail: regex only, no checksum and no spelled-out digits; OCR letter-for-digit swaps are handled for PAN only.
"""
import re
import unicodedata
from dataclasses import dataclass, field

from .types import MaskingError

MASKING_VERSION = "mask-2"
PAGE_BREAK = "\x0c"

_FOLD: dict[int, str | None] = dict.fromkeys(map(ord, "​‌‍⁠﻿­‎‏‪‫‬‭‮"))
_FOLD.update(dict.fromkeys(map(ord, "‐‑‒–—―−﹘﹣－"), "-"))
_FOLD[ord(PAGE_BREAK)] = "\n"
_FOLD.update({ord(a): b for a, b in zip(
    "АВСЕНКМОРТХЅІЈасеорхуіјѕΑΒΕΖΗΙΚΜΝΟΡΤΥΧοικ", "ABCEHKMOPTXSIJaceopxyijsABEZHIKMNOPTYXoik")})


def normalise(text: str) -> str:
    """NFKC, ASCII digits, invisible characters removed, dashes and lookalike letters folded, delimiters neutralised."""
    t = unicodedata.normalize("NFKC", text).translate(_FOLD)
    t = "".join(str(unicodedata.digit(c)) if c.isdecimal() and not c.isascii() else c for c in t)
    return t.replace("<<<", "‹‹‹").replace(">>>", "›››")


# Every quantifier below is bounded or linear, so there is no catastrophic backtracking (F-03).
ACCOUNT_LABEL = (
    r"(?:beneficiary[ \t]{1,3})?(?:a/c|acc(?:ou)?nt|acct|folio)"
    r"(?:[ \t]{0,3}(?:no|number|num)\b\.?)?[ \t:#\-]{0,6}"
)
# optional short letter prefix, then digits joined by at most two blanks, dots, slashes or hyphens (same line)
ACCOUNT_VALUE = r"(?P<v>[A-Za-z]{0,4}[/-]?\d(?:[ \t./-]{0,2}\d){3,})"
LABELLED_ACCOUNT = re.compile(ACCOUNT_LABEL + ACCOUNT_VALUE, re.I)

_PAN_CONTIGUOUS = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]{5}[0-9OIl]{4}[A-Za-z](?![A-Za-z0-9])", re.I)
_PAN_SEPARATED = re.compile(r"(?<![A-Za-z0-9])[A-Z]{5}[^A-Za-z0-9]{0,2}[0-9OIL]{4}[^A-Za-z0-9]{0,2}[A-Z](?![A-Za-z0-9])")

_DATE = (r"(?<![\d/.\-])(?:\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])"
         r"|(?:0?[1-9]|[12]\d|3[01])[/.\-](?:0?[1-9]|1[0-2])[/.\-]\d{4})(?!\d)")
_AMOUNT = r"(?<![\d,.])(?:\d{1,2}(?:,\d{2})*,\d{3}|\d{1,3}(?:,\d{3})+)(?:\.\d+)?(?!\d|,\d)"
_CHAIN = r"(?<!_)\d+(?:[^A-Za-z0-9]{1,4}\d+)*"
_NUMBERS = re.compile(f"(?P<keep>{_DATE}|{_AMOUNT})|(?P<chain>{_CHAIN})")

# Residual scan: independent expressions, looser separators, no exemptions except tokens, dates and grouped amounts.
_TOKEN = re.compile(r"\[[A-Z]+_\d+\]")
_R_EXEMPT = [re.compile(r"\b\d{1,4}[/.\-]\d{1,2}[/.\-]\d{2,4}\b"), re.compile(r"\b\d{1,3}(?:,\d{2,3})+(?:\.\d+)?\b")]
_RESIDUAL: list[tuple[str, re.Pattern[str]]] = [
    ("grouped_digits", re.compile(r"(?:\d[^A-Za-z0-9]{0,4}){11}\d")),
    ("long_digits", re.compile(r"\d{9,}")),
    ("pan_like", _PAN_CONTIGUOUS),
    ("pan_like_separated", re.compile(r"(?<![A-Za-z0-9])[A-Z]{5}[^A-Za-z0-9]{0,3}\d{4}[^A-Za-z0-9]{0,3}[A-Z](?![A-Za-z0-9])")),
    ("labelled_account", re.compile(r"(?:a/c|acco?u?nt|acct|folio)[^0-9\n]{0,24}\d(?:[^A-Za-z0-9]{0,3}\d){4}", re.I)),
]


@dataclass(frozen=True)
class MaskedText:
    text: str
    masking_version: str
    counts: dict[str, int] = field(default_factory=dict)  # token kind -> number of distinct tokens; no values


def _count_digits(s: str) -> int:
    return sum(c.isdigit() for c in s)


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

    def _sub(self, rx: re.Pattern[str], kind: str, text: str, min_digits: int = 0) -> str:
        def repl(m: re.Match[str]) -> str:
            whole = m.group(0)
            s, e = (m.start("v") - m.start(), m.end("v") - m.start()) if "v" in rx.groupindex else (0, len(whole))
            if _count_digits(whole[s:e]) < min_digits:
                return whole
            return self._wrap(kind, whole[s:e], whole[:s], whole[e:])
        return rx.sub(repl, text)

    def _wrap(self, kind: str, secret: str, before: str = "", after: str = "") -> str:
        # keep page breaks inside a masked span so the pages can be split again afterwards
        return before + self._token(kind, secret) + PAGE_BREAK * secret.count(PAGE_BREAK) + after

    def _numbers(self, text: str) -> str:
        def repl(m: re.Match[str]) -> str:
            if m.group("keep") is not None:
                return m.group(0)
            whole = m.group(0)
            groups = re.findall(r"\d+", whole)
            n = sum(map(len, groups))
            if n < 12 and max(map(len, groups)) < 9:
                return whole
            return self._wrap("AADHAAR" if n == 12 else "NUM", whole)
        return _NUMBERS.sub(repl, text)

    def mask_pages(self, pages: list[str]) -> list[str]:
        t = PAGE_BREAK.join(normalise(p) for p in pages)
        for rule in _MASK_RULES:
            t = rule(self, t)
        out = t.split(PAGE_BREAK)
        if len(out) != len(pages):
            raise MaskingError("page structure lost while masking")
        joined = "\n".join(out)
        for rx in _R_EXEMPT:
            joined = rx.sub(" ", _TOKEN.sub(" ", joined))
        for name, rx in _RESIDUAL:
            if rx.search(joined):
                raise MaskingError(f"residual {name} pattern after masking")
        return out

    def mask(self, text: str) -> MaskedText:
        out = self.mask_pages([text])[0]
        counts: dict[str, int] = {}
        for kind, _ in self._tokens:
            counts[kind] = counts.get(kind, 0) + 1
        return MaskedText(out, MASKING_VERSION, counts)


_MASK_RULES = [
    lambda m, t: m._sub(LABELLED_ACCOUNT, "ACCT", t, 5),
    lambda m, t: m._sub(_PAN_SEPARATED, "PAN", m._sub(_PAN_CONTIGUOUS, "PAN", t)),
    lambda m, t: m._numbers(t),
]


def mask(text: str) -> MaskedText:
    return Masker().mask(text)
