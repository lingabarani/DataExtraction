"""Seven-stage deterministic processing contract.

Stage 1 accepts a source snapshot supplied by a trusted adapter; it does not
claim to crawl the internet. Stage 4 performs syntax validation only, not SMTP
verification. Stage 5 gates all canonical publication. Stage 7 serves via store.
"""

import hashlib
import json
import re
from datetime import datetime, timezone
from urllib.parse import urlsplit

from .models import Observation, StageResult
from .policy import ValidationPolicy

_EMAIL = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
_DOMAIN = re.compile(r"^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$")
_NAME_WS = re.compile(r"\s+")


def _canonical_domain(value: str | None) -> str | None:
    if not value:
        return None
    raw = value.strip().lower()
    if not raw:
        return None
    if any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in raw):
        raise ValueError("Invalid company domain")
    if "://" not in raw:
        raw = "https://" + raw
    url = urlsplit(raw)
    if url.scheme not in {"http", "https"}:
        raise ValueError("Company domain must use HTTP or HTTPS")
    host = (url.hostname or "").rstrip(".")
    if url.username or url.password or url.port not in (None, 80, 443):
        raise ValueError("Company domain must not contain credentials or a nonstandard port")
    if url.path not in {"", "/"} or url.query or url.fragment:
        raise ValueError("Company domain must not contain a path, query, or fragment")
    if not _DOMAIN.fullmatch(host):
        raise ValueError("Invalid company domain")
    return host


def _fingerprint(observation: Observation) -> str:
    payload = {
        "source_id": observation.source_id,
        "external_id": observation.external_id,
        "company_name": observation.company_name,
        "country": observation.country,
        "domain": observation.domain,
        "contact_email": observation.contact_email,
        "industry": observation.industry,
        "evidence": observation.evidence,
        "collected_at": observation.collected_at.isoformat(),
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()


def execute_stages(tenant_id: str, observation: Observation, *, as_of: datetime | None = None, policy: ValidationPolicy | None = None) -> StageResult:
    """Stages 1-5 are deterministic; Stage 6 is the transactional store call.

    No network calls, LLMs, SMTP probes, or database writes occur here.
    Supply as_of explicitly for reproducible replay and tests.
    """
    policy = policy if policy is not None else ValidationPolicy.from_environment()
    if not tenant_id or not tenant_id.strip():
        raise ValueError("Tenant identity is required")
    if not observation.source_id.strip() or not observation.external_id.strip():
        raise ValueError("Source and external IDs are required")

    # Stage 1: accept an explicitly identified, timestamped source observation.
    ts = observation.collected_at
    if ts.tzinfo is None:
        raise ValueError("Observation timestamp must be timezone-aware")

    # Stage 2: normalize without hallucinating company or industry attributes.
    name = _NAME_WS.sub(" ", observation.company_name).strip()
    country = observation.country.strip().upper()
    domain = _canonical_domain(observation.domain)
    industry = (observation.industry or "").strip() or None

    # Stage 3: deterministic identity key; real-world probabilistic linking is
    # a separate approved service. A shared domain is not proof of identity.
    identity = f"{name.casefold()}|{country}|{domain or ''}"
    company_id = hashlib.sha256(identity.encode()).hexdigest()

    # Stage 4: syntax check only; do not mislabel as deliverability verified.
    email = (observation.contact_email or "").strip().lower() or None
    contact_status = "not_provided"
    if email is not None:
        contact_status = "syntax_valid" if _EMAIL.fullmatch(email) else "syntax_invalid"
    if contact_status == "syntax_invalid":
        email = None

    # Stage 5: explicit evidence and freshness gates.
    reasons: list[str] = []
    if not name or len(name) < 2:
        reasons.append("missing_company_name")
    if not re.fullmatch(r"[A-Z]{2}", country):
        reasons.append("invalid_country_code")
    evaluation_time = as_of if as_of is not None else datetime.now(timezone.utc)
    if evaluation_time.tzinfo is None:
        raise ValueError("Evaluation timestamp must be timezone-aware")
    age_seconds = (evaluation_time.astimezone(timezone.utc) - ts.astimezone(timezone.utc)).total_seconds()
    if age_seconds > policy.max_age_days * 86400:
        reasons.append("stale_observation")
    # Clock-skew tolerance may guide acquisition diagnostics, but a timestamp
    # later than the evaluation clock cannot establish field freshness.
    if age_seconds < 0:
        reasons.append("future_observation")
    # A rejected optional contact must not block an otherwise eligible company.
    # Contact status remains separate and the invalid address is not published.
    if not domain:
        reasons.append("missing_domain")
    if policy.require_evidence_url:
        evidence_url = observation.evidence.get("source_url") if isinstance(observation.evidence, dict) else None
        if not isinstance(evidence_url, str) or not evidence_url.strip():
            reasons.append("missing_source_evidence_url")
        else:
            try:
                evidence_parts = urlsplit(evidence_url.strip())
                # Accessing port validates malformed/non-numeric port values.
                evidence_port = evidence_parts.port
                evidence_valid = (
                    evidence_parts.scheme in {"http", "https"}
                    and bool(evidence_parts.hostname)
                    and not evidence_parts.username
                    and not evidence_parts.password
                    and evidence_port in (None, 80, 443)
                    and not any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in evidence_url)
                )
            except ValueError:
                evidence_valid = False
            if not evidence_valid:
                reasons.append("invalid_source_evidence_url")

    confidence = round(
        max(0, 1.0 - (0.35 if "missing_domain" in reasons else 0)
             - (0.4 if any(r in reasons for r in (
                "missing_company_name", "invalid_country_code",
                "stale_observation", "future_observation")) else 0)),
        2,
    )
    accepted = not reasons and confidence >= policy.min_confidence
    return StageResult(
        tenant_id=tenant_id.strip(),
        observation=observation,
        company_id=company_id,
        normalized_name=name,
        normalized_domain=domain,
        country=country,
        industry=industry,
        contact_email=email,
        contact_status=contact_status,
        confidence=confidence,
        accepted=accepted,
        reasons=tuple(reasons),
        content_hash=_fingerprint(observation),
    )
