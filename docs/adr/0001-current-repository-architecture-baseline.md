# ADR-0001: Current Repository Architecture Baseline

## Status

Accepted as documentation baseline, pending direct source revalidation after major refactors.

## Context

DataExtraction currently has a modular repository documented around:

- FastAPI backend,
- Temporal orchestration,
- domain/pipeline processing,
- scraper modules,
- discovery/chatbot modules,
- PostgreSQL/PostGIS,
- lakehouse/object storage integrations,
- search synchronization,
- Next.js frontend,
- Docker-based infrastructure.

Multiple AI agents are used by a two-developer team. Without a shared baseline, agents can make incompatible architectural assumptions.

## Decision

The existing documented repository structure is the default architecture.

AI agents must not reorganize responsibilities or introduce replacement infrastructure without an explicit task and, where significant, another ADR.

## Consequences

Positive:

- safer AI-assisted development,
- smaller refactors,
- clearer ownership,
- easier review.

Negative:

- legacy boundaries may persist until deliberately refactored.

## Revisit Conditions

Revisit when an approved enterprise refactor materially changes the repository structure.
