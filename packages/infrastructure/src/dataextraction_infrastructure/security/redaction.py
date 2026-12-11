"""Safe redaction helpers for structured operational data."""

from collections.abc import Mapping, Sequence
from typing import Any

REDACTED = "[REDACTED]"
_SENSITIVE = frozenset({"authorization", "cookie", "password", "secret", "token", "api_key", "apikey"})


def redact(value: Any) -> Any:
    """Return a recursively redacted copy without mutating caller-owned data."""
    if isinstance(value, Mapping):
        return {str(key): REDACTED if str(key).lower() in _SENSITIVE else redact(item) for key, item in value.items()}
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return [redact(item) for item in value]
    return value


def redact_mapping(value: Mapping[str, Any]) -> dict[str, Any]:
    return redact(value)
