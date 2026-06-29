# ADR 0003 — Authentication: one fixed shared key

- **Status:** Accepted
- **Date:** 2026-06-29

## Context

Access control is required, but the deployment model is simple and the requirement
is explicitly a single fixed key — not per-user keys, quotas, or billing.

## Decision

Authenticate with **one fixed shared bearer token** supplied via the `API_KEY`
environment variable. Compare in **constant time** (`hmac.compare_digest`).
**Fail closed:** if no key is configured, the service refuses to start. The key is
a secret: never logged, echoed, or committed.

## Consequences

- No database, user model, or auth server.
- Rotating the key means changing the env value and restarting; all clients share
  it. Multi-key/per-user auth is a future product decision (new ADR), not a quiet
  add.
- 401s use the OpenAI error envelope (`invalid_api_key`).
