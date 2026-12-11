# AGENTS.md

## Purpose

This is the canonical instruction file for all AI coding agents working on DataExtraction.

Human developers and AI agents must treat this file as the shared source of truth for repository-wide engineering rules.

Agent-specific files such as `CLAUDE.md` and `GEMINI.md` must remain thin wrappers that point here rather than duplicating rules.

## Mandatory Reading Order

Before modifying code:

1. `AGENTS.md`
2. `ARCHITECTURE.md`
3. `DEVELOPMENT.md`
4. `CONTRIBUTING.md`
5. `SECURITY.md`
6. Relevant `docs/adr/*.md`
7. Relevant module code and tests

## Evidence-First Rule

Do not invent features, routes, schemas, queues, workers, AWS services, configuration keys, or deployment behavior.

Before making a claim about the codebase, inspect the relevant code/configuration.

If implementation is unclear:

- state what is known,
- state what is unknown,
- identify the exact files that must be checked.

## Change Scope Rule

Before editing, state:

```text
Task:
Affected files:
Architecture impact:
Database impact:
API/contract impact:
Security impact:
Tests required:
```

Do not modify unrelated files.

## Current Documented Architectural Boundaries

The documented repository currently contains:

- FastAPI in `packages/api/`
- Temporal in `packages/temporal/`
- scrapers in `packages/scrapers/`
- discovery in `packages/discovery/`
- chatbot in `packages/chatbot/`
- domain/pipeline logic in `packages/domain/` and `packages/pipeline/`
- infrastructure/migrations in `packages/infrastructure/`
- Next.js customer portal in `apps/customer-portal/`
- Next.js administration portal in `apps/admin-portal/`
- Docker/infrastructure files in `infra/`

Do not move responsibilities across these boundaries without explicit refactoring scope.

## Temporal Rules

- Workflow code must remain deterministic.
- External I/O belongs in activities or services invoked from activities.
- Avoid large payloads in workflow history.
- Prefer identifiers/references for large data.
- Retry behavior must be explicit.
- Long-running activities should use heartbeats where appropriate.
- Workflow compatibility/replay concerns must be considered before changing deployed workflow code.
- Do not create a second workflow engine without architecture approval.

## Database Rules

- Use migrations for schema changes.
- Do not make undocumented production schema changes.
- Preserve backward compatibility where practical.
- Validate index impact.
- Avoid unbounded full-table operations in request paths.
- Use transactions for critical multi-write operations.
- Respect existing schema ownership and current migration conventions.

## API Rules

- Preserve existing API behavior unless the task explicitly requires a breaking change.
- Validate inputs.
- Enforce authentication/authorization on protected routes.
- Keep response schemas stable.
- Update `API.md` when public API behavior changes.

## Scraping/Discovery Rules

- Source-specific logic belongs in source/scraper adapters.
- Shared scraper functionality belongs in common scraper infrastructure.
- Use bounded concurrency.
- Use explicit timeouts.
- Preserve source provenance.
- Avoid silent data loss.
- Add retry/backoff only where retry is safe.
- Do not bypass source-specific stop/error behavior without reviewing impact.

## Security Rules

Never add:

- passwords,
- API keys,
- access tokens,
- private keys,
- secrets,
- production credentials

to source code, tests, prompts, fixtures, examples, logs, or documentation.

Avoid logging protected personal/contact data.

## AI-Generated Code Quality Rules

AI-generated code is not considered complete until:

- the developer understands the change,
- tests exist,
- required static checks pass,
- peer review is complete,
- architecture/security impact has been reviewed.

Do not approve your own code merely because another AI model agrees with it.

## Refactoring Rules

For existing code:

1. Add/confirm regression tests.
2. Make one bounded change.
3. Preserve behavior unless behavior change is explicit.
4. Avoid combining architecture refactor + feature change + schema change in one PR.
5. Keep rollback simple.

## New Dependencies

Do not add a new library, database, queue, cloud service, AI framework, or orchestration engine unless:

- existing options were checked,
- justification is documented,
- licensing/security/operational impact is understood,
- architect approval is obtained when architecture is affected.

## Required Final Agent Report

After implementation, report:

```text
Files changed:
Behavior changed:
Tests run:
Tests added:
Known limitations:
Migration required:
Rollback considerations:
Documentation updated:
```
