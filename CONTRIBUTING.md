# Contributing

## Team Model

DataExtraction is maintained primarily by two developers with periodic Senior Solution Architect involvement.

Each change must have one owner and one reviewer.

## Branching

Recommended naming:

```text
feature/DE-123-short-description
bugfix/DE-124-short-description
refactor/DE-125-short-description
hotfix/DE-126-short-description
```

Do not work directly on `main`.

## Task Ownership

Before development:

- add/claim the task in `TASKS.md`,
- identify primary owner,
- identify reviewer,
- identify affected modules.

Avoid both developers refactoring the same module simultaneously unless explicitly coordinated.

## Pull Requests

Prefer small PRs.

A PR should contain one primary logical change.

Every PR must explain:

- what changed,
- why,
- affected modules,
- architecture impact,
- database impact,
- API/contract impact,
- tests,
- risks,
- rollback.

## AI-Generated Code

AI-generated code must be reviewed exactly like human-written code.

The author must understand:

- why the change works,
- failure modes,
- performance impact,
- security impact,
- interaction with existing code.

Do not merge unexplained AI-generated code.

## Review Responsibility

Normal changes:

```text
Developer A implements → Developer B reviews
Developer B implements → Developer A reviews
```

Architect review is required for high-impact changes such as:

- new infrastructure technology,
- database topology,
- workflow architecture,
- major schema redesign,
- authentication/security architecture,
- breaking public contracts,
- major cross-module refactor.

## Merge Rules

Merge only when:

- required CI is green,
- reviewer approves,
- requested changes are resolved,
- documentation is updated,
- database migration is reviewed if applicable,
- security concerns are resolved.

## Conflict Prevention

- Keep PRs small.
- Rebase/update before final review when needed.
- Coordinate shared migration numbers.
- Coordinate edits to central orchestration/config files.
- Do not let two AI agents independently rewrite the same module.

## Documentation Responsibility

The developer changing behavior owns the documentation update.

Examples:

- API change → `API.md`
- schema change → `DATABASE.md`
- new test strategy → `TESTING.md`
- deployment change → `DEPLOYMENT.md`
- architecture decision → ADR
