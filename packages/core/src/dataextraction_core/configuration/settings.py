"""Typed, immutable configuration for the target platform."""
from dataclasses import dataclass, field
from enum import StrEnum


class Environment(StrEnum):
    DEVELOPMENT = "development"
    TESTING = "testing"
    STAGING = "staging"
    PRODUCTION = "production"


@dataclass(frozen=True, slots=True)
class Settings:
    environment: Environment
    database_dsn: str = field(repr=False)
    temporal_address: str
    temporal_namespace: str
    object_store_bucket: str
    object_store_endpoint: str | None
    aws_region: str
    request_timeout_seconds: int
    worker_concurrency: int
    auth_issuer: str
    auth_audience: str
