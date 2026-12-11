"""Explicit scope checks; provider-specific role mapping stays outside infrastructure."""

from collections.abc import Collection


class AuthorizationError(PermissionError):
    """Raised when a principal lacks a required scope."""


def require_scopes(granted: Collection[str], required: Collection[str]) -> None:
    missing = sorted(set(required) - set(granted))
    if missing:
        raise AuthorizationError("Missing required authorization scope")
