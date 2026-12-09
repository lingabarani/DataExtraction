"""PostgreSQL observation gate, trusted master publication and tenant-scoped search.

The observation and canonical company writes are in the same transaction.
A rejected observation is retained with reasons but cannot be published.
"""

from __future__ import annotations

import json
from typing import Any

from packages.infrastructure.db_connector import get_db_cursor, DATABASE_TYPE
from .models import StageResult

def _require_postgres() -> None:
    if DATABASE_TYPE != "postgresql":
        raise RuntimeError("enterprise_v2 requires PostgreSQL; no silent SQLite fallback")


def publish(result: StageResult) -> dict[str, Any]:
    """Stage 6: atomic observation capture and validation-gated publication."""
    _require_postgres()
    with get_db_cursor() as (_conn, cur):
        o = result.observation
        cur.execute(
            """
            INSERT INTO enterprise_v2.observations (
                tenant_id, source_id, external_id, content_hash, collected_at,
                company_name, country, domain, industry, evidence,
                accepted, validation_reasons
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s, %s)
            ON CONFLICT DO NOTHING
            """,
            (result.tenant_id, o.source_id, o.external_id, result.content_hash,
             o.collected_at, o.company_name, result.country, result.normalized_domain,
             result.industry, json.dumps(o.evidence), result.accepted, list(result.reasons)),
        )
        if not result.accepted:
            return {"status": "quarantined", "company_id": None, "reasons": list(result.reasons)}
        cur.execute(
            """
            INSERT INTO enterprise_v2.companies (
                tenant_id, company_id, name, country, domain, industry,
                confidence, last_observation_hash
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (tenant_id, company_id) DO UPDATE SET
                name = EXCLUDED.name,
                country = EXCLUDED.country,
                domain = EXCLUDED.domain,
                industry = EXCLUDED.industry,
                confidence = EXCLUDED.confidence,
                last_observation_hash = EXCLUDED.last_observation_hash,
                updated_at = now()
            WHERE (
                SELECT collected_at
                FROM enterprise_v2.observations
                WHERE tenant_id = EXCLUDED.tenant_id
                  AND content_hash = EXCLUDED.last_observation_hash
                ORDER BY collected_at DESC
                LIMIT 1
            ) >= (
                SELECT collected_at
                FROM enterprise_v2.observations
                WHERE tenant_id = enterprise_v2.companies.tenant_id
                  AND content_hash = enterprise_v2.companies.last_observation_hash
                ORDER BY collected_at DESC
                LIMIT 1
            )
            RETURNING company_id
            """,
            (result.tenant_id, result.company_id, result.normalized_name,
             result.country, result.normalized_domain, result.industry,
             result.confidence, result.content_hash),
        )
        if cur.fetchone() is None:
            return {"status": "ignored_stale", "company_id": result.company_id, "reasons": []}
        return {"status": "published", "company_id": result.company_id, "reasons": []}


def search(tenant_id: str, term: str, limit: int = 20) -> list[dict[str, Any]]:
    """Stage 7: bounded, tenant-scoped serving from trusted records only."""
    _require_postgres()
    if not tenant_id or not tenant_id.strip():
        raise ValueError("Tenant identity required")
    if not term or not term.strip():
        return []
    limit = max(1, min(limit, 100))
    with get_db_cursor(dict_cursor=True) as (_conn, cur):
        cur.execute(
            """
            SELECT company_id, name, country, domain, industry, confidence, updated_at
            FROM enterprise_v2.companies
            WHERE tenant_id = %s AND (
                name ILIKE %s OR domain ILIKE %s
            )
            ORDER BY confidence DESC, name ASC, company_id ASC
            LIMIT %s
            """,
            (tenant_id, "%" + term.strip().replace("%", "\\%").replace("_", "\\_") + "%",
             "%" + term.strip().replace("%", "\\%").replace("_", "\\_") + "%", limit),
        )
        return [dict(r) for r in cur.fetchall()]
