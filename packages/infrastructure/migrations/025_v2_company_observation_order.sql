-- V2 integrity: trusted company state must never regress when jobs arrive out of order.
-- Add an explicit source observation timestamp; keep schema history append-only.
ALTER TABLE enterprise_v2.companies
    ADD COLUMN IF NOT EXISTS last_observed_at TIMESTAMPTZ;

-- Backfill for databases that have already applied migration 024.
UPDATE enterprise_v2.companies AS c
SET last_observed_at = COALESCE(
    (
        SELECT MAX(o.collected_at)
        FROM enterprise_v2.observations AS o
        WHERE o.tenant_id = c.tenant_id
          AND o.content_hash = c.last_observation_hash
          AND o.accepted
    ),
    c.updated_at
)
WHERE c.last_observed_at IS NULL;

ALTER TABLE enterprise_v2.companies
    ALTER COLUMN last_observed_at SET NOT NULL;
