"""Operational probes: GET /health (liveness) and GET /ready (readiness).

Both are UNAUTHENTICATED and live OUTSIDE /v1 (never part of the OpenAI surface).
- /health: 200 the moment the process is up; never touches the model.
- /ready: 200 only after model load + warmup succeed; 503 until then.

Implemented in: PR-1 (health + ready stub), PR-4 (ready reflects real warmup).
See docs/api-reference.md and docs/build-sequence.md.
"""

from __future__ import annotations

# PR-1: define `router = APIRouter()` with /health and /ready.
