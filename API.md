# API Documentation

## Scope

This document summarizes API behavior supported by available DataExtraction technical evidence.

The authoritative API definition is the actual FastAPI router code.

Do not add an endpoint to this document unless it exists in source.

## Documented API Areas

### Authentication

The technical guide references:

```text
POST /api/auth/register
POST /api/auth/login
GET  /api/auth/me
POST /api/auth/logout
```

Implementation path referenced:

```text
packages/api/routers/auth_router.py
```

### Company Search

Documented flow references:

```text
POST /api/search/companies
POST /api/ai/chat-search
```

Associated UI areas include company directory/prospecting views.

### People / Decision-Maker Search

Documented endpoint:

```text
POST /api/search/people
```

Search inputs may include seniority, department, state, and company-related filters.

### Live Discovery

Documented endpoints include:

```text
POST /api/v1/discovery/search
GET  /api/v1/discovery/search/{id}/stream
POST /api/v1/discovery/search/{id}/export
```

Streaming is documented using Server-Sent Events.

### Orchestration / Extraction

Documented examples include:

```text
POST /api/orchestration/start
GET  /api/orchestration/extracted-data/export
POST /api/map-extraction/start
```

### Chat

Documented examples include:

```text
POST /api/v1/chat/sessions
GET  /api/v1/chat/sessions/{id}/stream
POST /api/v1/chat/sessions/{id}/messages
```

### Export

Documented examples include:

```text
GET /api/export/leads
GET /api/export/leads/csv
```

### Delivery

A documented integration example is:

```text
POST /api/delivery/onereach/dispatch
```

## Router Sources

Project assessments reference routers including:

```text
packages/api/routers/auth_router.py
packages/api/routers/prospecting_router.py
packages/api/routers/orchestration_router.py
packages/api/routers/discovery_router.py
packages/api/routers/leads_router.py
packages/api/routers/delivery_router.py
packages/api/routers/places_router.py
packages/api/routers/export_router.py
```

Verify current router registration in `packages/api/main.py`.

## API Standards

All API changes should preserve:

- authentication,
- authorization,
- input validation,
- response consistency,
- correlation IDs where implemented,
- bounded pagination,
- safe error responses.

## Versioning

Where versioned paths already exist, preserve them.

Do not silently introduce breaking response changes.

## Updating This File

When changing an endpoint:

1. update implementation,
2. update tests,
3. update this document,
4. update frontend/client contract if required.

## Local V2 integration API

Set `ENABLE_LOCAL_V2_API=true` in a non-production environment to register `GET /api/v2/companies` and `POST /api/v2/observations`. Search requires authentication; observation ingestion requires administrator authorization and rejects unknown request fields. Workspace identity is derived from the authenticated principal. The flag defaults to false and is forbidden in production. This relational slice is not the final DuckLake publication path or durable identity-provider integration.
