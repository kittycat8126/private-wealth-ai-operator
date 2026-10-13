"""Deterministic bank-detail extraction and change detection. The model never decides any of this (THR-016).

Rule of thumb: a bank detail may never look unchanged because it became harder to read.
"""
import hashlib
import re

from .masking import ACCOUNT_LABEL, LABELLED_ACCOUNT
from .schema import BANK_KEYS
from .types import FieldResult

_IFSC = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]{4}0[A-Za-z0-9]{6}(?![A-Za-z0-9])")
_MASKED_ACCT = re.compile(ACCOUNT_LABEL + r"\[ACCT_\d+\]", re.I)


def _line(text: str, needle: str) -> str:
    return next((ln.strip() for ln in text.splitlines() if needle in ln), needle)


def extract_ifsc(masked_pages: list[str]) -> FieldResult:
    hits = [(i, m.group(0)) for i, t in enumerate(masked_pages, 1) for m in _IFSC.finditer(t)]
    if not hits:
        return FieldResult("ifsc", None, None, None, None, "not_read", ("not_found",))
    page, code = hits[0]
    flags = ("multiple_values",) if len({c.upper() for _, c in hits}) > 1 else ()
    return FieldResult("ifsc", code.upper(), None, page, _line(masked_pages[page - 1], code),
                       "flagged" if flags else "unverified", flags)


def _account_unreadable(flag: str) -> FieldResult:
    return FieldResult("beneficiary_account_last4", None, None, None, None, "not_read", ("not_found", flag))


def extract_account_last4(norm_raw_pages: list[str], masked_pages: list[str]) -> FieldResult:
    """Last 4 digits come from the RAW (normalised) text, in code. The quote comes from the masked page."""
    found = []
    for i, raw in enumerate(norm_raw_pages, 1):
        for m in LABELLED_ACCOUNT.finditer(raw):
            if "folio" not in m.group(0).lower():
                found.append((i, m["v"]))
    if not found:
        return FieldResult("beneficiary_account_last4", None, None, None, None, "not_read", ("not_found",))
    page, value = found[0]  # ponytail: first labelled account wins; a second distinct one is flagged, not resolved
    groups = re.findall(r"\d+", value)
    # One long group followed by more groups (a long number then a short group, or a date) would let trailing
    # digits steer last4, so it is treated as unreadable rather than guessed.
    if len(groups) > 1 and max(map(len, groups)) >= 9 or sum(map(len, groups)) > 20:
        return _account_unreadable("account_format_ambiguous")
    last4s = {"".join(groups)[-4:] for _, v in found for groups in [re.findall(r"\d+", v)]}
    flags = ["multiple_accounts"] if len(last4s) > 1 else []
    q = _MASKED_ACCT.search(masked_pages[page - 1])
    if not q:
        flags.append("quote_not_found")
    return FieldResult("beneficiary_account_last4", "".join(groups)[-4:], None, page,
                       q.group(0).strip() if q else None, "flagged" if flags else "unverified", tuple(flags))


def _norm(key: str, v: str) -> str:
    if key == "payee_name":  # punctuation stays significant: "A & B" and "A and B" are different payees to a reviewer
        return " ".join(v.casefold().split())
    if key == "beneficiary_account_last4":
        return re.sub(r"\D", "", v)
    return v.strip().upper()


def fingerprint(key: str, value: str) -> str:
    """What an app may store instead of the plaintext value (prior_confirmed['<key>_sha256'])."""
    return hashlib.sha256(f"{key}:{_norm(key, value)}".encode()).hexdigest()


def apply_bank_checks(fields: dict[str, FieldResult], prior: dict[str, str] | None) -> dict[str, FieldResult]:
    """Per key: changed, unreadable-but-prior-exists, or no prior to compare. Any change flags all three fields."""
    from .validators import with_flags

    prior = prior or {}
    changed, per_key = False, {k: set() for k in BANK_KEYS}
    for k in BANK_KEYS:
        cur = fields[k].value
        old_hash = prior.get(f"{k}_sha256") or (fingerprint(k, prior[k]) if prior.get(k) else None)
        if old_hash is None:
            per_key[k].add("no_prior_bank_details")
        elif cur is None:
            per_key[k].add("bank_detail_unreadable_vs_prior")
            changed = True  # cannot be shown equal, so it must not look equal
        elif fingerprint(k, cur) != old_hash:
            changed = True
    out = {}
    for k, f in fields.items():
        if k in BANK_KEYS:
            f = with_flags(f, (*(("bank_details_changed",) if changed else ()), *sorted(per_key[k])))
        out[k] = f
    return out
