"""Validation for bounded worker-pool resource limits."""

from __future__ import annotations

from dataclasses import dataclass


class ResourceLimitError(ValueError):
    """Raised when a worker profile would allow unbounded execution."""


@dataclass(frozen=True, slots=True)
class ResourceLimits:
    """Per-pool admission limits loaded from deployment configuration."""

    max_concurrent_activities: int
    max_batch_size: int = 100
    memory_limit_mb: int | None = None

    def __post_init__(self) -> None:
        if not 1 <= self.max_concurrent_activities <= 1000:
            raise ResourceLimitError("max_concurrent_activities must be between 1 and 1000")
        if not 1 <= self.max_batch_size <= 100_000:
            raise ResourceLimitError("max_batch_size must be between 1 and 100000")
        if self.memory_limit_mb is not None and not 128 <= self.memory_limit_mb <= 1_048_576:
            raise ResourceLimitError("memory_limit_mb must be between 128 and 1048576")
