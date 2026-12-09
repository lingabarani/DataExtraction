"""Strict, environment-configurable preliminary observation validation policy.

This policy controls only the local V2 entry gate. Source-specific policies,
provenance verification, probabilistic matching and the final publication
approval remain separate enterprise implementation requirements.
"""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class ValidationPolicy:
    max_age_days: int = 90
    max_future_skew_seconds: int = 300
    min_confidence: float = 0.8
    require_evidence_url: bool = True

    def __post_init__(self) -> None:
        if self.max_age_days <= 0:
            raise ValueError("V2 max_age_days must be positive")
        if self.max_future_skew_seconds < 0:
            raise ValueError("V2 max_future_skew_seconds cannot be negative")
        if not 0.0 <= self.min_confidence <= 1.0:
            raise ValueError("V2 min_confidence must be between 0 and 1")

    @classmethod
    def from_environment(cls) -> "ValidationPolicy":
        """Reject invalid configuration rather than silently relaxing gates."""
        evidence = os.getenv("V2_REQUIRE_EVIDENCE_URL", "true").strip().lower()
        if evidence not in {"true", "false"}:
            raise ValueError("V2_REQUIRE_EVIDENCE_URL must be true or false")
        return cls(
            max_age_days=int(os.getenv("V2_MAX_AGE_DAYS", "90")),
            max_future_skew_seconds=int(os.getenv("V2_MAX_FUTURE_SKEW_SECONDS", "300")),
            min_confidence=float(os.getenv("V2_MIN_CONFIDENCE", "0.8")),
            require_evidence_url=evidence == "true",
        )
