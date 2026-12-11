# Architecture Decision Records

## Purpose

Use ADRs for significant technical decisions that affect long-term architecture.

Do not create ADRs for ordinary implementation details.

## ADR Required For

- new database technology,
- new search engine,
- new workflow/orchestration technology,
- new cloud service with architectural impact,
- authentication/security model change,
- major data contract change,
- major repository boundary change,
- major deployment topology change.

## Naming

```text
0001-short-title.md
0002-short-title.md
```

## Template

```markdown
# ADR-XXXX: Title

## Status
Proposed | Accepted | Deprecated | Superseded

## Context

## Decision

## Alternatives Considered

## Consequences

## Risks

## Rollback / Revisit Conditions
```

## Approval

For high-impact architecture changes:

- both developers review,
- Senior Solution Architect approves.
