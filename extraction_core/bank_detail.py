"""Deterministic bank-detail extraction and change detection. The model never decides any of this (THR-016)."""
import hashlib
import re

from .masking import ACCOUNT_LABEL, LABELLED_ACCOUNT
from .schema import BANK_KEYS
from .types import FieldResult

_IFSC = re.compile(r"(?<![A-Za-z0-9])[A-Z]{4}0[A-Z0-9]{6}(?![A-Za-z0-9])")
_MASKED_ACCT = re.compile(ACCOUNT_LABEL + r"\[ACCT_\d+\]", re.I)


def _line(text: str, needle: str) -> str:
    return next((ln.strip() for ln in text.splitlines() if needle in ln), needle)


def extract_ifsc(masked_pages: list[str]) -> FieldResult:
    hits = [(i, m.group(0)) for i, t in enumerate(masked_pages, 1) for m in _IFSC.finditer(t)]
    if not hits:
        return FieldResult("ifsc", None, None, None, None, "not_read", ("not_found",))
    page, code = hits[0]
    flags = ("multiple_values",) if len({c for _, c in hits}) > 1 else ()
    return FieldResult("ifsc", code, None, page, _line(masked_pages[page - 1], code), "flagged" if flags else "unverified", flags)


def extract_account_last4(norm_raw_pages: list[str], masked_pages: list[str]) -> FieldResult:
    """Last 4 digits come from the RAW (normalised) text, in code. The quote comes from the masked page."""
    found = []
    for i, raw in enumerate(norm_raw_pages, 1):
        for m in LABELLED_ACCOUNT.finditer(raw):
            if "folio" not in m.group(0).lower():
                found.append((i, re.sub(r"\D", "", m["v"])[-4:]))
    if not found:
        return FieldResult("beneficiary_account_last4", None, None, None, None, "not_read", ("not_found",))
    page, last4 = found[0]  # ponytail: first labelled account wins; a second distinct one is flagged, not resolved
    flags = ["multiple_accounts"] if len({v for _, v in found}) > 1 else []
    q = _MASKED_ACCT.search(masked_pages[page - 1])
    if not q:
        flags.append("quote_not_found")
    return FieldResult("beneficiary_account_last4", last4, None, page, q.group(0).strip() if q else None,
                       "flagged" if flags else "unverified", tuple(flags))


def _norm(key: str, v: str) -> str:
    if key == "payee_name":
        return " ".join(re.sub(r"[^\w]+", " ", v.casefold()).split())
    if key == "beneficiary_account_last4":
        return re.sub(r"\D", "", v)
    return v.strip().upper()


def fingerprint(key: str, value: str) -> str:
    """What an app may store instead of the plaintext value (prior_confirmed['<key>_sha256'])."""
    return hashlib.sha256(f"{key}:{_norm(key, value)}".encode()).hexdigest()


def apply_bank_checks(fields: dict[str, FieldResult], prior: dict[str, str] | None) -> dict[str, FieldResult]:
    """Flag bank fields when they differ from the prior confirmed notice, or when there is no prior to compare."""
    from .validators import with_flags

    prior = prior or {}
    changed = known = False
    for k in BANK_KEYS:
        cur = fields[k].value
        old_hash = prior.get(f"{k}_sha256") or (fingerprint(k, prior[k]) if prior.get(k) else None)
        if old_hash is None:
            continue
        known = True
        if cur is not None and fingerprint(k, cur) != old_hash:
            changed = True
    flag = "bank_details_changed" if changed else (None if known else "no_prior_bank_details")
    if not flag:
        return fields
    return {k: with_flags(f, (flag,)) if k in BANK_KEYS else f for k, f in fields.items()}
