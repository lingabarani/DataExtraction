# Security Guidelines

## Purpose

Define minimum security expectations for developers and AI coding agents.

## Secrets

Never commit:

- passwords,
- API keys,
- tokens,
- private keys,
- cloud credentials,
- database credentials,
- SMTP credentials,
- encryption keys.

Use the existing configuration/key-vault abstraction where applicable.

## Authentication

The documented implementation includes JWT-based authentication.

Before modifying auth:

- inspect current signing algorithm,
- expiry behavior,
- token storage,
- refresh/session behavior,
- password hashing.

Auth changes require security-focused review.

## Authorization

Authentication is not authorization.

Protected endpoints must validate:

- user identity,
- role/permission,
- tenant/data scope where applicable.

## Sensitive Data

The platform handles business/contact intelligence.

Do not log full protected:

- email values,
- phone numbers,
- tokens,
- credentials,
- identity secrets.

Apply data minimization to logs and traces.

## Database Security

- no public production database endpoints,
- least-privilege DB roles,
- TLS where configured,
- parameterized queries,
- migration controls.

## Scraping / External Requests

Protect against:

- SSRF,
- unsafe redirects,
- unbounded downloads,
- malicious HTML/content,
- credential leakage in URLs/logs.

## LLM / AI Security

Do not send secrets or protected data to model providers unless explicitly approved.

Treat model output as untrusted input.

Validate structured model output before persistence or execution.

## Dependency Security

Use repository-supported dependency scanning.

Review new libraries for:

- maintenance status,
- license,
- known vulnerabilities,
- transitive risk.

## Vulnerability Handling

High-severity vulnerabilities affecting:

- authentication,
- authorization,
- secrets,
- remote code execution,
- SQL injection,
- tenant isolation,
- sensitive data exposure

must block production release until resolved or formally accepted.

## Incident Handling

See `docs/operations/runbook.md`.

## Supplied credential handling

Invalid or expired supplied bearer/query tokens always return 401, including local operator mode. Only an absent token may use the explicitly configured non-production operator fallback. A JWT grants administrator privileges only when its `is_admin` claim is the JSON boolean `true`. This does not replace the pending durable identity provider and tenant-membership implementation.

## Workspace claim integrity

Signed tokens must contain expiration, subject and a nonblank string workspace identifier. Profile refresh retains the authenticated workspace instead of assigning a default tenant. Legacy login and development registration use the configured operator workspace. This is not durable tenant membership or production RBAC; those remain release blockers. Tokens missing the required claims must be replaced through login.
