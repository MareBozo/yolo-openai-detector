"""Fixed-key bearer authentication dependency.

Extracts the `Authorization: Bearer <key>` token and compares it to the configured
API_KEY in CONSTANT TIME (hmac.compare_digest). On any failure, raise the OpenAI
error envelope with HTTP 401 and code "invalid_api_key" (see docs/architecture.md
Section 5). Never log or echo the key. Applied to all /v1 routes; never to
/health or /ready.

Implemented in: PR-2. See docs/build-sequence.md.
"""

from __future__ import annotations

import hmac


def keys_match(provided: str, expected: str) -> bool:
    """Constant-time comparison of two keys. Never use `==` for this."""
    return hmac.compare_digest(provided.encode(), expected.encode())


def require_api_key() -> None:
    """FastAPI dependency enforcing the bearer key on /v1 routes."""
    raise NotImplementedError("Implement in PR-2; see docs/build-sequence.md")
