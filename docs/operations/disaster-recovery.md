# Disaster Recovery

## Scope

This document defines the minimum recovery expectations. Exact RPO/RTO targets must be approved by stakeholders and verified against deployed infrastructure.

## Recoverable Components

Identify and test recovery for:

- PostgreSQL,
- Temporal persistence,
- object/lakehouse storage,
- deployment configuration,
- application releases,
- critical secrets/config references.

## Recovery Principles

- backups are not valid until restore is tested,
- migrations must be reproducible,
- worker/application images must be versioned,
- workflow compatibility must be preserved.

## Recovery Test

A recovery exercise should verify:

1. restore database,
2. verify migrations,
3. restore/reconnect Temporal,
4. start workers,
5. validate API,
6. validate critical pipeline,
7. validate search/delivery.

## Evidence

Record:

- recovery date,
- owner,
- backup identifier,
- restored environment,
- validation outcome,
- issues found.
