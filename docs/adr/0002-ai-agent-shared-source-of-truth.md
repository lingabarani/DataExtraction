# ADR-0002: AGENTS.md as Shared AI Source of Truth

## Status

Accepted.

## Context

The team uses multiple AI coding tools with different instruction mechanisms.

Duplicating full project rules across `CLAUDE.md`, `GEMINI.md`, editor rules, and other agent files creates drift.

## Decision

`AGENTS.md` is the canonical AI-development instruction file.

Agent-specific instruction files must be thin compatibility wrappers that reference `AGENTS.md` and other canonical documentation.

## Consequences

Positive:

- consistent behavior across models,
- fewer contradictory instructions,
- simpler maintenance.

Negative:

- some tools may require small compatibility wrappers.

## Revisit Conditions

Revisit only if a tool requires a format that cannot reference the shared documentation effectively.
