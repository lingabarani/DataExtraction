# Monitoring Guide

## Scope

Document monitoring that exists in the repository/runtime. Do not list tools as active unless they are actually configured.

## Core Signals

### API

- request rate,
- latency,
- error rate,
- authentication failures.

### Temporal

- workflow failures,
- activity failures,
- retry counts,
- queue backlog,
- worker availability.

### Database

- connection pool usage,
- slow queries,
- locks,
- CPU/memory/storage,
- migration failures.

### Scrapers

- requests,
- successful records,
- failed records,
- source latency,
- rate-limit responses,
- parser failures.

### Search Synchronization

- lag,
- failed sync operations,
- stale projections,
- retry backlog.

## Logging

Use structured logs where supported.

Include identifiers such as:

- request/correlation ID,
- workflow ID,
- source ID,
- job/run ID.

Do not include secrets or protected personal values.

## Alert Ownership

Every production alert should have:

- severity,
- owner,
- response action,
- escalation path.
