"""PostgreSQL vertical slice: immutable observations and ordered publication.

This is the existing relational V2 implementation, not the final DuckLake
publication adapter. All writes occur within the database cursor transaction.
"""

from __future__ import annotations

import json
import re
from typing import Any

from packages.infrastructure.db_connector import DATABASE_TYPE, get_db_cursor

from .models import StageResult

_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _require_postgres() -> None:
    if DATABASE_TYPE != "postgresql":
        raise RuntimeError("enterprise_v2 requires PostgreSQL; no silent SQLite fallback")


def _literal_search_pattern(term: str) -> str:
    """Escape PostgreSQL LIKE metacharacters, including the escape itself."""
    return "%" + term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def _validate_result(result: StageResult) -> None:
    """Defend the persistence boundary from manually constructed results."""
    if not result.tenant_id or not result.tenant_id.strip():
        raise ValueError("Tenant identity required")
    if not _SHA256.fullmatch(result.company_id):
        raise ValueError("Invalid company identity")
    if not _SHA256.fullmatch(result.content_hash):
        raise ValueError("Invalid observation content hash")
    if not result.observation.source_id.strip() or not result.observation.external_id.strip():
        raise ValueError("Source and external IDs are required")
    if result.observation.collected_at.tzinfo is None:
        raise ValueError("Observation timestamp must be timezone-aware")


def publish(result: StageResult) -> dict[str, Any]:
    """Persist a decision and publish only accepted, strictly newer observations."""
    _validate_result(result)
    _require_postgres()
    with get_db_cursor() as (_conn, cur):
        o = result.observation
        observation_key = (result.tenant_id, o.source_id, o.external_id, result.content_hash)
        cur.execute(
            """
            INSERT INTO enterprise_v2.observations (
                tenant_id, source_id, external_id, content_hash, collected_at,
                company_name, country, domain, industry, evidence,
                accepted, validation_reasons
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s, %s)
            ON CONFLICT DO NOTHING
            RETURNING accepted, validation_reasons
            """,
            (*observation_key, o.collected_at, o.company_name, result.country,
             result.normalized_domain, result.industry, json.dumps(o.evidence),
             result.accepted, list(result.reasons)),
        )
        decision = cur.fetchone()
        if decision is None:
            # The persisted decision is authoritative for a replay of this exact
            # observation. A new approval requires a separate reprocessing flow.
            cur.execute(
                """
                SELECT accepted, validation_reasons
                FROM enterprise_v2.observations
                WHERE tenant_id = %s AND source_id = %s
                  AND external_id = %s AND content_hash = %s
                """,
                observation_key,
            )
            decision = cur.fetchone()
            if decision is None:
                raise RuntimeError("Observation conflict could not be reconciled")
        if not result.accepted:
            return {"status": "quarantined", "company_id": None, "reasons": list(result.reasons)}
        if not decision[0]:
            return {"status": "quarantined", "company_id": None, "reasons": list(decision[1])}

        # The timestamp is stored directly on the canonical row (migration 025).
        # PostgreSQL locks the conflicting row during the conditional upsert.
        # Equal timestamps deliberately do not change state; explicit conflict
        # resolution for contradictory observations is a separate Stage 5 task.
        cur.execute(
            """
            INSERT INTO enterprise_v2.companies AS current_company (
                tenant_id, company_id, name, country, domain, industry,
                confidence, last_observation_hash, last_observed_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (tenant_id, company_id) DO UPDATE SET
                name = EXCLUDED.name,
                country = EXCLUDED.country,
                domain = EXCLUDED.domain,
                industry = EXCLUDED.industry,
                confidence = EXCLUDED.confidence,
                last_observation_hash = EXCLUDED.last_observation_hash,
                last_observed_at = EXCLUDED.last_observed_at,
                updated_at = now()
            WHERE EXCLUDED.last_observed_at > current_company.last_observed_at
            RETURNING company_id
            """,
            (result.tenant_id, result.company_id, result.normalized_name,
             result.country, result.normalized_domain, result.industry,
             result.confidence, result.content_hash, o.collected_at),
        )
        if cur.fetchone() is None:
            return {"status": "ignored_stale", "company_id": result.company_id, "reasons": []}
        return {"status": "published", "company_id": result.company_id, "reasons": []}


def search(tenant_id: str, term: str, limit: int = 20) -> list[dict[str, Any]]:
    """Bounded, literal substring search over tenant-scoped trusted records."""
    if not tenant_id or not tenant_id.strip():
        raise ValueError("Tenant identity required")
    if not term or not term.strip():
        return []
    _require_postgres()
    tenant_id = tenant_id.strip()
    limit = max(1, min(limit, 100))
    pattern = _literal_search_pattern(term.strip())
    with get_db_cursor(dict_cursor=True) as (_conn, cur):
        cur.execute(
            """
            SELECT company_id, name, country, domain, industry, confidence, updated_at
            FROM enterprise_v2.companies
            WHERE tenant_id = %s AND (
                name ILIKE %s ESCAPE E'\\\\' OR domain ILIKE %s ESCAPE E'\\\\'
            )
            ORDER BY confidence DESC, name ASC, company_id ASC
            LIMIT %s
            """,
            (tenant_id, pattern, pattern, limit),
        )
        return [dict(r) for r in cur.fetchall()]
