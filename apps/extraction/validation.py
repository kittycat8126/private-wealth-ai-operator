"""Server-side validation of human edits, per field type. ASCII only: Unicode digits are rejected (F8)."""
import datetime
import re
import unicodedata


class InvalidReview(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


_MONEY = re.compile(r"[0-9]{1,15}")
_LAST4 = re.compile(r"[0-9]{4}")
_IFSC = re.compile(r"[A-Z]{4}0[A-Z0-9]{6}")
_CURRENCY = re.compile(r"[A-Z]{3}")
MAX_AMOUNT_PAISE = 10**14  # INR 1 trillion; a sanity bound, not a business rule
MIN_DATE, MAX_DATE = datetime.date(2000, 1, 1), datetime.date(2100, 12, 31)


def _kind(key):
    key = key.lower()
    if "amount" in key:
        return "money"
    if key.endswith("last4"):
        return "last4"
    if "ifsc" in key:
        return "ifsc"
    if key.endswith("date"):
        return "date"
    return "text"


def validate_edit(field_key, value, currency=""):
    """Returns the cleaned (value, currency) or raises InvalidReview with a closed reason code."""
    value, currency = (value or "").strip(), (currency or "").strip().upper()
    if currency and not _CURRENCY.fullmatch(currency):
        raise InvalidReview("bad_currency")
    kind = _kind(field_key)
    if kind == "ifsc":
        value = value.upper()
    if not value or len(value) > 500:
        raise InvalidReview("bad_value")
    if kind == "money":
        if not _MONEY.fullmatch(value):
            raise InvalidReview("amount_must_be_integer_paise")
        if not 0 < int(value) <= MAX_AMOUNT_PAISE:
            raise InvalidReview("amount_out_of_range")
    elif kind == "last4":
        if not _LAST4.fullmatch(value):
            raise InvalidReview("bad_last4")
    elif kind == "ifsc":
        if not _IFSC.fullmatch(value):
            raise InvalidReview("bad_ifsc")
    elif kind == "date":
        try:
            parsed = datetime.date.fromisoformat(value) if value.isascii() and len(value) == 10 else None
        except ValueError:
            parsed = None
        if parsed is None or not MIN_DATE <= parsed <= MAX_DATE:
            raise InvalidReview("bad_date")
    elif any(unicodedata.category(c) in ("Cc", "Cf") for c in value):
        raise InvalidReview("bad_value")
    return value, currency
