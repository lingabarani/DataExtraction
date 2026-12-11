"""Syntactic URL and resolved-IP checks for outbound HTTP adapters."""

from collections.abc import Iterable
from ipaddress import ip_address
from urllib.parse import urlsplit


class UnsafeUrlError(ValueError):
    """Raised when a URL violates the outbound transport boundary."""


def validate_http_url(value: str) -> str:
    """Validate URL syntax; callers must also validate each resolved address and redirect."""
    if not value or any(character.isspace() or ord(character) < 32 for character in value) or "\\" in value:
        raise UnsafeUrlError("Invalid HTTP URL")
    try:
        parsed = urlsplit(value)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError:
        raise UnsafeUrlError("Invalid HTTP URL") from None
    if (
        parsed.scheme not in {"http", "https"}
        or not hostname
        or parsed.username is not None
        or parsed.password is not None
    ):
        raise UnsafeUrlError("Only credential-free HTTP(S) URLs are allowed")
    if port is not None and port < 1:
        raise UnsafeUrlError("Invalid HTTP port")
    normalized_host = hostname.rstrip(".").lower()
    if normalized_host == "localhost" or normalized_host.endswith((".localhost", ".local")):
        raise UnsafeUrlError("Local destinations are not allowed")
    try:
        address = ip_address(hostname)
    except ValueError:
        labels = normalized_host.split(".")
        if all(label.isdigit() for label in labels) or any(label.startswith("0x") for label in labels):
            raise UnsafeUrlError("Ambiguous numeric destinations are not allowed") from None
        return value
    if not address.is_global:
        raise UnsafeUrlError("Private or local destinations are not allowed")
    return value


def validate_resolved_addresses(addresses: Iterable[str]) -> tuple[str, ...]:
    """Reject any non-public DNS answer before an adapter connects to a pinned IP."""
    result = tuple(addresses)
    if not result:
        raise UnsafeUrlError("No resolved destination addresses")
    for value in result:
        try:
            address = ip_address(value)
        except ValueError:
            raise UnsafeUrlError("Invalid resolved destination address") from None
        if not address.is_global:
            raise UnsafeUrlError("Private or local resolved destination")
    return result
