# DataExtraction Architecture

## Scope

This document describes the current architecture supported by available repository evidence. It intentionally separates verified/documented implementation from future target-state plans.

## Current Documented Structure

```text
Frontend (Next.js 16)
        │
        ▼
FastAPI application
packages/api/
        │
        ├─────────────► Discovery / Chat / Prospecting APIs
        │
        ▼
Temporal orchestration
packages/temporal/
        │
        ├── workflows
        ├── activities
        ├── workers
        └── schedules
        │
        ▼
Business/data processing
packages/domain/
packages/pipeline/
packages/enrichment/
packages/leadintel/
packages/scrapers/
        │
        ▼
Persistence / infrastructure
packages/infrastructure/
        │
        ├── PostgreSQL + PostGIS
        ├── migrations
        ├── lakehouse/object storage
        ├── key vault/config
        └── search synchronization
```

## Backend

The documented backend uses FastAPI under `packages/api/`.

The technical guides reference routers for:

- authentication,
- prospecting/search,
- orchestration,
- discovery,
- exports,
- places/geospatial operations,
- leads,
- delivery/integration,
- secrets/planner functions.

Exact current routes must be derived from router registrations and route decorators in the source.

## Frontend

The frontend is split into two Next.js 16 App Router applications: `apps/customer-portal/` for customer search and intelligence, and `apps/admin-portal/` for operations and administration.

Documented UI areas include:

- login/authentication,
- company search,
- people/decision-maker search,
- live discovery,
- orchestration/extraction views,
- conversational assistant,
- export/download flows.

Each portal currently has its own API client at `apps/customer-portal/src/lib/api.ts` and `apps/admin-portal/src/lib/api.ts`. Shared generated contracts and static-compatible deployment remain target architecture work.

## Temporal Orchestration

The repository documentation references:

- `packages/temporal/workflows/master_orchestrator.py`
- multiple worker-specific workflow files,
- activity modules,
- schedules,
- worker startup/supervision.

The documented implementation describes a multi-agent Temporal saga with domain-specific task queues.

Any change to workflow code must consider determinism and compatibility with existing workflow history.

## Documented Agent/Processing Domains

The currently documented implementation includes workflows or modules for:

- registry/federal ingestion,
- geospatial harvesting,
- website intelligence,
- identity resolution,
- email enrichment,
- executive/contact discovery,
- governance/quality,
- search synchronization and persistence.

This list must be treated as current only if the corresponding source modules still exist.

## Discovery

`packages/discovery/` is documented as the live multi-source discovery layer.

Responsibilities referenced in project documentation:

- planning,
- parallel source search,
- entity resolution,
- ranking,
- persistence,
- streaming/live result delivery.

## Scraping

`packages/scrapers/` is documented to contain collectors for areas such as:

- federal sources,
- Google Maps,
- open maps,
- Mexico,
- LinkedIn-related integrations,
- jobs,
- U.S. enrichment,
- technographics.

Do not infer that every directory is currently enabled in production.

## Data Processing

Documented components include:

- normalization,
- Splink-based linkage,
- graph identity resolution,
- Bayesian quality scoring,
- master/golden record logic,
- enrichment and contact intelligence.

## Persistence

The documented implementation uses PostgreSQL 16 with PostGIS.

The architecture assessment references 23 migrations and schemas covering raw, staging, knowledge graph/master, discovery/chat, and operations concerns.

The exact authoritative schema is the migration set in the current repository.

## Lakehouse / Object Storage

The repository assessment references:

- `packages/infrastructure/storage_lakehouse.py`
- Parquet observation storage,
- MinIO/Amazon S3 integration paths,
- outbox/publication behavior.

Exact bucket names, object layout, and cloud deployment mode must be read from current configuration.

## Search

The current documented implementation includes OpenSearch CDC synchronization through `packages/infrastructure/opensearch_cdc_sync.py`.

This is important: later planning discussions may propose PostgreSQL-native search, but that should not be documented as implemented until the repository has actually been changed.

## Authentication

The technical guide references:

- registration,
- login,
- current-user,
- logout routes,
- bcrypt hashing with a documented fallback,
- JWT-based auth.

The exact token storage, algorithm, expiry, and production safety must be checked directly against current auth code before release.

## Cross-Cutting Concerns

- configuration management,
- secret/key handling,
- rate limiting,
- retries and circuit breaking,
- quality/governance,
- observability,
- DLQ/replay behavior,
- migrations and compatibility,
- export/delivery.

## Architecture Change Process

A change requires an ADR when it introduces or replaces:

- a database,
- a search engine,
- an orchestration system,
- a cloud service,
- an authentication model,
- a major data contract,
- a major repository boundary,
- a deployment topology,
- a cross-stage ownership rule.

See `docs/adr/README.md`.
