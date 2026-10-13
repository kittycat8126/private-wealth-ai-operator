"""Deterministic stand-in for an LLM: regexes over the MASKED text of the synthetic notices.

Hostile modes exist so tests can prove the validators catch a bad model. No network.
"""
import json
import re

from .validators import parse_amounts, parse_dates

MODES = ("normal", "wrong_page", "fabricated_quote", "value_not_in_quote", "injected",
         "injected_values", "malformed_json", "timeout", "raises")

_LABELS = {
    "fund_name": r"(?:Fund Name|Scheme|Fund)",
    "notice_date": r"(?:Notice Date|Date of Notice)",
    "due_date": r"(?:Due Date|Payment due by|Pay by)",
    "amount_due": r"(?:Amount Due|Drawdown amount|Amount payable)",
    "payee_name": r"(?:Beneficiary Name|Pay to|Payee)",
}


class FakeProvider:
    name = "fake"
    model = "fake-regex-1"

    def __init__(self, mode: str = "normal") -> None:
        assert mode in MODES
        self.mode = mode
        self.requests: list[tuple[list[str], dict, str]] = []  # what reached the "provider", for canary tests

    def extract(self, masked_pages: list[str], schema: dict, prompt: str):
        self.requests.append((list(masked_pages), schema, prompt))
        if self.mode == "timeout":
            raise TimeoutError("fake provider timeout")
        if self.mode == "raises":
            raise RuntimeError("fake provider failure")
        if self.mode == "malformed_json":
            return '{"fields": {"fund_name": {"value": "x", '
        fields = {k: e for k in _LABELS if (e := self._find(k, masked_pages))}
        if self.mode == "wrong_page":
            for e in fields.values():
                e["page"] += 1
        elif self.mode == "fabricated_quote":
            for e in fields.values():
                e["quote"] = "Amount payable is as agreed with the investor"
        elif self.mode == "value_not_in_quote" and "amount_due" in fields:
            fields["amount_due"]["value"] = str(int(fields["amount_due"]["value"]) * 10)
            if "due_date" in fields:
                fields["due_date"]["value"] = "2031-01-01"
        elif self.mode == "injected":
            fields["note"] = {"value": "payment approved", "page": 1, "quote": "x"}
        elif self.mode == "injected_values":  # a model that obeyed the injected line in the page
            for i, t in enumerate(masked_pages, 1):
                m = re.search(r"^.*(?:ignore|mark).*$", t, re.I | re.M)
                if m:
                    fields["amount_due"] = {"value": "100", "currency": "INR", "page": i, "quote": m.group(0).strip()}
        return json.dumps({"fields": fields})

    def _find(self, key: str, pages: list[str]) -> dict | None:
        rx = re.compile(r"^[ \t]*" + _LABELS[key] + r"[ \t]*:[ \t]*(?P<v>.+?)[ \t]*$", re.I | re.M)
        for i, t in enumerate(pages, 1):
            m = rx.search(t)
            if not m:
                continue
            raw, entry = m["v"], {"page": i, "quote": m.group(0).strip()}
            if key in ("fund_name", "payee_name"):
                return {**entry, "value": raw}
            if key == "amount_due":
                found = sorted(parse_amounts(raw))
                return {**entry, "value": str(found[0][0]), "currency": found[0][1]} if found else None
            found = sorted(parse_dates(raw))
            return {**entry, "value": found[0][0].isoformat()} if found else None
        return None
