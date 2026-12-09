# Development Tasks

## Purpose

Shared lightweight task board for two developers.

This file is not a replacement for the team's ticket system. It provides repository-local visibility so both developers and AI agents know who owns current work.

## Status Values

```text
Backlog
Ready
In Progress
Blocked
Review
Done
```

## Active Tasks

| ID | Task | Owner | Reviewer | Status | Branch | Architecture Review |
|---|---|---|---|---|---|---|
| P0-TARGET-CORE-01 | Implement target shared typed configuration and independent CI | AI-assisted; human owner pending | Pending assignment | Review | feature/data | Pending |
| P0-AUTH-02 | Require JWT claims and preserve authenticated workspace during refresh | AI-assisted; human owner pending | Pending assignment | Review | feature/data | Pending |
| P0-MIG-02 | Serialize central PostgreSQL migrations and guarantee session cleanup | AI-assisted; human owner pending | Pending assignment | Review | feature/data | Pending |
| P2-FRESH-01 | Prevent unverified or future-dated fields receiving freshness credit | AI-assisted; human owner pending | Pending assignment | Review | feature/data | Pending |
| P5-CI-01 | Execute V2 contract and PostgreSQL regression suite independently of legacy bootstrap | AI-assisted; human owner pending | Pending assignment | Review | feature/data | Pending |
| P3-API-01 | Register local V2 API behind explicit non-production flag and enforce request contracts | AI-assisted; human owner pending | Pending assignment | Review | feature/data | Pending |
| P0-OSM-01 | Append-only OSM checkpoint schema compatibility and required V2 bootstrap | AI-assisted; human owner pending | Pending assignment | Review | feature/data | Pending |
| P4-AUTH-01 | Reject invalid supplied tokens and non-boolean administrator claims | AI-assisted; human owner pending | Pending assignment | Review | feature/data | Pending |
| P1-VAL-01 | Separate company eligibility from invalid optional contact and reject malformed web identifiers | AI-assisted; human owner pending | Pending assignment | Review | feature/data | Pending |
| P2-PUB-01 | Fix relational publication version fence and literal search; add PostgreSQL integration tests | AI-assisted; human owner pending | Pending assignment | Review | feature/data | Pending |
| P0-MIG-01 | Migration integrity preflight and regression tests | Unassigned developer (AI-assisted implementation) | Pending assignment | Review | feature/data | Pending |

## Ownership Rules

- One primary owner per task.
- One peer reviewer.
- Do not edit the same high-conflict module simultaneously without coordination.
- Migration changes must coordinate sequence/numbering.
- Central orchestration changes must be announced here.

## AI Usage

Before an AI agent begins work, provide:

```text
Task ID:
Owner:
Allowed scope:
Acceptance criteria:
Relevant docs:
```

## Blocking Issues

| Issue | Owner | Dependency | Next Action |
|---|---|---|---|
| - | - | - | - |

## Recently Completed

Move completed entries here only if useful for short-term coordination. Long-term history belongs in Git and the ticket system.
