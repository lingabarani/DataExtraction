-- V2 seven-stage vertical slice. PostgreSQL-only migration; do not use SQLite fallback.
CREATE SCHEMA IF NOT EXISTS enterprise_v2;

CREATE TABLE IF NOT EXISTS enterprise_v2.observations (
    tenant_id TEXT NOT NULL,
    source_id TEXT NOT NULL,
    external_id TEXT NOT NULL,
    content_hash CHAR(64) NOT NULL,
    collected_at TIMESTAMPTZ NOT NULL,
    company_name TEXT NOT NULL,
    country CHAR(2) NOT NULL,
    domain TEXT,
    industry TEXT,
    evidence JSONB NOT NULL DEFAULT '{}'::jsonb,
    accepted BOOLEAN NOT NULL,
    validation_reasons TEXT[] NOT NULL DEFAULT ARRAY[]::TEXT[],
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, source_id, external_id, content_hash)
);
CREATE INDEX IF NOT EXISTS idx_v2_observations_tenant_created
  ON enterprise_v2.observations(tenant_id, created_at DESC);

CREATE TABLE IF NOT EXISTS enterprise_v2.companies (
    tenant_id TEXT NOT NULL,
    company_id CHAR(64) NOT NULL,
    name TEXT NOT NULL,
    country CHAR(2) NOT NULL,
    domain TEXT NOT NULL,
    industry TEXT,
    confidence NUMERIC(4,3) NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    last_observation_hash CHAR(64) NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, company_id)
);
CREATE INDEX IF NOT EXISTS idx_v2_companies_tenant_name
  ON enterprise_v2.companies(tenant_id, lower(name));
CREATE INDEX IF NOT EXISTS idx_v2_companies_name_trgm
  ON enterprise_v2.companies USING gin(name gin_trgm_ops);
-- The extension is required for the preceding index. Create it first.
