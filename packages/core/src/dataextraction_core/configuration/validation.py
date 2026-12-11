"""Fail-closed configuration checks without exposing secret values."""
from urllib.parse import urlsplit

from ..exceptions import ConfigurationError
from .settings import Environment, Settings


def validate_settings(settings: Settings) -> Settings:
    for name in (
        "database_dsn", "temporal_address", "temporal_namespace",
        "object_store_bucket", "aws_region", "auth_issuer", "auth_audience",
    ):
        if not getattr(settings, name).strip():
            raise ConfigurationError(f"Missing configuration: {name}")
    if not 1 <= settings.request_timeout_seconds <= 300:
        raise ConfigurationError("request_timeout_seconds must be between 1 and 300")
    if not 1 <= settings.worker_concurrency <= 1000:
        raise ConfigurationError("worker_concurrency must be between 1 and 1000")
    secured = settings.environment in (Environment.STAGING, Environment.PRODUCTION)
    for name in ("auth_issuer", "object_store_endpoint"):
        value = getattr(settings, name)
        if value is None and name == "object_store_endpoint":
            continue
        try:
            parsed = urlsplit(value)
            valid = (
                parsed.scheme in ("https",) if secured
                else parsed.scheme in ("http", "https")
            )
            if not valid or not parsed.hostname or parsed.username is not None or parsed.password is not None:
                raise ValueError
            if parsed.query or parsed.fragment:
                raise ValueError
            if parsed.port is not None and not 1 <= parsed.port <= 65535:
                raise ValueError
        except ValueError:
            raise ConfigurationError(f"Invalid or insecure URL: {name}") from None
    return settings
