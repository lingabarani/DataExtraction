# Production Operations Runbook

## Start-of-Incident Checklist

1. Identify affected user flow.
2. Capture correlation/workflow/job IDs.
3. Check recent deployment/config changes.
4. Check database health.
5. Check Temporal and workers.
6. Check dependent source/service.
7. Contain impact before applying broad fixes.

## Severity Guide

### SEV-1

- broad production outage,
- major security incident,
- data corruption/loss.

### SEV-2

- major feature unavailable,
- large backlog,
- serious degradation.

### SEV-3

- isolated failure with workaround.

## Common Controls

Possible containment actions:

- pause affected worker,
- disable affected source,
- rollback application,
- stop problematic workflow starts,
- quarantine bad records.

Do not perform destructive database operations during incident response without explicit approval.

## Post-Incident

Create:

- timeline,
- root cause,
- contributing factors,
- permanent fix,
- regression test,
- documentation update.
