# ADR 0008 — Shared package boundaries

Status: Proposed implementation, architect review pending.

The V2 repository structure is the target. Shared core configuration must not import legacy packages or infrastructure. API and worker entry points consume a typed immutable settings object. Configuration precedence is defaults YAML, selected environment YAML, then explicit DEX_ environment variables. Database connection material is injected only via environment; it is excluded from settings representations. Missing values and invalid configuration fail closed.

The initial settings contract covers PostgreSQL, Temporal, object storage, region, identity issuer/audience and bounded execution settings. It does not establish database connectivity, TLS enforcement for PostgreSQL/Temporal, secret rotation, identity verification or worker execution. These remain separate P0 acceptance requirements.

Required runtime variables: DEX_ENVIRONMENT, DEX_DATABASE_DSN, DEX_TEMPORAL_ADDRESS, DEX_TEMPORAL_NAMESPACE, DEX_OBJECT_STORE_BUCKET, DEX_AWS_REGION, DEX_AUTH_ISSUER, DEX_AUTH_AUDIENCE. Optional overrides: DEX_OBJECT_STORE_ENDPOINT, DEX_REQUEST_TIMEOUT_SECONDS, DEX_WORKER_CONCURRENCY. Staging and production require HTTPS identity and explicit object storage URLs when supplied.

Test with the Target Python foundation workflow. No database migration is required for this change.
