"""Bounded token-bucket admission control; callers decide how to wait."""

from dataclasses import dataclass, field
from math import isfinite
from threading import Lock


@dataclass
class TokenBucket:
    capacity: int
    refill_per_second: float
    _tokens: float = field(init=False)
    _updated_at: float | None = field(default=None, init=False)
    _lock: Lock = field(default_factory=Lock, init=False, repr=False)

    def __post_init__(self) -> None:
        if self.capacity < 1 or not isfinite(self.refill_per_second) or self.refill_per_second <= 0:
            raise ValueError("capacity must be positive and refill_per_second must be positive")
        self._tokens = float(self.capacity)

    def try_acquire(self, now: float, tokens: int = 1) -> bool:
        if tokens < 1 or tokens > self.capacity:
            raise ValueError("tokens must be within bucket capacity")
        if not isfinite(now):
            raise ValueError("now must be finite")
        with self._lock:
            if self._updated_at is not None:
                if now < self._updated_at:
                    raise ValueError("now must be monotonic")
                self._tokens = min(self.capacity, self._tokens + (now - self._updated_at) * self.refill_per_second)
            self._updated_at = now
            if self._tokens < tokens:
                return False
            self._tokens -= tokens
            return True
