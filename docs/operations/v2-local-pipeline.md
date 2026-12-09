# Enterprise V2 — Local Pipeline Foundation

## Status

This PR provides an initial **local vertical slice**, not a fully implemented
or production-ready DataExtraction enterprise platform.

### Implemented in this branch

- Immutable, versioned observation/result contracts in `packages/enterprise_v2/models.py`.
- Deterministic normalization, provisional company fingerprinting,
  preliminary email syntax validation, freshness checks and publication
  gate in `packages/enterprise_v2/stages.py`.
- PostgreSQL observation ledger, quarantined records, master-data upsert,
  and tenant-filtered search in `packages/enterprise_v2/repository.py`.
- Protected API router in `packages/enterprise_v2/api.py`.
- PostgreSQL migration `024_v2_observation_master_search.sql`.
- Basic regression tests in `tests/unit/test_enterprise_v2_pipeline.py`.

### Not implemented by this change

- Source acquisition, live crawling, SearXNG connectors, source policy/rate limits.
- LLM extraction, enterprise taxonomy/ontology and source evidence evaluation.
- Probabilistic company matching and canonical entity clustering.
- SMTP deliverability or identity-verified contact intelligence.
- Strong identity provider, tenant registration, user roles, authorization policy.
- Temporal execution, durable workers, retries, replay and scheduling.
- DuckDB/DuckLake + S3 publication manifests, outbox and reconciliation.
- Scalable full-text search relevance, API pagination beyond a bounded sample,
  customer/admin frontend and full AWS/on-prem deployment.
- Security penetration testing, recovery/load testing or a verified local deployment.

## Running isolated core tests

```bash
python -m pytest tests/unit/test_enterprise_v2_pipeline.py -q
```

Use Python 3.12 and install the repository's existing dependencies.

## Database provisioning

Migration 024 assumes PostgreSQL and creates the `enterprise_v2` schema,
tables and a `pg_trgm` index. Extension installation needs database privileges.

Test the complete migration chain on a **disposable** PostgreSQL instance.
Never run migrations 001–024 directly on production without backup and
compatibility review.

## Explicit safety boundary

The V2 API router is registered only when `ENABLE_LOCAL_V2_API=true` in a non-production environment. The legacy principal does not establish durable enterprise tenant membership; production activation remains forbidden.

A `published` result in this initial vertical slice means only that the
preliminary local validation gate passed, not that company/contact claims are
independently verified. Existing stage markers are architectural placeholders,
not proof of seven fully operational distributed services.

## Field freshness

A general organization verification does not establish field-specific freshness. Missing field verification timestamps are exposed as unknown dimensions and receive zero freshness credit. Future timestamps receive zero credit. Legacy decay constants and scheduling remain pending approved policy integration.

## Implementation dependencies

1. Complete production identity and tenant authorization.
2. Test transactional publication and tenant isolation against PostgreSQL.
3. Add versioned per-stage contracts and Temporal execution.
4. Implement real discovery adapters, extraction and source provenance.
5. Implement validated entity resolution and contact intelligence.
6. Implement DuckLake/S3 evidence and manifest publication.
7. Add freshness, serving, UI, observability and hybrid deployment.
8. Pass security, performance and recovery gates before enabling production.
