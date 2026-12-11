"""Small deterministic circuit-breaker state machine for transport adapters."""

from dataclasses import dataclass
from enum import StrEnum
from math import isfinite
from threading import Lock
from dataclasses import field


class CircuitState(StrEnum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


@dataclass
class CircuitBreaker:
    failure_threshold: int = 5
    recovery_timeout_seconds: float = 30.0
    state: CircuitState = CircuitState.CLOSED
    failures: int = 0
    opened_at: float | None = None
    _probe_in_flight: bool = field(default=False, init=False, repr=False)
    _lock: Lock = field(default_factory=Lock, init=False, repr=False)

    def __post_init__(self) -> None:
        if (
            self.failure_threshold < 1
            or not isfinite(self.recovery_timeout_seconds)
            or self.recovery_timeout_seconds < 0
        ):
            raise ValueError("Circuit breaker thresholds must be positive")

    def allow_request(self, now: float) -> bool:
        if not isfinite(now):
            raise ValueError("now must be finite")
        with self._lock:
            if (
                self.state is CircuitState.OPEN
                and self.opened_at is not None
                and now - self.opened_at >= self.recovery_timeout_seconds
            ):
                self.state = CircuitState.HALF_OPEN
            if self.state is CircuitState.HALF_OPEN:
                if self._probe_in_flight:
                    return False
                self._probe_in_flight = True
                return True
            return self.state is CircuitState.CLOSED

    def record_success(self) -> None:
        with self._lock:
            self.state, self.failures, self.opened_at = CircuitState.CLOSED, 0, None
            self._probe_in_flight = False

    def record_failure(self, now: float) -> None:
        if not isfinite(now):
            raise ValueError("now must be finite")
        with self._lock:
            if self.state is CircuitState.HALF_OPEN:
                self.state, self.opened_at = CircuitState.OPEN, now
                self._probe_in_flight = False
                return
            self.failures += 1
            if self.failures >= self.failure_threshold:
                self.state, self.opened_at = CircuitState.OPEN, now
