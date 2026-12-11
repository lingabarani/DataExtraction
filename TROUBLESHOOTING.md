# Troubleshooting

## Diagnostic Order

Use this order before changing code:

1. configuration,
2. database,
3. Temporal,
4. workers,
5. API,
6. frontend,
7. source adapter,
8. downstream storage/search.

## Database Issues

Check:

```text
- DATABASE_URL / connection config
- host/port
- PostgreSQL service health
- migration status
- schema existence
- connection pool exhaustion
```

Project documentation has previously noted possible differences between local database ports/configurations. Always verify the active environment.

## Temporal Issues

Check:

```text
- Temporal server reachable
- namespace correct
- worker running
- expected task queue has pollers
- workflow/activity errors
- retry state
```

## Worker Not Processing

Check:

```text
- worker process started
- queue name matches workflow
- configuration loaded
- activity registered
- dependency available
```

## API Problems

Check:

```text
- FastAPI startup log
- registered routers
- environment config
- DB connectivity
- auth middleware
- rate limiter
```

## Frontend Problems

Check:

```text
- frontend API base URL
- authentication token/session state
- backend CORS/config
- browser network errors
- build/runtime environment
```

## Discovery/Scraper Problems

Check:

```text
- source availability
- timeout
- pagination
- rate limit
- response format change
- browser/session health
- parser errors
```

## Search Mismatch

Compare:

```text
database/master record
        ↓
search synchronization state
        ↓
search result
        ↓
API response
        ↓
frontend rendering
```

## Before Applying a Fix

Capture:

- error,
- correlation/workflow ID,
- failing input,
- logs,
- relevant configuration,
- reproducible test.

Then add a regression test where practical.
