# Database and Data Architecture

## Current Documented Database

The DataExtraction architecture assessment documents PostgreSQL 16 with PostGIS as the primary relational database.

The assessment references a pool configuration and 23 SQL migrations.

The migration directories are:

```text
data/migrations/onprem-postgres/     # preferred by migration_manager.py
packages/infrastructure/migrations/  # legacy fallback (23 SQL migrations)
```

## Source of Truth

The authoritative schema is the ordered migration history plus current bootstrap/migration tooling.

Do not rely on this Markdown file as a substitute for migration SQL.

## Documented Schema Areas

Available project evidence references schema/data concerns including:

- raw ingestion,
- staging,
- knowledge graph/entity resolution,
- master/golden records,
- discovery,
- chat/review,
- operations,
- search projections,
- geospatial/place data,
- website intelligence,
- secret/planner metadata.

Exact table names and constraints must be verified in migration files.

## Important Infrastructure Paths

```text
packages/infrastructure/db_connector.py
packages/infrastructure/migration_manager.py
data/migrations/onprem-postgres/
packages/infrastructure/migrations/
packages/infrastructure/storage_lakehouse.py
```

## Identity / Data Quality

The documented pipeline includes:

- normalization,
- probabilistic record linkage,
- graph-based identity resolution,
- quality scoring,
- master/golden record promotion,
- provenance.

Relevant documented paths include modules under:

```text
packages/domain/
packages/pipeline/
```

## Lakehouse / Object Storage

The documented current implementation references:

- Parquet storage,
- MinIO and/or S3,
- observation storage,
- outbox/publishing integration.

The actual environment decides which backend is active.

## Search Synchronization

The current documented repository includes:

```text
packages/infrastructure/opensearch_cdc_sync.py
```

Do not document PostgreSQL-native search as implemented unless that migration/refactor exists in source.

## Migration Rules

Every schema change must:

1. use the repository migration mechanism,
2. be forward-safe,
3. document rollback/mitigation,
4. consider lock duration,
5. consider existing rows,
6. include required indexes,
7. include tests where practical.

## High-Risk Changes

Require extra review for:

- destructive column drops,
- primary-key changes,
- identifier changes,
- tenant-boundary changes,
- search projection changes,
- master/golden record schema changes,
- bulk backfills,
- partition changes.

## Data Flow

High-level documented flow:

```text
Source collection
  ↓
Raw/staging persistence
  ↓
Normalization/enrichment
  ↓
Identity resolution
  ↓
Quality/governance
  ↓
Master/golden record
  ↓
Search / delivery / export
```

## Documentation Update Rule

When adding a migration, update this file only if the logical data architecture changes.

## Migration integrity preflight

The migration manager checks the complete applied history before executing pending SQL. Duplicate versions, missing applied migration files, missing migration directories and checksum drift fail closed. Restore original migration files rather than editing the ledger or rewriting applied SQL; introduce changes through a new migration. This check does not replace database-level migration concurrency controls or recovery testing.
