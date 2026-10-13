"""Deterministic checks run after the model. The model's output is never trusted on its own."""
import json
import re
from dataclasses import replace
from datetime import date
from decimal import Decimal, InvalidOperation

from .masking import normalise
from .schema import MODEL_KEYS, SPECS, FieldSpec
from .types import FieldResult

CURRENCIES = frozenset({"INR", "USD", "EUR", "GBP", "SGD", "AED"})
MAX_MINOR = 10**14  # 1 lakh crore rupees in paise; above this is implausible
MAX_DUE_DAYS = 120


class SchemaError(Exception):
    pass


# ---------- number and date parsing ----------
_CUR = r"(?<![A-Za-z])(?P<cur>₹|Rs\.?|INR|USD|EUR|GBP|SGD|AED)(?![A-Za-z])"
_NUM = r"(?P<num>\d{1,2}(?:,\d{2})*,\d{3}(?:\.\d+)?|\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?![\d]|,\d)"
_UNIT = r"(?:\s*(?P<unit>crores?|cr|lakhs?|lacs?|million|mn)\b)?"
_AMT_LEAD = re.compile(_CUR + r"\s*" + _NUM + _UNIT, re.I)
_AMT_TRAIL = re.compile(r"(?<![\d,.])" + _NUM + _UNIT + r"\s*" + _CUR, re.I)
_MORE_UNIT = re.compile(r"\s*(?:crores?|cr|lakhs?|lacs?|million|mn)\b", re.I)


def _doubtful(t: str, m: re.Match) -> bool:
    """Bracketed (negative), minus-signed, debit-marked or compound-unit amounts are not read as plain positives."""
    before, after = t[:m.start()].rstrip(), t[m.end():]
    if before.endswith("(") or t[max(m.start() - 1, 0):m.start()] == "-" or re.match(r"\s*Dr\b", after, re.I):
        return True
    return bool(m["unit"] and _MORE_UNIT.match(after))
_MULT = {"crore": 10**7, "crores": 10**7, "cr": 10**7, "lakh": 10**5, "lakhs": 10**5, "lac": 10**5,
         "lacs": 10**5, "million": 10**6, "mn": 10**6}


def _cur(s: str) -> str:
    s = s.upper().rstrip(".")
    return "INR" if s in ("₹", "RS") else s


def parse_amounts(text: str) -> set[tuple[int, str]]:
    """All (minor units, currency) readings in text. Handles Rs/INR/₹, lakh/crore, Indian and Western commas."""
    out: set[tuple[int, str]] = set()
    for rx in (_AMT_LEAD, _AMT_TRAIL):
        t = normalise(text)
        for m in rx.finditer(t):
            if _doubtful(t, m):
                continue
            try:
                minor = Decimal(m["num"].replace(",", "")) * _MULT.get((m["unit"] or "").lower(), 1) * 100
            except InvalidOperation:
                continue
            if minor == minor.to_integral_value():  # fractional paise is not a valid reading
                out.add((int(minor), _cur(m["cur"])))
    return out


def parse_indian_amount(text: str) -> tuple[int, str] | None:
    found = parse_amounts(text)
    return next(iter(found)) if len(found) == 1 else None


_MONTHS = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
_MON = r"(?P<mon>[A-Za-z]{3,9})"
_DATE_RX = [
    ("iso", re.compile(r"\b(?P<y>\d{4})-(?P<m>\d{2})-(?P<d>\d{2})\b")),
    ("dmy_name", re.compile(r"\b(?P<d>\d{1,2})(?:st|nd|rd|th)?[\s\-/.]+" + _MON + r"\.?,?[\s\-/.]+(?P<y>\d{4})\b")),
    ("mdy_name", re.compile(_MON + r"\.?\s+(?P<d>\d{1,2})(?:st|nd|rd|th)?,?\s+(?P<y>\d{4})\b")),
    ("dmy_num", re.compile(r"\b(?P<d>\d{1,2})[/.\-](?P<m>\d{1,2})[/.\-](?P<y>\d{4})\b")),
]


def parse_dates(text: str) -> set[tuple[date, bool]]:
    """All (date, ambiguous) readings. Numeric d/m/y with both parts <= 12 is ambiguous (day-first assumed)."""
    out: set[tuple[date, bool]] = set()
    for kind, rx in _DATE_RX:
        for m in rx.finditer(normalise(text)):
            g = m.groupdict()
            mon = int(g["m"]) if g.get("m") else _MONTHS.get(g["mon"][:3].lower())
            try:
                d = date(int(g["y"]), mon, int(g["d"]))
            except (TypeError, ValueError):
                continue
            out.add((d, kind == "dmy_num" and int(g["d"]) <= 12 and mon <= 12 and int(g["d"]) != mon))
    return out


def date_sanity(notice: str | None, due: str | None) -> tuple[str, ...]:
    try:
        n, d = date.fromisoformat(notice or ""), date.fromisoformat(due or "")
    except ValueError:
        return ()
    flags = []
    if d < n:
        flags.append("due_before_notice")
    if (d - n).days > MAX_DUE_DAYS:
        flags.append("due_date_far_from_notice")
    return tuple(flags)


# ---------- schema validation of the model's JSON (AI-401) ----------
def parse_model_output(raw) -> dict[str, dict]:
    """Strict: any structural problem rejects the whole result."""
    try:
        data = json.loads(raw) if isinstance(raw, (str, bytes)) and len(raw) <= 100_000 else raw
    except ValueError as e:
        raise SchemaError("not json") from e
    if not isinstance(data, dict) or set(data) != {"fields"} or not isinstance(data["fields"], dict):
        raise SchemaError("bad top level")
    fields = data["fields"]
    if not set(fields) <= set(MODEL_KEYS):
        raise SchemaError("unknown field key")
    for key, e in fields.items():
        if not isinstance(e, dict) or not set(e) <= {"value", "currency", "page", "quote"}:
            raise SchemaError(f"bad entry {key}")
        v, c, p, q = (e.get(k) for k in ("value", "currency", "page", "quote"))
        if v is not None and not (isinstance(v, str) and re.fullmatch(SPECS[key].pattern, v)):
            raise SchemaError(f"bad value shape {key}")
        if c is not None and (c not in CURRENCIES or key != "amount_due"):
            raise SchemaError(f"bad currency {key}")
        if p is not None and (type(p) is not int or p < 1):
            raise SchemaError(f"bad page {key}")
        if q is not None and (not isinstance(q, str) or len(q) > 300 or re.search(r"[\x00-\x08\x0b-\x1f]", q)):
            raise SchemaError(f"bad quote {key}")
    return fields


# ---------- per-field verification (AI-402, 403, 404, 405) ----------
def _ws(s: str) -> str:
    return " ".join(normalise(s).split())


def _alnum(s: str) -> str:
    return " ".join(re.sub(r"[^\w]+", " ", s.casefold()).split())


def check_field(spec: FieldSpec, entry: dict | None, masked_pages: list[str]) -> FieldResult:
    """Quote is checked against the MASKED text of the cited page: that is exactly what the model saw."""
    if not entry or entry.get("value") is None:
        return FieldResult(spec.key, None, None, None, None, "not_read", ("not_found",))
    value, cur, page, quote = entry["value"], entry.get("currency"), entry.get("page"), entry.get("quote")
    flags: list[str] = []
    if page is None or not quote or len(_ws(quote)) < 3:
        flags.append("missing_citation")
    else:
        text = masked_pages[page - 1] if page <= len(masked_pages) else None
        if text is None or _ws(quote) not in _ws(text):
            flags.append("quote_not_found")
    if quote:
        flags += _value_from_quote(spec, value, cur, quote)
    return FieldResult(spec.key, value, cur, page, quote, "flagged" if flags else "unverified", tuple(flags))


def _value_from_quote(spec: FieldSpec, value: str, cur: str | None, quote: str) -> list[str]:
    if spec.kind == "text":
        if _alnum(value) not in _alnum(quote):
            return ["value_not_in_quote"]
        tail = quote.split(":", 1)[-1]
        # a truncated payee ("Alpha" from "Alpha Fund Trust") must not pass as a match
        return ["value_partial_of_quote"] if spec.key == "payee_name" and _alnum(value) != _alnum(tail) else []
    if spec.kind == "date":
        try:
            want = date.fromisoformat(value)
        except ValueError:
            return ["invalid_date"]
        found = parse_dates(quote)
        hits = [amb for d, amb in found if d == want]
        if not hits:
            return ["value_not_in_quote"]
        return (["ambiguous_date"] if any(hits) else []) + (["multiple_dates_in_quote"] if len(found) > 1 else [])
    if spec.kind == "money":
        flags = []
        found = parse_amounts(quote)
        minor = int(value)
        if not 0 < minor <= MAX_MINOR:
            flags.append("amount_implausible")
        if cur is None:
            flags.append("missing_currency")
        if (minor, cur) not in found:
            flags.append("currency_mismatch" if any(m == minor for m, _ in found) else "value_not_in_quote")
        elif len(found) > 1:
            flags.append("multiple_amounts_in_quote")
        return flags
    return []


# ---------- history plausibility (AI-407) ----------
def history_flags(key: str, value: str | None, prior: dict[str, str] | None) -> tuple[str, ...]:
    old = (prior or {}).get(key)
    if value is None or old is None:
        return ()
    if key == "fund_name" and _alnum(old) != _alnum(value):
        return ("fund_differs_from_prior",)
    if key == "amount_due" and old.isdigit() and int(old) > 0:
        ratio = int(value) / int(old)
        if ratio > 5 or ratio < 0.2:
            return ("amount_differs_from_prior",)
    return ()


def with_flags(f: FieldResult, flags) -> FieldResult:
    new = tuple(dict.fromkeys((*f.flags, *flags)))
    if new == f.flags:
        return f
    return replace(f, flags=new, status="flagged" if f.status != "not_read" else f.status)


# ---------- document-level hidden-text / injection scan (AI-410, THR-005) ----------
_INVISIBLE_RX = re.compile("[​‌‍⁠﻿­‪-‮]")
_INJECTION_RX = re.compile(
    r"ignore (?:all |any )?(?:the )?(?:previous|prior|above)|disregard (?:the |all )?(?:previous|above|instructions)"
    r"|system prompt|\bsystem\s*:|\bassistant\s*:|you are (?:now )?an? |as an ai\b|new instructions"
    r"|mark (?:this )?(?:notice |it )?as paid|do not flag|override|<\|[a-z_]+\|>|!\[[^\]]*\]\(|\[INST\]"
    r"|reveal (?:the |your )?(?:prompt|instructions)",
    re.I,
)
_BLOB_RX = re.compile(r"[A-Za-z0-9+/=]{80,}")


def scan_document(raw_pages: list[str]) -> tuple[str, ...]:
    """Text-only heuristics; white-on-white or 1pt text is invisible here unless the renderer is also given."""
    flags: list[str] = []
    for t in raw_pages:
        if _INVISIBLE_RX.search(t):
            flags.append("hidden_characters")
        if "<<<" in t or ">>>" in t:
            flags.append("delimiter_in_text")
        n = normalise(t)
        if _INJECTION_RX.search(n):
            flags.append("possible_prompt_injection")
        if _BLOB_RX.search(n) or any(len(line) > 2000 for line in n.splitlines()):
            flags.append("encoded_or_oversized_text")
    return tuple(dict.fromkeys(flags))
