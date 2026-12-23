from __future__ import annotations

import logging
import re
from typing import Any

# Patterns that must never appear in application logs or be forwarded raw to external LLMs.
_PII_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\b[2-9]\d{3}\s?\d{4}\s?\d{4}\b"), "[REDACTED_ID_NUMBER]"),  # Aadhaar-like 12 digits
    (re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"), "[REDACTED_PAN]"),
    (re.compile(r"\b(?:\+91[\s-]?)?[6-9]\d{9}\b"), "[REDACTED_PHONE]"),
    (re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"), "[REDACTED_EMAIL]"),
    (re.compile(r"\b\d{9,18}\b"), "[REDACTED_ACCOUNT_NUM]"),
]

_SENSITIVE_KEYS = {
    "password",
    "password_hash",
    "hashed_password",
    "secret",
    "token",
    "access_token",
    "refresh_token",
    "api_key",
    "authorization",
    "otp",
    "pin",
    "aadhaar",
    "aadhaar_number",
    "pan",
    "bank_account",
}


def redact_pii(text: str) -> str:
    """Redact potential sensitive personal identifiers before logging or external LLM calls."""
    if not text:
        return text
    sanitized = text
    for pattern, replacement in _PII_PATTERNS:
        sanitized = pattern.sub(replacement, sanitized)
    return sanitized


def redact_dict(data: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of a dict with sensitive keys redacted."""
    clean: dict[str, Any] = {}
    for k, v in data.items():
        if k.lower() in _SENSITIVE_KEYS:
            clean[k] = "[REDACTED]"
        elif isinstance(v, str):
            clean[k] = redact_pii(v)
        elif isinstance(v, dict):
            clean[k] = redact_dict(v)
        else:
            clean[k] = v
    return clean


class PrivacyLogFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = redact_pii(record.msg)
        return True


def configure_logging(debug: bool = False) -> logging.Logger:
    level = logging.DEBUG if debug else logging.INFO
    root = logging.getLogger("janmitra")
    if not root.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        handler.addFilter(PrivacyLogFilter())
        root.addHandler(handler)
    root.setLevel(level)
    return root


logger = configure_logging()
