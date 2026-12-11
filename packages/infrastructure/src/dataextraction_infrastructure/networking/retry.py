"""Deterministic retry policy calculations; transport adapters perform sleeping."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 3
    initial_delay_seconds: float = 0.25
    max_delay_seconds: float = 30.0
    backoff_multiplier: float = 2.0

    def __post_init__(self) -> None:
        if self.max_attempts < 1 or any(
            not isfinite(value) or value < 0 for value in (self.initial_delay_seconds, self.max_delay_seconds)
        ):
            raise ValueError("Retry policy values must be non-negative and max_attempts must be positive")
        if not isfinite(self.backoff_multiplier) or self.backoff_multiplier < 1:
            raise ValueError("backoff_multiplier must be at least 1")

    def delay_for_retry(self, retry_number: int) -> float:
        if retry_number < 1 or retry_number >= self.max_attempts:
            raise ValueError("retry_number must be within the configured attempts")
        try:
            delay = self.initial_delay_seconds * self.backoff_multiplier ** (retry_number - 1)
        except OverflowError:
            delay = self.max_delay_seconds
        return min(self.max_delay_seconds, delay)


def is_retryable_status(status_code: int) -> bool:
    return status_code in {408, 425, 429} or 500 <= status_code <= 599
