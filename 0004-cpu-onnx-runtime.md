# ADR 0005 — Licensing: AGPL-3.0 exposure (OPEN — owner decision required)

- **Status:** Open — decision required from the domain owner
- **Date:** 2026-06-29

## Context

Ultralytics YOLO ships under **AGPL-3.0**. AGPL's network-use clause can require
offering source to users who interact with the software over a network — which is
exactly what serving this API does. Ultralytics also sells an **Enterprise
license** that removes the AGPL obligations for production use. Splitting
`ultralytics` out of the serving image (ADR 0004) reduces the surface but does not
clearly eliminate the obligation, since the ONNX weights are derived from the
AGPL model.

## Decision

**Deferred.** This is a business/legal decision for the domain owner, not the
coding agent. Options on the table:

1. Operate under AGPL-3.0 and comply (offer source to interacting users).
2. Obtain an Ultralytics Enterprise license.
3. Switch to a detection model with a more permissive license.

## Consequences (until resolved)

- The project's own `LICENSE` is **not finalized**; `LICENSE` states the situation
  and points here.
- Do not assert a project license beyond what this ADR allows. Do not remove the
  AGPL notice.
- **This document is not legal advice.** Obtain qualified advice before relying on
  any interpretation above.
