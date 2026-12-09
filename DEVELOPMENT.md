# Development Guide

## Goal

Provide a consistent local-development and coding workflow for two developers using different AI coding agents.

## Before Starting Work

1. Check `TASKS.md`.
2. Claim the task.
3. Create a feature/bugfix/refactor branch.
4. Read relevant docs and code.
5. Define the change boundary.
6. Ask the AI agent to inspect before editing.

## Coding Standards

### Python

- Follow the repository's configured Python version.
- Follow formatter/linter/type-checker settings from `pyproject.toml`.
- Prefer typed public interfaces.
- Avoid large multi-responsibility functions.
- Use explicit error types where appropriate.
- Keep I/O at boundaries.
- Avoid hidden global state.

### TypeScript / Next.js

- Follow current ESLint/TypeScript settings.
- Prefer typed API models.
- Keep API calls centralized in existing client abstractions.
- Avoid duplicating backend domain logic in the UI.
- Handle loading, error, empty, and partial-result states explicitly.

## Repository Discipline

Do not create new folders merely because an AI agent prefers a different structure.

Use the current repository organization unless the task is an approved refactor.

## External Integrations

All external integrations should have:

- timeout behavior,
- retry policy,
- rate-limit handling,
- error translation,
- test doubles/fixtures where practical.

## Database Changes

Before changing schema:

- inspect current migrations,
- identify owning schema,
- check affected queries,
- consider rollback,
- consider index/locking cost,
- add migration tests where available.

## Temporal Development

Workflow code should be deterministic.

Do not perform direct:

- HTTP calls,
- database queries,
- object storage operations,
- LLM calls

inside workflows unless the existing framework explicitly wraps them in a deterministic-safe abstraction. Prefer activities.

## Scraper Development

Every scraper/source adapter should define:

- source identifier,
- input contract,
- output contract,
- timeout,
- retry/backoff behavior,
- pagination/continuation behavior,
- provenance metadata,
- stop/failure conditions.

## Environment Variables

Use `.env.example` as documentation only.

Never commit real `.env` files.

When adding an environment variable:

1. add it to the appropriate config model,
2. document it in `.env.example` if present,
3. document required/optional status,
4. update deployment documentation if production-relevant.

## AI-Assisted Workflow

Recommended prompt structure:

```text
Read AGENTS.md and relevant project docs.

Task:
Scope:
Allowed files:
Do not modify:
Acceptance criteria:
Tests required:
Architecture constraints:
```

Require the AI to explain the proposed approach before changing multiple modules.

## Local Verification

Before PR:

```text
- lint
- formatting check
- type check
- unit tests
- affected integration tests
- contract/API tests if applicable
- build check
```

Use exact repository commands from current tooling; do not invent commands if they are not configured.
