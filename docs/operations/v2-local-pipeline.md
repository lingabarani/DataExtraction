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
python -m pytest \
  tests/unit/test_enterprise_v2_pipeline.py \
  tests/unit/test_enterprise_v2_repository.py \
  -q
```

Use Python 3.12 and install the repository's existing dependencies.

The local policy defaults are `V2_MAX_AGE_DAYS=90`,
`V2_MAX_FUTURE_SKEW_SECONDS=300`, `V2_MIN_CONFIDENCE=0.8`, and
`V2_REQUIRE_EVIDENCE_URL=true`. Invalid values fail closed. Future-dated
observations are ineligible regardless of the diagnostic clock-skew allowance.

## Database provisioning

Migration 024 assumes PostgreSQL and creates the `enterprise_v2` schema,
tables and a `pg_trgm` index. Extension installation needs database privileges.

Test the complete migration chain on a **disposable** PostgreSQL instance.
Never run migrations 001–024 directly on production without backup and
compatibility review.

## Target foundation bootstrap

The target foundation Compose file is `deployments/local/compose.yaml`. It
starts only the approved local foundation dependencies: PostgreSQL and
self-hosted Temporal. The optional `object-store` profile provides temporary
S3-compatible staging; it is not the durable production master.
Temporal mounts the checked-in development dynamic configuration read-only.
If host port 5433 is already in use, set `DEX_LOCAL_POSTGRES_PORT` to an unused
port before starting Compose; the internal PostgreSQL port remains 5432.

Provide local-only values through an untracked environment file or the shell,
then validate the worker registry without starting external activities:

`DEX_LOCAL_POSTGRES_DB`, `DEX_LOCAL_POSTGRES_USER`, and
`DEX_LOCAL_POSTGRES_PASSWORD` are required for the base Compose stack. Supply
`DEX_LOCAL_OBJECT_STORE_ACCESS_KEY` and `DEX_LOCAL_OBJECT_STORE_SECRET_KEY`
only when enabling the optional `object-store` profile. Choose distinct local
credentials; `.env.example` documents legacy settings and is not a ready-to-run
target environment file. Do not commit `.env.local`.

The target worker configuration additionally requires the `DEX_` variables
listed in `docs/adr/0008-shared-package-boundaries.md`. Set those in the
process environment before running the worker configuration command; Compose's
`--env-file` does not export variables to that Python process.

```bash
docker compose --env-file .env.local -f deployments/local/compose.yaml up -d
PYTHONPATH=packages/core/src:packages/infrastructure/src:workers/src:. \
  python -m dataextraction_workers.main \
  --configuration-dir configuration \
  --pool-config configuration/worker-pools/defaults.yaml
```

On PowerShell, set the equivalent process-local variable before running the
command:

```powershell
$env:PYTHONPATH = "packages/core/src;packages/infrastructure/src;workers/src;."
python -m dataextraction_workers.main `
  --configuration-dir configuration `
  --pool-config configuration/worker-pools/defaults.yaml
```

The worker bootstrap fails closed unless all nine target pools are configured
with unique queues and bounded concurrency. It does not claim readiness for
Temporal activities until real workflow/activity registration is implemented.

Run the repository-local acceptance gate from the project root:

```powershell
python scripts/validation/validate_local_ready.py --env-file .env.local
```

The gate runs deterministic configuration, contract, architecture, worker, and
Compose-definition checks. It uses a workspace-local temporary directory for
pytest, then checks Docker engine access, Compose configuration, and running,
healthy PostgreSQL and Temporal services. A passing gate verifies this local
foundation only; it does not verify migrations, worker execution, storage
publication, tenant isolation, or P0 release acceptance.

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
