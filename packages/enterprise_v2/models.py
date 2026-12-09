"""Versioned observation and stage result contracts for the V2 platform."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class Observation:
    source_id: str
    external_id: str
    company_name: str
    country: str
    domain: str | None = None
    contact_email: str | None = None
    industry: str | None = None
    evidence: dict[str, Any] = field(default_factory=dict)
    collected_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass(frozen=True)
class StageResult:
    tenant_id: str
    observation: Observation
    company_id: str
    normalized_name: str
    normalized_domain: str | None
    country: str
    industry: str | None
    contact_email: str | None
    contact_status: str
    confidence: float
    accepted: bool
    reasons: tuple[str, ...]
    content_hash: str
    stage_versions: tuple[str, ...] = (
        "discovery.v1", "enrichment.v1", "resolution.v1",
        "contact.v1", "validation.v1", "master.v1", "serving.v1",
    )
