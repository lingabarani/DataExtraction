# Deployment Guide

## Scope

This document captures deployment practices supported by currently available DataExtraction documentation.

The exact production deployment topology must be verified against the active infrastructure configuration.

## Documented Deployment Components

The repository documentation references:

```text
infra/docker-compose.yml
infra/docker/
config/
scripts/
```

and local/on-premises operation of PostgreSQL, Temporal, workers, and supporting services.

## Environment Separation

Maintain separate configuration for at least:

- development,
- staging,
- production.

Never reuse production secrets in development.

## Deployment Sequence

Recommended controlled sequence:

```text
1. Validate configuration and secrets
2. Validate PostgreSQL/PostGIS
3. Apply reviewed migrations
4. Start/validate Temporal
5. Start workers
6. Start backend API
7. Start frontend
8. Validate storage/search integration
9. Run smoke tests
10. Observe health before increasing traffic
```

## Migration Safety

Before deployment:

- back up critical data,
- review migration order,
- estimate lock/backfill impact,
- test rollback/mitigation in staging.

## Temporal Deployment Safety

When changing workflow code:

- consider existing running workflows,
- validate compatibility,
- avoid nondeterministic changes,
- verify worker/task queue compatibility.

## Frontend

The current documented frontend is Next.js.

Deployment details must follow the current frontend build/deploy scripts rather than assumed cloud hosting.

## Rollback

Every production release should define:

```text
Application rollback:
Worker rollback:
Migration rollback/mitigation:
Frontend rollback:
Configuration rollback:
```

## Release Evidence

Capture:

- commit SHA,
- release tag,
- migration version,
- image/build version,
- deployment owner,
- deployment time,
- validation results.

## Production Readiness

A release is not production-ready merely because it starts successfully.

Validate:

- auth,
- search,
- orchestration,
- critical data flows,
- exports,
- monitoring,
- failure alerts.
