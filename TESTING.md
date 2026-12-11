# Testing Strategy

## Goal

Prevent regressions and production bugs, especially when code is generated or refactored by AI agents.

## Documented Test Areas

The current project documentation references:

- unit tests,
- integration tests,
- E2E tests,
- load/performance tests,
- Playwright-based frontend/browser tests.

Exact commands must be taken from the current repository configuration.

## Required Test Layers

### Unit Tests

Use for:

- normalization,
- scoring,
- parsing,
- mapping,
- domain rules,
- deterministic helper logic.

### Integration Tests

Use for:

- PostgreSQL,
- migrations,
- Temporal activities,
- object storage,
- source adapters,
- search synchronization,
- FastAPI integration.

### Workflow Tests

Temporal changes should test:

- workflow behavior,
- activity failures,
- retries,
- timeouts,
- compatibility/replay where applicable.

### API Tests

Test:

- happy path,
- validation errors,
- authentication,
- authorization,
- pagination,
- failure responses.

### Frontend Tests

Test:

- key user flows,
- API error handling,
- loading/empty states,
- important form/query behaviors.

### Regression Tests

Every production/QA bug should get a regression test before or together with the fix.

## AI-Generated Code Rule

AI-generated implementation without tests is incomplete.

## Pull Request Quality Gate

At minimum, run:

```text
- configured linter
- formatter/check
- type checker if configured
- affected unit tests
- affected integration tests
- build check
```

For high-risk changes also run:

```text
- E2E tests
- migration tests
- load/performance tests
- workflow replay/compatibility checks
```

## Test Data

Do not use real credentials or sensitive personal data in fixtures.

Prefer deterministic synthetic fixtures.

## Failure Testing

Important areas:

- source timeout,
- malformed response,
- rate limit,
- database outage,
- worker restart,
- duplicate execution,
- retry safety,
- partial publish,
- search synchronization failure.

## Coverage

Coverage percentage alone is not a quality guarantee.

Prioritize business-critical and failure-path coverage.

## Independent V2 regression gate

The contract-tests workflow runs the V2 processing, migration integrity, authorization and API tests independently of legacy bootstrap, followed by real PostgreSQL 16 compatibility and publication tests against a disposable database. The trust authentication setting is restricted to the ephemeral CI service; do not reuse it in local shared or production environments. Passing this workflow does not replace the broader backend, security, full pipeline, performance or recovery acceptance gates.
