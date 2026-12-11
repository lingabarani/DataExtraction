"""Configuration-backed secret access; providers must not log returned values."""

import os
from collections.abc import Mapping
from dataclasses import dataclass


class SecretConfigurationError(ValueError):
    """Raised when a required secret is missing or empty."""


@dataclass(frozen=True)
class EnvironmentSecretProvider:
    environ: Mapping[str, str] | None = None

    def _values(self) -> Mapping[str, str]:
        return os.environ if self.environ is None else self.environ

    def get_optional(self, name: str) -> str | None:
        value = self._values().get(name)
        return value if value else None

    def get_required(self, name: str) -> str:
        value = self.get_optional(name)
        if value is None:
            raise SecretConfigurationError(f"Required secret is missing: {name}")
        return value
