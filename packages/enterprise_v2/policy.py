"""Strict, environment-configurable preliminary observation validation policy.

This policy controls only the local V2 entry gate. Source-specific policies,
provenance verification, probabilistic matching and the final publication
approval remain separate enterprise implementation requirements.
"""
from __future__ import annotations

import os
from collections.abc import Mapping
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
    def from_environment(
        cls,
        environ: Mapping[str, str] | None = None,
    ) -> "ValidationPolicy":
        """Reject invalid configuration rather than silently relaxing gates."""
        env = os.environ if environ is None else environ
        evidence = env.get("V2_REQUIRE_EVIDENCE_URL", "true").strip().lower()
        if evidence not in {"true", "false"}:
            raise ValueError("V2_REQUIRE_EVIDENCE_URL must be true or false")
        try:
            return cls(
                max_age_days=int(env.get("V2_MAX_AGE_DAYS", "90")),
                max_future_skew_seconds=int(env.get("V2_MAX_FUTURE_SKEW_SECONDS", "300")),
                min_confidence=float(env.get("V2_MIN_CONFIDENCE", "0.8")),
                require_evidence_url=evidence == "true",
            )
        except (TypeError, ValueError) as exc:
            raise ValueError("Invalid V2 validation policy configuration") from exc
