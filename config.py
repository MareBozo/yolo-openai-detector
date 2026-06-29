"""Application composition root.

Responsibility: build the FastAPI app, manage the lifespan (load the ONNX model and
run one warmup inference, then mark readiness true), and register routers
(/v1/chat/completions, /v1/models, /health, /ready). Inference must run off the
event loop with a concurrency bound (see docs/architecture.md Section 4).

Implemented across: PR-1 (factory + health/ready), PR-4 (model warmup wires
readiness), PR-2/5/6/7 (routers). See docs/build-sequence.md.

Public interface expected by the Dockerfile and Makefile:

    app  # an ASGI application object, importable as "app.main:app"
"""

from __future__ import annotations


def create_app() -> "object":
    """Build and return the configured ASGI application."""
    raise NotImplementedError("Implement in PR-1; see docs/build-sequence.md")


# The Dockerfile/Makefile import `app.main:app`. PR-1 should bind it, e.g.:
#     app = create_app()
