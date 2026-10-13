"""High-risk fields (A10): amount, due date, bank details. One explicit confirm each; never bulk."""

# Defence in depth: the schema owner's list (extraction_core.schema.HIGH_RISK_KEYS) UNION a substring match,
# so a newly added bank/amount field is high-risk even if the schema list is not updated.
_HIGH_RISK_PARTS = ("amount", "due_date", "ifsc", "account", "beneficiary", "payee", "bank")


def _schema_keys():
    try:
        from extraction_core.schema import HIGH_RISK_KEYS

        return set(HIGH_RISK_KEYS)
    except ImportError:
        return set()


def is_high_risk(field_key):
    key = field_key.lower()
    return key in _schema_keys() or any(part in key for part in _HIGH_RISK_PARTS)
