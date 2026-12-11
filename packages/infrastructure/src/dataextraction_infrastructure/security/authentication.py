"""Provider-neutral validation of already-decoded identity claims."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass


class AuthenticationError(ValueError):
    """Raised when required identity claims are absent or invalid."""


@dataclass(frozen=True)
class IdentityClaims:
    subject: str
    issuer: str
    audience: str
    expires_at: int


def validate_claims(claims: Mapping[str, object], *, issuer: str, audience: str, now: int) -> IdentityClaims:
    subject = claims.get("sub")
    token_issuer = claims.get("iss")
    token_audience = claims.get("aud")
    expires_at = claims.get("exp")
    if not isinstance(subject, str) or not subject or token_issuer != issuer or not isinstance(expires_at, int) or expires_at <= now:
        raise AuthenticationError("Identity claims are invalid or expired")
    audiences: Sequence[object] = token_audience if isinstance(token_audience, (list, tuple)) else (token_audience,)
    if audience not in audiences:
        raise AuthenticationError("Identity audience is invalid")
    return IdentityClaims(subject, issuer, audience, expires_at)
